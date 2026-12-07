import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { after, before, describe, test } from 'node:test'
import { fileURLToPath } from 'node:url'

import { close, load } from '../helpers/loader.mjs'

const fixture = (name) => JSON.parse(readFileSync(fileURLToPath(new URL(`./fixtures/${name}.json`, import.meta.url)), 'utf8'))

let M, S
before(async () => {
  M = await load('/src/pages/dashboard/documents/local/localModel.js')
  S = await load('/src/pages/dashboard/documents/local/startModel.js')
})
after(close)

describe('Golden path view (invoice 10 versus packing slip 9), built from a REAL local run', () => {
  const view = () => M.buildRunView(fixture('run-ip03'))

  test('both document identities and the seven stage statuses are shown', () => {
    const v = view()
    assert.equal(v.documents.length, 2)
    for (const d of v.documents) {
      assert.match(d.sha256, /^[0-9a-f]{64}$/)
      assert.equal(d.stages.length, 7)
      assert.deepEqual(d.stages.map((s) => s.stage), M.STAGES)
      assert.ok(d.stages.every((s) => s.ran === true && s.tone === 'green'), d.role)
      assert.equal(d.output.outcome, 'processed')
    }
    assert.equal(v.documents[0].output.documentType, 'invoice')
    assert.equal(v.documents[1].output.documentType, 'packing_slip')
  })

  test('the quantity finding is a MISMATCH with raw and normalized values 10 and 9 for SKU BK-R201', () => {
    const v = view()
    const q = v.findings.find((f) => f.id === 'IP-12:BK-R201')
    assert.ok(q)
    assert.equal(q.outcome, 'MISMATCH')
    assert.equal(q.item, 'BK-R201')
    assert.equal(q.A.raw, '10')
    assert.equal(q.B.raw, '9')
    assert.equal(q.A.normalized, '10')
    assert.equal(q.B.normalized, '9')
    assert.equal(q.A.documentType, 'invoice')
    assert.equal(q.B.documentType, 'packing_slip')
    assert.equal(q.A.inputRole, 'first')
    assert.equal(q.B.inputRole, 'second')
    assert.ok(q.reasons.includes('QUANTITY_DIFFERS'))
    assert.ok(q.attention)
  })

  test('evidence identifiers and source locations are carried, and only real ids are shown', () => {
    const q = view().findings.find((f) => f.id === 'IP-12:BK-R201')
    for (const s of [q.A, q.B]) {
      assert.match(s.evidenceId, /^ev_[0-9a-f]{16}$/)
      assert.equal(s.evidenceStatus, 'location_verified')
      assert.match(s.locationText, /^page 1 · block \d+ · block$/)
    }
  })

  test('the relationship is an assumption and is never shown as verified', () => {
    const v = view()
    assert.equal(v.relationship.mode, 'synthetic_fixture_assumed')
    assert.equal(v.relationship.verified, false)
    assert.match(v.relationship.label, /NOT verified/)
    assert.equal(v.authority.class, 'LOCAL_TEST_RUN_NON_AUTHORITATIVE')
    assert.equal(v.authority.backend_record, false)
  })

  test('the comparison category and the human-review request are reported, not turned into approval', () => {
    const v = view()
    assert.equal(v.comparison.state, 'compared')
    assert.equal(v.comparison.category, 'potential_mismatch')
    assert.equal(v.comparison.humanReviewNeeded, true)
    assert.equal(M.CATEGORY_LABEL[v.comparison.category], 'Potential mismatch')
    assert.ok(v.attentionCount >= 1)
  })

  test('reports and source files are offered only when the agent says they exist', () => {
    const v = view()
    assert.deepEqual(M.reportLinks(v).map((l) => l.key), ['report.md', 'report.json', 'comparison.json', 'comparison_report.md', 'advisory.json'])
    assert.deepEqual(M.evidenceAvailability(v, 'first'), { source: true, report: true, annotated: true })
    const gone = fixture('run-ip03')
    gone.run.files['first.evidence_annotated.pdf'] = false
    gone.run.files['report.md'] = false
    const v2 = M.buildRunView(gone)
    assert.equal(M.evidenceAvailability(v2, 'first').annotated, false)
    assert.ok(!M.reportLinks(v2).some((l) => l.key === 'report.md'))
  })
})

