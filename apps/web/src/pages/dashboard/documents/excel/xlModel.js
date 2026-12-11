// ------------------------------------------------------------
// Pure view logic for the Excel Trade Reconciliation evidence viewer (no React, no network).
// Discrepancy-first: the default view lists findings only; matching values are shown only on request
// and are NEVER highlighted. Only VERIFIED references are highlighted; a primary (mismatch) cell and a
// supporting cell are visually different, and supporting cells appear only on demand.
// ------------------------------------------------------------

export const CATEGORIES = [
  { id: 'QUANTITY_MISMATCH', label: 'Quantity mismatch', tone: 'maroon' },
  { id: 'FINANCIAL_DIFFERENCE', label: 'Financial difference', tone: 'gold' },
  { id: 'MISSING_ITEM', label: 'Missing item', tone: 'maroon' },
  { id: 'DUPLICATE_ITEM', label: 'Duplicate item', tone: 'gold' },
  { id: 'OUTSTANDING_DIFFERENCE', label: 'Outstanding difference', tone: 'maroon' },
  { id: 'RETURN_EXCEPTION', label: 'Returns / exceptions', tone: 'blue' },
  { id: 'CALCULATION_CHECK', label: 'Calculation check', tone: 'blue' },
  { id: 'DATA_QUALITY', label: 'Missing or ambiguous data', tone: 'neutral' },
]
export const CATEGORY_LABEL = Object.fromEntries(CATEGORIES.map((c) => [c.id, c.label]))
export const CATEGORY_TONE = Object.fromEntries(CATEGORIES.map((c) => [c.id, c.tone]))

export const STATUS_LABEL = {
  MATCH: 'Match', MISMATCH: 'Mismatch', MISSING: 'Missing', AMBIGUOUS: 'Ambiguous', NOT_COMPARABLE: 'Not comparable', REQUIRES_REVIEW: 'Requires review',
}

export const EXPLANATION = {
  OBSERVED_DIFFERENCE: { label: 'Observed difference', hint: 'What the two workbooks actually record', css: 'observed' },
  RECORDED_REASON: { label: 'Recorded reason', hint: 'Quoted from the source - not a verified cause', css: 'recorded' },
  POSSIBLE_EXPLANATION: { label: 'Possible explanation', hint: 'Supported by related evidence - not proven', css: 'possible' },
  UNKNOWN_REASON: { label: 'Unknown reason', hint: 'No supported explanation is available', css: 'unknown' },
}
export const EXPLANATION_ORDER = ['OBSERVED_DIFFERENCE', 'RECORDED_REASON', 'POSSIBLE_EXPLANATION', 'UNKNOWN_REASON']

export const DOC_KEYS = ['a', 'b']

// ---------------------------------------------------------------- summary
export function summaryTiles(result) {
  const h = (result && result.summary && result.summary.headline) || {}
  return [
    { key: 'total_discrepancies', label: 'Total findings', value: h.total_discrepancies, tone: 'maroon', note: 'every finding needs review' },
    { key: 'quantity_discrepancies', label: 'Quantity discrepancies', value: h.quantity_discrepancies, tone: 'maroon' },
    { key: 'monetary_discrepancies', label: 'Monetary discrepancies', value: h.monetary_discrepancies, tone: 'gold' },
    { key: 'missing_or_duplicate_items', label: 'Missing or duplicate items', value: h.missing_or_duplicate_items, tone: 'maroon' },
    { key: 'returns_or_exceptions', label: 'Returns / exceptions', value: h.returns_or_exceptions, tone: 'blue' },
    { key: 'unresolved_cases', label: 'Unresolved cases', value: h.unresolved_cases, tone: 'neutral' },
  ]
}

