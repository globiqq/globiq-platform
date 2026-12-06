import { REVIEW_API_URL } from '../config/review.js'

// ------------------------------------------------------------
// Reviewer read client (Stage 09 Phase 05).
//
// GET only, for the five read routes the Backend exposes. It never sends a body, never writes,
// never invents data and never falls back to sample values: every call resolves to
// { state, httpStatus, data } and never throws.
//
//   state 'ok'              the Backend answered 200 and the answer has exactly the expected fields
//   state 'not-configured'  no Backend URL is configured (nothing is sent)
//   state 'invalid'         the identifiers are not valid (nothing is sent) or the Backend said 400
//   state 'unauthenticated' 401 / 403: not signed in, or the session is not accepted
//   state 'denied'          404: not available to you. The Backend answers identically for a wrong
//                           organization, wrong role, unknown id, wrong revision or a stale run, so
//                           this client never tries to tell them apart
//   state 'unavailable'     5xx or 429: a dependency is temporarily unavailable
//   state 'network-error'   the request could not be made
//   state 'bad-response'    anything else, including a 200 with missing or unexpected fields
// ------------------------------------------------------------

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/
const MAX_REVISION = 2147483647

export const isUuid = (value) => typeof value === 'string' && UUID.test(value.trim().toLowerCase())
export const isRevision = (value) => {
  const text = String(value ?? '').trim()
  if (!/^[0-9]{1,10}$/.test(text)) return false
  const number = Number(text)
  return number >= 1 && number <= MAX_REVISION
}
const norm = (value) => String(value ?? '').trim().toLowerCase()

const exact = (data, keys) =>
  data !== null && typeof data === 'object' && !Array.isArray(data) &&
  Object.keys(data).length === keys.length && keys.every((key) => Object.prototype.hasOwnProperty.call(data, key))

// Shape checks mirror the Backend allowlists. A response that does not match is not displayed.
const SHAPES = {
  detail: (d) =>
    exact(d, ['representation', 'comparison_id', 'source_versions', 'link_confirmation_id', 'scope', 'comparison_outcome', 'freshness', 'current_reliance', 'differences']) &&
    d.representation === 'DETAILED_COMPARISON' && Array.isArray(d.source_versions) && d.source_versions.length === 2 &&
    exact(d.scope, ['lot_ref']) && Array.isArray(d.differences) &&
    d.differences.every((x) => exact(x, ['field', 'invoice_value', 'packing_list_value', 'uom'])) &&
    ['MATCHED', 'POTENTIAL_DISCREPANCY'].includes(d.comparison_outcome) && d.freshness === 'CURRENT' && d.current_reliance === 'UNKNOWN',
  summary: (d) =>
    exact(d, ['representation', 'comparison']) && d.representation === 'LIFECYCLE_SUMMARY' &&
    exact(d.comparison, ['execution_state', 'freshness']) && d.comparison.execution_state === 'COMPLETED' && d.comparison.freshness === 'CURRENT',
  finding: (d) => exact(d, ['finding_id', 'revision', 'field', 'disposition']) && d.field === 'quantity' && d.disposition === 'OPEN',
  metadata: (d) => exact(d, ['version_id', 'document_id', 'provenance_revision', 'evidence_availability', 'observed_at']) &&
    ['AVAILABLE', 'UNAVAILABLE'].includes(d.evidence_availability),
  link: (d) => exact(d, ['reference', 'revision', 'disposition']) && d.disposition === 'QUALIFIED',
}

const result = (state, httpStatus = null, data = null) => ({ state, httpStatus, data })

function classify(httpStatus) {
  if (httpStatus === 400) return 'invalid'
  if (httpStatus === 401 || httpStatus === 403) return 'unauthenticated'
  if (httpStatus === 404) return 'denied'
  if (httpStatus === 429 || (httpStatus >= 500 && httpStatus <= 599)) return 'unavailable'
  return 'bad-response'
}

export async function get(path, shape, { baseUrl = REVIEW_API_URL, fetchImpl } = {}) {
  if (!baseUrl) return result('not-configured')
  const doFetch = fetchImpl || (typeof fetch === 'function' ? fetch : null)
  if (!doFetch) return result('network-error')
  let response
  try {
    response = await doFetch(`${baseUrl.replace(/\/+$/, '')}${path}`, {
      method: 'GET',
      headers: { Accept: 'application/json' },
      credentials: 'include',
      cache: 'no-store',
    })
  } catch (error) {
    return result('network-error')
  }
  if (response.status !== 200) return result(classify(response.status), response.status)
  let data
  try {
    data = await response.json()
  } catch (error) {
    return result('bad-response', 200)
  }
  return SHAPES[shape](data) ? result('ok', 200, data) : result('bad-response', 200)
}

const invalid = () => Promise.resolve(result('invalid'))

export function getComparisonDetail({ runId, revision }, options) {
  if (!isUuid(runId) || !isRevision(revision)) return invalid()
  return get(`/comparison-runs/${norm(runId)}/revisions/${Number(revision)}/detail`, 'detail', options)
}

export function getComparisonSummary({ runId, revision }, options) {
  if (!isUuid(runId) || !isRevision(revision)) return invalid()
  return get(`/comparison-runs/${norm(runId)}/revisions/${Number(revision)}/lifecycle-summary`, 'summary', options)
}

export function getFinding({ findingId, revision }, options) {
  if (!isUuid(findingId) || !isRevision(revision)) return invalid()
  return get(`/findings/${norm(findingId)}/revisions/${Number(revision)}`, 'finding', options)
}

export function getVersionMetadata({ caseId, documentId, versionId }, options) {
  if (![caseId, documentId, versionId].every(isUuid)) return invalid()
  return get(`/trade-cases/${norm(caseId)}/documents/${norm(documentId)}/versions/${norm(versionId)}/metadata`, 'metadata', options)
}

export function getLinkState({ caseId, invoiceDocument, invoiceVersion, packingDocument, packingVersion }, options) {
  const ids = [caseId, invoiceDocument, invoiceVersion, packingDocument, packingVersion]
  if (!ids.every(isUuid)) return invalid()
  const query = new URLSearchParams({
    invoice_document: norm(invoiceDocument), invoice_version: norm(invoiceVersion),
    packing_document: norm(packingDocument), packing_version: norm(packingVersion),
  })
  return get(`/trade-cases/${norm(caseId)}/version-scope-links?${query.toString()}`, 'link', options)
}
