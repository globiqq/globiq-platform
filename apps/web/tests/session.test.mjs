import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'

import { isSignInEmail, passwordTooLong, trimEmail } from '../src/auth/credentials.js'
import { safeDestination } from '../src/auth/destination.js'
import { CHAIN_MS, createSessionController, POLL_MS } from '../src/auth/sessionController.js'
import { createSessionApi } from '../src/services/sessionApi.js'

const CONTRACT = new URL('../../../packages/contracts/vs-001/examples/http/responses.json', import.meta.url)
const EXAMPLES = JSON.parse(readFileSync(CONTRACT, 'utf8')).examples

const A = `${'A'.repeat(42)}A`
const B = `${'B'.repeat(42)}E`

// An answer with exactly these headers.
const raw = (status, body, headers = {}) =>
  new Response(body === undefined ? null : typeof body === 'string' ? body : JSON.stringify(body), { status, headers })
// The cache headers that the contract puts on every answer.
const CACHE = { 'Cache-Control': 'no-store', Vary: 'Cookie' }
const reply = (status, body, headers = {}) => raw(status, body, { ...CACHE, ...headers })
const problem = (status, code, headers) => reply(status, { error: { code, message: 'x' } }, headers)
const apiFor = (response) => createSessionApi({ fetchImpl: async () => response })
const exampleBody = (id) => EXAMPLES.find((one) => one.id === id).body

// ---------- The client against the contract ----------

const EXPECTED = {
  'GET /auth/csrf/': { call: (api) => api.readCsrf(), 200: 'ok', other: () => 'unavailable' },
  'POST /auth/login/': {
    call: (api) => api.login('t', { email: 'sara@example.test', password: 'x' }),
    204: 'accepted', 400: 'invalid', 401: 'credentials', 403: 'csrf', 429: 'rate-limited', 500: 'error', 503: 'unavailable',
  },
  'GET /auth/session/': { call: (api) => api.readSession(), 200: 'signed-in', 401: 'signed-out', other: () => 'unavailable' },
  'POST /auth/logout/': { call: (api) => api.logout('t', A), 204: 'revoked', 412: 'mismatch', other: () => 'failed' },
}

test('every contract example of the four routes is classified', async () => {
  let checked = 0
  for (const example of EXAMPLES) {
    const route = EXPECTED[example.route]
    if (!route) continue
    const headers = new Headers()
    for (const [name, value] of example.headers) headers.append(name, value)
    const result = await route.call(apiFor(raw(example.status, example.body, headers)))
    assert.equal(result.kind, route[example.status] || route.other(), example.id)
    checked += 1
  }
  assert.ok(checked >= 20, `only ${checked} examples found`)
})

test('a session answer that is not exactly the contract is never a sign-in or a sign-out', async () => {
  const ok = { 'X-Globiq-Session-Binding': A }
  const cases = [
    reply(200, { userId: 1, name: 'x' }, ok),
    reply(200, { userId: '1' }, ok),
    reply(200, { userId: 0 }, ok),
    reply(200, { userId: 1 }),
    reply(200, { userId: 1 }, { 'X-Globiq-Session-Binding': `${A}, ${A}` }),
    reply(200, { userId: 1 }, { 'X-Globiq-Session-Binding': 'A'.repeat(42) + 'B' }),
    reply(200, '<html></html>', ok),
    reply(401, '<html></html>'),
    problem(401, 'AUTHENTICATION_FAILED'),
    problem(401, 'AUTHENTICATION_REQUIRED', ok),
    problem(403, 'CONTEXT_ACCESS_DENIED'),
    reply(404, { detail: 'Not found.' }),
  ]
  for (const response of cases) assert.equal((await apiFor(response).readSession()).kind, 'unavailable')

  const down = createSessionApi({ fetchImpl: async () => { throw new TypeError('offline') } })
  assert.equal((await down.readSession()).kind, 'unavailable')
  assert.equal((await down.login('t', { email: 'a@b.co', password: 'x' })).kind, 'unknown')
  assert.equal((await down.logout('t', A)).kind, 'unknown')
})

