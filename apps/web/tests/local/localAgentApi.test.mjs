import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { after, before, describe, test } from 'node:test'
import { fileURLToPath } from 'node:url'

import { close, load } from '../helpers/loader.mjs'

const fixture = (name) => JSON.parse(readFileSync(fileURLToPath(new URL(`./fixtures/${name}.json`, import.meta.url)), 'utf8'))
const BASE = 'http://127.0.0.1:8765'
const RUN = 'run_0123456789abcdef'

let A
before(async () => { A = await load('/src/services/localAgentApi.js') })
after(close)

const respond = (status, body) => async () => ({ status, json: async () => { if (body === undefined) throw new Error('no body'); return body } })
const recorder = (status, body) => {
  const calls = []
  const fetchImpl = async (url, init) => { calls.push({ url, init }); return respond(status, body)() }
  return { calls, fetchImpl }
}

describe('Local agent client states', () => {
  test('nothing is sent when no agent is configured', async () => {
    const { calls, fetchImpl } = recorder(200, {})
    const r = await A.getCatalog({ baseUrl: null, fetchImpl })
    assert.equal(r.state, 'not-configured')
    assert.equal(calls.length, 0)
  })

  test('an invalid run id sends nothing', async () => {
    const { calls, fetchImpl } = recorder(200, {})
    for (const bad of ['', 'run_x', '../etc/passwd', 'run_0123456789abcdeg', 'RUN_0123456789ABCDEF']) {
      assert.equal((await A.getRun(bad, { baseUrl: BASE, fetchImpl })).state, 'invalid', bad)
      assert.equal((await A.deleteRun(bad, { baseUrl: BASE, fetchImpl })).state, 'invalid', bad)
    }
    assert.equal(calls.length, 0)
  })

  test('a valid run is read with a GET and recognised only with the expected shape and authority', async () => {
    const data = fixture('run-ip03')
    const { calls, fetchImpl } = recorder(200, data)
    const r = await A.getRun(data.run.run_id, { baseUrl: BASE, fetchImpl })
    assert.equal(r.state, 'ok')
    assert.equal(calls[0].init.method, 'GET')
    assert.equal(calls[0].init.body, undefined)
    assert.match(calls[0].url, /\/api\/local\/runs\/run_[0-9a-f]{16}$/)
  })

  test('a run that claims to be a Backend record or lacks the local authority class is not accepted', async () => {
    const forged = fixture('run-ip03')
    forged.run.authority.backend_record = true
    assert.equal((await A.getRun(forged.run.run_id, { baseUrl: BASE, fetchImpl: recorder(200, forged).fetchImpl })).state, 'bad-response')
    const other = fixture('run-ip03')
    other.run.authority.class = 'BACKEND_AUTHORITATIVE'
    assert.equal((await A.getRun(other.run.run_id, { baseUrl: BASE, fetchImpl: recorder(200, other).fetchImpl })).state, 'bad-response')
    const noDocs = fixture('run-ip03')
    delete noDocs.run.documents.second
    assert.equal((await A.getRun(noDocs.run.run_id, { baseUrl: BASE, fetchImpl: recorder(200, noDocs).fetchImpl })).state, 'bad-response')
  })

  test('every failure class maps to one explicit state', async () => {
    const expect = [[404, { error: { code: 'RUN_UNKNOWN', message: 'no such run' } }, 'refused'], [400, { error: { code: 'BAD_REQUEST', message: 'x' } }, 'refused'], [429, { error: { code: 'BUSY', message: 'x' } }, 'busy'],
      [503, {}, 'unavailable'], [200, { unexpected: true }, 'bad-response'], [302, {}, 'bad-response']]
    for (const [status, body, state] of expect) {
      const r = await A.getRun(RUN, { baseUrl: BASE, fetchImpl: recorder(status, body).fetchImpl })
      assert.equal(r.state, state, String(status))
      assert.equal(r.data, null)
    }
    assert.equal((await A.getRun(RUN, { baseUrl: BASE, fetchImpl: async () => { throw new Error('down') } })).state, 'unavailable')
    assert.equal((await A.getRun(RUN, { baseUrl: BASE, fetchImpl: recorder(200, undefined).fetchImpl })).state, 'bad-response')
  })

  test('a refusal keeps the agent’s stable code and message', async () => {
    const r = await A.getRun(RUN, { baseUrl: BASE, fetchImpl: recorder(404, { error: { code: 'RUN_UNKNOWN', message: 'no such run' } }).fetchImpl })
    assert.deepEqual(r.error, { code: 'RUN_UNKNOWN', message: 'no such run' })
  })
})

describe('Uploads and run creation never carry a path', () => {
  test('an upload sends the bytes as application/pdf and only a label as the name', async () => {
    const { calls, fetchImpl } = recorder(201, { upload_id: 'up_0123456789abcdef', sha256: 'a'.repeat(64) })
    const file = { name: 'C:\\secret\\my docs\\invoice.pdf', size: 1234 }
    const r = await A.uploadPdf(file, { baseUrl: BASE, fetchImpl })
    assert.equal(r.state, 'ok')
    assert.equal(calls[0].init.method, 'POST')
    assert.equal(calls[0].init.headers['Content-Type'], 'application/pdf')
    assert.equal(calls[0].init.body, file)
    assert.ok(!/credentials/.test(JSON.stringify(calls[0].init)))
  })

  test('an empty or oversized file is refused before anything is sent', async () => {
    const { calls, fetchImpl } = recorder(201, {})
    assert.equal((await A.uploadPdf({ name: 'a.pdf', size: 0 }, { baseUrl: BASE, fetchImpl })).error.code, 'EMPTY_UPLOAD')
    assert.equal((await A.uploadPdf({ name: 'a.pdf', size: A.MAX_UPLOAD_BYTES + 1 }, { baseUrl: BASE, fetchImpl })).error.code, 'UPLOAD_TOO_LARGE')
    assert.equal((await A.uploadPdf(null, { baseUrl: BASE, fetchImpl })).state, 'invalid')
    assert.equal(calls.length, 0)
  })

  test('a run is created with JSON ids and flags only', async () => {
    const { calls, fetchImpl } = recorder(202, { run_id: RUN, state: 'queued' })
    const r = await A.createRun({ sources: { first: { kind: 'sample', id: 'inv_base' }, second: { kind: 'sample', id: 'ps_short9' } } }, { baseUrl: BASE, fetchImpl })
    assert.equal(r.state, 'ok')
    assert.equal(calls[0].init.headers['Content-Type'], 'application/json')
    assert.doesNotMatch(calls[0].init.body, /[A-Z]:\\|\.\.\//)
  })
})

describe('File links come from an allowlist', () => {
  test('known keys give a link, anything else gives none', () => {
    assert.equal(A.fileUrl(RUN, 'first.source.pdf', { baseUrl: BASE }), `${BASE}/api/local/runs/${RUN}/files/first.source.pdf`)
    assert.equal(A.fileUrl(RUN, '../../etc/passwd', { baseUrl: BASE }), null)
    assert.equal(A.fileUrl(RUN, 'report.json/../x', { baseUrl: BASE }), null)
    assert.equal(A.fileUrl('run_../x', 'report.json', { baseUrl: BASE }), null)
    assert.equal(A.fileUrl(RUN, 'report.json', { baseUrl: null }), null)
  })
})
