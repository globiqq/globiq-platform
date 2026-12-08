import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { Outlet, useLocation, useNavigate } from 'react-router-dom'

import { isAuthPath } from '../../config/auth.js'

import { AUTH_TEXT } from './authI18n.js'
import AuthBrand from './AuthBrand.jsx'
import { AuthContext } from './authContext.jsx'
import AuthTopBar from './AuthTopBar.jsx'
import TradeMap from './TradeMap.jsx'
import { playPlaneTransition, warmUpPlaneTransition } from './planeTransition.js'

import './auth.css'
import './forms.css'
import './night-reference.css'

// ------------------------------------------------------------
// The split auth screen (Sign In / Sign Up / Forgot / Reset).
//
// This layout stays mounted while the visitor moves between the four
// pages, so the plane animation can fly over the screen, swap the page
// underneath and then uncover it.
//
//   (useAuth and <AuthLink> live in authContext.jsx)
// ------------------------------------------------------------

const VARIANTS = {
  '/sign-in': 'signin',
  '/sign-up': 'signup',
  '/forgot-password': 'forgot',
  '/reset-password': 'reset',
}

const PAGE_TITLES = {
  signin: 'Sign In',
  signup: 'Create Account',
  forgot: 'Reset Password',
  reset: 'Set New Password',
}

const LANG_KEY = 'globiq-auth-lang'

function readSavedLanguage() {
  try {
    const saved = window.localStorage.getItem(LANG_KEY)
    return AUTH_TEXT[saved] ? saved : 'en'
  } catch (error) {
    return 'en'
  }
}

function prefersReducedMotion() {
  return window.matchMedia('(prefers-reduced-motion: reduce)').matches
}

export default function AuthLayout() {
  const { pathname } = useLocation()
  const navigate = useNavigate()

  const variant = VARIANTS[pathname] || 'signin'
  const [lang, setLangState] = useState(readSavedLanguage)
  const t = AUTH_TEXT[lang]

  const [flying, setFlying] = useState(false)
  const canvasRef = useRef(null)
  const planeRef = useRef(null)
  const pendingRef = useRef(null)
  const busyRef = useRef(false)

  const setLang = useCallback((next) => {
    if (!AUTH_TEXT[next]) return
    setLangState(next)

    try {
      window.localStorage.setItem(LANG_KEY, next)
    } catch (error) {
      // The choice just will not be remembered.
    }
  }, [])

  // The rest of the site is left-to-right; only this screen follows the language.
  const originalRef = useRef(null)

  useEffect(() => {
    const root = document.documentElement

    if (!originalRef.current) {
      originalRef.current = { lang: root.getAttribute('lang'), dir: root.getAttribute('dir') }
    }

    root.setAttribute('lang', lang)
    root.setAttribute('dir', t.dir)
  }, [lang, t.dir])

  useEffect(
    () => () => {
      const root = document.documentElement
      const original = originalRef.current

      if (original && original.lang) root.setAttribute('lang', original.lang)
      else root.setAttribute('lang', 'en')

      if (original && original.dir) root.setAttribute('dir', original.dir)
      else root.removeAttribute('dir')
    },
    [],
  )

  useEffect(() => {
    const previous = document.title
    document.title = `${PAGE_TITLES[variant]} | Globiq`
    return () => {
      document.title = previous
    }
  }, [variant])

  // Get the animation ready while the visitor reads the page.
  useEffect(() => {
    const ready = () => warmUpPlaneTransition()

    if ('requestIdleCallback' in window) {
      const id = window.requestIdleCallback(ready, { timeout: 1500 })
      return () => window.cancelIdleCallback(id)
    }

    const id = window.setTimeout(ready, 400)
    return () => window.clearTimeout(id)
  }, [])

  // ---------- Page change with the plane ----------

  const go = useCallback(
    (to, options) => {
      if (busyRef.current) return

      const target = typeof to === 'string' ? to.split(/[?#]/)[0] : to.pathname

      if (target === pathname) return

      // Leaving the auth screen: the normal page loader takes over.
      if (!isAuthPath(target) || prefersReducedMotion()) {
        navigate(to, options)
        return
      }

      busyRef.current = true
      pendingRef.current = { to, options }
      setFlying(true)
    },
    [navigate, pathname],
  )

  useEffect(() => {
    if (!flying) return undefined

    return playPlaneTransition(canvasRef.current, {
      planeEl: planeRef.current,
      rtl: t.dir === 'rtl',
      onCover: () => {
        const pending = pendingRef.current
        pendingRef.current = null

        if (pending) {
          navigate(pending.to, pending.options)
        }
      },
      onDone: () => {
        busyRef.current = false
        setFlying(false)
      },
    })
    // The animation must not restart when the language or path changes mid-flight.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [flying])

  const value = useMemo(
    () => ({ t, lang, setLang, go, variant, flying }),
    [t, lang, setLang, go, variant, flying],
  )

  return (
    <AuthContext.Provider value={value}>
      <div className={`auth auth--${variant}`} dir={t.dir} lang={lang}>
        {/* World map and trade routes fill the whole window, behind the card */}
        <TradeMap paused={flying} />

        {/* One single block: picture on one half, form on the other */}
        <div className="au-shell">
          <AuthBrand variant={variant} t={t} />

          <section className="auth__panel">
            <AuthTopBar variant={variant} />

            <main className="auth__main" key={pathname}>
              <Outlet />
            </main>
          </section>
        </div>

        {/* Plane animation layer: smoke on a canvas, plane on top as a picture */}
        <div className={`auth__fx${flying ? ' au-is-on' : ''}`} aria-hidden="true">
          <canvas ref={canvasRef} className="auth__fx-canvas" />
          <img
            ref={planeRef}
            className="auth__fx-plane"
            src="/auth/plane.webp"
            alt=""
            draggable="false"
          />
        </div>
      </div>
    </AuthContext.Provider>
  )
}
