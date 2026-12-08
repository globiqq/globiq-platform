import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useEffect, useMemo, useRef, useState } from 'react'
import { Link } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { WsHead } from '../workspace/wsParts.jsx'

import { ROLE_TONE, avatarTone } from './teamData.js'

// ------------------------------------------------------------
// Pieces shared by the Team Access pages.
// ------------------------------------------------------------

// header of every Team Access page
export function TeamHead({ height = 137, ...props }) {
  return <WsHead className="ws-head--team" headHeight={height} overlay="globe" {...props} />
}

export function Avatar({ name, initials, size = 40, tone }) {
  const short = initials || name.split(' ').map((w) => w[0]).slice(0, 2).join('').toUpperCase()
  return (
    <span className="tm-avatar" data-who={short} style={{ width: size, height: size, fontSize: Math.round(size * 0.36), background: tone || avatarTone(name || short) }}>
      {short}
    </span>
  )
}

export function RolePill({ role, className = '' }) {
  return <span className={`tm-pill tm-pill--${ROLE_TONE[role] || 'green'} ${className}`}>{role}</span>
}

export function StatusPill({ status }) {
  const tone = status === 'Active' || status === 'Approved' ? 'green' : status === 'Pending' || status === 'Medium' ? 'gold' : status === 'Urgent' || status === 'Declined' || status === 'High' ? 'rose' : status === 'Low' ? 'green' : 'grey'
  const dot = status === 'Active' || status === 'Inactive'
  return (
    <span className={`tm-status tm-status--${tone}`}>
      {dot && <i />}
      {status}
    </span>
  )
}

// four number cards under the header
export function StatTiles({ items, className = '', cols }) {
  return (
    <div className={`tm-stats ${className}`} style={cols ? { gridTemplateColumns: `repeat(${cols}, minmax(0, 1fr))` } : undefined}>
      {items.map(([label, value, icon, tone, trend], index) => (
        <article key={label} className="db-card tm-stat" style={{ '--d': `${0.05 + index * 0.05}s` }}>
          <span className={`tm-stat__icon tm-tone--${tone}`}>
            <Icon name={icon} size={30} strokeWidth={1.5} />
          </span>
          <span className="tm-stat__text">
            <small>{label}</small>
            <strong>{value}</strong>
          </span>
          {trend && (
            <em className={`tm-trend${trend.down ? ' is-down' : ''}`}>
              <Icon name={trend.down ? 'trendDown' : 'trendUp'} size={16} strokeWidth={2.2} /> {trend.text}
            </em>
          )}
        </article>
      ))}
    </div>
  )
}

// small rounded select with its label in front ("Role  [All Roles v]")
export function FilterSelect({ label, value, options, onChange }) {
  return (
    <label className="tm-filter">
      <span>{label}</span>
      <span className="tm-filter__box">
        {value}
        <Icon name="chevronDown" size={15} strokeWidth={2.4} />
        <StyledSelect value={value} onChange={(event) => onChange(event.target.value)} aria-label={label}>
          {options.map((option) => (
            <option key={option}>{option}</option>
          ))}
        </StyledSelect>
      </span>
    </label>
  )
}

export function SearchField({ value, onChange, placeholder }) {
  return (
    <label className="tm-search">
      <Icon name="search" size={19} strokeWidth={1.9} />
      <input value={value} onChange={(event) => onChange(event.target.value)} placeholder={placeholder} aria-label={placeholder} />
    </label>
  )
}

// row checkbox
export function Check({ checked, onChange, label }) {
  return (
    <label className="tm-check">
      <input type="checkbox" checked={checked} onChange={onChange} aria-label={label} />
      <span aria-hidden="true">
        <Icon name="check" size={12} strokeWidth={3.4} />
      </span>
    </label>
  )
}

// sortable table header
export function useSort(rows, accessors, initial) {
  const [sort, setSort] = useState(initial || null)
  const sorted = useMemo(() => {
    if (!sort) return rows
    const get = accessors[sort.key]
    const list = [...rows].sort((a, b) => String(get(a)).localeCompare(String(get(b)), undefined, { numeric: true }))
    return sort.dir === 'desc' ? list.reverse() : list
  }, [rows, sort, accessors])
  const toggle = (key) => setSort((current) => (current && current.key === key ? (current.dir === 'asc' ? { key, dir: 'desc' } : null) : { key, dir: 'asc' }))
  return { sorted, sort, toggle }
}

export function SortTh({ label, sortKey, sort, onSort, className = '' }) {
  const active = sort && sort.key === sortKey
  return (
    <th className={className} aria-sort={active ? (sort.dir === 'asc' ? 'ascending' : 'descending') : 'none'}>
      <button type="button" className={`tm-sort${active ? ' is-active' : ''}`} onClick={() => onSort(sortKey)}>
        {label}
        <Icon name="swap" size={14} strokeWidth={2} className="tm-sort__icon" />
      </button>
    </th>
  )
}