test('requests carry exactly what the contract allows', async () => {
  const sent = []
  const api = createSessionApi({ fetchImpl: async (path, options) => { sent.push([path, options]); return reply(204) } })
  await api.login('token', { email: 'sara@example.test', password: ' p ', remember: true })
  await api.logout('token', A)

  const [[loginPath, login], [logoutPath, logout]] = sent
  assert.equal(loginPath, '/auth/login/')
  assert.deepEqual(JSON.parse(login.body), { email: 'sara@example.test', password: ' p ' })
  assert.equal(login.headers['X-CSRFToken'], 'token')
  assert.equal(logoutPath, '/auth/logout/')
  assert.equal(logout.body, undefined)
  assert.equal(logout.headers['X-Globiq-Expected-Session-Binding'], A)
  for (const [, options] of sent) {
    assert.equal(options.credentials, 'same-origin')
    assert.equal(options.cache, 'no-store')
    assert.equal(options.redirect, 'error')
  }
})

test('request rules and safe destinations', () => {
  assert.equal(trimEmail('  a@b.co '), 'a@b.co')
  assert.equal(trimEmail('\ta@b.co'), '\ta@b.co')
  assert.ok(isSignInEmail('s.ara+work@example.test'))
  for (const bad of ['nour@', 'a@localhost', `${'a'.repeat(65)}@b.co`, '\ta@b.co']) assert.ok(!isSignInEmail(bad), bad)
  assert.ok(!passwordTooLong('é'.repeat(128)))
  assert.ok(passwordTooLong('a'.repeat(129)))

  const app = readFileSync(new URL('../src/App.jsx', import.meta.url), 'utf8')
  const block = app.slice(app.indexOf('path="/dashboard"'), app.indexOf('path="/get-started"'))
  for (const [, path] of block.matchAll(/<Route path="([^"]+)"/g)) {
    if (path.startsWith('/') || path === ':section') continue
    const real = `/dashboard/${path.replace(':id', 'x1').replace(':slug', 'x1').replace(':runId', 'x1').replace(':tab', 'x1').replace('/*', '')}`
    assert.equal(safeDestination(real), real, path)
  }
  for (const bad of ['https://evil.test/dashboard', '//evil.test', '/dashboard/../sign-in', '/dashboard/%2e%2e', '/dashboard\\evil', '/dashboard/unknown', '/dashboard?next=//x', '/sign-in', undefined]) {
    assert.equal(safeDestination(bad), '/dashboard', String(bad))
  }
})

// ---------- The tab controller against a small stand-in server ----------

const READY = { state: 'ready', organization: 'Nile Trade', role: 'CONTRIBUTOR', adminGrant: false }

function world() {
  const server = { session: null, down: false, log: [], next: A, workspace: { ...READY } }
  const api = {
    async readContext() {
      server.log.push('context')
      return { kind: 'resolved', binding: server.session, workspace: { ...server.workspace } }
    },
    async readCsrf() { server.log.push('csrf'); return server.down ? { kind: 'unavailable' } : { kind: 'ok', token: 't' } },
    async login(token, { password }) {
      server.log.push('login')
      if (password !== 'right') return { kind: 'credentials' }
      server.session = server.next
      return { kind: 'accepted' }
    },
    async readSession() {
      server.log.push('session')
      if (server.down) return { kind: 'unavailable' }
      return server.session ? { kind: 'signed-in', userId: 7, binding: server.session } : { kind: 'signed-out' }
    },
    async logout(token, binding) {
      server.log.push('logout')
      if (binding !== server.session) return { kind: 'mismatch' }
      server.session = null
      return { kind: 'revoked' }
    },
  }
  let queue = Promise.resolve()
  const locks = { request(name, run) { const done = queue.then(run); queue = done.catch(() => {}); return done } }
  const tabs = []
  const tab = (options = {}) => {
    const messages = []
    const channel = {
      messages,
      postMessage(data) {
        messages.push(data)
        for (const other of tabs) if (other.channel !== channel) other.channel.onmessage?.({ data })
      },
    }
    const polls = []
    const timers = { set: (run, ms) => polls.push({ run, ms }), clear: () => {} }
    const controller = createSessionController({ api, locks, channel, timers, ...options })
    tabs.push({ channel })
    return { controller, channel, polls, state: () => controller.getSnapshot() }
  }
  const count = (name) => server.log.filter((entry) => entry === name).length
  return { server, api, tab, count }
}

