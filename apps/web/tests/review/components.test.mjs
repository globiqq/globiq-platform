import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { after, before, describe, test } from 'node:test'
import { fileURLToPath } from 'node:url'

import React from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router-dom'

import { close, load } from '../helpers/loader.mjs'
import { loadThemeProvider } from '../helpers/theme.mjs'

const fixture = (name) => readFileSync(fileURLToPath(new URL(`./fixtures/${name}.json`, import.meta.url)), 'utf8')
const h = React.createElement
const U = (n) => `${String(n).repeat(8)}-${String(n).repeat(4)}-4${String(n).repeat(3)}-8${String(n).repeat(3)}-${String(n).repeat(12)}`

const DETAIL = { representation: 'DETAILED_COMPARISON', comparison_id: 'cmp-syn-1', source_versions: [U(5), U(7)], link_confirmation_id: U(3), scope: { lot_ref: 'LOT-SYN-A' }, comparison_outcome: 'MATCHED', freshness: 'CURRENT', current_reliance: 'UNKNOWN', differences: [] }
const DIFF = { ...DETAIL, comparison_outcome: 'POTENTIAL_DISCREPANCY', differences: [{ field: 'quantity', invoice_value: 100, packing_list_value: 110, uom: 'carton' }] }
const ok = (data) => ({ state: 'ok', httpStatus: 200, data })
const state = (s) => ({ state: s, httpStatus: null, data: null })

