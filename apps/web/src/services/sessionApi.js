// ------------------------------------------------------------
// IC-EP01-SESSION v3.1.0 (four session routes) and IC-EP03-CONTEXT v1.1.0
// (the context read), same origin only.
// Contract: packages/contracts/vs-001. Server notes: apps/api/SESSION_API.md.
//
// Every call resolves to { kind, ... } and never throws. An answer counts only
// when its status, code and shape are exactly the contract's; anything else is
// "unknown" / "unavailable". Messages from the server are never read or shown.
// Nothing here is stored or logged.
// ------------------------------------------------------------

export const BINDING_HEADER = 'X-Globiq-Session-Binding'
export const EXPECTED_BINDING_HEADER = 'X-Globiq-Expected-Session-Binding'

const BINDING = /^[A-Za-z0-9_-]{42}[AEIMQUYcgkosw048]$/

// Every answer of these routes, errors included, must say `no-store` and vary by
// cookie (OpenAPI headers CacheControlNoStore and VaryCookie, AC-EP03-047-16).
// The `cache` option of a request does not show what the server, or a proxy on
// the way, declared.
const NO_STORE = /^(.*,)?[ \t]*no-store[ \t]*(,.*)?$/i
const VARY_COOKIE = /^(.*,)?[ \t]*cookie[ \t]*(,.*)?$/i

const cacheSafe = (headers) =>
  NO_STORE.test(headers.get('Cache-Control') || '') && VARY_COOKIE.test(headers.get('Vary') || '')

export const READ_TIMEOUT_MS = 10000
// How long a command may stay unanswered before the request is aborted and the
// outcome is treated as unknown (operating value, GATE-US-001-C2).
export const COMMAND_TIMEOUT_MS = 20000

const UUID = /^([0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}|0{8}-0{4}-0{4}-0{4}-0{12}|f{8}-f{4}-f{4}-f{4}-f{12})$/i
const ROLES = ['VIEWER', 'CONTRIBUTOR', 'REVIEWER']

const exact = (value, keys) =>
  value !== null && typeof value === 'object' && !Array.isArray(value) &&
  Object.keys(value).length === keys.length &&
  keys.every((key) => Object.prototype.hasOwnProperty.call(value, key))

function errorCode(data) {
  if (!exact(data, ['error']) || !exact(data.error, ['code', 'message'])) return null
  return typeof data.error.code === 'string' && typeof data.error.message === 'string' ? data.error.code : null
}

// The 200 body of the context read, or null when it is not exactly the contract.
// Only what a screen shows is kept: no membership id, no revision.
function workspaceFrom(data) {
  if (!exact(data, ['status', 'organization', 'membership'])) return null

  const { status, organization, membership } = data

  if (status === 'NO_ACTIVE_MEMBERSHIP') {
    return organization === null && membership === null ? { state: 'no-workspace' } : null
  }

  const valid =
    status === 'ACTIVE' &&
    exact(organization, ['id', 'name']) &&
    typeof organization.id === 'string' && UUID.test(organization.id) &&
    typeof organization.name === 'string' && /\S/.test(organization.name) &&
    exact(membership, ['id', 'status', 'operationalRole', 'adminGrant', 'revision']) &&
    typeof membership.id === 'string' && UUID.test(membership.id) &&
    membership.status === 'ACTIVE' &&
    (membership.operationalRole === null || ROLES.includes(membership.operationalRole)) &&
    typeof membership.adminGrant === 'boolean' &&
    Number.isSafeInteger(membership.revision) && membership.revision >= 1

  return valid
    ? {
      state: 'ready',
      organization: organization.name,
      role: membership.operationalRole,
      adminGrant: membership.adminGrant,
    }
    : null
}

