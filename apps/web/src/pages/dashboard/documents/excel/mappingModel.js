// ------------------------------------------------------------
// Pure logic of the "confirm identity and column mapping" step (no React, no network).
// The form starts from the engine's PROPOSALS, but nothing is confirmed until the tester ticks the
// confirmation for each workbook. Unresolved columns stay unresolved unless the tester sets them.
// ------------------------------------------------------------

export const DOCS = ['a', 'b']
export const COMPANY_ROLES = ['UNRESOLVED', 'BUYER', 'SUPPLIER']
const TIMED = ['DATED_QUANTITY']

export function sheetProposal(inspection, sheetName) {
  return inspection && Array.isArray(inspection.sheets) ? inspection.sheets.find((s) => s.name === sheetName) || null : null
}

export function columnsFrom(sheet) {
  const cols = {}
  for (const c of (sheet && sheet.columns) || []) {
    if (c.header_kind === 'empty' && c.role === 'UNRESOLVED') continue
    cols[c.letter] = { role: c.role, event_kind: TIMED.includes(c.role) ? (c.event_kind || 'UNRESOLVED') : null }
  }
  return cols
}

export function initialDocForm(inspection) {
  if (!inspection) return null
  const sheet = inspection.sheet_choice && inspection.sheet_choice.status === 'PROPOSED' ? inspection.sheet_choice.sheet : ''
  const prop = sheetProposal(inspection, sheet)
  return { sheet, columns: columnsFrom(prop), currency: '', unitOfMeasure: '', dateOrder: '', orgLabel: '', issuerLabel: '', role: 'UNRESOLVED', confirmSource: false, confirmed: false }
}

export function initialForm(inspection) {
  return { a: initialDocForm(inspection && inspection.a), b: initialDocForm(inspection && inspection.b) }
}

export function changeSheet(docForm, inspection, sheet) {
  return { ...docForm, sheet, columns: columnsFrom(sheetProposal(inspection, sheet)), confirmed: false }
}

export function setColumn(docForm, letter, patch) {
  const next = { ...docForm.columns[letter], ...patch }
  if (!TIMED.includes(next.role)) next.event_kind = null
  else if (!next.event_kind) next.event_kind = 'UNRESOLVED'
  return { ...docForm, columns: { ...docForm.columns, [letter]: next }, confirmed: false }
}

// The bundled tester confirmations for the synthetic golden path: fills the form, never ticks the confirmation.
export function applyGolden(docForm, golden) {
  if (!golden) return docForm
  const cols = {}
  for (const [letter, spec] of Object.entries(golden.columns || {})) cols[letter] = { role: spec.role, event_kind: TIMED.includes(spec.role) ? spec.event_kind || 'UNRESOLVED' : null }
  const id = golden.identity || {}
  return {
    ...docForm, sheet: golden.sheet, columns: { ...Object.fromEntries(Object.keys(docForm.columns).map((k) => [k, { role: 'UNRESOLVED', event_kind: null }])), ...cols },
    currency: golden.currency || '', unitOfMeasure: golden.unit_of_measure || '', dateOrder: golden.date_order || '',
    orgLabel: id.organization_label || '', issuerLabel: id.issuer_label || '', role: id.role || 'UNRESOLVED', confirmSource: id.confirm_source_candidate === true, confirmed: false,
  }
}

export function docErrors(docForm, label) {
  const errors = []
  if (!docForm) return [`${label}: the workbook could not be inspected.`]
  if (!docForm.sheet) errors.push(`${label}: choose the worksheet to reconcile.`)
  const codes = Object.values(docForm.columns).filter((c) => c.role === 'ITEM_CODE').length
  if (codes !== 1) errors.push(`${label}: exactly one column must be the item code (now ${codes}).`)
  if (docForm.currency && !/^[A-Za-z]{3}$/.test(docForm.currency)) errors.push(`${label}: a currency is a three-letter code such as XTS, or leave it empty (unresolved).`)
  if (docForm.unitOfMeasure && !/^[A-Za-z0-9]{1,10}$/.test(docForm.unitOfMeasure)) errors.push(`${label}: a unit of measure is a short code such as PCS, or leave it empty.`)
  if (!docForm.confirmed) errors.push(`${label}: tick the confirmation after reviewing the mapping.`)
  return errors
}

export function formErrors(form) {
  return [...docErrors(form.a, 'Document A'), ...docErrors(form.b, 'Document B')]
}

export function docRequest(docForm) {
  const columns = {}
  for (const [letter, c] of Object.entries(docForm.columns)) {
    if (c.role === 'UNRESOLVED') continue
    columns[letter] = TIMED.includes(c.role) ? { role: c.role, event_kind: c.event_kind || 'UNRESOLVED' } : { role: c.role }
  }
  return {
    sheet: docForm.sheet, columns, mapping_confirmed: docForm.confirmed === true,
    currency: docForm.currency ? docForm.currency.toUpperCase() : null, unit_of_measure: docForm.unitOfMeasure ? docForm.unitOfMeasure.toUpperCase() : null,
    date_order: docForm.dateOrder || null,
    identity: { organization_label: docForm.orgLabel || null, issuer_label: docForm.issuerLabel || null, role: docForm.role, confirm_source_candidate: docForm.confirmSource === true },
  }
}

export function buildRequest(form) {
  return { a: docRequest(form.a), b: docRequest(form.b) }
}

export const PROPOSAL_RULE = {
  'XM-HDR-SYN': 'header name', 'XM-HDR-DATE': 'date header', 'XM-HDR-DATED': 'date in header text', 'XM-HDR-RETURN': "'return' header",
  'XM-FORMULA-PRODUCT': 'formula (product)', 'XM-FORMULA-SUM': 'formula (sum)', 'XM-FORMULA-BALANCE': 'formula (balance)',
}