const credentials = { email: 'sara@example.test', password: 'right' }

test('sign-in is confirmed by a session read, and the binding stays private', async () => {
  const { tab } = world()
  const one = tab()
  assert.deepEqual(await one.controller.signIn(credentials), { kind: 'signed-in' })
  assert.equal(one.state().status, 'signed-in')
  assert.ok(!JSON.stringify(one.state()).includes(A))
  assert.deepEqual(one.channel.messages, [{ type: 'INVALIDATE_AUTH_CONTEXT' }])
})

test('without Web Locks nothing is sent', async () => {
  const { tab, server } = world()
  const one = tab({ locks: undefined })
  assert.equal((await one.controller.signIn(credentials)).kind, 'unsupported')
  assert.equal((await one.controller.signOut()).kind, 'unsupported')
  assert.deepEqual(server.log, [])
})

test('an unknown sign-in outcome never adopts the session that was already there', async () => {
  const { tab, server, api, count } = world()
  server.session = B
  api.login = async () => { server.log.push('login'); return { kind: 'unknown' } }
  const one = tab()
  assert.equal((await one.controller.signIn(credentials)).kind, 'unconfirmed')
  assert.equal((await one.controller.confirmSignIn()).kind, 'unconfirmed')
  assert.equal(count('login'), 1)
})

test('an ended session asks for sign-in; an outage does not', async () => {
  const { tab, server } = world()
  const one = tab()
  await one.controller.signIn(credentials)

  server.down = true
  await one.controller.check()
  assert.equal(one.state().status, 'unavailable')

  server.down = false
  server.session = null
  await one.controller.check()
  assert.deepEqual([one.state().status, one.state().ended], ['signed-out', 'session-ended'])
})

test('one read at a time, and an answer of an older generation has no effect', async () => {
  const { tab, api, server } = world()
  const waiting = []
  api.readSession = () => { server.log.push('session'); return new Promise((resolve) => waiting.push(resolve)) }
  const one = tab()
  const first = one.controller.check()
  one.controller.check()
  assert.equal(waiting.length, 1)

  one.controller.invalidate()
  waiting.shift()({ kind: 'signed-out' })
  await Promise.resolve()
  assert.equal(one.state().status, 'checking')

  const turn = () => new Promise((resolve) => setImmediate(resolve))
  server.session = A
  await turn()
  waiting.shift()({ kind: 'signed-in', userId: 7, binding: A })
  await turn()
  waiting.shift()({ kind: 'signed-in', userId: 7, binding: A })
  await first
  assert.equal(one.state().status, 'signed-in')
})

test('polls every 30 s while watched, and a hidden tab reads nothing', async () => {
  const { tab, count } = world()
  const one = tab()
  const unwatch = one.controller.watch()
  await one.controller.check()
  assert.equal(one.polls.at(-1).ms, POLL_MS)
  unwatch()

  const hidden = tab({ isHidden: () => true })
  const before = count('session')
  await hidden.controller.invalidate()
  assert.equal(count('session'), before)
  assert.equal(hidden.state().status, 'checking')
})

test('sign-out is confirmed only by the 204, then the session read', async () => {
  const { tab, count } = world()
  const one = tab()
  await one.controller.signIn(credentials)
  await one.controller.signOut()
  assert.deepEqual([one.state().status, one.state().ended], ['signed-out', 'signed-out'])
  assert.equal(count('logout'), 1)
})

test('two tabs send one sign-out', async () => {
  const { tab, count } = world()
  const one = tab()
  const two = tab()
  await one.controller.signIn(credentials)
  await two.controller.check()
  await Promise.all([one.controller.signOut(), two.controller.signOut()])
  assert.equal(count('logout'), 1)
  assert.equal(two.state().status, 'signed-out')
})