export function createSessionApi({
  fetchImpl = (...args) => globalThis.fetch(...args),
  readTimeoutMs = READ_TIMEOUT_MS,
  commandTimeoutMs = COMMAND_TIMEOUT_MS,
} = {}) {
  // Resolves to null when there is no answer, or none that may be used.
  async function send(path, { method = 'GET', headers, body, timeout }) {
    const abort = new AbortController()
    const timer = setTimeout(() => abort.abort(), timeout)

    try {
      const response = await fetchImpl(path, {
        method,
        headers: { Accept: 'application/json', ...headers },
        body,
        mode: 'same-origin',
        credentials: 'same-origin',
        cache: 'no-store',
        redirect: 'error',
        signal: abort.signal,
      })

      // A refused answer is not read at all: no body, status or header of it.
      if (!cacheSafe(response.headers)) return null

      let data

      if (response.status !== 204) {
        try {
          data = await response.json()
        } catch {
          data = undefined
        }
      }

      return { status: response.status, headers: response.headers, data }
    } catch {
      return null
    } finally {
      clearTimeout(timer)
    }
  }

  return {
    async readCsrf() {
      const answer = await send('/auth/csrf/', { timeout: readTimeoutMs })

      if (answer && answer.status === 200 && exact(answer.data, ['csrfToken'])) {
        const token = answer.data.csrfToken
        if (typeof token === 'string' && /\S/.test(token)) return { kind: 'ok', token }
      }

      return { kind: 'unavailable' }
    },

    async login(token, { email, password }) {
      const answer = await send('/auth/login/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'X-CSRFToken': token },
        body: JSON.stringify({ email, password }),
        timeout: commandTimeoutMs,
      })

      if (!answer) return { kind: 'unknown' }

      const { status, data, headers } = answer
      const code = errorCode(data)

      if (status === 204) return { kind: 'accepted' }
      if (status === 400 && code === 'INVALID_REQUEST') return { kind: 'invalid' }
      if (status === 401 && code === 'AUTHENTICATION_FAILED') return { kind: 'credentials' }
      // A 403 without JSON still gets the safe "refresh and try again" advice.
      if (status === 403 && (code === 'CSRF_REJECTED' || data === undefined)) return { kind: 'csrf' }
      if (status === 429 && code === 'RATE_LIMITED') {
        const wait = headers.get('Retry-After') || ''
        return { kind: 'rate-limited', retryAfter: /^[1-9][0-9]*$/.test(wait) ? Number(wait) : null }
      }
      if (status === 503 && code === 'IDENTITY_UNAVAILABLE') return { kind: 'unavailable' }
      if (status === 500 && code === 'INTERNAL_ERROR') return { kind: 'error' }

      return { kind: 'unknown' }
    },

    async readSession() {
      const answer = await send('/auth/session/', { timeout: readTimeoutMs })

      if (!answer) return { kind: 'unavailable' }

      const { status, data, headers } = answer
      const binding = headers.get(BINDING_HEADER)

      // A repeated header arrives comma-joined, so it fails the pattern.
      if (
        status === 200 && exact(data, ['userId']) &&
        Number.isSafeInteger(data.userId) && data.userId >= 1 &&
        binding !== null && BINDING.test(binding)
      ) {
        return { kind: 'signed-in', userId: data.userId, binding }
      }

      if (status === 401 && errorCode(data) === 'AUTHENTICATION_REQUIRED' && binding === null) {
        return { kind: 'signed-out' }
      }

      return { kind: 'unavailable' }
    },

    // No organization, user or role is ever sent: the server resolves them.
    async readContext() {
      const answer = await send('/auth/context/', { timeout: readTimeoutMs })

      if (!answer) return { kind: 'unavailable' }

      const { status, data, headers } = answer
      const binding = headers.get(BINDING_HEADER)
      const bound = binding !== null && BINDING.test(binding)

      if (status === 200 && bound) {
        const workspace = workspaceFrom(data)
        if (workspace) return { kind: 'resolved', binding, workspace }
      }

      // A refusal counts only when it names the session it was made for.
      if (status === 403 && bound && errorCode(data) === 'CONTEXT_ACCESS_DENIED') {
        return { kind: 'resolved', binding, workspace: { state: 'denied' } }
      }

      if (status === 401 && binding === null && errorCode(data) === 'AUTHENTICATION_REQUIRED') {
        return { kind: 'unauthenticated' }
      }

      return { kind: 'unavailable' }
    },

    async logout(token, binding) {
      const answer = await send('/auth/logout/', {
        method: 'POST',
        headers: { 'X-CSRFToken': token, [EXPECTED_BINDING_HEADER]: binding },
        timeout: commandTimeoutMs,
      })

      if (!answer) return { kind: 'unknown' }
      if (answer.status === 204 && answer.headers.get(BINDING_HEADER) === null) return { kind: 'revoked' }
      if (answer.status === 412 && errorCode(answer.data) === 'SESSION_BINDING_MISMATCH') return { kind: 'mismatch' }

      return { kind: 'failed' }
    },
  }
}
