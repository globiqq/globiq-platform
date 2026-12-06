import { isRevision, isUuid } from '../../../../services/reviewApi.js'

// ------------------------------------------------------------
// Pure logic for the Review Workspace (no React, no network). Everything here is tested.
// ------------------------------------------------------------

export const SELECTOR_KEYS = {
  caseId: 'case',
  runId: 'run',
  runRevision: 'rev',
  findingId: 'finding',
  findingRevision: 'frev',
  invoiceDocument: 'invdoc',
  invoiceVersion: 'invver',
  packingDocument: 'pkdoc',
  packingVersion: 'pkver',
}

export function parseSelectors(searchParams) {
  const read = (key) => String(searchParams.get(SELECTOR_KEYS[key]) ?? '').trim().toLowerCase().slice(0, 64)
  const selectors = {}
  Object.keys(SELECTOR_KEYS).forEach((key) => {
    selectors[key] = read(key)
  })
  return selectors
}

export const hasComparison = (s) => isUuid(s.runId) && isRevision(s.runRevision)
export const hasFinding = (s) => isUuid(s.findingId) && isRevision(s.findingRevision)
export const hasVersions = (s) => isUuid(s.caseId) && isUuid(s.invoiceDocument) && isUuid(s.invoiceVersion) && isUuid(s.packingDocument) && isUuid(s.packingVersion)

// What each client state means for the reviewer. The wording never reveals why a read was denied.
export const STATE_TEXT = {
  idle: { tone: 'neutral', title: 'Not requested', message: 'Enter the identifiers to read this from the Backend.' },
  loading: { tone: 'neutral', title: 'Loading', message: 'Asking the Backend…' },
  'not-configured': { tone: 'gold', title: 'No Backend configured', message: 'This build is not connected to a Backend, so nothing can be read. No sample values are shown in its place.' },
  invalid: { tone: 'gold', title: 'Check the identifiers', message: 'These identifiers are not valid, so nothing was requested.' },
  unauthenticated: { tone: 'maroon', title: 'Sign-in required', message: 'The Backend did not accept your session. Sign in with an account that may review this case.' },
  denied: { tone: 'gold', title: 'Not available to you', message: 'The Backend has no information it may show you for these identifiers. This can mean the item does not exist, belongs to another organization, is not available to your role, or is out of date. The Backend does not say which.' },
  unavailable: { tone: 'gold', title: 'Temporarily unavailable', message: 'The Backend could not answer right now. Nothing was changed. Try again later.' },
  'network-error': { tone: 'maroon', title: 'Could not reach the Backend', message: 'The request did not complete. Check your connection.' },
  'bad-response': { tone: 'maroon', title: 'Unexpected response', message: 'The Backend answered in a way this page does not recognise, so nothing is displayed.' },
  ok: { tone: 'green', title: 'Read from the Backend', message: '' },
}

export const describeState = (state) => STATE_TEXT[state] || STATE_TEXT['bad-response']

// ---- Stage 09 advisory preview (local file only; never Backend data) ----------------------------------------

export const ADVISORY_MAX_BYTES = 2 * 1024 * 1024
const FORBIDDEN_KEYS = new Set(['approved', 'verified', 'certified', 'compliant', 'decision', 'success', 'disposition', 'approved_by', 'verified_by'])
const DIGEST = /^[0-9a-f]{64}$/
const EVIDENCE_ID = /^ev_[0-9a-f]{16}$/
const STATUSES = ['MAPPED', 'UNMAPPED', 'UNSUPPORTED', 'POLICY_BLOCKED', 'REQUIRES_DECISION']
const OUTCOMES = ['MATCH', 'MISMATCH', 'MISSING_VALUE', 'AMBIGUOUS', 'NOT_COMPARABLE', 'REQUIRES_REVIEW']

function findForbiddenKey(value) {
  if (Array.isArray(value)) return value.map(findForbiddenKey).find(Boolean) || null
  if (value && typeof value === 'object') {
    for (const [key, inner] of Object.entries(value)) {
      if (FORBIDDEN_KEYS.has(key.toLowerCase())) return key
      const nested = findForbiddenKey(inner)
      if (nested) return nested
    }
  }
  return null
}

const isObject = (value) => value !== null && typeof value === 'object' && !Array.isArray(value)

