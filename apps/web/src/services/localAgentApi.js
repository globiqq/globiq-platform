import { LOCAL_AGENT_URL } from '../config/localAgent.js'

// ------------------------------------------------------------
// Client for the Local Document Agent (Stage 09 Phase 06).
//
// Talks ONLY to the local agent the tester started on their own computer. It never talks to the
// Backend, never sends a file path (documents are chosen by sample id or uploaded as bytes) and never
// invents data. Every call resolves to { state, httpStatus, data, error } and never throws.
//
//   state 'ok'              the agent answered with exactly the expected shape
//   state 'not-configured'  no agent URL is configured (nothing is sent)
//   state 'invalid'         the input is not acceptable (nothing is sent)
//   state 'refused'         the agent refused the request (4xx); `error` carries its stable code and message
//   state 'busy'            the agent has too many runs waiting (429)
//   state 'unavailable'     the agent is not running or answered 5xx
//   state 'bad-response'    anything else, including a 200 whose shape is not the expected one
// ------------------------------------------------------------

export const RUN_ID = /^run_[0-9a-f]{16}$/
export const MAX_UPLOAD_BYTES = 10 * 1024 * 1024
const isObject = (v) => v !== null && typeof v === 'object' && !Array.isArray(v)

const SHAPES = {
  health: (d) => isObject(d) && d.status === 'ok' && isObject(d.authority) && d.backend_connected === false,
  catalog: (d) => isObject(d) && isObject(d.samples) && Array.isArray(d.samples.documents) && Array.isArray(d.samples.scenarios) && Array.isArray(d.pairs) && isObject(d.limits) && Array.isArray(d.limitations),
  upload: (d) => isObject(d) && /^up_[0-9a-f]{16}$/.test(String(d.upload_id)) && /^[0-9a-f]{64}$/.test(String(d.sha256)),
  created: (d) => isObject(d) && RUN_ID.test(String(d.run_id)),
  run: (d) => isObject(d) && isObject(d.run) && d.run.schema === 'local-agent-run/1' && RUN_ID.test(String(d.run.run_id)) &&
    isObject(d.run.authority) && d.run.authority.class === 'LOCAL_TEST_RUN_NON_AUTHORITATIVE' && d.run.authority.backend_record === false &&
    isObject(d.run.documents) && isObject(d.run.documents.first) && isObject(d.run.documents.second) && isObject(d.run.comparison) && isObject(d.run.advisory) &&
    (d.comparison === null || isObject(d.comparison)) && (d.advisory === null || isObject(d.advisory)),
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

export const getHealth = (options) => call('GET', '/api/local/health', 'health', options)
export const getCatalog = (options) => call('GET', '/api/local/catalog', 'catalog', options)
export const getRun = (runId, options) => (RUN_ID.test(String(runId)) ? call('GET', `/api/local/runs/${runId}`, 'run', options) : Promise.resolve(result('invalid')))
export const deleteRun = (runId, options) => (RUN_ID.test(String(runId)) ? call('DELETE', `/api/local/runs/${runId}`, 'deleted', options) : Promise.resolve(result('invalid')))

export function uploadPdf(file, options) {
  if (!file || typeof file.size !== 'number') return Promise.resolve(result('invalid'))
  if (file.size === 0 || file.size > MAX_UPLOAD_BYTES) return Promise.resolve(result('invalid', null, null, { code: file.size === 0 ? 'EMPTY_UPLOAD' : 'UPLOAD_TOO_LARGE', message: file.size === 0 ? 'The file is empty.' : 'The file is larger than 10 MB.' }))
  // Only the file name (a label) and the bytes are sent. The agent decides whether it is a valid PDF.
  return call('POST', '/api/local/uploads', 'upload', { ...options, body: file, headers: { 'Content-Type': 'application/pdf', 'X-File-Name': encodeURIComponent(String(file.name || 'document.pdf').slice(0, 80)) } })
}

export function createRun(request, options) {
  if (!isObject(request)) return Promise.resolve(result('invalid'))
  return call('POST', '/api/local/runs', 'created', { ...options, body: JSON.stringify(request), headers: { 'Content-Type': 'application/json' } })
}

export const FILE_KEYS = ['report.json', 'report.md', 'comparison.json', 'comparison_report.md', 'advisory.json', 'first.source.pdf', 'second.source.pdf', 'first.evidence_report.html', 'second.evidence_report.html',
  'first.evidence_annotated.pdf', 'second.evidence_annotated.pdf', 'first.output.json', 'second.output.json']

// A link to one allowlisted file of a run. Returns null for an unknown run id or key (so a link is never built from free text).
export function fileUrl(runId, key, { baseUrl = LOCAL_AGENT_URL } = {}) {
  if (!baseUrl || !RUN_ID.test(String(runId)) || !FILE_KEYS.includes(key)) return null
  return `${baseUrl.replace(/\/+$/, '')}/api/local/runs/${runId}/files/${key}`
}