test('a sign-out meant for an older sign-in is not sent', async () => {
  const { tab, server, count } = world()
  const one = tab()
  await one.controller.signIn(credentials)
  server.session = B
  await one.controller.signOut()
  assert.equal(count('logout'), 0)
  assert.deepEqual([one.state().status, one.state().signOut], ['signed-in', 'superseded'])
})

test('a lost sign-out is never repeated by itself', async () => {
  const { tab, api, server, count } = world()
  const one = tab()
  await one.controller.signIn(credentials)
  api.logout = async () => { server.log.push('logout'); return { kind: 'unknown' } }
  await one.controller.signOut()
  await one.controller.check()
  await one.controller.invalidate()
  assert.equal(one.state().signOut, 'retry-required')
  assert.equal(count('logout'), 1)
})

test('a 204 that the session read contradicts stays unknown', async () => {
  const { tab, api } = world()
  const one = tab()
  await one.controller.signIn(credentials)
  api.logout = async () => ({ kind: 'revoked' })
  await one.controller.signOut()
  await one.controller.check()
  assert.deepEqual([one.state().status, one.state().signOut], ['signed-in', 'unknown'])
})

test('an outage during sign-out is never shown as signed out', async () => {
  const { tab, server } = world()
  const one = tab()
  await one.controller.signIn(credentials)
  server.down = true
  await one.controller.signOut()
  assert.deepEqual([one.state().status, one.state().signOut], ['unavailable', 'unknown'])
})

// ---------- The context read and the entry chain (IC-EP03-CONTEXT, IC-EP05-073) ----------

const exampleReply = (status, body, headers) => {
  const list = new Headers()
  for (const [name, value] of headers) list.append(name, value)
  return raw(status, body, list)
}

test('every contract example of the context read is classified', async () => {
  const seen = {}
  for (const example of EXAMPLES) {
    if (example.route !== 'GET /auth/context/') continue
    const result = await apiFor(exampleReply(example.status, example.body, example.headers)).readContext()
    seen[example.id.replace('context-', '')] = result.workspace?.state || result.kind
  }
  assert.deepEqual(seen, {
    '200-activeReviewer': 'ready',
    '200-activeAdmin': 'ready',
    '200-activeAdminContributor': 'ready',
    '200-activeContributor': 'ready',
    '200-noActiveMembership': 'no-workspace',
    '401-AUTHENTICATION_REQUIRED': 'unauthenticated',
    // A refusal that names no session is not a confirmed refusal.
    '403-CONTEXT_ACCESS_DENIED': 'unavailable',
    '403-CONTEXT_ACCESS_DENIED-with-binding': 'denied',
    '503-CONTEXT_UNAVAILABLE': 'unavailable',
    '503-CONTEXT_INCONSISTENT': 'unavailable',
    '500-INTERNAL_ERROR': 'unavailable',
  })
})

test('refused contract examples never open a workspace', async () => {
  const url = new URL('../../../packages/contracts/vs-001/examples/invalid/ContextResponse.json', import.meta.url)
  const { cases } = JSON.parse(readFileSync(url, 'utf8'))
  const accepted = []

  for (const { id, value } of cases) {
    const result = await apiFor(raw(value.status, value.body, value.headers)).readContext()
    if (result.kind !== 'unavailable') accepted.push(id.slice(-3))
  }

  // Refused here too: no Cache-Control (050), `private` alone (051) and a Vary
  // without Cookie (052). Accepted: the type header, which this client does not
  // check (053), and outer spaces, which fetch removes (067, 074).
  assert.deepEqual(accepted, ['053', '067', '074'])
  assert.ok(cases.length >= 80, `only ${cases.length} examples found`)
})

test('only the confirmed values of the context are kept, and no payload is sent', async () => {
  const example = EXAMPLES.find((one) => one.id === 'context-200-activeAdmin')
  const calls = []
  const api = createSessionApi({
    fetchImpl: async (path, init) => { calls.push([path, init]); return exampleReply(200, example.body, example.headers) },
  })
  const result = await api.readContext()

  assert.deepEqual(result.workspace, { state: 'ready', organization: 'Nile Trade', role: null, adminGrant: true })
  const [path, init] = calls[0]
  assert.equal(path, '/auth/context/')
  assert.deepEqual([init.method, init.body, Object.keys(init.headers)], ['GET', undefined, ['Accept']])
})

