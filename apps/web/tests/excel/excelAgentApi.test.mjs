import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { after, before, describe, test } from 'node:test'
import { fileURLToPath } from 'node:url'

import { close, load } from '../helpers/loader.mjs'

const fixture = (name) => JSON.parse(readFileSync(fileURLToPath(new URL(`./fixtures/${name}.json`, import.meta.url)), 'utf8'))
const BASE = 'http://127.0.0.1:8765'
let api
before(async () => { api = await load('/src/services/excelAgentApi.js') })
after(close)

function fakeFetch(status, body, seen = []) {
  return async (url, init) => {
    seen.push({ url, init })
    return { status, json: async () => (body === undefined ? Promise.reject(new Error('no body')) : body) }
  }
}

describe('Excel agent client', () => {
  test('a real run view passes the shape check; a PDF run view does not', async () => {
    const ok = await api.getXlRun('xrun_0123456789abcdef', { baseUrl: BASE, fetchImpl: fakeFetch(200, fixture('xl-run-completed')) })
    assert.equal(ok.state, 'ok')
    const pdfLike = await api.getXlRun('xrun_0123456789abcdef', { baseUrl: BASE, fetchImpl: fakeFetch(200, { run: { schema: 'local-agent-run/1' } }) })
    assert.equal(pdfLike.state, 'bad-response')
  })

  test('ids are validated before anything is sent', async () => {
    const seen = []
    for (const bad of ['../x', 'run_0123456789abcdef', 'xrun_0123456789ABCDEF', '', null]) {
      assert.equal((await api.getXlRun(bad, { baseUrl: BASE, fetchImpl: fakeFetch(200, {}, seen) })).state, 'invalid')
      assert.equal((await api.getXlEvidence('xrun_0123456789abcdef', bad, { baseUrl: BASE, fetchImpl: fakeFetch(200, {}, seen) })).state, 'invalid')
    }
    assert.equal((await api.getXlGrid('xrun_0123456789abcdef', 'c', 1, { baseUrl: BASE, fetchImpl: fakeFetch(200, {}, seen) })).state, 'invalid')
    assert.equal((await api.getXlComparisons('xrun_0123456789abcdef', { status: 'ANY' }, { baseUrl: BASE, fetchImpl: fakeFetch(200, {}, seen) })).state, 'invalid')
    assert.equal(seen.length, 0)
    assert.equal(api.xlFileUrl('xrun_0123456789abcdef', '../../etc/passwd', { baseUrl: BASE }), null)
    assert.equal(api.xlFileUrl('xrun_0123456789abcdef', 'report.md', { baseUrl: BASE }), `${BASE}/api/local/xl/runs/xrun_0123456789abcdef/files/report.md`)
  })

  test('uploads send bytes and a label only; runs need the attestation', async () => {
    const seen = []
    const file = { size: 10, name: 'C:\\secret\\folder\\book.xlsx' }
    await api.uploadXlsx(file, { baseUrl: BASE, fetchImpl: fakeFetch(201, { upload_id: 'xup_0123456789abcdef', sha256: 'a'.repeat(64) }, seen) })
    assert.equal(seen[0].init.body, file)
    assert.equal(seen[0].init.headers['Content-Type'], 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    assert.equal((await api.uploadXlsx({ size: 6 * 1024 * 1024 }, { baseUrl: BASE })).error.code, 'UPLOAD_TOO_LARGE')
    assert.equal((await api.createXlRun({ sources: {} }, { baseUrl: BASE, fetchImpl: fakeFetch(201, {}, seen) })).state, 'invalid')
  })

  test('refusals carry the agent code; a stopped agent is unavailable; not configured sends nothing', async () => {
    const r = await api.reconcileXlRun('xrun_0123456789abcdef', { a: {}, b: {} }, { baseUrl: BASE, fetchImpl: fakeFetch(400, { error: { code: 'ITEM_CODE_REQUIRED', message: 'Document A: exactly one column must be mapped as the item code' } }) })
    assert.deepEqual([r.state, r.error.code], ['refused', 'ITEM_CODE_REQUIRED'])
    const down = await api.getXlCatalog({ baseUrl: BASE, fetchImpl: async () => { throw new Error('ECONNREFUSED') } })
    assert.equal(down.state, 'unavailable')
    assert.equal((await api.getXlCatalog({ baseUrl: null })).state, 'not-configured')
    const ev = await api.getXlEvidence('xrun_0123456789abcdef', 'XF-0001', { baseUrl: BASE, fetchImpl: fakeFetch(200, fixture('xl-evidence-tampered')) })
    assert.equal(ev.state, 'ok')
  })
})
