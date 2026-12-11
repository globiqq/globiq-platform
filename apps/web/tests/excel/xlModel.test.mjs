import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { after, before, describe, test } from 'node:test'
import { fileURLToPath } from 'node:url'

import { close, load } from '../helpers/loader.mjs'

// Fixtures were written by services/document-processor/local_agent/tests/make_xl_ui_fixtures.py from a REAL run of the engine on genuine .xlsx files.
const fixture = (name) => JSON.parse(readFileSync(fileURLToPath(new URL(`./fixtures/${name}.json`, import.meta.url)), 'utf8'))

let M, MM
before(async () => {
  M = await load('/src/pages/dashboard/documents/excel/xlModel.js')
  MM = await load('/src/pages/dashboard/documents/excel/mappingModel.js')
})
after(close)

describe('Discrepancy summary', () => {
  test('tiles show the engine headline counts', () => {
    const view = fixture('xl-run-completed')
    const tiles = M.summaryTiles(view.result)
    const h = view.result.summary.headline
    assert.deepEqual(tiles.map((t) => t.value), [h.total_discrepancies, h.quantity_discrepancies, h.monetary_discrepancies, h.missing_or_duplicate_items, h.returns_or_exceptions, h.unresolved_cases])
    assert.equal(tiles[0].value, view.result.findings.length)
  })

  test('financial totals only with an established currency, positive and negative kept apart', () => {
    const view = fixture('xl-run-completed')
    const fin = M.financialView(view.result)
    assert.equal(fin.shown, true)
    assert.equal(fin.currency, 'XTS')
    const po = fin.fields.find((f) => f.rule_id === 'XR-AMT-PO')
    assert.match(po.positive, /^\+/)
    assert.match(po.negative, /^-/)
    const recv = fin.fields.find((f) => f.rule_id === 'XR-AMT-RECEIVED')
    assert.equal(recv.compared, false)
    assert.equal(recv.positive, null)
    const withheld = M.financialView({ financial_summary: { state: 'WITHHELD', reason: 'CURRENCY_UNRESOLVED', message: 'No financial totals: the currency of A and B is not declared.' } })
    assert.equal(withheld.shown, false)
  })
})

describe('Navigator: discrepancies first', () => {
  test('the default list holds findings only, never a MATCH', () => {
    const { findings } = fixture('xl-run-completed').result
    const shown = M.filterFindings(findings, {})
    assert.equal(shown.length, findings.length)
    assert.ok(shown.every((f) => f.status !== 'MATCH'))
  })

  test('category and status filters and search', () => {
    const { findings } = fixture('xl-run-completed').result
    const counts = M.categoryCounts(findings)
    for (const [cat, n] of Object.entries(counts)) assert.equal(M.filterFindings(findings, { category: cat }).length, n)
    const key = findings.find((f) => f.category === 'QUANTITY_MISMATCH').item.key
    assert.ok(M.filterFindings(findings, { query: key.toLowerCase() }).every((f) => M.searchText(f).includes(key.toLowerCase())))
    assert.ok(M.filterFindings(findings, { query: 'PO Outstanding!E' }).length > 0)
    assert.ok(M.filterFindings(findings, { status: 'AMBIGUOUS' }).every((f) => f.status === 'AMBIGUOUS'))
  })

  test('a row shows both values and the signed difference', () => {
    const f = fixture('xl-run-completed').result.findings.find((x) => x.rule_id === 'XR-QTY-PO')
    const row = M.findingRow(f)
    assert.equal(row.a.text, f.values.a.normalized)
    assert.equal(row.b.text, f.values.b.normalized)
    assert.equal(row.difference, f.difference.signed)
    assert.equal(Number(row.b.text) - Number(row.a.text), Number(row.difference))
  })
})

describe('Highlights: only verified mismatch cells', () => {
  test('primary verified refs are mismatch; supporting only on demand, never as mismatch', () => {
    const ev = fixture('xl-evidence-qty')
    for (const k of ['a', 'b']) {
      const doc = ev.documents[k]
      const hl = M.highlightMap(doc)
      const prim = doc.refs.filter((r) => r.group === 'primary' && r.verified).map((r) => r.cell)
      assert.deepEqual(Object.keys(hl).sort(), [...prim].sort())
      assert.ok(Object.values(hl).every((v) => v === 'mismatch'))
      const withSup = M.highlightMap(doc, { showSupporting: true })
      for (const r of doc.refs.filter((x) => x.group !== 'primary')) if (!prim.includes(r.cell)) assert.equal(withSup[r.cell], 'supporting')
      for (const cell of prim) {
        assert.ok(doc.window.cells[cell], `${cell} is inside the grid window`)
        assert.equal(doc.window.cells[cell].v, doc.refs.find((r) => r.cell === cell).raw)
      }
    }
  })

  test('an unverified reference is never highlighted', () => {
    const ev = structuredClone(fixture('xl-evidence-qty'))
    const doc = ev.documents.a
    doc.refs = doc.refs.map((r) => (r.group === 'primary' ? { ...r, verified: false, reason: 'VALUE_CHANGED' } : r))
    assert.deepEqual(M.highlightMap(doc), {})
    assert.equal(M.unverifiedRefs(doc).length, 1)
  })

  test('matching comparison cells never appear among any finding highlight', () => {
    const comps = fixture('xl-comparisons-match').comparisons
    const ev = fixture('xl-evidence-qty')
    const hlA = Object.keys(M.highlightMap(ev.documents.a))
    const key = fixture('xl-run-completed').result.findings.find((f) => f.finding_id === ev.finding_id).item.key
    for (const c of comps.filter((x) => x.item_key === key)) for (const cell of c.a.cells) assert.ok(!hlA.includes(cell))
    assert.ok(comps.every((c) => c.status === 'MATCH' && c.finding === null))
  })

  test('the window focuses the finding rows and always includes the header row', () => {
    const ev = fixture('xl-evidence-received-return')
    const run = fixture('xl-run-completed').result
    for (const k of ['a', 'b']) {
      const w = ev.documents[k].window
      assert.equal(w.rows[0], run.documents[k].header_row)
      const f = run.findings.find((x) => x.finding_id === ev.finding_id)
      for (const r of f.item.rows[k]) assert.ok(w.rows.includes(r))
      const rows = M.gridRows(w)
      assert.ok(rows[0].header)
      assert.equal(rows.some((r) => r.gap), w.rows[1] > w.rows[0] + 1)   // a visible gap between the header and distant data rows
    }
  })
})