test('a route that is not built yet keeps the workspace closed', async () => {
  const missing = apiFor(reply(404, '<h1>Not Found</h1>', { 'Content-Type': 'text/html' }))
  assert.equal((await missing.readContext()).kind, 'unavailable')
})

test('the workspace opens on session, context, session with one binding', async () => {
  const { tab, server } = world()
  const one = tab()
  await one.controller.signIn(credentials)
  server.log.length = 0

  await one.controller.check()
  assert.deepEqual(server.log, ['session', 'context', 'session'])
  assert.deepEqual(one.state().workspace, READY)
  assert.ok(!JSON.stringify(one.state()).includes(A))
})

test('answers that disagree are thrown away, with one automatic retry', async () => {
  for (const change of [{ binding: B }, { userId: 8 }]) {
    const { tab, api, server, count } = world()
    const one = tab()
    await one.controller.signIn(credentials)
    server.log.length = 0
    let reads = 0
    api.readSession = async () => {
      server.log.push('session')
      reads += 1
      return { kind: 'signed-in', userId: 7, binding: A, ...(reads % 2 === 0 ? change : {}) }
    }

    await one.controller.check()
    assert.deepEqual([count('session'), count('context')], [4, 2])
    assert.equal(one.state().status, 'unavailable')
    assert.equal(one.state().workspace, undefined)
  }
})

test('a 401 of the context read signs out only when the session read agrees', async () => {
  const { tab, api, server } = world()
  const one = tab()
  await one.controller.signIn(credentials)
  api.readContext = async () => ({ kind: 'unauthenticated' })

  await one.controller.check()
  assert.deepEqual([one.state().status, one.state().workspace.state], ['signed-in', 'unavailable'])

  api.readContext = async () => { server.session = null; return { kind: 'unauthenticated' } }
  await one.controller.check()
  assert.deepEqual([one.state().status, one.state().ended], ['signed-out', 'session-ended'])
})

test('a 401 of the context read clears the screen, then one fresh read brings the workspace back', async () => {
  const { tab, api, server, count } = world()
  const one = tab()
  await one.controller.signIn(credentials)
  await one.controller.check()

  const read = api.readContext
  let refused = false
  let shownAtSecondRead = null
  api.readContext = async () => {
    if (!refused) { refused = true; server.log.push('context'); return { kind: 'unauthenticated' } }
    shownAtSecondRead = one.state().workspace ?? 'nothing'
    return read()
  }
  server.log.length = 0

  await one.controller.check()
  assert.equal(shownAtSecondRead, 'nothing')
  assert.equal(count('context'), 2)
  assert.deepEqual(one.state().workspace, READY)
})

test('answers that disagree remove a shown workspace before the retry', async () => {
  const { tab, api } = world()
  const one = tab()
  await one.controller.signIn(credentials)
  await one.controller.check()

  const seen = []
  api.readContext = async () => {
    seen.push(one.state().workspace ?? 'nothing')
    return { kind: 'resolved', binding: B, workspace: { ...READY } }
  }

  await one.controller.check()
  assert.equal(seen[1], 'nothing')
  assert.equal(one.state().workspace, undefined)
})

test('no workspace, refused and unavailable keep the person signed in, and replace what was shown', async () => {
  const { tab, api, server } = world()
  const one = tab()
  await one.controller.signIn(credentials)
  await one.controller.check()

  for (const state of ['no-workspace', 'denied']) {
    server.workspace = { state }
    await one.controller.check()
    assert.deepEqual([one.state().status, one.state().workspace], ['signed-in', { state }])
  }

  api.readContext = async () => ({ kind: 'unavailable' })
  await one.controller.check()
  assert.deepEqual([one.state().status, one.state().workspace], ['signed-in', { state: 'unavailable' }])
})

