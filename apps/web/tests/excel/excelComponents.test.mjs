import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { after, before, describe, test } from 'node:test'
import { fileURLToPath } from 'node:url'

import React from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router-dom'

import { close, load } from '../helpers/loader.mjs'

// Fixtures come from a REAL local run (make_xl_ui_fixtures.py). These tests render the real components.
const fixture = (name) => JSON.parse(readFileSync(fileURLToPath(new URL(`./fixtures/${name}.json`, import.meta.url)), 'utf8'))
const h = React.createElement
const html = (el) => renderToStaticMarkup(h(MemoryRouter, null, el))
const text = (m) => m.replace(/<[^>]+>/g, ' ').replace(/&#x27;/g, "'").replace(/&quot;/g, '"').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/\s+/g, ' ')
const count = (m, re) => (m.match(re) || []).length
const BASE = 'http://127.0.0.1:8765'

let P, R, MR, A
before(async () => {
  P = await load('/src/pages/dashboard/documents/excel/ExcelParts.jsx')
  R = await load('/src/pages/dashboard/documents/excel/ExcelRun.jsx')
  MR = await load('/src/pages/dashboard/documents/excel/MappingReview.jsx')
  A = await load('/src/pages/dashboard/documents/excel/ExcelAgent.jsx')
})
after(close)

const completed = () => fixture('xl-run-completed')
const findingOf = (ev) => completed().result.findings.find((f) => f.finding_id === fixture(ev).finding_id)
const fakeApi = (evidenceName) => ({
  getXlEvidence: async () => ({ state: 'ok', data: fixture(evidenceName) }),
  getXlComparisons: async () => ({ state: 'ok', data: fixture('xl-comparisons-match') }),
})

describe('1. The default view focuses on discrepancies', () => {
  test('summary tiles, navigator of findings only, no matched values until asked', () => {
    const view = completed()
    const m = html(h(R.EvidenceViewer, { view, runId: view.run.run_id, api: fakeApi('xl-evidence-qty'), baseUrl: BASE }))
    const t = text(m)
    assert.match(t, new RegExp(`${view.result.summary.headline.total_discrepancies} Total findings`))
    assert.match(t, /Quantity discrepancies/)
    assert.match(t, /Monetary discrepancies/)
    assert.match(t, /Missing or duplicate items/)
    assert.match(t, /Returns \/ exceptions/)
    assert.match(t, /Unresolved cases/)
    assert.equal(count(m, /data-finding="XF-/g), view.result.findings.length)
    assert.doesNotMatch(t, /Matching values \(/)                                   // the matched list is not rendered by default
    assert.match(t, /Observed differences in recorded amounts · XTS/)
    assert.match(t, /never netted/)
  })

  test('financial totals are withheld without a shared currency', () => {
    const view = structuredClone(completed())
    view.result.financial_summary = { state: 'WITHHELD', reason: 'CURRENCY_UNRESOLVED', message: 'No financial totals: the currency of A and B is not declared.', fields: [] }
    const t = text(html(h(P.SummaryStrip, { result: view.result })))
    assert.match(t, /Financial totals withheld\. No financial totals: the currency of A and B is not declared\./)
    assert.doesNotMatch(t, /B higher than A/)
  })
})

describe('2 + 4. Only verified mismatch cells are highlighted, at their worksheet location', () => {
  test('each pane highlights exactly the verified primary cells', () => {
    const view = completed()
    const ev = fixture('xl-evidence-qty')
    const m = html(h(P.SourcePanes, { evidence: ev, result: view.result, showSupporting: false, onToggleSupporting: () => {}, state: 'ok' }))
    const prim = ['a', 'b'].flatMap((k) => ev.documents[k].refs.filter((r) => r.group === 'primary' && r.verified))
    assert.equal(count(m, /<td class="xl-cell--mismatch/g), prim.length)
    assert.equal(count(m, /<td class="xl-cell--supporting/g), 0)
    for (const r of prim) {
      assert.match(m, new RegExp(`class="xl-cell--mismatch[^"]*" data-cell="${r.cell}"`))
      assert.match(text(m), new RegExp(`${r.sheet.replace(/[-]/g, '\\-')}!${r.cell}`))
    }
  })

  test('supporting cells appear only on demand and are outlined, not marked as mismatch', () => {
    const view = completed()
    const ev = fixture('xl-evidence-qty')
    const m = html(h(P.SourcePanes, { evidence: ev, result: view.result, showSupporting: true, onToggleSupporting: () => {}, state: 'ok' }))
    assert.ok(count(m, /<td class="xl-cell--supporting/g) > 0)
    assert.equal(count(m, /<td class="xl-cell--mismatch/g), 2)
  })

  test('matching values view never highlights', () => {
    const m = html(h(P.MatchedList, { read: { state: 'ok', data: fixture('xl-comparisons-match') } }))
    assert.equal(count(m, /xl-cell--/g), 0)
    assert.match(text(m), /never highlighted/)
  })
})

describe('3. Numeric differences come from the actual source values', () => {
  test('A, B, signed B − A, unit/currency, item, description, file names and identity', () => {
    const view = completed()
    const f = findingOf('xl-evidence-qty')
    const t = text(html(h(P.FindingDetail, { finding: f, result: view.result, acknowledged: false, onAcknowledge: () => {} })))
    assert.match(t, new RegExp(`Document A · ${view.result.documents.a.display_name}`))
    assert.match(t, new RegExp(`Document B · ${view.result.documents.b.display_name}`))
    assert.match(t, new RegExp(` ${f.values.a.normalized} `))
    assert.match(t, new RegExp(` ${f.values.b.normalized} `))
    assert.match(t, /Difference \(B − A\)/)
    assert.match(t, new RegExp(f.difference.signed.replace('+', '\\+')))
    assert.match(t, new RegExp(`B - A = ${f.values.b.normalized} - ${f.values.a.normalized}`))
    assert.match(t, /Unit of measure unresolved/)
    assert.match(t, new RegExp(f.item.key))
    assert.match(t, new RegExp(f.item.description.a))
    assert.match(t, new RegExp(`PO Outstanding!${f.values.a.cells[0].cell}`))
    assert.equal(Number(f.values.b.normalized) - Number(f.values.a.normalized), Number(f.difference.value))
    const strip = text(html(h(P.DocumentStrip, { result: view.result, run: view.run })))
    assert.match(strip, /Synthetic Buyer Co\. \(test label\) label typed by the tester, unverified/)
    assert.match(strip, /SYNTHETIC SUPPLIER TRADING CO \(TEST DATA\) confirmed from a labelled cell/)
  })

  test('the calculation breakdown lists source cells, steps, assumptions and unsupported conclusions', () => {
    const view = completed()
    const f = findingOf('xl-evidence-received-return')
    const t = text(html(h(P.CalculationBreakdown, { finding: f })))
    assert.match(t, /rule XR-QTY-RECEIVED/)
    assert.match(t, /A received = sum of RECEIPT event cells/)
    assert.match(t, /Assumptions .*Empty receipt-event cells/)
    const amt = text(html(h(P.CalculationBreakdown, { finding: findingOf('xl-evidence-amount') })))
    assert.match(amt, /PO Outstanding!G\d+/)
  })
})

describe('5 + 6. Recorded reasons, possible explanations and unknown reasons are distinguishable and honest', () => {
  test('typed explanation blocks with distinct classes', () => {
    const view = completed()
    const m = html(h(P.FindingDetail, { finding: findingOf('xl-evidence-received-return'), result: view.result, acknowledged: false, onAcknowledge: () => {} }))
    assert.match(m, /class="xl-ex xl-ex--observed" data-type="OBSERVED_DIFFERENCE"/)
    assert.match(m, /class="xl-ex xl-ex--recorded" data-type="RECORDED_REASON"/)
    assert.match(m, /class="xl-ex xl-ex--possible" data-type="POSSIBLE_EXPLANATION"/)
    const t = text(m)
    assert.match(t, /Recorded reason · Quoted from the source - not a verified cause/)
    assert.match(t, /Possible explanation · Supported by related evidence - not proven/)
    assert.match(t, /'wrong barcode'|'different package'|'damaged in transit'/)
  })

  test('unknown reason is stated', () => {
    const view = completed()
    const m = html(h(P.FindingDetail, { finding: findingOf('xl-evidence-unknown'), result: view.result, acknowledged: false, onAcknowledge: () => {} }))
    assert.match(m, /data-type="UNKNOWN_REASON"/)
    assert.doesNotMatch(m, /data-type="POSSIBLE_EXPLANATION"/)
    assert.match(text(m), /Neither workbook records a reason/)
  })
})

describe('7. Selecting a finding navigates to its source rows; unavailable states are explicit', () => {
  test('the evidence window holds the item rows of the selected finding', () => {
    const view = completed()
    for (const name of ['xl-evidence-qty', 'xl-evidence-received-return', 'xl-evidence-amount']) {
      const ev = fixture(name)
      const f = view.result.findings.find((x) => x.finding_id === ev.finding_id)
      const m = html(h(P.SourcePanes, { evidence: ev, result: view.result, showSupporting: false, onToggleSupporting: () => {}, state: 'ok' }))
      for (const k of ['a', 'b']) for (const row of f.item.rows[k]) assert.match(m, new RegExp(`<tr class="[^"]*xl-focusrow[^"]*"><th scope="row">${row}</th>`))
    }
  })

  test('a missing item has no location in the other workbook', () => {
    const view = completed()
    const ev = fixture('xl-evidence-missing')
    const absent = ['a', 'b'].find((k) => ev.documents[k].status === 'NO_LOCATION')
    assert.ok(absent)
    const t = text(html(h(P.SourcePanes, { evidence: ev, result: view.result, showSupporting: false, onToggleSupporting: () => {}, state: 'ok' })))
    assert.match(t, /No source location in this workbook\./)
  })

  test('a tampered source shows an unavailable state and highlights nothing', () => {
    const view = completed()
    const ev = fixture('xl-evidence-tampered')
    assert.equal(ev.integrity.ok, false)
    const m = html(h(P.SourcePanes, { evidence: ev, result: view.result, showSupporting: true, onToggleSupporting: () => {}, state: 'ok' }))
    assert.equal(count(m, /<td class="xl-cell--/g), 0)
    assert.match(text(m), /Source integrity check failed\./)
    assert.match(text(m), /Source unavailable\./)
  })

  test('review actions are honest: acknowledgement is local, authoritative actions are unavailable', () => {
    const view = completed()
    const m = html(h(P.FindingDetail, { finding: view.result.findings[0], result: view.result, acknowledged: true, onAcknowledge: () => {} }))
    assert.equal(count(m, /<button type="button" disabled=""/g), 4)
    assert.match(text(m), /Review need acknowledged \(local, visual only\)/)
    assert.match(text(m), /Unavailable: no approved Backend service/)
  })
})

describe('Workflow selection and mapping step', () => {
  test('both workflows are offered; the start page asks for the synthetic attestation', () => {
    const t = text(html(h(P.WorkflowSwitch, { active: 'excel' })))
    assert.match(t, /PDF Document Comparison/)
    assert.match(t, /Excel Trade Reconciliation/)
    assert.deepEqual(A.startErrors({ a: { kind: 'sample', sampleId: 'x' }, b: { kind: 'sample', sampleId: 'y' }, attest: false }), ['Confirm that both workbooks are synthetic or test documents.'])
    assert.match(A.slotError({ kind: 'upload', file: { size: 6 * 1024 * 1024 } }, 'Document A'), /larger than 5 MB/)
  })

  test('the mapping step shows proposals with their evidence and requires confirmation', () => {
    const view = fixture('xl-run-awaiting')
    const m = html(h(R.MappingStep, { view: { ...view, golden: null }, runId: view.run.run_id, api: {}, baseUrl: BASE, onDone: () => {} }))
    const t = text(m)
    assert.match(t, /Document A: SYN-A_po_outstanding_details\.xlsx/)
    assert.match(t, /formula \(product\)/)
    assert.match(t, /date ambiguous: 2026-03-05 or 2026-05-03/)
    assert.match(t, /Includes return columns N, O/)
    assert.match(t, /Several worksheets look equally suitable/)
    assert.match(t, /No labelled company cell was found/)                       // A has none: identity unresolved unless typed
    assert.match(m, /<button type="submit" class="db-btn rv-submit" disabled=""/)
  })

  test('after the tester picks B\'s worksheet, the labelled company cell is offered for confirmation', async () => {
    const MM = await load('/src/pages/dashboard/documents/excel/mappingModel.js')
    const view = fixture('xl-run-awaiting')
    const form = MM.changeSheet(MM.initialForm(view.inspection).b, view.inspection.b, 'SYN-PO-2526-0001')
    const t = text(html(h(MR.DocMapping, { docKey: 'b', run: view.run, inspection: view.inspection.b, form, onChange: () => {}, vocabulary: view.inspection.vocabulary })))
    assert.match(t, /Confirm the company named in cell A1 ?: “SYNTHETIC SUPPLIER TRADING CO \(TEST DATA\)” \(supplier label in the workbook\)/)
  })

  test('a refused workbook shows its intake code', () => {
    const view = fixture('xl-run-refused')
    const t = text(html(h(MR.DocMapping, { docKey: 'b', run: view.run, inspection: null, form: null, onChange: () => {}, vocabulary: { roles: [], event_kinds: [] } })))
    assert.match(t, /This workbook was refused\. MACROS_PRESENT/)
  })
})