export function financialView(result) {
  const fs = result && result.financial_summary
  if (!fs) return { shown: false, message: 'No financial summary is available.' }
  if (fs.state !== 'SHOWN') return { shown: false, message: fs.message, reason: fs.reason }
  return {
    shown: true, currency: fs.currency, statement: fs.statement, basis: fs.currency_basis,
    fields: fs.fields.map((f) => ({ ...f, positive: f.compared ? `+${f.positive_total}` : null, negative: f.compared ? f.negative_total : null })),
  }
}

// ---------------------------------------------------------------- navigator
export function categoryCounts(findings) {
  const counts = Object.fromEntries(CATEGORIES.map((c) => [c.id, 0]))
  for (const f of findings || []) counts[f.category] = (counts[f.category] || 0) + 1
  return counts
}

const lower = (v) => String(v == null ? '' : v).toLowerCase()

export function searchText(f) {
  const item = f.item || {}
  const desc = item.description || {}
  const cells = ((f.evidence && f.evidence.primary) || []).map((r) => `${r.sheet}!${r.cell}`)
  return lower([f.finding_id, item.key, desc.a, desc.b, f.label, f.rule_id, CATEGORY_LABEL[f.category], STATUS_LABEL[f.status], ...cells].join(' '))
}

export function filterFindings(findings, { category = 'ALL', query = '', status = 'ALL' } = {}) {
  const q = lower(query).trim()
  return (findings || []).filter((f) => (category === 'ALL' || f.category === category) && (status === 'ALL' || f.status === status) && (!q || searchText(f).includes(q)))
}

const sideValue = (side) => {
  if (!side) return { text: 'not present', state: 'ABSENT' }
  if (side.normalized !== null && side.normalized !== undefined) return { text: String(side.normalized), state: side.state }
  return { text: side.state === 'EMPTY' ? 'empty' : lower(side.state).replace(/_/g, ' '), state: side.state }
}

export function findingRow(f) {
  const item = f.item || {}
  const desc = item.description || {}
  return {
    id: f.finding_id, category: f.category, categoryLabel: CATEGORY_LABEL[f.category], tone: CATEGORY_TONE[f.category], status: f.status, statusLabel: STATUS_LABEL[f.status],
    itemKey: item.key || null, description: desc.a || desc.b || null, field: f.label || fieldLabel(f.field),
    a: sideValue((f.values || {}).a), b: sideValue((f.values || {}).b), difference: f.difference ? f.difference.signed : null,
  }
}

export function fieldLabel(field) {
  if (!field) return null
  return String(field).toLowerCase().replace(/_/g, ' ').replace(/^\w/, (c) => c.toUpperCase())
}

// ---------------------------------------------------------------- one finding
export function measureText(measure) {
  if (!measure || measure.kind === 'NONE' || !measure.kind) return null
  if (measure.kind === 'QUANTITY') return measure.unit ? `Unit ${measure.unit} (declared by the tester for both workbooks)` : measure.unit_status === 'DECLARED_DIFFERENT' ? `Units differ: A ${measure.unit_a}, B ${measure.unit_b}` : 'Unit of measure unresolved'
  const kind = measure.kind === 'UNIT_PRICE' ? 'Unit price' : 'Monetary amount'
  if (measure.currency) return `${kind} in ${measure.currency} (declared by the tester for both workbooks)`
  if (measure.currency_status === 'DECLARED_DIFFERENT') return `${kind}: currencies differ (A ${measure.currency_a}, B ${measure.currency_b})`
  return `${kind}, currency unresolved`
}

export function explanationGroups(f) {
  const list = (f && f.explanations) || []
  return EXPLANATION_ORDER.flatMap((type) => list.filter((e) => e.type === type).map((e, i) => ({ ...e, key: `${type}-${i}`, meta: EXPLANATION[type] })))
}

export function hasKnownReason(f) {
  return ((f && f.explanations) || []).some((e) => e.type === 'RECORDED_REASON' || e.type === 'POSSIBLE_EXPLANATION')
}

export function cellsText(side) {
  if (!side || !side.cells || !side.cells.length) return null
  return side.cells.map((c) => `${c.sheet}!${c.cell}`).join(', ')
}