// numbered pager with arrows and "..." for long lists
export function Pager({ total, page, per, onPage, noun }) {
  const pages = Math.max(1, Math.ceil(total / per))
  const current = Math.min(page, pages)
  const from = total ? (current - 1) * per + 1 : 0
  const to = Math.min(current * per, total)
  const list = []
  for (let n = 1; n <= pages; n += 1) {
    if (n <= 5 || n === pages || Math.abs(n - current) <= 1) list.push(n)
    else if (list[list.length - 1] !== '…') list.push('…')
  }
  return (
    <footer className="tm-pager">
      <span>
        Showing {from}–{to} of {total} {noun}
      </span>
      <button type="button" className="tm-pager__arrow" aria-label="Previous page" disabled={current === 1} onClick={() => onPage(current - 1)}>
        <Icon name="chevronDown" size={18} strokeWidth={2.4} className="is-left" />
      </button>
      {list.map((n, index) =>
        n === '…' ? (
          <span key={`d${index}`} className="tm-pager__dots">
            …
          </span>
        ) : (
          <button key={n} type="button" className={`tm-pager__num${n === current ? ' is-active' : ''}`} aria-current={n === current ? 'page' : undefined} onClick={() => onPage(n)}>
            {n}
          </button>
        ),
      )}
      <button type="button" className="tm-pager__arrow" aria-label="Next page" disabled={current === pages} onClick={() => onPage(current + 1)}>
        <Icon name="chevronDown" size={18} strokeWidth={2.4} className="is-right" />
      </button>
    </footer>
  )
}

// dots + line list ("Recent Team Activity", timelines)
export function Timeline({ items, pale = false }) {
  return (
    <ol className={`tm-timeline${pale ? ' is-pale' : ''}`}>
      {items.map((item, index) => (
        <li key={`${item.title}-${index}`}>
          <i />
          <span className="tm-timeline__text">
            <strong>{item.title}</strong>
            <small>{item.text}</small>
          </span>
          <time>{item.time}</time>
        </li>
      ))}
    </ol>
  )
}

// colour dot + label + value (%) next to a donut
export function DonutLegend({ items, total }) {
  return (
    <ul className="tm-legend">
      {items.map(([label, value, color]) => (
        <li key={label}>
          <i style={{ background: color }} />
          <span>{label}</span>
          <b>{value}</b>
          <em>({((value / total) * 100).toFixed(1)}%)</em>
        </li>
      ))}
    </ul>
  )
}

export const DONUT_COLORS = ['#3d6119', '#92c15a', '#f6d15f', '#f4a3a8', '#c8b6ea', '#6f4ab8', '#c9c5c0']

// white card with a serif title (same look as WsPanel but with its own link slot)
export function Card({ icon, title, sub, link, className = '', delay = 0, children, action }) {
  return (
    <section className={`db-card tm-card ${className}`} style={{ '--d': `${delay}s` }}>
      <header className="tm-card__head">
        <h3>
          {icon && <Icon name={icon} size={26} strokeWidth={1.6} />}
          <span>
            {title}
            {sub && <small>{sub}</small>}
          </span>
        </h3>
        {link &&
          (link.to ? (
            <Link to={link.to} className="tm-link">
              {link.label} <Icon name="arrowRight" size={15} strokeWidth={2.4} />
            </Link>
          ) : (
            <button type="button" className="tm-link" onClick={link.onClick}>
              {link.label} <Icon name="arrowRight" size={15} strokeWidth={2.4} />
            </button>
          ))}
        {action}
      </header>
      {children}
    </section>
  )
}

// modal window (Escape and the dark backdrop close it)
export function Dialog({ title, onClose, children, wide = false }) {
  const ref = useRef(null)
  const closeRef = useRef(onClose)
  closeRef.current = onClose
  useEffect(() => {
    const previousFocus = document.activeElement
    const keyboard = (event) => {
      if (event.key === 'Escape') closeRef.current()
      if (event.key !== 'Tab') return
      const focusable = [...(ref.current?.querySelectorAll('button:not(:disabled), a[href], input:not(:disabled), select:not(:disabled), textarea:not(:disabled), [tabindex="0"]') || [])]
        .filter((element) => element.getClientRects().length > 0)
      const first = focusable[0]
      const last = focusable[focusable.length - 1]
      if (!first) {
        event.preventDefault()
        ref.current?.focus()
      } else if (event.shiftKey && (document.activeElement === first || document.activeElement === ref.current)) {
        event.preventDefault()
        last.focus()
      } else if (!event.shiftKey && (document.activeElement === last || document.activeElement === ref.current)) {
        event.preventDefault()
        first.focus()
      }
    }
    document.addEventListener('keydown', keyboard)
    ref.current?.focus()
    return () => {
      document.removeEventListener('keydown', keyboard)
      if (previousFocus?.isConnected) previousFocus.focus()
    }
  }, [])
  return (
    <div className="ig-modal" onMouseDown={(event) => event.target === event.currentTarget && onClose()}>
      <div className={`ig-dialog tm-dialog${wide ? ' is-wide' : ''}`} role="dialog" aria-modal="true" aria-label={title} tabIndex={-1} ref={ref}>
        <header>
          <h3>{title}</h3>
          <button type="button" aria-label="Close" onClick={onClose}>
            <Icon name="x" size={22} strokeWidth={2} />
          </button>
        </header>
        {children}
      </div>
    </div>
  )
}

export function DialogField({ label, children, error }) {
  return (
    <label className={`tm-dfield${error ? ' has-error' : ''}`}>
      <span>{label}</span>
      {children}
      {error && <em className="ws-error">{error}</em>}
    </label>
  )
}
