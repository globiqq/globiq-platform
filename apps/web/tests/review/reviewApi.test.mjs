import assert from 'node:assert/strict'
import { after, before, describe, test } from 'node:test'

import { close, load } from '../helpers/loader.mjs'

const RUN = '11111111-1111-4111-8111-111111111111'
const CASE = '22222222-2222-4222-8222-222222222222'
const DOC = '33333333-3333-4333-8333-333333333333'
const VER = '44444444-4444-4444-8444-444444444444'
const BASE = 'https://backend.test/api/v1'

const DETAIL = {
  representation: 'DETAILED_COMPARISON', comparison_id: `cmp-syn-${RUN}`, source_versions: [VER, DOC], link_confirmation_id: CASE,
  scope: { lot_ref: 'LOT-SYN-A' }, comparison_outcome: 'POTENTIAL_DISCREPANCY', freshness: 'CURRENT', current_reliance: 'UNKNOWN',
  differences: [{ field: 'quantity', invoice_value: 100, packing_list_value: 110, uom: 'carton' }],
}
const SUMMARY = { representation: 'LIFECYCLE_SUMMARY', comparison: { execution_state: 'COMPLETED', freshness: 'CURRENT' } }
const FINDING = { finding_id: DOC, revision: 1, field: 'quantity', disposition: 'OPEN' }
const META = { version_id: VER, document_id: DOC, provenance_revision: 2, evidence_availability: 'AVAILABLE', observed_at: '2026-12-06T10:00:00+00:00' }
const LINK = { reference: CASE, revision: 1, disposition: 'QUALIFIED' }

function stub(status, body, { throws = false, badJson = false } = {}) {
  const calls = []
  const fetchImpl = async (url, init) => {
    calls.push({ url, init })
    if (throws) throw new TypeError('network down')
    return { status, json: async () => { if (badJson) throw new SyntaxError('x'); return body } }
  }
  return { calls, options: { baseUrl: BASE, fetchImpl } }
}

let api
before(async () => { api = await load('/src/services/reviewApi.js') })
after(close)

describe('request shape', () => {
  test('every route is one GET with no body, credentials included and no cache', async () => {
    const cases = [
      [() => api.getComparisonDetail({ runId: RUN, revision: 3 }, s.options), DETAIL, `${BASE}/comparison-runs/${RUN}/revisions/3/detail`],
      [() => api.getComparisonSummary({ runId: RUN, revision: '3' }, s.options), SUMMARY, `${BASE}/comparison-runs/${RUN}/revisions/3/lifecycle-summary`],
      [() => api.getFinding({ findingId: DOC, revision: 1 }, s.options), FINDING, `${BASE}/findings/${DOC}/revisions/1`],
      [() => api.getVersionMetadata({ caseId: CASE, documentId: DOC, versionId: VER }, s.options), META, `${BASE}/trade-cases/${CASE}/documents/${DOC}/versions/${VER}/metadata`],
    ]
    var s
    for (const [call, body, url] of cases) {
      s = stub(200, body)
      const result = await call()
      assert.equal(result.state, 'ok', url)
      assert.equal(s.calls.length, 1)
      assert.equal(s.calls[0].url, url)
      assert.equal(s.calls[0].init.method, 'GET')
      assert.equal(s.calls[0].init.credentials, 'include')
      assert.equal(s.calls[0].init.cache, 'no-store')
      assert.equal('body' in s.calls[0].init, false)
      assert.deepEqual(s.calls[0].init.headers, { Accept: 'application/json' })
    }
  })

  test('the link route sends exactly the four version query parameters', async () => {
    const s = stub(200, LINK)
    const ids = { caseId: CASE, invoiceDocument: DOC, invoiceVersion: VER, packingDocument: RUN, packingVersion: CASE }
    assert.equal((await api.getLinkState(ids, s.options)).state, 'ok')
    const url = new URL(s.calls[0].url)
    assert.equal(url.pathname, `/api/v1/trade-cases/${CASE}/version-scope-links`)
    assert.deepEqual([...url.searchParams.keys()].sort(), ['invoice_document', 'invoice_version', 'packing_document', 'packing_version'])
    assert.equal(s.calls[0].init.method, 'GET')
  })

  test('identifiers are trimmed and lower-cased, and a trailing slash on the base URL is harmless', async () => {
    const s = stub(200, DETAIL)
    s.options.baseUrl = `${BASE}///`
    await api.getComparisonDetail({ runId: `  ${RUN.toUpperCase()}  `, revision: ' 07 ' }, s.options)
    assert.equal(s.calls[0].url, `${BASE}/comparison-runs/${RUN}/revisions/7/detail`)
  })
})

