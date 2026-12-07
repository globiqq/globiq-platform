import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { after, before, describe, test } from 'node:test'
import { fileURLToPath } from 'node:url'

import { close, load } from '../helpers/loader.mjs'

const fixture = (name) => readFileSync(fileURLToPath(new URL(`./fixtures/${name}.json`, import.meta.url)), 'utf8')
const RUN = '11111111-1111-4111-8111-111111111111'

let m
before(async () => { m = await load('/src/pages/dashboard/documents/review/reviewModel.js') })
after(close)

describe('selectors', () => {
  test('are read from the address, trimmed, lower-cased and bounded', () => {
    const p = new URLSearchParams({ run: `  ${RUN.toUpperCase()} `, rev: ' 2 ', finding: 'x'.repeat(500) })
    const s = m.parseSelectors(p)
    assert.equal(s.runId, RUN)
    assert.equal(s.runRevision, '2')
    assert.equal(s.findingId.length, 64)
    assert.equal(s.caseId, '')
    assert.equal(m.hasComparison(s), true)
    assert.equal(m.hasFinding(s), false)
    assert.equal(m.hasVersions(s), false)
  })

  test('a comparison needs a valid id and a positive revision', () => {
    assert.equal(m.hasComparison({ runId: RUN, runRevision: '0' }), false)
    assert.equal(m.hasComparison({ runId: 'nope', runRevision: '1' }), false)
  })
})

describe('state wording', () => {
  test('every state has an honest, neutral description', () => {
    for (const state of ['idle', 'loading', 'not-configured', 'invalid', 'unauthenticated', 'denied', 'unavailable', 'network-error', 'bad-response', 'ok']) {
      assert.ok(m.describeState(state).title, state)
    }
    assert.equal(m.describeState('something-new').title, m.describeState('bad-response').title)
  })

  test('a denial does not say why', () => {
    const text = m.describeState('denied').message.toLowerCase()
    assert.match(text, /does not say which/)
    assert.doesNotMatch(m.describeState('denied').title.toLowerCase(), /forbidden|wrong organization|stale/)
  })
})

describe('advisory preview', () => {
  test('a real adapter output (IP03) is accepted and summarised without upgrading it', () => {
    const r = m.parseAdvisory(fixture('advisory-ip03'))
    assert.equal(r.ok, true, r.errors.join('; '))
    const v = r.view
    assert.equal(v.findings.length, 9)
    assert.equal(v.reviewRequiredCount, 1)
    assert.equal(v.matchCount, 8)
    assert.equal(v.pairDisplayable, false)
    assert.equal(v.relationshipMode, 'synthetic_fixture_assumed')
    const f = v.findings.find((x) => x.reviewRequired)
    assert.equal(f.outcome, 'MISMATCH')
    assert.deepEqual([f.first.raw, f.second.raw], ['10', '9'])
    assert.equal(f.units, 'POLICY_BLOCKED')
    assert.equal(f.outcomeMapping, 'UNSUPPORTED')
    assert.match(f.first.evidenceId, /^ev_[0-9a-f]{16}$/)
    assert.deepEqual(v.documents.map((d) => d.familyStatus).sort(), ['MAPPED', 'POLICY_BLOCKED'])
    assert.ok(v.openDecisions.includes('Q8'))
  })

  test('a refused comparison previews as nothing compared', () => {
    const r = m.parseAdvisory(fixture('advisory-refused'))
    assert.equal(r.ok, true)
    assert.equal(r.view.findings.length, 0)
    assert.equal(r.view.overallStatus, 'not_run')
  })

  test('everything that could pass advice off as authority is rejected', () => {
    const base = JSON.parse(fixture('advisory-ip04'))
    const cases = {
      'unknown version': (d) => { d.advisory_contract.version = 'stage09-advisory/2' },
      'verified relationship': (d) => { d.relationship.independently_verified = true },
      'authority upgraded': (d) => { d.authority.backend_finding = true },
      'granted authority': (d) => { d.authority.granted_authority = 'REVIEWER' },
      'human review completed': (d) => { d.authority.human_review_completed = true },
      'decision-like key at the root': (d) => { d.approved = true },
      'decision-like key deep inside': (d) => { d.findings[0].sides.first.verified = true },
      'claimed backend binding': (d) => { d.documents[0].backend_binding = { status: 'BOUND', document_version_id: '11111111-1111-4111-8111-111111111111' } },
      'bad digest': (d) => { d.documents[0].source_digest = 'abc' },
      'three documents': (d) => { d.documents.push(d.documents[0]) },
      'no findings list': (d) => { delete d.findings },
    }
    for (const [name, mutate] of Object.entries(cases)) {
      const doc = structuredClone(base)
      mutate(doc)
      const r = m.parseAdvisory(JSON.stringify(doc))
      assert.equal(r.ok, false, name)
      assert.equal(r.view, null, name)
      assert.ok(r.errors.length > 0, name)
    }
  })

  test('unreadable input is rejected with a reason', () => {
    for (const text of ['', 'not json', '[]', '"x"', 'null', '{}']) assert.equal(m.parseAdvisory(text).ok, false, text)
    assert.equal(m.parseAdvisory('x'.repeat(m.ADVISORY_MAX_BYTES + 1)).ok, false)
    assert.equal(m.parseAdvisory(undefined).ok, false)
  })

  test('an evidence id that is not valid is never shown as one', () => {
    const doc = JSON.parse(fixture('advisory-ip04'))
    doc.findings[0].sides.first.evidence.evidence_id = 'ev_zzz'
    const view = m.parseAdvisory(JSON.stringify(doc)).view
    assert.equal(view.findings[0].first.evidenceId, null)
  })

  test('machine wording never says approved, verified or matched-in-the-Backend-sense', () => {
    const labels = [...Object.values(m.MACHINE_OUTCOME_LABEL), ...Object.values(m.MAPPING_LABEL)].join(' ').toLowerCase()
    for (const word of ['approved', 'verified', 'certified', 'compliant', 'accepted']) assert.equal(labels.includes(word), false, word)
    assert.ok(Object.values(m.MACHINE_OUTCOME_LABEL).every((l) => l.startsWith('Machine:')))
  })

  test('locations are described without inventing coordinates', () => {
    assert.equal(m.locationText(null), 'No location')
    assert.equal(m.locationText({}), 'No location')
    assert.equal(m.locationText({ page_number: 2, block_orders: [15], location_precision: 'block' }), 'page 2 · block 15 · block')
  })
})
