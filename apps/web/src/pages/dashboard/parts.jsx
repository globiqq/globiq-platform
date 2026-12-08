import StyledSelect from '../../components/common/StyledSelect.jsx'
import { Link } from 'react-router-dom'

import Icon from '../../components/common/Icon.jsx'
import Picture from '../../components/common/Picture.jsx'

// ------------------------------------------------------------
// Pieces used by every dashboard page.
// ------------------------------------------------------------

// Title + subtitle on the left, the port picture on the right
//   titleC: optional third part, back in the normal colour ("Find the right | trade partners | faster")
//   compact: a shorter header (the search pages)
export function PageHead({ icon, titleA, titleB, titleC, text, extra, compact = false }) {
  return (
    <section className={`db-head${compact ? ' db-head--compact' : ''}`}>
      <div className="db-head__text">
        <h2 className="db-head__title">
          {icon && <Icon name={icon} size={40} strokeWidth={1.7} className="db-head__icon" />}
          <span>
            {titleA} <em>{titleB}</em>
            {titleC ? ` ${titleC}` : ''}
          </span>
          {extra}
        </h2>
        <p className="db-head__sub">{text}</p>
        <span className="db-head__bar" aria-hidden="true" />
      </div>

      <div className="db-head__art" aria-hidden="true">
        <Picture src="/img/hero-explore.webp" alt="" sizes="(max-width: 1100px) 100vw, 760px" priority className="db-head__img" />
      </div>
    </section>
  )
}

// One number card: icon circle, label, value, trend chip
export function StatCard({ stat, delay = 0 }) {
  const trendTone = stat.chip ? stat.chip : stat.alert ? 'maroon' : stat.down ? 'gold' : stat.up ? 'green' : 'maroon'
  const trendIcon = stat.alert ? null : stat.up && !stat.down ? 'trendUp' : 'trendDown'

  return (
    <article className="db-card db-stat" style={{ '--d': `${delay}s` }}>
      <span className={`db-stat__icon db-tone--${stat.tone}`}>
        <Icon name={stat.icon} size={34} strokeWidth={1.5} />
      </span>

      <div className="db-stat__body">
        <span className="db-stat__label">{stat.label}</span>
        <span className="db-stat__row">
          <strong className="db-stat__value">{stat.value}</strong>
          {stat.trend && (
            <span className={`db-chip db-chip--${trendTone}`}>
              {stat.plain ? null : stat.alert ? <span className="db-chip__tri">▲</span> : <Icon name={trendIcon} size={14} strokeWidth={2.2} />}
              {stat.trend}
            </span>
          )}
        </span>
      </div>
    </article>
  )
}

export function StatRow({ stats }) {
  return (
    <div className={`db-stats${stats.length === 5 ? " db-stats--five" : ""}`}>
      {stats.map((stat, index) => (
        <StatCard key={stat.label} stat={stat} delay={0.05 + index * 0.06} />
      ))}
    </div>
  )
}

// White rounded panel with a serif title, an icon and an optional link / select on the right
export function Panel({ icon, title, link, action, className = '', delay = 0, children }) {
  return (
    <section className={`db-card db-panel ${className}`} style={{ '--d': `${delay}s` }}>
      <header className="db-panel__head">
        <h3 className="db-panel__title">
          {icon && <Icon name={icon} size={26} strokeWidth={1.8} />}
          {title}
        </h3>
        {link && (
          <Link to={link.to} className="db-panel__link">
            {link.label} <Icon name="arrowRight" size={16} />
          </Link>
        )}
        {action}
      </header>
      {children}
    </section>
  )
}

// Small rounded drop-down (This Month / Last 7 Days ...)
export function MiniSelect({ value, options, onChange, label }) {
  return (
    <label className="db-mini-select">
      <span className="sr-only">{label}</span>
      <StyledSelect value={value} onChange={(event) => onChange(event.target.value)}>
        {options.map((option) => (
          <option key={option}>{option}</option>
        ))}
      </StyledSelect>
      <Icon name="chevronDown" size={14} />
    </label>
  )
}

export function Avatar({ initials }) {
  return <span className="db-avatar">{initials}</span>
}

// status text -> colour
export function statusTone(status) {
  if (/issue|reject|error|mismatch|non-compliant/i.test(status)) return 'maroon'
  if (/analyzing/i.test(status)) return 'violet'
  if (/^processing$|in processing/i.test(status)) return 'blue'
  if (/needs|pending|due tomorrow|warning|revision/i.test(status)) return 'gold'
  if (/awaiting/i.test(status)) return 'violet'
  if (/progress/i.test(status)) return 'blue'
  if (/not started/i.test(status)) return 'grey'
  if (/due today|non/i.test(status)) return 'maroon'
  return 'green'
}

export function Status({ children }) {
  return <span className={`db-status db-status--${statusTone(children)}`}>{children}</span>
}

// Activity line with the coloured dot on the left
export function ActivityIcon({ kind, icon }) {
  return (
    <span className={`db-act-icon db-act-icon--${kind}`}>
      <Icon name={icon} size={20} strokeWidth={1.8} />
    </span>
  )
}
