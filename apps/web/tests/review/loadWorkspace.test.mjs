import assert from 'node:assert/strict'
import { after, before, describe, test } from 'node:test'

import { close, load } from '../helpers/loader.mjs'

const U = (n) => `${String(n).repeat(8)}-${String(n).repeat(4)}-4${String(n).repeat(3)}-8${String(n).repeat(3)}-${String(n).repeat(12)}`
const [RUN, FIND, CASE, IDOC, IVER, PDOC, PVER] = [1, 2, 3, 4, 5, 6, 7].map(U)
const BASE = 'https://backend.test/api/v1'

const BODIES = {
  detail: { representation: 'DETAILED_COMPARISON', comparison_id: `cmp-syn-${RUN}`, source_versions: [IVER, PVER], link_confirmation_id: CASE, scope: { lot_ref: 'LOT-SYN-A' }, comparison_outcome: 'POTENTIAL_DISCREPANCY', freshness: 'CURRENT', current_reliance: 'UNKNOWN', differences: [{ field: 'quantity', invoice_value: 100, packing_list_value: 110, uom: 'carton' }] },
  'lifecycle-summary': { representation: 'LIFECYCLE_SUMMARY', comparison: { execution_state: 'COMPLETED', freshness: 'CURRENT' } },
  finding: { finding_id: FIND, revision: 1, field: 'quantity', disposition: 'OPEN' },
  metadata: { version_id: IVER, document_id: IDOC, provenance_revision: 1, evidence_availability: 'AVAILABLE', observed_at: '2026-12-06T10:00:00+00:00' },
  'version-scope-links': { reference: CASE, revision: 1, disposition: 'QUALIFIED' },
}

function backend({ fail = {} } = {}) {
  const calls = []
  const fetchImpl = async (url, init) => {
    calls.push({ url, init })
    const key = Object.keys(BODIES).find((k) => url.includes(k) || (k === 'finding' && url.includes('/findings/')))
    const status = fail[key] || 200
    return { status, json: async () => BODIES[key] }
  }
  return { calls, options: { baseUrl: BASE, fetchImpl } }
}

let w
before(async () => { w = await load('/src/pages/dashboard/documents/review/loadWorkspace.js') })
after(close)

const full = { runId: RUN, runRevision: '1', findingId: FIND, findingRevision: '1', caseId: CASE, invoiceDocument: IDOC, invoiceVersion: IVER, packingDocument: PDOC, packingVersion: PVER }

describe('what is requested', () => {
  test('nothing is requested when no identifier is given', async () => {
    const b = backend()
    const out = await w.loadWorkspace({}, b.options)
    assert.equal(b.calls.length, 0)
    assert.deepEqual(Object.values(out).map((r) => r.state), ['idle', 'idle', 'idle', 'idle', 'idle', 'idle'])
  })

  test('only the parts with valid identifiers are requested', async () => {
    let b = backend()
    await w.loadWorkspace({ runId: RUN, runRevision: '1' }, b.options)
    assert.equal(b.calls.length, 2)
    assert.ok(b.calls.every((c) => /comparison-runs/.test(c.url)))

    b = backend()
    await w.loadWorkspace({ findingId: FIND, findingRevision: '1' }, b.options)
    assert.equal(b.calls.length, 1)

    b = backend()
    await w.loadWorkspace({ caseId: CASE, invoiceDocument: IDOC, invoiceVersion: IVER }, b.options)   // an incomplete pair is not requested
    assert.equal(b.calls.length, 0)

    b = backend()
    await w.loadWorkspace({ runId: 'nope', runRevision: '1', findingId: FIND, findingRevision: 'x' }, b.options)
    assert.equal(b.calls.length, 0)
  })

  test('a full request is five independent read-only GETs plus the summary, and nothing else', async () => {
    const b = backend()
    const out = await w.loadWorkspace(full, b.options)
    assert.equal(b.calls.length, 6)
    assert.ok(b.calls.every((c) => c.init.method === 'GET' && !('body' in c.init) && c.init.credentials === 'include'))
    assert.deepEqual(Object.values(out).map((r) => r.state), ['ok', 'ok', 'ok', 'ok', 'ok', 'ok'])
    assert.equal(out.detail.data.freshness, 'CURRENT')
    assert.equal(out.detail.data.current_reliance, 'UNKNOWN')
  })

  test('no Backend means no request and no data', async () => {
    const b = backend()
    const out = await w.loadWorkspace(full, { ...b.options, baseUrl: null })
    assert.equal(b.calls.length, 0)
    assert.ok(Object.values(out).every((r) => r.state === 'not-configured' && r.data === null))
  })
})

describe('failures stay independent', () => {
  test('one denied read does not hide the others', async () => {
    const out = await w.loadWorkspace(full, backend({ fail: { detail: 404 } }).options)
    assert.equal(out.detail.state, 'denied')
    assert.equal(out.finding.state, 'ok')
    assert.equal(out.invoice.state, 'ok')
  })

  test('an outage, a missing session and a malformed answer are each reported where they happen', async () => {
    const out = await w.loadWorkspace(full, backend({ fail: { finding: 503, metadata: 401, 'version-scope-links': 500 } }).options)
    assert.equal(out.finding.state, 'unavailable')
    assert.equal(out.invoice.state, 'unauthenticated')
    assert.equal(out.packing.state, 'unauthenticated')
    assert.equal(out.link.state, 'unavailable')
    assert.equal(out.detail.state, 'ok')
  })
})
