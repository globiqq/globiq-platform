import { useCallback, useEffect, useMemo } from 'react'
import { Link, Outlet, useLocation, useNavigate } from 'react-router-dom'


import ThemeToggle from '../../../components/theme/ThemeToggle.jsx'

import { CheckIcon, UserIcon } from '../AuthIcons.jsx'
import { LanguageMenu } from '../AuthTopBar.jsx'
import { AuthContext } from '../authContext.jsx'
import { useAuthLanguage } from '../useAuthLanguage.js'

import { ONB_TEXT } from './onboardText.js'

import '../auth.css'
import './onboarding.css'
import '../forms.css'
import '../night-reference.css'

// ------------------------------------------------------------
// Frame of the pages after sign up:
//   header (logo, language, sign in)  ->  card with the 4-step progress
//   bar and the current page  ->  faint map and port in the background.
//
// The card and the progress bar stay while the page inside changes,
// so the progress fills and the page content slides in.
// ------------------------------------------------------------

// Which of the four steps each page belongs to
const STEP_OF = {
  '/verify-email': 2,
  '/company-setup': 3,
  '/company/create': 3,
  '/company/join': 3,
  '/complete-profile': 4,
  '/all-set': 4,
}

// Pages with many fields get a wider card, so the fields can be bigger
const WIDE = ['/company/create', '/company/join', '/complete-profile']

const TITLES = {
  '/verify-email': 'Verify Email',
  '/company-setup': 'Company Setup',
  '/company/create': 'Create Company',
  '/company/join': 'Join Company',
  '/complete-profile': 'Complete Profile',
  '/all-set': 'All Set',
}

function Stepper({ current, labels, title }) {
  return (
    <ol className="onb-steps" aria-label={title}>
      {labels.map((label, index) => {
        const number = index + 1
        const done = number < current
        const active = number === current
        const state = done ? 'is-done' : active ? 'is-active' : ''

        return (
          <li
            key={label}
            className={`onb-step ${state}`}
            aria-current={active ? 'step' : undefined}
          >
            {index < labels.length - 1 && (
              <span className={`onb-step__line${done ? ' is-filled' : ''}`} aria-hidden="true" />
            )}

            <span className="onb-step__dot">
              {done ? <CheckIcon className="onb-step__check" /> : number}
            </span>

            <span className="onb-step__label">{label}</span>
          </li>
        )
      })}
    </ol>
  )
}

export default function OnboardLayout() {
  const { pathname } = useLocation()
  const navigate = useNavigate()
  const { lang, setLang, text } = useAuthLanguage()

  const onb = ONB_TEXT[lang]
  const t = useMemo(() => ({ ...text, onb }), [text, onb])

  // Moving between these pages is a simple slide / fade of the card content.
  const go = useCallback((to, options) => navigate(to, options), [navigate])

  const value = useMemo(
    () => ({ t, lang, setLang, go, variant: 'onboarding', flying: false }),
    [t, lang, setLang, go],
  )

  const step = STEP_OF[pathname] || 3

  useEffect(() => {
    const previous = document.title
    document.title = `${TITLES[pathname] || 'Welcome'} | Globiq`
    return () => {
      document.title = previous
    }
  }, [pathname])

  return (
    <AuthContext.Provider value={value}>
      <div className="onb" dir={text.dir} lang={lang}>
        {/* Faint map and port picture: decoration only */}
        <div className="onb-bg" aria-hidden="true">
          <img className="onb-bg__map" src="/onboard/map.webp" alt="" draggable="false" />
          <img className="onb-bg__port" src="/onboard/port.webp" alt="" draggable="false" />
        </div>

        <header className="onb-header">
          <Link to="/" className="onb-brand" aria-label={text.homeLabel}>
            <img src="/onboard/logo.png" alt="Globiq" draggable="false" />
            <span className="onb-brand__line" aria-hidden="true" />
            <span className="onb-brand__tagline">{onb.tagline}</span>
          </Link>

          <div className="onb-header__tools">
            <div className="au-theme"><ThemeToggle /></div>
            <LanguageMenu />

            <Link to="/sign-in" className="onb-signin">
              <UserIcon />
              <span>{onb.signIn}</span>
            </Link>
          </div>
        </header>

        <main className="onb-main">
          <section className={`onb-card${WIDE.includes(pathname) ? ' onb-card--wide' : ''}`}>
            <Stepper current={step} labels={onb.steps} title={onb.stepsLabel} />

            <div className="onb-page" key={pathname}>
              <Outlet />
            </div>
          </section>
        </main>
      </div>
    </AuthContext.Provider>
  )
}
