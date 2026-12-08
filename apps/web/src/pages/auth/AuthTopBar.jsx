import { useEffect, useRef, useState } from 'react'


import ThemeToggle from '../../components/theme/ThemeToggle.jsx'

import { AUTH_LANGS, AUTH_TEXT } from './authI18n.js'
import { ArrowRightIcon, ChevronDownIcon, GlobeIcon } from './AuthIcons.jsx'
import { AuthLink, useAuth } from './authContext.jsx'

export function LanguageMenu() {
  const { lang, setLang, t } = useAuth()
  const [open, setOpen] = useState(false)
  const rootRef = useRef(null)

  useEffect(() => {
    if (!open) return undefined

    const onPointer = (event) => {
      if (rootRef.current && !rootRef.current.contains(event.target)) {
        setOpen(false)
      }
    }
    const onKey = (event) => {
      if (event.key === 'Escape') setOpen(false)
    }

    document.addEventListener('mousedown', onPointer)
    document.addEventListener('keydown', onKey)

    return () => {
      document.removeEventListener('mousedown', onPointer)
      document.removeEventListener('keydown', onKey)
    }
  }, [open])

  return (
    <div className="au-lang" ref={rootRef}>
      <button
        type="button"
        className="au-lang__button"
        aria-haspopup="listbox"
        aria-expanded={open}
        aria-label={t.chooseLanguage}
        onClick={() => setOpen((value) => !value)}
      >
        <GlobeIcon className="au-lang__globe" />
        <span>{t.langName}</span>
        <ChevronDownIcon className={`au-lang__chevron${open ? ' au-is-open' : ''}`} />
      </button>

      {open && (
        <ul className="au-lang__menu" role="listbox" aria-label={t.chooseLanguage}>
          {AUTH_LANGS.map((key) => (
            <li key={key}>
              <button
                type="button"
                role="option"
                aria-selected={key === lang}
                onClick={() => {
                  setLang(key)
                  setOpen(false)
                }}
              >
                {AUTH_TEXT[key].langName}
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

// Top row of the right side. The links on it depend on the page:
//   Sign In   -> New to Globiq?  [Create an account]
//   Sign Up   -> Already have an account?  Sign In
//   Forgot    -> Back to Sign In
//   Reset     -> Back to Sign In  [Create an account]
export default function AuthTopBar({ variant }) {
  const { t } = useAuth()

  return (
    <header className="au-topbar">
      <div className="au-topbar__left">
        <div className="au-theme"><ThemeToggle /></div>
        <LanguageMenu />
      </div>

      <span className="au-topbar__divider" aria-hidden="true" />

      {variant === 'signin' && (
        <>
          <span className="au-topbar__text">{t.newTo}</span>
          <AuthLink to="/sign-up" className="au-topbar__button">
            {t.createAccount}
            <ArrowRightIcon className="au-arrow" />
          </AuthLink>
        </>
      )}

      {variant === 'signup' && (
        <>
          <span className="au-topbar__text">{t.alreadyHave}</span>
          <AuthLink to="/sign-in" className="au-topbar__link">
            {t.signInLink}
            <ArrowRightIcon className="au-arrow" />
          </AuthLink>
        </>
      )}

      {variant === 'forgot' && (
        <AuthLink to="/sign-in" className="au-topbar__text au-topbar__text--link">
          {t.backToSignIn}
        </AuthLink>
      )}

      {variant === 'reset' && (
        <>
          <AuthLink to="/sign-in" className="au-topbar__text au-topbar__text--link">
            {t.backToSignIn}
          </AuthLink>
          <AuthLink to="/sign-up" className="au-topbar__button">
            {t.createAccount}
            <ArrowRightIcon className="au-arrow" />
          </AuthLink>
        </>
      )}
    </header>
  )
}