let P, M, W, ThemeProvider
const html = (el) => renderToStaticMarkup(el)
const page = (props = {}, url = '/dashboard/documents/review') => html(h(MemoryRouter, { initialEntries: [url] }, h(ThemeProvider, null, h(W.default, { baseUrl: null, ...props }))))
const text = (markup) => markup.replace(/<[^>]+>/g, ' ').replace(/&[a-z#0-9]+;/gi, (e) => ({ '&amp;': '&', '&quot;': '"', '&#x27;': "'", '&ldquo;': '“', '&rdquo;': '”' })[e] || ' ').replace(/\s+/g, ' ')

before(async () => {
  P = await load('/src/pages/dashboard/documents/review/ReviewParts.jsx')
  M = await load('/src/pages/dashboard/documents/review/reviewModel.js')
  W = await load('/src/pages/dashboard/documents/review/ReviewWorkspace.jsx')
  ThemeProvider = await loadThemeProvider()
})
after(close)

describe('Backend comparison card', () => {
  test('shows the Backend outcome with its freshness and reliance limits, never as an approval', () => {
    const t = text(html(h(P.ComparisonCard, { read: ok(DIFF), summary: ok({ representation: 'LIFECYCLE_SUMMARY', comparison: { execution_state: 'COMPLETED', freshness: 'CURRENT' } }) })))
    assert.match(t, /Backend record/)
    assert.match(t, /Potential discrepancy/)
    assert.match(t, /CURRENT/)
    assert.match(t, /UNKNOWN/)
    assert.match(t, /not an approval/)
    assert.match(t, /does not stay true if a document changes/)
    assert.match(t, /quantity 100 110 carton/)
    // The word appears only inside the sentence that says what the outcome is NOT.
    const sentences = t.split('.').filter((s) => /\bapproved\b/i.test(s))
    assert.equal(sentences.length, 1)
    assert.match(sentences[0], /does not mean the documents are approved/)
  })

  test('a historical MATCHED is shown with the caution that it is not approval or current safety', () => {
    const t = text(html(h(P.ComparisonCard, { read: ok(DETAIL), summary: state('idle') })))
    assert.match(t, /Matched/)
    assert.match(t, /No difference recorded for this lot/)
    assert.match(t, /does not mean the documents are approved/)
    assert.match(t, /not shown as safe to rely on/)
  })

  test('every unavailable state explains itself and shows no values', () => {
    for (const s of ['idle', 'not-configured', 'invalid', 'unauthenticated', 'denied', 'unavailable', 'network-error', 'bad-response']) {
      const t = text(html(h(P.ComparisonCard, { read: state(s), summary: state('idle') })))
      assert.match(t, new RegExp(M.describeState(s).title), s)
      assert.doesNotMatch(t, /LOT-SYN|cmp-syn|Potential discrepancy|Matched/, s)
    }
  })

  test('the state notice is announced to assistive technology', () => {
    assert.match(html(h(P.StateNotice, { read: state('unavailable') })), /role="status"[^>]*aria-live="polite"/)
  })
})

describe('Backend finding card', () => {
  test('an open finding is shown as open with no way to close it', () => {
    const markup = html(h(P.FindingCard, { read: ok({ finding_id: U(2), revision: 1, field: 'quantity', disposition: 'OPEN' }) }))
    const t = text(markup)
    assert.match(t, /Open/)
    assert.match(t, /blocked by policy/)
    assert.doesNotMatch(markup, /<button/)
    assert.doesNotMatch(t, /\b(close|resolve|dismiss)\b.*\bbutton\b/i)
  })

  test('denied and unauthenticated are different, honest messages', () => {
    assert.match(text(html(h(P.FindingCard, { read: state('denied') }))), /Not available to you/)
    assert.match(text(html(h(P.FindingCard, { read: state('unauthenticated') }))), /Sign-in required/)
  })
})

describe('document versions and link', () => {
  test('a recorded link is described as synthetic test scope, never as proof or verification', () => {
    const meta = ok({ version_id: U(5), document_id: U(4), provenance_revision: 2, evidence_availability: 'AVAILABLE', observed_at: '2026-12-06T10:00:00+00:00' })
    const t = text(html(h(P.VersionsCard, { invoice: meta, packing: state('denied'), link: ok({ reference: U(3), revision: 1, disposition: 'QUALIFIED' }) })))
    assert.match(t, /qualified link/)
    assert.match(t, /Synthetic test scope/)
    assert.match(t, /not proof of a real shipment/)
    assert.match(t, /no preview is offered/)
    assert.match(t, /Not available to you/)
    assert.doesNotMatch(t, /independently verified|verified relationship/i)
  })
})

describe('machine advice', () => {
  test('before anything is loaded it says Stage 08 advice is not connected', () => {
    const t = text(html(h(P.AdvisoryPanel, { preview: { status: 'none' }, onFile() {}, onClear() {} })))
    assert.match(t, /Stage 08 advice is not connected/)
    assert.match(t, /does not yet store or serve/)
    assert.match(t, /Machine advice, not a review result/)
    assert.match(t, /nothing is uploaded, saved or sent to the Backend/)
  })

  test('a previewed advisory is labelled local, unverified and non-authoritative, with field-level detail', () => {
    const view = M.parseAdvisory(fixture('advisory-ip03')).view
    const markup = html(h(P.AdvisoryPanel, { preview: { status: 'ready', view, name: 'advisory-ip03.json' }, onFile() {}, onClear() {} }))
    const t = text(markup)
    assert.match(t, /Local preview of advisory-ip03\.json, not read from the Backend/)
    assert.match(t, /not a Backend comparison, not a finding, not a completed review and not an approval/)
    assert.match(t, /not verified/)
    assert.match(t, /Not linked to any Backend document version/)
    assert.match(t, /Machine: values differ/)
    assert.match(t, /no unit stated/)
    assert.match(t, /Blocked by policy/)
    assert.match(t, /identifier only, no preview/)
    assert.match(t, /Review needed by the machine 1 of 9 findings/)
    assert.match(markup, /class="rv-row--attention"/)
    assert.doesNotMatch(t, /independently verified|\bapproved\b/i)
    assert.match(t, /describes the machine run, not approval/)
  })

  test('a refused comparison is shown as nothing compared', () => {
    const view = M.parseAdvisory(fixture('advisory-refused')).view
    const t = text(html(h(P.AdvisoryPanel, { preview: { status: 'ready', view, name: 'x.json' }, onFile() {}, onClear() {} })))
    assert.match(t, /Nothing was compared/)
  })

  test('a rejected file shows why, as an alert', () => {
    const markup = html(h(P.AdvisoryPanel, { preview: { status: 'rejected', errors: ['The relationship is not marked as unverified.'] }, onFile() {}, onClear() {} }))
    assert.match(markup, /role="alert"/)
    assert.match(text(markup), /This file cannot be previewed/)
  })

  test('absent and ambiguous values are shown honestly, not filled in', () => {
    const doc = JSON.parse(fixture('advisory-ip04'))
    const f = doc.findings.find((x) => x.review_required_by_source)
    f.sides.second.present = false
    f.sides.second.raw_value = null
    f.sides.first.extraction_state = 'ambiguous'
    const view = M.parseAdvisory(JSON.stringify(doc)).view
    const t = text(html(h(P.AdvisoryView, { view, source: 'Local preview' })))
    assert.match(t, /absent/)
    assert.match(t, /ambiguous/)
  })
})

describe('tables are accessible', () => {
  test('every table has a caption, column headers with a scope and row headers where rows are labelled', () => {
    const view = M.parseAdvisory(fixture('advisory-ip03')).view
    const advice = html(h(P.AdvisoryView, { view, source: 'Local preview' }))
    const backend = html(h(P.ComparisonCard, { read: ok(DIFF), summary: state('idle') }))
    for (const markup of [advice, backend]) {
      assert.equal((markup.match(/<table/g) || []).length, 1)
      assert.match(markup, /<caption class="rv-sr">[^<]+<\/caption>/)
      assert.ok((markup.match(/<th scope="col"/g) || []).length >= 4)
      assert.doesNotMatch(markup, /<th>/)
    }
    assert.ok((advice.match(/<th scope="row"/g) || []).length === view.findings.length)
  })
})

describe('what is not available', () => {
  test('the unavailable capabilities are listed as disabled items, never as controls', () => {
    const markup = html(h(P.LimitationsPanel))
    assert.equal((markup.match(/aria-disabled="true"/g) || []).length, 4)
    assert.doesNotMatch(markup, /<button|<a /)
    const t = text(markup)
    for (const needle of [/Browse the documents of a case/, /Field-level review values/, /Source document preview/, /Approve, reject, request clarification, comment/, /WP-G-01/]) assert.match(t, needle)
  })
})

describe('the whole page', () => {
  test('without a Backend it says so and shows no sample values anywhere', () => {
    const markup = page()
    const t = text(markup)
    assert.match(t, /No Backend configured/)
    assert.match(t, /Synthetic internal slice/)
    assert.match(t, /Backend-owned review results/)
    assert.match(t, /Machine advice \(not a review result\)/)
    assert.match(t, /Not requested/)
    for (const sample of [/TC-1023/, /Compliance 92/, /LOT-SYN/, /cmp-syn/, /Discrepancy detected/, /Needs Review/]) assert.doesNotMatch(t, sample)
  })

  test('there is no approve, reject, clarify, comment or close control', () => {
    const markup = page()
    const buttons = [...markup.matchAll(/<button[^>]*>(.*?)<\/button>/g)].map((m) => text(m[1]).trim())
    assert.deepEqual(buttons, ['Read from the Backend'])
    for (const label of ['Approve', 'Reject', 'Clarif', 'Comment', 'Close finding', 'Resolve', 'Escalate']) assert.equal(buttons.some((b) => b.includes(label)), false, label)
  })

  test('Backend results and machine advice are visually and textually separate', () => {
    const markup = page()
    assert.ok(markup.indexOf('Backend-owned review results') < markup.indexOf('Machine advice (not a review result)'))
    assert.match(markup, /rv-card--owner/)
    assert.match(markup, /rv-card--advice/)
    assert.equal((markup.match(/class="rv-badge rv-badge--owner"/g) || []).length, 3)
    assert.equal((markup.match(/class="rv-badge rv-badge--advice"/g) || []).length, 1)
  })

  test('every form field has a label, a hint and a unique id; headings and tables are structured', () => {
    const markup = page()
    const inputs = [...markup.matchAll(/<input[^>]*id="([^"]+)"[^>]*>/g)].map((m) => m[1])
    assert.ok(inputs.length >= 10)
    assert.equal(new Set(inputs).size, inputs.length)
    for (const id of inputs) {
      assert.match(markup, new RegExp(`<label for="${id}"`), id)
    }
    for (const id of inputs.filter((i) => i !== 'rv-advisory-file')) assert.match(markup, new RegExp(`id="${id}-hint"`), id)
    assert.match(markup, /<fieldset>\s*<legend>/)
    assert.match(markup, /<form[^>]*aria-label="Open a review by identifiers"/)
    assert.match(markup, /<h2/)
    assert.ok((markup.match(/<h3/g) || []).length >= 5)
    assert.doesNotMatch(markup, /<h1/)
  })

  test('the form is prefilled from the address and only reads what it can', () => {
    const markup = page({}, `/dashboard/documents/review?run=${U(1)}&rev=1`)
    assert.match(markup, new RegExp(`value="${U(1)}"`))
    assert.match(text(markup), /Only the parts you fill in are requested\. Every request is read-only\./)
  })

  test('the old sample page is labelled as sample data and points here', async () => {
    const src = readFileSync(fileURLToPath(new URL('../../src/pages/dashboard/documents/DocValidation.jsx', import.meta.url)), 'utf8')
    assert.match(src, /Sample data\./)
    assert.match(src, /nothing you click here is recorded/)
    assert.match(src, /to="\/dashboard\/documents\/review"/)
  })
})
