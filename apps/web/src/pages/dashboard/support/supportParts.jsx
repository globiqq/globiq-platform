import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useEffect, useRef, useState } from 'react'

import Flag from '../../../components/common/Flag.jsx'
import Icon from '../../../components/common/Icon.jsx'

// ------------------------------------------------------------
// Pieces shared by the Settings and Help & Support pages.
// ------------------------------------------------------------

// on / off switch
export function Toggle({ checked, onChange, label }) {
  return (
    <button type="button" role="switch" aria-checked={checked} aria-label={label} className={`st-toggle${checked ? ' is-on' : ''}`} onClick={() => onChange(!checked)}>
      <i />
    </button>
  )
}

// rounded select with an optional icon on the left
export function PillSelect({ value, options, onChange, icon, label, className = '', flagCode }) {
  return (
    <label className={`st-select ${className}`}>
      {flagCode ? <Flag code={flagCode} /> : icon && <Icon name={icon} size={20} strokeWidth={1.6} />}
      <span>{value}</span>
      <Icon name="chevronDown" size={18} strokeWidth={2} className="st-select__chev" />
      <StyledSelect value={value} onChange={(event) => onChange(event.target.value)} aria-label={label}>
        {options.map((option) => (
          <option key={option}>{option}</option>
        ))}
      </StyledSelect>
    </label>
  )
}

// big search field with the green Search button
export function HelpSearch({ placeholder, onSearch, initial = '', className = '' }) {
  const [value, setValue] = useState(initial)
  return (
    <form
      className={`hl-search ${className}`}
      role="search"
      onSubmit={(event) => {
        event.preventDefault()
        onSearch(value.trim())
      }}
    >
      <Icon name="search" size={26} strokeWidth={1.8} />
      <input value={value} onChange={(event) => setValue(event.target.value)} placeholder={placeholder} aria-label="Search" />
      <button type="submit">Search</button>
    </form>
  )
}

export const statusTone = (status) => (status === 'Open' ? 'rose' : status === 'In Progress' ? 'gold' : 'green')
export const priorityTone = (priority) => (priority === 'High' ? 'rose' : priority === 'Medium' ? 'gold' : 'green')

export function StatusPill({ status }) {
  const icon = status === 'Resolved' ? 'checkCircle' : status === 'In Progress' ? 'loader' : null
  return (
    <span className={`hl-status hl-status--${statusTone(status)}`}>
      {icon ? <Icon name={icon} size={15} strokeWidth={2.2} /> : <i />}
      {status}
    </span>
  )
}

export function PriorityPill({ priority }) {
  const icon = priority === 'High' ? 'chevronDown' : priority === 'Low' ? 'chevronDown' : 'list'
  return (
    <span className={`hl-priority hl-priority--${priorityTone(priority)}`}>
      <Icon name={icon} size={15} strokeWidth={2.4} className={priority === 'High' ? 'is-up' : ''} />
      {priority}
    </span>
  )
}

// values that survive a refresh (kept in the browser; works without storage too)
export function usePersist(key, initial) {
  const [value, setValue] = useState(() => {
    try {
      const saved = JSON.parse(localStorage.getItem(key))
      return saved ? { ...initial, ...saved } : initial
    } catch {
      return initial
    }
  })
  const update = (patch) =>
    setValue((current) => {
      const next = { ...current, ...patch }
      try {
        localStorage.setItem(key, JSON.stringify(next))
      } catch {
        /* storage blocked: keep it in memory */
      }
      return next
    })
  return [value, update]
}

// the "..." button with a small menu: items = [{ label, onClick, danger, disabled }]
export function DotsMenu({ items, label = 'More options', vertical = false }) {
  const [open, setOpen] = useState(false)
  const ref = useRef(null)

  useEffect(() => {
    if (!open) return undefined
    const close = (event) => {
      if (ref.current && !ref.current.contains(event.target)) setOpen(false)
    }
    const esc = (event) => event.key === 'Escape' && setOpen(false)
    document.addEventListener('mousedown', close)
    document.addEventListener('keydown', esc)
    return () => {
      document.removeEventListener('mousedown', close)
      document.removeEventListener('keydown', esc)
    }
  }, [open])

  return (
    <span className="st-dots" ref={ref}>
      <button type="button" className={`st-dots__btn${vertical ? ' is-vertical' : ''}`} aria-label={label} aria-expanded={open} onClick={() => setOpen((v) => !v)}>
        <Icon name="dots" size={22} />
      </button>
      {open && (
        <ul className="db-pop st-dots__pop">
          {items.map((item) => (
            <li key={item.label}>
              <button
                type="button"
                disabled={item.disabled}
                className={item.danger ? 'is-danger' : ''}
                onClick={() => {
                  setOpen(false)
                  item.onClick()
                }}
              >
                {item.label}
              </button>
            </li>
          ))}
        </ul>
      )}
    </span>
  )
}

// round progress ring with a number in the middle
export function Ring({ value, size = 108, stroke = 12, children, label }) {
  const r = (size - stroke) / 2
  const c = 2 * Math.PI * r
  return (
    <span className="st-ring" style={{ width: size, height: size }} role="img" aria-label={label || `${value}%`}>
      <svg viewBox={`0 0 ${size} ${size}`}>
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="#e4e0d8" strokeWidth={stroke} />
        <circle
          className="st-ring__arc"
          cx={size / 2}
          cy={size / 2}
          r={r}
          fill="none"
          stroke="#3d6119"
          strokeWidth={stroke}
          strokeLinecap="round"
          strokeDasharray={`${(value / 100) * c} ${c}`}
          transform={`rotate(-90 ${size / 2} ${size / 2})`}
          style={{ '--len': (value / 100) * c, '--full': c }}
        />
      </svg>
      <span className="st-ring__center">{children}</span>
    </span>
  )
}