describe('Explanations', () => {
  test('the four types are ordered and visually distinct', () => {
    const f = fixture('xl-run-completed').result.findings.find((x) => x.finding_id === fixture('xl-evidence-received-return').finding_id)
    const groups = M.explanationGroups(f)
    const types = groups.map((g) => g.type)
    assert.deepEqual([...types].sort((a, b) => M.EXPLANATION_ORDER.indexOf(a) - M.EXPLANATION_ORDER.indexOf(b)), types)
    assert.ok(types.includes('RECORDED_REASON') && types.includes('POSSIBLE_EXPLANATION'))
    assert.equal(new Set(Object.values(M.EXPLANATION).map((e) => e.css)).size, 4)
    assert.ok(M.hasKnownReason(f))
  })

  test('unknown reasons are honest', () => {
    const f = fixture('xl-run-completed').result.findings.find((x) => x.finding_id === fixture('xl-evidence-unknown').finding_id)
    assert.deepEqual(M.explanationGroups(f).map((g) => g.type), ['OBSERVED_DIFFERENCE', 'UNKNOWN_REASON'])
    assert.equal(M.hasKnownReason(f), false)
  })

  test('measures are never mixed and unresolved units are said', () => {
    const fs = fixture('xl-run-completed').result.findings
    assert.equal(M.measureText(fs.find((f) => f.rule_id === 'XR-QTY-PO').measure), 'Unit of measure unresolved')
    assert.match(M.measureText(fs.find((f) => f.rule_id === 'XR-AMT-PO').measure), /^Monetary amount in XTS/)
    assert.match(M.measureText(fs.find((f) => f.rule_id === 'XR-PRICE-UNIT-COST').measure), /^Unit price in XTS/)
  })
})

describe('Returns timeline', () => {
  test('return events keep the recorded reason, date ambiguity and cell', () => {
    const t = M.returnsTimeline(fixture('xl-run-completed').result)
    assert.ok(t.length >= 8)
    const wrong = t.find((e) => e.reason_raw === 'wrong barcode')
    assert.equal(wrong.reason_category, 'BARCODE_ISSUE_RECORDED')
    assert.match(M.dateText(wrong.date), /ambiguous: 2026-03-05 or 2026-05-03|2026-04-14/)
    assert.match(wrong.cell.cell, /^[A-Z]+\d+$/)
  })
})

describe('Mapping form', () => {
  test('starts from the proposals, never confirmed, and a tie leaves the sheet to the tester', () => {
    const view = fixture('xl-run-awaiting')
    const form = MM.initialForm(view.inspection)
    assert.equal(form.a.sheet, 'PO Outstanding')
    assert.equal(form.b.sheet, '')
    assert.equal(form.a.confirmed, false)
    assert.equal(form.a.columns.D.role, 'ITEM_CODE')
    assert.equal(form.a.columns.H.event_kind, 'UNRESOLVED')
    assert.equal(form.a.columns.A.role, 'UNRESOLVED')                  // an unresolved column with a header stays unresolved
    const errs = MM.formErrors(form)
    assert.ok(errs.some((e) => /Document B: choose the worksheet/.test(e)))
    assert.ok(errs.some((e) => /tick the confirmation/.test(e)))
  })

  test('the bundled tester confirmations fill the form but do not confirm it', () => {
    const view = fixture('xl-run-awaiting')
    const golden = fixture('xl-catalog').golden_mapping
    let a = MM.applyGolden(MM.initialForm(view.inspection).a, golden.a)
    assert.equal(a.columns.H.event_kind, 'RECEIPT')
    assert.equal(a.confirmed, false)
    a = { ...a, confirmed: true }
    const req = MM.docRequest(a)
    assert.equal(req.mapping_confirmed, true)
    assert.equal(req.currency, 'XTS')
    assert.deepEqual(req.columns.L, { role: 'DATED_QUANTITY', event_kind: 'SCHEDULE' })
    assert.equal(Object.values(req.columns).filter((c) => c.role === 'ITEM_CODE').length, 1)
  })

  test('changing a role or the sheet withdraws the confirmation', () => {
    const view = fixture('xl-run-awaiting')
    const a = { ...MM.initialForm(view.inspection).a, confirmed: true }
    assert.equal(MM.setColumn(a, 'H', { event_kind: 'RECEIPT' }).confirmed, false)
    assert.equal(MM.setColumn(a, 'H', { role: 'IGNORE' }).columns.H.event_kind, null)
    assert.equal(MM.changeSheet(a, view.inspection.a, 'Earlier copy').confirmed, false)
  })
})