describe('nothing is sent when it should not be', () => {
  test('without a configured Backend nothing is requested and no sample data is returned', async () => {
    const calls = []
    const options = { baseUrl: null, fetchImpl: async (...a) => { calls.push(a) } }
    const results = await Promise.all([
      api.getComparisonDetail({ runId: RUN, revision: 1 }, options),
      api.getFinding({ findingId: DOC, revision: 1 }, options),
      api.getVersionMetadata({ caseId: CASE, documentId: DOC, versionId: VER }, options),
    ])
    assert.deepEqual(results.map((r) => r.state), ['not-configured', 'not-configured', 'not-configured'])
    assert.deepEqual(results.map((r) => r.data), [null, null, null])
    assert.equal(calls.length, 0)
  })

  test('invalid identifiers never reach the network', async () => {
    const s = stub(200, DETAIL)
    const bad = ['', 'not-a-uuid', '../../etc/passwd', `${RUN}/../x`, `${RUN}?x=1`, `${RUN}#frag`, 'null', undefined, null, 42, `${RUN}00`]
    for (const value of bad) {
      assert.equal((await api.getComparisonDetail({ runId: value, revision: 1 }, s.options)).state, 'invalid', String(value))
      assert.equal((await api.getFinding({ findingId: value, revision: 1 }, s.options)).state, 'invalid', String(value))
      assert.equal((await api.getVersionMetadata({ caseId: value, documentId: DOC, versionId: VER }, s.options)).state, 'invalid')
    }
    for (const revision of [0, '0', -1, '-1', 1.5, '1.5', '1e3', '', null, undefined, 'abc', 2147483648, '99999999999']) {
      assert.equal((await api.getComparisonDetail({ runId: RUN, revision }, s.options)).state, 'invalid', String(revision))
    }
    assert.equal((await api.getLinkState({ caseId: CASE, invoiceDocument: DOC, invoiceVersion: VER, packingDocument: RUN, packingVersion: 'x' }, s.options)).state, 'invalid')
    assert.equal(s.calls.length, 0)
  })
})

describe('status mapping (it never throws)', () => {
  const table = [[400, 'invalid'], [401, 'unauthenticated'], [403, 'unauthenticated'], [404, 'denied'], [405, 'bad-response'], [409, 'bad-response'],
    [429, 'unavailable'], [500, 'unavailable'], [503, 'unavailable'], [302, 'bad-response'], [204, 'bad-response']]
  for (const [status, state] of table) {
    test(`HTTP ${status} is "${state}" and carries no data`, async () => {
      const s = stub(status, DETAIL)
      const result = await api.getComparisonDetail({ runId: RUN, revision: 1 }, s.options)
      assert.equal(result.state, state)
      assert.equal(result.data, null)
      assert.equal(result.httpStatus, status)
    })
  }

  test('a network failure and an unreadable body are reported, not thrown', async () => {
    assert.equal((await api.getComparisonDetail({ runId: RUN, revision: 1 }, stub(200, null, { throws: true }).options)).state, 'network-error')
    assert.equal((await api.getComparisonDetail({ runId: RUN, revision: 1 }, stub(200, null, { badJson: true }).options)).state, 'bad-response')
  })

  test('different denial causes are indistinguishable to the page', async () => {
    const a = await api.getFinding({ findingId: DOC, revision: 1 }, stub(404, { detail: 'wrong tenant' }).options)
    const b = await api.getFinding({ findingId: DOC, revision: 1 }, stub(404, { detail: 'stale run' }).options)
    assert.deepEqual(a, b)
  })
})

describe('responses are refused unless they match the Backend contract exactly', () => {
  const refuse = async (call, body) => assert.equal((await call(stub(200, body).options)).state, 'bad-response', JSON.stringify(body).slice(0, 80))
  const detail = (o) => api.getComparisonDetail({ runId: RUN, revision: 1 }, o)
  const finding = (o) => api.getFinding({ findingId: DOC, revision: 1 }, o)

  test('an unexpected extra field is never accepted', async () => {
    await refuse(detail, { ...DETAIL, audit_payload: {} })
    await refuse((o) => api.getComparisonSummary({ runId: RUN, revision: 1 }, o), { ...SUMMARY, note: 'x' })
    await refuse(finding, { ...FINDING, reviewer_notes: 'x' })
    await refuse((o) => api.getVersionMetadata({ caseId: CASE, documentId: DOC, versionId: VER }, o), { ...META, storage_path: '/srv/x' })
    await refuse((o) => api.getLinkState({ caseId: CASE, invoiceDocument: DOC, invoiceVersion: VER, packingDocument: RUN, packingVersion: CASE }, o), { ...LINK, digest: 'x' })
  })

  test('a missing field is never accepted', async () => {
    const { freshness, ...rest } = DETAIL
    await refuse(detail, rest)
    await refuse(finding, { finding_id: DOC, revision: 1 })
    await refuse(detail, [])
    await refuse(detail, null)
  })

  test('values the Backend never produces are refused rather than displayed', async () => {
    await refuse(detail, { ...DETAIL, freshness: 'STALE' })
    await refuse(detail, { ...DETAIL, freshness: 'UNAVAILABLE' })
    await refuse(detail, { ...DETAIL, current_reliance: 'VERIFIED_NO_HOLD' })
    await refuse(detail, { ...DETAIL, comparison_outcome: 'APPROVED' })
    await refuse(detail, { ...DETAIL, comparison_outcome: 'NOT_RUN' })
    await refuse((o) => api.getComparisonSummary({ runId: RUN, revision: 1 }, o), { ...SUMMARY, comparison: { execution_state: 'RUNNING', freshness: 'CURRENT' } })
    await refuse(finding, { ...FINDING, disposition: 'CLOSED_RESOLVED' })
    await refuse(finding, { ...FINDING, field: 'net_weight' })
    await refuse((o) => api.getLinkState({ caseId: CASE, invoiceDocument: DOC, invoiceVersion: VER, packingDocument: RUN, packingVersion: CASE }, o), { ...LINK, disposition: 'VERIFIED' })
    await refuse((o) => api.getVersionMetadata({ caseId: CASE, documentId: DOC, versionId: VER }, o), { ...META, evidence_availability: 'VERIFIED' })
  })

  test('a differences row with extra or missing keys is refused', async () => {
    await refuse(detail, { ...DETAIL, differences: [{ field: 'quantity', invoice_value: 1 }] })
    await refuse(detail, { ...DETAIL, differences: [{ field: 'quantity', invoice_value: 1, packing_list_value: 2, uom: 'x', approved: true }] })
  })
})
