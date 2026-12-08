import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { Fragment, useState } from 'react'
import { Link, NavLink } from 'react-router-dom'

import Flag from '../../../components/common/Flag.jsx'
import Icon from '../../../components/common/Icon.jsx'
import Picture from '../../../components/common/Picture.jsx'

// ------------------------------------------------------------
// Pieces shared by the Company Workspace pages.
// ------------------------------------------------------------

// status / tag text -> colour
export function wsTone(text) {
  if (/needs attention|not submitted|requires/i.test(text)) return 'rose'
  if (/^import$|in review|pending|needs review|under review/i.test(text)) return 'gold'
  if (/^processing$/i.test(text)) return 'blue'
  if (/closed|not available|not processed|member/i.test(text)) return 'grey'
  return 'green'
}

export function Pill({ children, tone, icon, className = '' }) {
  return (
    <span className={`ws-pill ws-pill--${tone || wsTone(children)} ${className}`}>
      {icon && <Icon name={icon} size={16} strokeWidth={2} />}
      {children}
    </span>
  )
}

// Header: optional breadcrumb / back link / kicker, the title and the port picture
//   crumbs: [[label, to], ...] (last one is the current page)
//   badge: 'pen' (green square) | 'file' (maroon square)
export function WsHead({ crumbs, back, kicker, badge, titleA, titleB, text, line = false, icon, headset = false, className = '', headHeight, iconLeft, noHome = false, overlay, titleSize, subSize, subWidth }) {
  return (
    <section className={`db-head ws-head${crumbs || back ? ' ws-head--crumbs' : ''} ${className}`} style={headHeight ? { '--ws-head-h': `${headHeight}px` } : undefined}>
      <div className="db-head__text ws-head__text">
        {crumbs && (
          <nav className="ws-crumbs" aria-label="Breadcrumb">
            {!noHome && (
              <Link to="/dashboard" aria-label="Dashboard home">
                <Icon name="home" size={20} strokeWidth={1.8} />
              </Link>
            )}
            {crumbs.map(([label, to], index) => (
              <Fragment key={label}>
                {(index > 0 || !noHome) && (
                  <span className="ws-crumbs__sep" aria-hidden="true">
                    ›
                  </span>
                )}
                {index === crumbs.length - 1 ? (
                  <span aria-current="page" className="ws-crumbs__here">
                    {label}
                  </span>
                ) : (
                  <Link to={to}>{label}</Link>
                )}
              </Fragment>
            ))}
          </nav>
        )}

        {back && (
          <Link to={back[1]} className="ws-back">
            <Icon name="arrowLeft" size={18} strokeWidth={2} /> {back[0]}
          </Link>
        )}

        {kicker && <p className="ws-kicker">{kicker}</p>}

        <h2 className={`db-head__title ws-head__title${line ? ' ws-head__title--line' : ''}`} style={titleSize ? { fontSize: `calc(${titleSize}px * var(--gq-font-scale, 1))` } : undefined}>
          {iconLeft && <Icon name={iconLeft} size={48} strokeWidth={1.4} className="ws-title-icon ws-title-icon--left" />}
          {badge && (
            <span className={`ws-badge ws-badge--${badge}`}>
              <Icon name={badge === 'pen' ? 'pen' : 'fileText'} size={30} strokeWidth={1.9} />
            </span>
          )}
          <span>
            {titleA} {titleB && <em>{titleB}</em>}
          </span>
          {icon && <Icon name={icon} size={44} strokeWidth={1.5} className="ws-title-icon" />}
        </h2>
        <p className="db-head__sub" style={subSize ? { fontSize: `calc(${subSize}px * var(--gq-font-scale, 1))`, maxWidth: subWidth ? `${subWidth}px` : undefined } : undefined}>
          {text}
        </p>
        <span className="db-head__bar" aria-hidden="true" />
      </div>

      <div className="db-head__art" aria-hidden="true">
        <Picture src="/img/hero-explore.webp" alt="" sizes="(max-width: 1100px) 100vw, 760px" priority className="db-head__img" />
        {overlay === 'shield' && (
          <svg className="ws-headset ws-overlay ws-overlay--shield" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="1.1" strokeLinecap="round" strokeLinejoin="round">
            <path d="M12 2.5l8 3v6c0 5-3.4 8.6-8 10-4.6-1.4-8-5-8-10v-6z" />
            <rect x="8.5" y="10.5" width="7" height="5.5" rx="1" fill="rgba(255,255,255,0.7)" />
            <path d="M10 10.5V9a2 2 0 0 1 4 0v1.5" />
          </svg>
        )}
        {(overlay === 'bellshield' || overlay === 'chatshield') && (
          <svg className="ws-headset ws-overlay ws-overlay--shield" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="1.1" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
            <path d="M12 2.5l8 3v6c0 5-3.4 8.6-8 10-4.6-1.4-8-5-8-10v-6z" />
            {overlay === 'bellshield' ? (
              <>
                <path d="M8.8 15.2h6.4l-1-1.4v-2.4a2.2 2.2 0 0 0-4.4 0v2.4z" fill="rgba(255,255,255,0.65)" />
                <path d="M11 16.4a1 1 0 0 0 2 0" />
              </>
            ) : (
              <>
                <path d="M8 9h8v5H11l-3 2.4z" fill="rgba(255,255,255,0.65)" />
              </>
            )}
          </svg>
        )}
        {overlay === 'globe' && (
          <svg className="ws-headset ws-overlay ws-overlay--globe" viewBox="0 0 120 120" fill="none" stroke="#fff" strokeWidth="0.8" aria-hidden="true">
            <circle cx="60" cy="60" r="56" />
            <ellipse cx="60" cy="60" rx="24" ry="56" />
            <ellipse cx="60" cy="60" rx="46" ry="56" />
            <path d="M6 44h108M4 60h112M6 76h108" />
            <circle cx="38" cy="34" r="2.2" fill="#fff" />
            <circle cx="82" cy="48" r="2.2" fill="#fff" />
            <circle cx="64" cy="82" r="2.2" fill="#fff" />
            <path d="M38 34L82 48L64 82Z" strokeWidth="0.6" />
          </svg>
        )}
        {overlay === 'cloud' && (
          <svg className="ws-headset ws-overlay ws-overlay--cloud" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="1.1" strokeLinecap="round" strokeLinejoin="round">
            <path d="M7 18a4.5 4.5 0 0 1-.6-8.9A6 6 0 0 1 18 8.5 4 4 0 0 1 17.5 18z" />
            <circle cx="12" cy="13" r="2.3" />
            <path d="M12 9.8v1M12 15.2v1M8.8 13h1M14.2 13h1" />
          </svg>
        )}
        {headset && (
          <svg className="ws-headset" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round">
            <path d="M4 14v-2a8 8 0 0 1 16 0v2" />
            <rect x="3" y="13" width="4" height="6" rx="1.6" />
            <rect x="17" y="13" width="4" height="6" rx="1.6" />
            <path d="M19 19c0 1.6-1.6 2.6-4 2.6h-1.5" />
          </svg>
        )}
      </div>
    </section>
  )
}