describe('Other real runs', () => {
  test('a matched run has no attention beyond the machine’s own statement', () => {
    const v = M.buildRunView(fixture('run-ip01-matched'))
    assert.equal(v.comparison.category, 'matched_within_checked_scope')
    assert.equal(v.findings.find((f) => f.id === 'IP-12:BK-R201').outcome, 'MATCH')
    assert.equal(v.findings.find((f) => f.id === 'IP-12:BK-R201').attention, false)
  })

  test('a classifier refusal keeps the refusal visible and manufactures nothing', () => {
    const v = M.buildRunView(fixture('run-refused-classifier'))
    const d = v.documents[0]
    assert.equal(d.output.outcome, 'not_processed')
    assert.equal(d.output.documentType, null)
    assert.ok(d.output.score < d.output.threshold)
    assert.equal(d.output.candidates, 0)
    assert.equal(v.comparison.state, 'refused')
    assert.ok(v.comparison.refusalCodes.includes('DOCUMENT_NOT_PROCESSED'))
    assert.deepEqual(v.findings, [])
    assert.equal(d.stages.find((s) => s.stage === 'extraction').status, 'type_unresolved')
    assert.equal(d.stages.find((s) => s.stage === 'extraction').tone, 'gold')
    assert.equal(d.stages.find((s) => s.stage === 'output').status, 'not_processed')
    assert.equal(d.stages.find((s) => s.stage === 'output').tone, 'maroon')
    assert.deepEqual(d.output.issues.map((i) => i.code), ['TYPE_UNRESOLVED'])
  })

  test('an unresolved relationship is refused, with both documents still processed', () => {
    const v = M.buildRunView(fixture('run-unresolved'))
    assert.ok(v.documents.every((d) => d.output.outcome === 'processed'))
    assert.ok(v.comparison.refusalCodes.includes('RELATIONSHIP_UNRESOLVED'))
    assert.equal(v.request.relationship, 'unresolved')
    assert.equal(v.relationship.mode, 'unresolved')
  })

  test('an unsupported pair is refused with PAIR_NOT_CONFIGURED', () => {
    const v = M.buildRunView(fixture('run-unsupported-pair'))
    assert.ok(v.comparison.refusalCodes.includes('PAIR_NOT_CONFIGURED'))
    assert.equal(v.comparison.category, null)
    assert.equal(v.outcome.code, 'COMPARISON_REFUSED')
  })

  test('a failed stage is attributed to its stage; no Output and no comparison exist', () => {
    const v = M.buildRunView(fixture('run-failed-stage'))
    const d = v.documents[0]
    assert.equal(d.processingState, 'failed')
    assert.equal(d.failedStage, 'extraction')
    assert.equal(d.output, null)
    assert.equal(d.stages.find((s) => s.stage === 'extraction').tone, 'maroon')
    assert.equal(d.stages.find((s) => s.stage === 'output').status, 'not_run')
    assert.equal(v.comparison.state, 'not_run')
    assert.equal(v.outcome.code, 'DOCUMENT_PROCESSING_FAILED')
    assert.deepEqual(v.findings, [])
  })
})

describe('Robustness of the view model', () => {
  test('a malformed comparison yields no findings instead of an error', () => {
    const data = fixture('run-ip03')
    for (const bad of [null, {}, { findings: 'x' }, { findings: null }, []]) {
      assert.deepEqual(M.buildFindings(bad), [])
    }
    data.comparison = { findings: [{ finding_id: 'X', outcome: 'APPROVED', sides: {} }] }
    const v = M.buildRunView(data)
    assert.equal(v.findings[0].outcome, null)
    assert.equal(v.findings[0].A.present, false)
  })

  test('an evidence id that is not the documented form is never displayed as one', () => {
    const data = fixture('run-ip03')
    data.comparison.findings[0].sides.A.evidence_id = '<script>alert(1)</script>'
    assert.equal(M.buildRunView(data).findings[0].A.evidenceId, null)
  })

  test('state descriptions exist for every client state and never say approved', () => {
    for (const state of ['idle', 'loading', 'not-configured', 'invalid', 'refused', 'busy', 'unavailable', 'bad-response', 'not-found', 'ok']) {
      const t = M.describeLocalState(state)
      assert.ok(t.title.length > 0, state)
      assert.doesNotMatch(`${t.title} ${t.message}`, /\bapproved\b/i)
    }
    assert.equal(M.describeLocalState('nonsense').title, M.describeLocalState('bad-response').title)
  })

  test('terminal states are recognised', () => {
    assert.equal(M.isTerminal({ state: 'completed' }), true)
    assert.equal(M.isTerminal({ state: 'failed' }), true)
    assert.equal(M.isTerminal({ state: 'running' }), false)
    assert.equal(M.isTerminal({ state: 'queued' }), false)
    assert.equal(M.isTerminal(null), false)
  })
})

describe('Start form logic', () => {
  test('a scenario fills the documents and pair but never the relationship declaration', () => {
    const next = S.applyScenario({ first: 'inv_base', second: 'ps_short9', pair_id: 'invoice_packing_slip' })
    assert.deepEqual(next.first, { kind: 'sample', sampleId: 'inv_base', file: null })
    assert.equal(next.pairId, 'invoice_packing_slip')
    assert.equal('declare' in next, false)
    assert.equal(S.applyScenario(null), null)
  })

  test('the form is incomplete until both documents are chosen and valid', () => {
    const form = { first: S.emptySlot(), second: S.emptySlot() }
    assert.equal(S.formErrors(form).length, 2)
    form.first.sampleId = 'inv_base'
    form.second = { kind: 'upload', sampleId: '', file: { size: 0 } }
    assert.match(S.formErrors(form)[0], /empty/)
    form.second.file = { size: 11 * 1024 * 1024 }
    assert.match(S.formErrors(form)[0], /10 MB/)
    form.second.file = { size: 5000 }
    assert.deepEqual(S.formErrors(form), [])
  })

  test('the request carries ids and flags only; no relationship is declared unless the tester confirms', () => {
    const form = { first: { kind: 'sample', sampleId: 'inv_base', file: null }, second: { kind: 'upload', sampleId: '', file: { size: 10 } }, pairId: '', declare: false, strictUnits: false }
    const body = S.buildRequest(form, { second: 'up_0123456789abcdef' })
    assert.deepEqual(body.sources, { first: { kind: 'sample', id: 'inv_base' }, second: { kind: 'upload', id: 'up_0123456789abcdef' } })
    assert.equal(body.relationship, 'unresolved')
    assert.equal(body.synthetic_attestation, null)
    assert.equal(body.pair_id, null)
    const declared = S.buildRequest({ ...form, declare: true, pairId: 'invoice_packing_slip', strictUnits: true }, { second: 'up_0123456789abcdef' })
    assert.equal(declared.relationship, 'declared_synthetic')
    assert.equal(declared.synthetic_attestation, true)
    assert.equal(declared.pair_id, 'invoice_packing_slip')
    assert.equal(declared.strict_units, true)
    assert.doesNotMatch(JSON.stringify(declared), /[A-Za-z]:\\|\.\.\//)
  })
})