// Validates the Stage 09 advisory document (stage09-advisory/1) strictly enough that the page cannot present it as authority.
export function parseAdvisory(text) {
  const errors = []
  if (typeof text !== 'string' || text.length === 0) return { ok: false, errors: ['The file is empty.'], view: null }
  if (text.length > ADVISORY_MAX_BYTES) return { ok: false, errors: ['The file is too large to preview.'], view: null }
  let doc
  try {
    doc = JSON.parse(text)
  } catch (error) {
    return { ok: false, errors: ['The file is not valid JSON.'], view: null }
  }
  if (!isObject(doc)) return { ok: false, errors: ['The file is not a Stage 09 advisory document.'], view: null }
  if (!isObject(doc.advisory_contract) || doc.advisory_contract.name !== 'globiq.stage09_advisory' || doc.advisory_contract.version !== 'stage09-advisory/1') {
    errors.push('Unknown advisory contract or version. Only stage09-advisory/1 can be previewed.')
  }
  const forbidden = findForbiddenKey(doc)
  if (forbidden) errors.push(`The document contains the decision-like attribute "${forbidden}", which advice must never carry.`)
  const authority = isObject(doc.authority) ? doc.authority : {}
  if (authority.class !== 'ADVISORY_NON_AUTHORITATIVE' || authority.backend_comparison_run !== false || authority.backend_finding !== false ||
      authority.human_review_completed !== false || authority.relationship_independently_verified !== false || authority.granted_authority !== 'NONE') {
    errors.push('The document does not declare itself as non-authoritative advice.')
  }
  if (!isObject(doc.relationship) || doc.relationship.independently_verified !== false) errors.push('The relationship is not marked as unverified.')
  if (!isObject(doc.source) || typeof doc.source.comparison_id !== 'string') errors.push('The source comparison is missing.')
  if (!Array.isArray(doc.documents) || doc.documents.length !== 2) errors.push('Exactly two source documents are required.')
  else if (doc.documents.some((d) => !isObject(d) || (d.source_digest !== null && !DIGEST.test(String(d.source_digest))))) errors.push('A source digest is malformed.')
  if (Array.isArray(doc.documents) && doc.documents.some((d) => !isObject(d.backend_binding) || d.backend_binding.status !== 'UNRESOLVED' || d.backend_binding.document_version_id !== null)) {
    errors.push('A Backend document version is claimed. This contract never binds one.')
  }
  if (!Array.isArray(doc.findings)) errors.push('The findings are missing.')
  if (errors.length) return { ok: false, errors, view: null }
  return { ok: true, errors: [], view: buildAdvisoryView(doc) }
}

function side(s) {
  const evidence = isObject(s.evidence) ? s.evidence : {}
  const evidenceId = typeof evidence.evidence_id === 'string' && EVIDENCE_ID.test(evidence.evidence_id) ? evidence.evidence_id : null
  return {
    field: s.field_id ?? null,
    present: s.present === true,
    raw: s.raw_value ?? null,
    state: s.extraction_state ?? null,
    evidenceId,
    evidenceStatus: evidence.evidence_status ?? null,
    location: isObject(evidence.location) ? evidence.location : null,
  }
}

function mappingStatus(m) {
  return isObject(m) && STATUSES.includes(m.status) ? m.status : 'UNMAPPED'
}

export function buildAdvisoryView(doc) {
  const documents = doc.documents.map((d) => ({
    role: d.role,
    type: d.source_document_type ?? null,
    familyStatus: mappingStatus(d.family_mapping),
    familyReason: isObject(d.family_mapping) ? d.family_mapping.reason : '',
    processing: d.source_processing_outcome ?? null,
    digest: d.source_digest ?? null,
  }))
  const findings = doc.findings.map((f) => ({
    id: f.source_finding_id,
    rule: f.rule_id,
    scope: f.scope,
    item: f.item_key ?? null,
    outcome: OUTCOMES.includes(f.source_outcome) ? f.source_outcome : null,
    reasons: Array.isArray(f.reason_codes) ? f.reason_codes : [],
    qualifiers: Array.isArray(f.qualifiers) ? f.qualifiers : [],
    reviewRequired: f.review_required_by_source === true,
    first: side(f.sides?.first || {}),
    second: side(f.sides?.second || {}),
    units: f.mappings?.units ? mappingStatus(f.mappings.units) : null,
    outcomeMapping: mappingStatus(f.mappings?.outcome),
  }))
  return {
    advisoryId: doc.advisory_id,
    comparisonId: doc.source.comparison_id,
    overallStatus: doc.source.overall_status ?? null,
    category: doc.source.result_category ?? null,
    relationshipMode: doc.relationship.mode ?? null,
    relationshipBasis: doc.relationship.basis ?? null,
    documents,
    findings,
    reviewRequiredCount: findings.filter((f) => f.reviewRequired).length,
    matchCount: findings.filter((f) => f.outcome === 'MATCH').length,
    openDecisions: Array.isArray(doc.mapping_summary?.open_decisions) ? doc.mapping_summary.open_decisions : [],
    pairDisplayable: doc.mapping_summary?.pair_displayable_against_backend === true,
  }
}

// Machine vocabulary shown as machine vocabulary: never "approved", never a Backend outcome.
export const MACHINE_OUTCOME_LABEL = {
  MATCH: 'Machine: values equal',
  MISMATCH: 'Machine: values differ',
  MISSING_VALUE: 'Machine: value missing',
  AMBIGUOUS: 'Machine: ambiguous',
  NOT_COMPARABLE: 'Machine: not comparable',
  REQUIRES_REVIEW: 'Machine: needs a human look',
}

export const MAPPING_LABEL = {
  MAPPED: 'Mapped',
  UNMAPPED: 'Not mapped',
  UNSUPPORTED: 'Not supported by the Backend',
  POLICY_BLOCKED: 'Blocked by policy',
  REQUIRES_DECISION: 'Needs a decision',
}

export function locationText(location) {
  if (!location) return 'No location'
  const parts = []
  if (location.page_number != null) parts.push(`page ${location.page_number}`)
  if (Array.isArray(location.block_orders) && location.block_orders.length) parts.push(`block ${location.block_orders.join(', ')}`)
  else if (location.block_no != null) parts.push(`block ${location.block_no}`)
  if (location.location_precision) parts.push(String(location.location_precision))
  return parts.length ? parts.join(' · ') : 'No location'
}