// White bar under the header: TC-024 | title | route | status | last updated | buttons
export function CaseBar({ item, flowPill = false, pin = false, updated, children, delay = 0.08 }) {
  return (
    <div className="db-card ws-casebar" style={{ '--d': `${delay}s` }}>
      <span className="ws-casebar__id">
        <Icon name="fileText" size={26} strokeWidth={1.6} />
        {item.id}
      </span>
      {flowPill ? (
        <>
          <Pill tone="green" icon="download">
            {item.flow}
          </Pill>
          <span className="ws-casebar__item">
            {item.title} {item.detail}
          </span>
        </>
      ) : (
        <>
          <span className="ws-casebar__item">{item.title}</span>
          <span className="ws-casebar__item">
            {pin && <Icon name="pin" size={20} className="db-text--maroon" />}
            {item.route}
          </span>
        </>
      )}
      <span className="ws-casebar__item">
        <Pill tone="rose" icon={flowPill || pin ? 'info' : undefined}>
          {item.status}
        </Pill>
      </span>
      <span className="ws-casebar__item ws-casebar__time">Last Updated: {updated}</span>
      {children && <span className="ws-casebar__actions">{children}</span>}
    </div>
  )
}

// Round tabs inside a case: [label, to, icon]
export function CaseTabs({ tabs, end = [] }) {
  return (
    <nav className="ws-tabs" aria-label="Case sections">
      {tabs.map(([label, to, icon], index) => (
        <NavLink
          key={label}
          to={to}
          end={end.includes(index)}
          className={({ isActive }) => `ws-tabs__tab${isActive ? ' is-active' : ''}`}
          style={{ '--d': `${0.12 + index * 0.04}s` }}
        >
          <Icon name={icon} size={24} strokeWidth={1.6} />
          {label}
        </NavLink>
      ))}
    </nav>
  )
}

// White panel with the maroon serif title (same look as db-panel)
export function WsPanel({ icon, title, sub, action, className = '', delay = 0, children }) {
  return (
    <section className={`db-card ws-panel ${className}`} style={{ '--d': `${delay}s` }}>
      <header className="ws-panel__head">
        <h3 className="ws-panel__title">
          {icon && <Icon name={icon} size={28} strokeWidth={1.7} />}
          <span>
            {title}
            {sub && <small>{sub}</small>}
          </span>
        </h3>
        {action}
      </header>
      {children}
    </section>
  )
}

// ---------- form fields ----------
function Label({ label, required, optional, htmlFor }) {
  return (
    <label className="ws-label" htmlFor={htmlFor}>
      {label}
      {required && <b> *</b>}
      {optional && <small> (Optional)</small>}
    </label>
  )
}

