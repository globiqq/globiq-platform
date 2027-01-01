import { useEffect, useLayoutEffect, useMemo, useState } from 'react'
import { Navigate, useLocation } from 'react-router-dom'

import ThemeToggle from '../components/theme/ThemeToggle.jsx'
import AuthBrand from '../pages/auth/AuthBrand.jsx'
import { AuthContext } from '../pages/auth/authContext.jsx'
import { LanguageMenu } from '../pages/auth/AuthTopBar.jsx'
import TradeMap from '../pages/auth/TradeMap.jsx'
import { useAuthLanguage } from '../pages/auth/useAuthLanguage.js'
import { authSession, useAuthSession } from './authSession.js'
import WorkspaceShell from './WorkspaceShell.jsx'

import '../pages/auth/auth.css'
import '../pages/auth/forms.css'
import '../pages/auth/night-reference.css'
import './WorkspaceGate.css'

// ------------------------------------------------------------
// Everything under /dashboard sits behind this gate (IC-EP05-073).
//
// Nothing of an organization is shown until session -> context -> session agree.
// Even then only WorkspaceShell opens: the confirmed organization, role and
// Admin Grant. The dashboard pages still hold mock data, so this gate renders
// NONE of them. Do not add an <Outlet /> here until a page reads real data that
// its own API authorizes.
// ------------------------------------------------------------

const NOTICES = {
  'session-ended': 'sessionEnded',
  'signed-out': 'signedOut',
  'signed-out-browser': 'signedOutBrowser',
}

// Session checks on arrival, focus, return, another tab's hint and every 30 s.
function useSessionWatch() {
  const [entered, setEntered] = useState(false)

  useLayoutEffect(() => {
    authSession.invalidate()
    setEntered(true)
  }, [])

  useEffect(() => {
    const unwatch = authSession.watch()

    const onVisibility = () => {
      if (document.visibilityState === 'hidden') authSession.conceal()
      else authSession.check()
    }
    const onFocus = () => authSession.check()
    const onPageShow = (event) => (event.persisted ? authSession.invalidate() : authSession.check())
    // Cleared before the page can be kept for the Back button.
    const onPageHide = () => authSession.conceal()

    document.addEventListener('visibilitychange', onVisibility)
    window.addEventListener('focus', onFocus)
    window.addEventListener('pageshow', onPageShow)
    window.addEventListener('pagehide', onPageHide)
    authSession.check()

    return () => {
      unwatch()
      document.removeEventListener('visibilitychange', onVisibility)
      window.removeEventListener('focus', onFocus)
      window.removeEventListener('pageshow', onPageShow)
      window.removeEventListener('pagehide', onPageHide)
    }
  }, [])

  return entered
}

const ICONS = {
  done: <path d="m5.5 12.5 4.2 4.2 8.8-9.4" />,
  problem: <path d="M12 6.5v7M12 17.4v.1" />,
  waiting: <path d="M7 4h10M7 20h10M8.5 4c0 4.5 3.5 4.8 3.5 8s-3.5 3.500-3.5 8M15.500 4c0 4.500-3.500 4.800-3.500 8s3.500 3.500 3.500 8" />,
  locked: <path d="M7.5 11V8.5a4.5 4.5 0 0 1 9 0V11M6 11h12v8.5H6z" />,
}

// The three stops between signing in and the workspace.
function Route({ account, organization, t }) {
  const stops = [
    { key: 'account', state: account, title: t.accountTitle, text: t.accountText[account] },
    { key: 'organization', title: t.organizationTitle, ...organization },
    { key: 'workspace', state: 'locked', title: t.workspaceTitle, text: t.workspaceText },
  ]

  return (
    <ol className="wg__route">
      {stops.map((stop) => (
        <li key={stop.key} className={`wg__stop wg__stop--${stop.state}`}>
          <span className="wg__dot" aria-hidden="true">
            {ICONS[stop.state] && (
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
                {ICONS[stop.state]}
              </svg>
            )}
          </span>
          <div>
            <h2>
              {stop.title}
              <span className="wg__sr">: {stop.label || t.states[stop.state]}</span>
            </h2>
            <p>{stop.text}</p>
          </div>
        </li>
      ))}
    </ol>
  )
}

