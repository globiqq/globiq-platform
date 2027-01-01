import { Link } from 'react-router-dom'

import { LogoMark } from '../components/brand/LogoMark.jsx'
import ThemeToggle from '../components/theme/ThemeToggle.jsx'
import { LanguageMenu } from '../pages/auth/AuthTopBar.jsx'

import './WorkspaceShell.css'

// ------------------------------------------------------------
// The confirmed workspace entry (AC-EP05-073-01, 02 and 07).
//
// It shows only what the context read returned: the organization, the
// operational role and the Admin Grant. No name of a person (no contract
// returns one), no counter, no widget and no dashboard page.
// ------------------------------------------------------------

export default function WorkspaceShell({ workspace, alert, signOutLabel, onSignOut, atOverview, text, lang }) {
  const t = text.gate.shell
  const { organization, role, adminGrant } = workspace

  // Three cases, kept apart: a grant is never shown as an operational role.
  const summary = role ? t.member : adminGrant ? t.adminOnly : t.restricted

  return (
    <div className="auth wsh" dir={text.dir} lang={lang}>
      <header className="wsh__bar">
        <LogoMark size={52} />
        <div className="wsh__tools">
          <div className="au-theme"><ThemeToggle /></div>
          <LanguageMenu />
          <button type="button" className="wsh__signout" onClick={onSignOut}>{signOutLabel}</button>
        </div>
      </header>

      <main className="wsh__main">
        {alert && <p className="wsh__alert" role="alert">{alert}</p>}

        <section className={`wsh__access${role || adminGrant ? '' : ' wsh__access--restricted'}`} aria-label={t.label}>
          <h1>{t.welcome}</h1>
          <p className="wsh__organization"><bdi>{organization}</bdi></p>
          <p className="wsh__summary">{summary}</p>

          <dl className="wsh__ledger">
            <div>
              <dt>{t.role}</dt>
              <dd>{role ? t.roles[role] : t.noRole}</dd>
            </div>
            <div>
              <dt>{t.grant}</dt>
              <dd>{adminGrant ? t.granted : t.notGranted}</dd>
            </div>
          </dl>
        </section>

        <section className="wsh__sections">
          <h2>{t.sectionsTitle}</h2>
          {atOverview ? (
            <p>{t.sectionsText}</p>
          ) : (
            <p>
              {t.sectionClosed} <Link to="/dashboard">{t.overview}</Link>
            </p>
          )}
        </section>
      </main>
    </div>
  )
}