let fieldCount = 0
function useFieldId() {
  const [id] = useState(() => `ws-f-${(fieldCount += 1)}`)
  return id
}

export function Field({ label, required, optional, icon, error, className = '', ...input }) {
  const id = useFieldId()
  return (
    <div className={`ws-field ${className}`}>
      {label && <Label label={label} required={required} optional={optional} htmlFor={id} />}
      <span className={`ws-input${error ? ' has-error' : ''}`}>
        {icon && <Icon name={icon} size={18} strokeWidth={1.7} />}
        <input id={id} {...input} />
      </span>
      {error && <span className="ws-error">{error}</span>}
    </div>
  )
}

export function SelectField({ label, required, optional, icon, flag, options, placeholder, value, onChange, error, tone, className = '' }) {
  const id = useFieldId()
  return (
    <div className={`ws-field ${className}`}>
      {label && <Label label={label} required={required} optional={optional} htmlFor={id} />}
      <span className={`ws-input ws-input--select${error ? ' has-error' : ''}${value ? '' : ' is-empty'}`}>
        {icon && <Icon name={icon} size={18} strokeWidth={1.7} />}
        {flag && <Flag code={flag} />}
        {tone ? <span className={`ws-pill ws-pill--${tone}`}>{value}</span> : <span className="ws-input__value">{value || placeholder}</span>}
        <Icon name="chevronDown" size={18} strokeWidth={2} className="ws-input__chev" />
        <StyledSelect id={id} value={value} onChange={(event) => onChange(event.target.value)}>
          {placeholder && (
            <option value="" disabled>
              {placeholder}
            </option>
          )}
          {options.map((option) => (
            <option key={option}>{option}</option>
          ))}
        </StyledSelect>
      </span>
      {error && <span className="ws-error">{error}</span>}
    </div>
  )
}

export function TextArea({ label, optional, required, max, value, onChange, placeholder, rows = 2, className = '' }) {
  const id = useFieldId()
  return (
    <div className={`ws-field ${className}`}>
      {label && <Label label={label} required={required} optional={optional} htmlFor={id} />}
      <span className="ws-input ws-input--area">
        <textarea id={id} value={value} rows={rows} maxLength={max} placeholder={placeholder} onChange={(event) => onChange(event.target.value)} />
        <small className="ws-count">
          {value.length} / {max}
        </small>
      </span>
    </div>
  )
}

// small square tick used in lists
export function Tick({ checked, onChange, label }) {
  return (
    <label className="ws-tick">
      <input type="checkbox" checked={checked} onChange={onChange} />
      <span aria-hidden="true">
        <Icon name="check" size={13} strokeWidth={3.2} />
      </span>
      {label}
    </label>
  )
}

// short message that appears at the bottom right after an action
export function Toast({ message, onDone }) {
  if (!message) return null
  return (
    <div className="ws-toast" role="status" onAnimationEnd={(event) => event.animationName === 'ws-toast-out' && onDone()}>
      <Icon name="checkCircle" size={20} strokeWidth={2} /> {message}
    </div>
  )
}

// Download a list of rows as CSV
export function downloadCsv(name, header, rows) {
  const esc = (value) => `"${String(value).replace(/"/g, '""')}"`
  const text = [header, ...rows].map((row) => row.map(esc).join(',')).join('\n')
  const url = URL.createObjectURL(new Blob([text], { type: 'text/csv' }))
  const a = document.createElement('a')
  a.href = url
  a.download = name
  a.click()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}

// demo download: a small text copy named after the document
export function downloadDemo(file) {
  const url = URL.createObjectURL(new Blob([`Globiq demo copy of ${file}\n`], { type: 'text/plain' }))
  const a = document.createElement('a')
  a.href = url
  a.download = file.replace(/\.pdf$/i, '.txt')
  a.click()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}

// the tabs inside a case (the designs show slightly different sets per page)
export function caseTabs(id, docs = 3, set = 'full') {
  const base = `/dashboard/workspace/case/${id}`
  if (set === 'short')
    return [
      ['Overview', base, 'gridView'],
      ['Documents', `${base}/documents`, 'layers'],
      ['Activity & Timeline', `${base}/activity`, 'sliders'],
      ['Tasks', '/dashboard/tasks', 'calendarCheck'],
    ]
  if (set === 'activity')
    return [
      ['Case Overview', base, 'users'],
      [`Documents (${docs})`, `${base}/documents`, 'fileText'],
      ['Tasks (4)', '/dashboard/tasks', 'checkSquare'],
      ['Activity & Timeline', `${base}/activity`, 'activity'],
    ]
  return [
    ['Overview', base, 'gridView'],
    [`Documents (${docs})`, `${base}/documents`, 'fileText'],
    ['Analysis', '/dashboard/documents/validation', 'trendUp'],
    ['Activity & Timeline', `${base}/activity`, 'clock'],
    ['Tasks', '/dashboard/tasks', 'clipboardCheck'],
  ]
}
