// ------------------------------------------------------------
// State of the session in ONE tab (US-001, US-010, US-011, US-073).
//
//  - The session binding lives only in this closure: never in the published
//    state, in storage, in a URL, in a log or in a message between tabs.
//  - IC-EP05-073: the workspace opens only on session -> context -> session
//    with one binding and one user. The whole chain has ten seconds.
//  - One read chain at a time. A hard event starts a new generation, and an
//    answer of an older generation has no effect at all.
//  - Sign-in and sign-out take turns through one Web Lock. Without it, nothing
//    is sent. Neither is ever repeated automatically.
// ------------------------------------------------------------

export const POLL_MS = 30000
export const CHAIN_MS = 10000
export const LOCK_NAME = 'globiq-authentication'
export const CHANNEL_NAME = 'globiq-auth'
const HINT = 'INVALIDATE_AUTH_CONTEXT'

export function createSessionController({
  api,
  locks,
  channel = null,
  isHidden = () => false,
  timers = { set: (run, ms) => setTimeout(run, ms), clear: (id) => clearTimeout(id) },
  deadlines = { set: (run, ms) => setTimeout(run, ms), clear: (id) => clearTimeout(id) },
}) {
  const listeners = new Set()

  // status:    'checking' | 'signed-in' | 'signed-out' | 'unavailable' | 'signing-out'
  // signOut:   null | 'retry-required' | 'unknown' | 'superseded'
  // ended:     null | 'session-ended' | 'signed-out' | 'signed-out-browser'
  // workspace: null, or what the context read confirmed for this very session:
  //   { state: 'ready', organization, role, adminGrant }
  //   { state: 'no-workspace' } | { state: 'denied' } | { state: 'unavailable' }
  let snapshot = Object.freeze({ status: 'checking', signOut: null, ended: null })
  let binding = null
  let generation = 0
  let chain = null
  let signingIn = false
  let signingOut = false
  let intent = null // a sign-out whose outcome is not settled yet
  let unconfirmed = null // the read made before a sign-in with an unknown outcome
  let superseded = false // the sign-out notice survives the next checks
  let watchers = 0
  let pollTimer = null

  // Whatever is not passed again is gone: an earlier workspace never stays.
  function publish(status, { signOut = null, ended = null, userId, workspace } = {}) {
    // An unsettled sign-out keeps the private content closed.
    const open = workspace && signOut !== 'unknown'
    snapshot = Object.freeze({
      status,
      signOut,
      ended,
      ...(userId ? { userId } : {}),
      ...(open ? { workspace: Object.freeze(workspace) } : {}),
    })
    listeners.forEach((listener) => listener())
  }

  const busy = () => signingIn || signingOut
  const hint = () => channel && channel.postMessage({ type: HINT })

  function cancelPoll() {
    if (pollTimer !== null) timers.clear(pollTimer)
    pollTimer = null
  }

  // The next poll is counted from the end of the last chain.
  function schedulePoll() {
    cancelPoll()
    if (watchers > 0) pollTimer = timers.set(() => check(), POLL_MS)
  }

  // After a sign-out attempt: what does the current session say about it?
  function settleSignOut(answer, workspace) {
    const confirmed = intent.result === 'revoked'

    if (answer.kind === 'signed-out') {
      intent = null
      binding = null
      publish('signed-out', { ended: confirmed ? 'signed-out' : 'signed-out-browser' })
    } else if (answer.kind === 'signed-in' && answer.binding === intent.binding) {
      // A 204 or a 412 followed by the same session contradicts itself: stays unknown.
      const conflicting = confirmed || intent.result === 'mismatch'
      publish('signed-in', { userId: answer.userId, signOut: conflicting ? 'unknown' : 'retry-required', workspace })
    } else if (answer.kind === 'signed-in') {
      intent = null
      binding = answer.binding
      superseded = true
      publish('signed-in', { userId: answer.userId, signOut: 'superseded', workspace })
    } else {
      publish('unavailable', { signOut: 'unknown' })
    }
  }

  function apply(answer, workspace) {
    if (intent) {
      settleSignOut(answer, workspace)
    } else if (answer.kind === 'signed-in') {
      const keep = superseded && answer.binding === binding
      superseded = keep
      binding = answer.binding
      publish('signed-in', { userId: answer.userId, signOut: keep ? 'superseded' : null, workspace })
    } else if (answer.kind === 'signed-out') {
      // Only a current 401 of the session read ends up here.
      const ended = binding ? 'session-ended' : snapshot.ended
      binding = null
      publish('signed-out', { ended })
    } else {
      publish('unavailable', { ended: snapshot.ended })
    }
  }

  // What is on the screen may be refused by now, or belong to another sign-in.
  const clearShown = () => publish('checking', { signOut: snapshot.signOut, ended: snapshot.ended })

  // session -> context -> session. Returns { session, workspace }, or null when
  // a hard event made the chain obsolete.
  async function resolve(stale) {
    // Answers that disagree are all thrown away, and one fresh chain starts.
    for (let attempt = 0; attempt < 2; attempt += 1) {
      const first = await api.readSession()
      if (stale()) return null
      if (first.kind !== 'signed-in') return { session: first }

      const context = await api.readContext()
      if (stale()) return null
      if (context.kind === 'unavailable') return { session: first, workspace: { state: 'unavailable' } }

      // A 401 of the context read proves nothing by itself: the session read decides.
      const last = await api.readSession()
      if (stale()) return null
      if (last.kind !== 'signed-in') return { session: last }
      if (context.kind === 'unauthenticated') {
        // The session still stands, so one fresh chain reads the context again.
        clearShown()
        if (attempt === 0) continue
        return { session: last, workspace: { state: 'unavailable' } }
      }

      if (first.binding === context.binding && context.binding === last.binding && first.userId === last.userId) {
        return { session: last, workspace: context.workspace }
      }

      clearShown()
    }

    return { session: { kind: 'unavailable' } }
  }

  // One chain, with one deadline. An answer after the deadline has no effect.
  async function timed(seen) {
    let over = false
    let timer
    const deadline = new Promise((done) => {
      timer = deadlines.set(() => {
        over = true
        done({ session: { kind: 'unavailable' } })
      }, CHAIN_MS)
    })

    try {
      return await Promise.race([resolve(() => over || seen !== generation || busy()), deadline])
    } finally {
      deadlines.clear(timer)
    }
  }

  // An ordinary reason to check (poll, focus, button) joins a running chain.
  function check() {
    if (busy() || isHidden()) return chain || Promise.resolve()
    if (chain) return chain

    cancelPoll()
    chain = (async () => {
      try {
        let seen
        do {
          seen = generation
          const result = await timed(seen)
          if (result && seen === generation && !busy()) apply(result.session, result.workspace)
        } while (seen !== generation && !busy() && !isHidden())
      } finally {
        chain = null
        schedulePoll()
      }
    })()

    return chain
  }

  // Hide what is shown now, without asking anything yet.
  function conceal() {
    if (busy()) return
    generation += 1
    cancelPoll()
    publish('checking', { signOut: snapshot.signOut, ended: snapshot.ended })
  }

  // A hard event: hide first, then read again.
  function invalidate() {
    conceal()
    return check()
  }

  if (channel) {
    channel.onmessage = (event) => {
      if (event && event.data && event.data.type === HINT && watchers > 0) invalidate()
    }
  }

  const isNewSession = (before, after) =>
    after.kind === 'signed-in' &&
    (before.kind === 'signed-out' || (before.kind === 'signed-in' && before.binding !== after.binding))

  async function signIn({ email, password }) {
    if (!locks) return { kind: 'unsupported' }
    if (busy()) return { kind: 'busy' }

    signingIn = true
    generation += 1
    cancelPoll()

    try {
      return await locks.request(LOCK_NAME, async () => {
        intent = null
        unconfirmed = null
        superseded = false
        binding = null
        publish('checking')

        const before = await api.readSession()
        const csrf = await api.readCsrf()

        if (csrf.kind !== 'ok') {
          apply(before)
          return { kind: 'unavailable' }
        }

        const result = await api.login(csrf.token, { email, password })

        if (result.kind !== 'accepted' && result.kind !== 'unknown') {
          apply(before)
          return result
        }

        // Signed in only when a session read confirms it.
        const after = await api.readSession()
        apply(after)

        if (after.kind === 'signed-in' && (result.kind === 'accepted' || isNewSession(before, after))) {
          return { kind: 'signed-in' }
        }
        if (result.kind === 'accepted' && after.kind === 'signed-out') return { kind: 'not-signed-in' }

        unconfirmed = { before, accepted: result.kind === 'accepted' }
        return { kind: 'unconfirmed' }
      })
    } finally {
      signingIn = false
      hint()
      schedulePoll()
    }
  }

  // "Check again" after an unconfirmed sign-in. It reads only; nothing is resent.
  async function confirmSignIn() {
    if (!unconfirmed || busy()) return { kind: 'unconfirmed' }

    const seen = generation
    const after = await api.readSession()
    if (seen !== generation || busy()) return { kind: 'unconfirmed' }

    const { before, accepted } = unconfirmed
    apply(after)

    if (after.kind === 'signed-in' && (accepted || isNewSession(before, after))) {
      unconfirmed = null
      return { kind: 'signed-in' }
    }
    if (after.kind === 'signed-out') {
      unconfirmed = null
      return { kind: 'not-signed-in' }
    }
    return { kind: 'unconfirmed' }
  }

  async function signOut() {
    if (!locks) return { kind: 'unsupported' }
    if (busy() || snapshot.status !== 'signed-in' || !binding) return { kind: 'ignored' }

    // Captured before waiting for the lock, and never replaced by a newer one.
    const intended = binding

    signingOut = true
    generation += 1
    intent = null
    cancelPoll()
    publish('signing-out')
    hint()

    try {
      await locks.request(LOCK_NAME, async () => {
        const before = await api.readSession()

        if (before.kind !== 'signed-in' || before.binding !== intended) {
          intent = { binding: intended, result: 'not-sent' }
          settleSignOut(before)
          return
        }

        const csrf = await api.readCsrf()
        const result = csrf.kind === 'ok' ? (await api.logout(csrf.token, intended)).kind : 'not-sent'

        intent = { binding: intended, result }
        settleSignOut(await api.readSession())
      })
    } finally {
      signingOut = false
      hint()
      schedulePoll()
    }

    // Still signed in (failed or superseded): one fresh chain decides what shows.
    if (snapshot.status === 'signed-in' && snapshot.signOut !== 'unknown') await check()

    return { kind: 'done' }
  }

  return {
    getSnapshot: () => snapshot,
    subscribe(listener) {
      listeners.add(listener)
      return () => listeners.delete(listener)
    },
    // Polls while something private-facing is on the screen.
    watch() {
      watchers += 1
      return () => {
        watchers -= 1
        if (watchers === 0) cancelPoll()
      }
    },
    check,
    conceal,
    invalidate,
    signIn,
    confirmSignIn,
    signOut,
  }
}