export function financialConclusionText(code) {
  return {
    WITHHELD_CURRENCY_UNRESOLVED: 'No financial conclusion: the currency is unresolved, so this is a numeric difference only.',
    OBSERVED_RECORDED_AMOUNT_DIFFERENCE_NOT_A_SETTLEMENT: 'Observed difference in recorded amounts. Not a settlement or approved amount.',
  }[code] || null
}

// ---------------------------------------------------------------- source grids
// cell -> 'mismatch' | 'supporting'. Only VERIFIED references; supporting and explanation cells only when asked for.
export function highlightMap(evidenceDoc, { showSupporting = false } = {}) {
  const map = {}
  if (!evidenceDoc || !Array.isArray(evidenceDoc.refs) || !evidenceDoc.window) return map
  for (const r of evidenceDoc.refs) {
    if (!r.verified) continue
    if (r.group === 'primary') map[r.cell] = 'mismatch'
  }
  if (showSupporting) {
    for (const r of evidenceDoc.refs) {
      if (r.verified && r.group !== 'primary' && !map[r.cell]) map[r.cell] = 'supporting'
    }
  }
  return map
}

export function unverifiedRefs(evidenceDoc) {
  return ((evidenceDoc && evidenceDoc.refs) || []).filter((r) => !r.verified)
}

export function gridRows(win) {
  if (!win) return []
  const out = []
  let prev = null
  for (const r of win.rows) {
    if (prev !== null && r > prev + 1) out.push({ gap: true, key: `gap-${prev}-${r}` })
    out.push({ gap: false, key: `r${r}`, row: r, header: r === win.header_row })
    prev = r
  }
  return out
}

export function cellOf(win, letter, row) {
  const c = win && win.cells ? win.cells[`${letter}${row}`] : null
  return c || null
}

// ---------------------------------------------------------------- returns timeline
export function returnsTimeline(result) {
  const events = ((result && result.events_timeline) || []).filter((e) => e.kind === 'RETURN')
  const dateKey = (d) => (d && d.iso) || (d && d.candidates && d.candidates[0]) || '9999'
  return [...events].sort((x, y) => dateKey(x.date).localeCompare(dateKey(y.date)) || String(x.item_key).localeCompare(String(y.item_key)) || x.doc.localeCompare(y.doc))
}

export function dateText(d) {
  if (!d) return 'undated'
  if (d.status === 'AMBIGUOUS') return `${d.raw.replace(/\s*return\s*$/i, '')} (ambiguous: ${d.candidates.join(' or ')})`
  if (d.status === 'DECLARED_ORDER') return `${d.iso} (declared ${d.declared_order} order)`
  if (d.status === 'USER_SET') return `${d.iso} (set by the tester)`
  return d.iso || d.raw || 'undated'
}

export const REASON_LABEL = {
  BARCODE_ISSUE_RECORDED: 'Barcode issue (recorded)', PACKAGING_DIFFERENCE_RECORDED: 'Packaging difference (recorded)', DAMAGE_RECORDED: 'Damage (recorded)',
  EXPIRY_RECORDED: 'Expiry (recorded)', OTHER_RECORDED_REASON: 'Other (recorded)',
}

// ---------------------------------------------------------------- documents
export function identityText(doc) {
  const rep = doc && doc.identity && doc.identity.represented_company
  if (!rep || !rep.label) return { text: 'Company unresolved', status: 'UNRESOLVED' }
  return { text: rep.label, status: rep.status }
}

export const IDENTITY_STATUS = {
  USER_CONFIRMED_FROM_SOURCE: 'confirmed from a labelled cell', USER_PROVIDED_LABEL_UNVERIFIED: 'label typed by the tester, unverified', UNRESOLVED: 'unresolved',
}

export const short = (sha) => (sha ? `${String(sha).slice(0, 12)}…` : '')
