import { LOCAL_AGENT_URL } from '../config/localAgent.js'

// ------------------------------------------------------------
// Client for the Excel Trade Reconciliation path of the Local Document Agent.
//
// Talks ONLY to the local agent on this computer (never the Backend), never sends a file path
// (workbooks are chosen by sample id or uploaded as bytes) and never invents data. Every call
// resolves to { state, httpStatus, data, error } and never throws:
//   'ok' | 'not-configured' | 'invalid' | 'refused' (4xx, with the agent's code and message) |
//   'busy' (429) | 'unavailable' (not running / 5xx) | 'bad-response' (unexpected shape)
// ------------------------------------------------------------

export const XL_RUN_ID = /^xrun_[0-9a-f]{16}$/
export const XL_UPLOAD_ID = /^xup_[0-9a-f]{16}$/
export const FINDING_ID = /^XF-\d{4,6}$/
export const MAX_XLSX_BYTES = 5 * 1024 * 1024
export const XLSX_MIME = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
const isObject = (v) => v !== null && typeof v === 'object' && !Array.isArray(v)
const isDoc = (d) => isObject(d) && typeof d.display_name === 'string' && /^[0-9a-f]{64}$/.test(String(d.sha256))

const SHAPES = {
  catalog: (d) => isObject(d) && Array.isArray(d.samples) && isObject(d.vocabulary) && Array.isArray(d.vocabulary.roles) && Array.isArray(d.limitations) && isObject(d.authority),
  upload: (d) => isObject(d) && XL_UPLOAD_ID.test(String(d.upload_id)) && /^[0-9a-f]{64}$/.test(String(d.sha256)),
  created: (d) => isObject(d) && XL_RUN_ID.test(String(d.run_id)) && typeof d.state === 'string',
  reconciled: (d) => isObject(d) && XL_RUN_ID.test(String(d.run_id)) && d.state === 'completed',
  run: (d) => isObject(d) && isObject(d.run) && d.run.schema === 'local-agent-xl-run/1' && XL_RUN_ID.test(String(d.run.run_id)) &&
    isObject(d.run.authority) && d.run.authority.class === 'LOCAL_TEST_RUN_NON_AUTHORITATIVE' && d.run.authority.backend_record === false &&
    isObject(d.run.documents) && isDoc(d.run.documents.a) && isDoc(d.run.documents.b) &&
    (d.inspection === null || isObject(d.inspection)) &&
    (d.result === null || (isObject(d.result) && Array.isArray(d.result.findings) && isObject(d.result.summary) && isObject(d.result.documents))),
  evidence: (d) => isObject(d) && FINDING_ID.test(String(d.finding_id)) && isObject(d.integrity) && isObject(d.documents) && isObject(d.documents.a) && isObject(d.documents.b),
  comparisons: (d) => isObject(d) && Array.isArray(d.comparisons) && Number.isInteger(d.total),
  grid: (d) => isObject(d) && isObject(d.window) && Array.isArray(d.window.rows),
  deleted: (d) => isObject(d) && d.deleted === true,
}

const result = (state, httpStatus = null, data = null, error = null) => ({ state, httpStatus, data, error })

function classify(status, body) {
  const error = isObject(body) && isObject(body.error) ? { code: String(body.error.code || ''), message: String(body.error.message || '') } : null
  if (status === 429) return result('busy', status, null, error)
  if (status >= 500) return result('unavailable', status, null, error)
  if (status >= 400) return result('refused', status, null, error)
  return result('bad-response', status, null, error)
}

export async function call(method, path, shape, { baseUrl = LOCAL_AGENT_URL, fetchImpl, body, headers } = {}) {
  if (!baseUrl) return result('not-configured')
  const doFetch = fetchImpl || (typeof fetch === 'function' ? fetch : null)
  if (!doFetch) return result('unavailable')
  let response
  try {
    response = await doFetch(`${baseUrl.replace(/\/+$/, '')}${path}`, { method, headers: { Accept: 'application/json', ...(headers || {}) }, body, cache: 'no-store' })
  } catch (error) {
    return result('unavailable')
  }
  let data = null
  try {
    data = await response.json()
  } catch (error) {
    data = null
  }
  if (response.status < 200 || response.status > 299) return classify(response.status, data)
  return SHAPES[shape](data) ? result('ok', response.status, data) : result('bad-response', response.status)
}