export default function WorkspaceGate() {
  const entered = useSessionWatch()
  const state = useAuthSession()
  const { pathname } = useLocation()
  const { lang, setLang, text } = useAuthLanguage()
  const t = text.gate
  const [rechecking, setRechecking] = useState(false)
  const [checkedAt, setCheckedAt] = useState(null)
  const shell = useMemo(() => ({ t: text, lang, setLang }), [text, lang, setLang])

  // The button answers for itself: a background check changes nothing on screen.
  const recheck = async () => {
    setRechecking(true)
    await authSession.check()
    setRechecking(false)
    setCheckedAt(new Date())
  }

  useEffect(() => {
    const previous = document.title
    document.title = `${t.pageTitle} | Globiq`
    return () => {
      document.title = previous
    }
  }, [t.pageTitle])

  if (entered && state.status === 'signed-out') {
    // After a sign-out the next person does not inherit the previous address.
    const signedOut = state.ended === 'signed-out' || state.ended === 'signed-out-browser'

    return (
      <Navigate
        to="/sign-in"
        replace
        state={{ notice: NOTICES[state.ended], from: signedOut ? undefined : pathname }}
      />
    )
  }

  const workspace = entered && state.status === 'signed-in' ? state.workspace : null
  const notice = state.signOut === 'retry-required' ? t.signOutFailed : state.signOut === 'superseded' ? t.superseded : null
  const signOutText = state.signOut === 'retry-required' ? t.signOutAgain : t.signOut

  if (workspace && workspace.state === 'ready') {
    return (
      <AuthContext.Provider value={shell}>
        <WorkspaceShell
          workspace={workspace}
          alert={notice}
          signOutLabel={signOutText}
          onSignOut={() => authSession.signOut()}
          atOverview={/^\/dashboard\/?$/.test(pathname)}
          text={text}
          lang={lang}
        />
      </AuthContext.Provider>
    )
  }

  let title = t.checking
  let account = 'busy'
  let organization = { state: 'pending', text: t.organizationPending }
  let alert = null
  let checkLabel = null
  let signOutLabel = null

  if (entered && state.status === 'signing-out') {
    title = t.signingOut
  } else if (entered && state.status === 'unavailable') {
    title = state.signOut === 'unknown' ? t.signOutUnknownTitle : t.unavailableTitle
    account = 'problem'
    checkLabel = t.checkAgain
  } else if (entered && state.status === 'signed-in' && state.signOut === 'unknown') {
    // An unknown outcome permits a new session check only.
    title = t.signOutUnknownTitle
    account = 'done'
    organization = { state: 'pending', text: t.organizationHeld }
    checkLabel = t.checkAgain
  } else if (workspace) {
    account = 'done'
    alert = notice
    signOutLabel = signOutText
    checkLabel = t.checkAgain

    if (workspace.state === 'no-workspace') {
      title = t.noWorkspaceTitle
      organization = { state: 'waiting', text: t.organizationNone }
    } else if (workspace.state === 'denied') {
      title = t.deniedTitle
      organization = { state: 'problem', label: t.deniedTitle.join(' '), text: t.organizationDenied }
    } else {
      title = t.contextUnavailableTitle
      organization = { state: 'problem', text: t.organizationFailed }
      checkLabel = t.tryAgain
    }
  }

  const busy = !entered || state.status === 'checking' || state.status === 'signing-out'

  return (
    <AuthContext.Provider value={shell}>
      <div className="auth auth--signin wg" dir={text.dir} lang={lang}>
        <TradeMap paused={false} />

        <div className="au-shell">
          <AuthBrand variant="signin" t={text} />

          <section className="auth__panel">
            <header className="au-topbar wg__topbar">
              <div className="au-topbar__left">
                <div className="au-theme"><ThemeToggle /></div>
                <LanguageMenu />
              </div>
            </header>

            <main className="auth__main" aria-busy={busy}>
              <div className="wg__body">
                <h1 role="status">
                  <span>{title[0]}</span> <span>{title[1]}</span>
                </h1>

                <Route account={account} organization={organization} t={t} />

                {alert && <p className="wg__alert" role="alert">{alert}</p>}

                {checkLabel && (
                  <button type="button" className="au-btn-main wg__primary" onClick={recheck} disabled={rechecking}>
                    {rechecking && <span className="au-btn-main__spinner" aria-hidden="true" />}
                    <span>{rechecking ? t.checkingShort : checkLabel}</span>
                  </button>
                )}
                {signOutLabel && (
                  <button type="button" className="wg__secondary" onClick={() => authSession.signOut()}>
                    {signOutLabel}
                  </button>
                )}

                <p className="wg__checked" aria-live="polite">
                  {checkLabel && checkedAt && !rechecking
                    ? t.lastChecked.replace('{time}', checkedAt.toLocaleTimeString(lang === 'ar' ? 'ar-EG' : 'en', { hour: '2-digit', minute: '2-digit' }))
                    : ''}
                </p>
              </div>
            </main>
          </section>
        </div>
      </div>
    </AuthContext.Provider>
  )
}