test('a hard event removes the workspace at once, and a late context answer is dropped', async () => {
  const { tab, api } = world()
  const one = tab()
  await one.controller.signIn(credentials)
  await one.controller.check()

  const waiting = []
  api.readContext = () => new Promise((resolve) => waiting.push(resolve))
  const running = one.controller.invalidate()
  assert.equal(one.state().workspace, undefined)
  await new Promise((resolve) => setImmediate(resolve))

  one.controller.conceal()
  waiting.shift()({ kind: 'resolved', binding: A, workspace: { ...READY, organization: 'Old' } })
  await new Promise((resolve) => setImmediate(resolve))
  assert.equal(one.state().workspace, undefined)

  waiting.shift()({ kind: 'resolved', binding: A, workspace: { ...READY } })
  await running
  assert.equal(one.state().workspace.organization, 'Nile Trade')
})

test('the whole chain has ten seconds, and a later answer has no effect', async () => {
  const { tab, api } = world()
  const ends = []
  const deadlines = { set: (run, ms) => ends.push({ run, ms }), clear: () => {} }
  const one = tab({ deadlines })
  await one.controller.signIn(credentials)

  let answer
  api.readContext = () => new Promise((resolve) => { answer = resolve })
  const running = one.controller.check()
  await new Promise((resolve) => setImmediate(resolve))
  assert.equal(ends.at(-1).ms, CHAIN_MS)
  ends.at(-1).run()
  await running
  assert.equal(one.state().status, 'unavailable')

  answer({ kind: 'resolved', binding: A, workspace: { ...READY } })
  await new Promise((resolve) => setImmediate(resolve))
  assert.deepEqual([one.state().status, one.state().workspace], ['unavailable', undefined])
})

test('a superseded sign-out reads the workspace again and is not sent again', async () => {
  const { tab, server, count } = world()
  const one = tab()
  await one.controller.signIn(credentials)
  await one.controller.check()
  server.session = B
  server.log.length = 0
  await one.controller.signOut()

  assert.deepEqual([count('logout'), count('context')], [0, 1])
  assert.deepEqual([one.state().signOut, one.state().workspace], ['superseded', READY])
})

// ---------- F-01: the cache header of an answer (AC-EP03-047-16, QA-EP03-047-19) ----------

const WITHOUT_NO_STORE = [
  null, '', 'private', 'no-cache', 'max-age=0', 'private, max-age=0',
  'no-storex', 'x-no-store', 'private="no-store"', 'no-store=1',
]

// Every answer that the client would otherwise act on, and what it is without `no-store`.
const ANSWERS = [
  ['csrf 200', (api) => api.readCsrf(), 200, { csrfToken: 't' }, {}, 'unavailable'],
  ['login 204', (api) => api.login('t', credentials), 204, undefined, {}, 'unknown'],
  ['login 401', (api) => api.login('t', credentials), 401, { error: { code: 'AUTHENTICATION_FAILED', message: 'x' } }, {}, 'unknown'],
  ['login 403', (api) => api.login('t', credentials), 403, '<h1>no</h1>', {}, 'unknown'],
  ['session 200', (api) => api.readSession(), 200, { userId: 1 }, { 'X-Globiq-Session-Binding': A }, 'unavailable'],
  ['session 401', (api) => api.readSession(), 401, { error: { code: 'AUTHENTICATION_REQUIRED', message: 'x' } }, {}, 'unavailable'],
  ['context 200', (api) => api.readContext(), 200, exampleBody('context-200-activeAdmin'), { 'X-Globiq-Session-Binding': A }, 'unavailable'],
  ['context 401', (api) => api.readContext(), 401, { error: { code: 'AUTHENTICATION_REQUIRED', message: 'x' } }, {}, 'unavailable'],
  ['context 403', (api) => api.readContext(), 403, { error: { code: 'CONTEXT_ACCESS_DENIED', message: 'x' } }, { 'X-Globiq-Session-Binding': A }, 'unavailable'],
  ['logout 204', (api) => api.logout('t', A), 204, undefined, {}, 'unknown'],
  ['logout 412', (api) => api.logout('t', A), 412, { error: { code: 'SESSION_BINDING_MISMATCH', message: 'x' } }, {}, 'unknown'],
]