const invalid = () => Promise.resolve(result('invalid'))
const jsonBody = (obj) => ({ body: JSON.stringify(obj), headers: { 'Content-Type': 'application/json' } })

export const getXlCatalog = (options) => call('GET', '/api/local/xl/catalog', 'catalog', options)
export const getXlRun = (runId, options) => (XL_RUN_ID.test(String(runId)) ? call('GET', `/api/local/xl/runs/${runId}`, 'run', options) : invalid())
export const deleteXlRun = (runId, options) => (XL_RUN_ID.test(String(runId)) ? call('DELETE', `/api/local/xl/runs/${runId}`, 'deleted', options) : invalid())

export function getXlEvidence(runId, findingId, options) {
  if (!XL_RUN_ID.test(String(runId)) || !FINDING_ID.test(String(findingId))) return invalid()
  return call('GET', `/api/local/xl/runs/${runId}/evidence/${findingId}`, 'evidence', options)
}

const STATUSES = ['MATCH', 'MISMATCH', 'MISSING', 'AMBIGUOUS', 'NOT_COMPARABLE', 'REQUIRES_REVIEW']
export function getXlComparisons(runId, { status = 'MATCH', offset = 0, limit = 200 } = {}, options) {
  if (!XL_RUN_ID.test(String(runId)) || !STATUSES.includes(status)) return invalid()
  const q = `status=${status}&offset=${Math.max(0, offset | 0)}&limit=${Math.min(500, Math.max(1, limit | 0))}`
  return call('GET', `/api/local/xl/runs/${runId}/comparisons?${q}`, 'comparisons', options)
}

export function getXlGrid(runId, doc, top, options) {
  if (!XL_RUN_ID.test(String(runId)) || !['a', 'b'].includes(doc)) return invalid()
  return call('GET', `/api/local/xl/runs/${runId}/grid/${doc}?top=${Math.max(1, top | 0)}`, 'grid', options)
}

export function uploadXlsx(file, options) {
  if (!file || typeof file.size !== 'number') return invalid()
  if (file.size === 0 || file.size > MAX_XLSX_BYTES) {
    return Promise.resolve(result('invalid', null, null, { code: file.size === 0 ? 'EMPTY_UPLOAD' : 'UPLOAD_TOO_LARGE', message: file.size === 0 ? 'The file is empty.' : 'The workbook is larger than 5 MB.' }))
  }
  // Only the file name (a label) and the bytes are sent. The agent's intake decides whether it is an acceptable .xlsx.
  return call('POST', '/api/local/xl/uploads', 'upload', { ...options, body: file, headers: { 'Content-Type': XLSX_MIME, 'X-File-Name': encodeURIComponent(String(file.name || 'workbook.xlsx').slice(0, 80)) } })
}

export function createXlRun(request, options) {
  if (!isObject(request) || request.synthetic_attestation !== true || !isObject(request.sources)) return invalid()
  return call('POST', '/api/local/xl/runs', 'created', { ...options, ...jsonBody(request) })
}

export function reconcileXlRun(runId, documents, options) {
  if (!XL_RUN_ID.test(String(runId)) || !isObject(documents) || !isObject(documents.a) || !isObject(documents.b)) return invalid()
  return call('POST', `/api/local/xl/runs/${runId}/reconcile`, 'reconciled', { ...options, ...jsonBody({ documents }) })
}

export const XL_FILE_KEYS = ['reconciliation.json', 'report.md', 'findings.csv']

// A link to one allowlisted export of a run; null for an unknown run id or key (a link is never built from free text).
export function xlFileUrl(runId, key, { baseUrl = LOCAL_AGENT_URL } = {}) {
  if (!baseUrl || !XL_RUN_ID.test(String(runId)) || !XL_FILE_KEYS.includes(key)) return null
  return `${baseUrl.replace(/\/+$/, '')}/api/local/xl/runs/${runId}/files/${key}`
}