test('an answer without no-store is refused on every route, errors included', async () => {
  for (const [name, call, status, body, headers, refused] of ANSWERS) {
    for (const value of WITHOUT_NO_STORE) {
      const response = raw(status, body, { ...headers, Vary: 'Cookie', ...(value === null ? {} : { 'Cache-Control': value }) })
      const result = await call(apiFor(response))
      assert.deepEqual(result, { kind: refused }, `${name}, Cache-Control: ${value}`)
      assert.equal(response.bodyUsed, false, `${name}: the body was read`)
    }
  }
})

test('no-store is found among other directives, in any case', async () => {
  const values = ['no-store', 'NO-STORE', 'private, no-store', 'no-cache,no-store, must-revalidate', 'max-age=0 , No-Store , private']
  for (const value of values) {
    for (const [name, call, status, body, headers, refused] of ANSWERS) {
      const result = await call(apiFor(raw(status, body, { ...headers, Vary: 'Cookie', 'Cache-Control': value })))
      // With the header, each answer is classified instead of refused.
      assert.notEqual(result.kind, refused, `${name}, Cache-Control: ${value}`)
    }
  }
})

test('an answer must also vary by cookie', async () => {
  for (const [name, call, status, body, headers, refused] of ANSWERS) {
    for (const value of [null, '', 'Accept', 'Cookies', 'X-Cookie']) {
      const answer = { ...headers, 'Cache-Control': 'no-store', ...(value === null ? {} : { Vary: value }) }
      assert.deepEqual(await call(apiFor(raw(status, body, answer))), { kind: refused }, `${name}, Vary: ${value}`)
    }
    const listed = { ...headers, 'Cache-Control': 'no-store', Vary: 'Accept-Encoding, cookie' }
    assert.notEqual((await call(apiFor(raw(status, body, listed)))).kind, refused, `${name}: a listed Cookie`)
  }
})

test('QA-EP03-047-19: a context without a usable cache header or binding opens nothing', async () => {
  const body = exampleBody('context-200-activeAdmin')
  const bound = { ...CACHE, 'X-Globiq-Session-Binding': A }
  assert.equal((await apiFor(raw(200, body, bound)).readContext()).workspace.organization, 'Nile Trade')

  const broken = [
    { Vary: 'Cookie', 'X-Globiq-Session-Binding': A },
    { ...bound, 'Cache-Control': 'private' },
    { ...CACHE },
    { ...CACHE, 'X-Globiq-Session-Binding': `${A}, ${A}` },
    { ...CACHE, 'X-Globiq-Session-Binding': A.slice(1) },
  ]
  for (const headers of broken) {
    assert.deepEqual(await apiFor(raw(200, body, headers)).readContext(), { kind: 'unavailable' })
  }
})

test('a refused answer removes the company that was on the screen', async () => {
  const body = exampleBody('context-200-activeAdmin')
  let bad = null // which read of the chain loses its header: 0, 1 or 2
  let call = 0
  const api = createSessionApi({
    fetchImpl: async (path) => {
      const headers = call++ % 3 === bad ? { ...CACHE, 'Cache-Control': 'private' } : { ...CACHE }
      headers['X-Globiq-Session-Binding'] = A
      return raw(200, path === '/auth/context/' ? body : { userId: 7 }, headers)
    },
  })
  const controller = createSessionController({ api, timers: { set: () => 0, clear: () => {} } })

  for (const [read, status] of [[0, 'unavailable'], [1, 'signed-in'], [2, 'unavailable']]) {
    bad = null
    call = 0
    await controller.check()
    assert.equal(controller.getSnapshot().workspace.organization, 'Nile Trade')

    bad = read
    call = 0
    await controller.check()
    const shown = controller.getSnapshot()
    assert.equal(shown.status, status)
    assert.deepEqual(shown.workspace, status === 'signed-in' ? { state: 'unavailable' } : undefined)
    assert.ok(!JSON.stringify(shown).includes('Nile Trade'), `read ${read} left the company on the screen`)
  }
})

