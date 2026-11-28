import { useEffect, useState } from 'react'

import Icon from './Icon.jsx'

import './AskBar.css'

// ------------------------------------------------------------
// Rounded input with a send button, used in the heroes.
//
//   icon:    'sparkle' (AI) or 'search'
//   notice:  text shown after sending (no backend is connected)
// ------------------------------------------------------------
export default function AskBar({
  placeholder,
  icon = 'sparkle',
  label = 'Ask Globiq',
  notice = 'The Globiq assistant is not live yet.',
  value,
  onChange,
  onSubmit,
}) {
  const [innerValue, setInnerValue] = useState('')
  const [showNotice, setShowNotice] = useState(false)

  // The notice disappears by itself after a few seconds.
  useEffect(() => {
    if (!showNotice) {
      return undefined
    }

    const timer = window.setTimeout(() => setShowNotice(false), 3500)

    return () => window.clearTimeout(timer)
  }, [showNotice])

  const controlled = value !== undefined
  const currentValue = controlled ? value : innerValue

  const handleChange = (event) => {
    setShowNotice(false)

    if (controlled) {
      onChange?.(event.target.value)
    } else {
      setInnerValue(event.target.value)
    }
  }

  const handleSubmit = (event) => {
    event.preventDefault()

    if (onSubmit) {
      onSubmit(currentValue)
      return
    }

    setShowNotice(true)
  }

  return (
    <div className="ask-bar-wrap">
      <form className="ask-bar" onSubmit={handleSubmit} role="search">
        <Icon name={icon} size={20} className="ask-bar__icon" />

        <label className="sr-only" htmlFor={`ask-${label}`}>
          {label}
        </label>

        <input
          id={`ask-${label}`}
          className="ask-bar__input"
          type="text"
          placeholder={placeholder}
          value={currentValue}
          onChange={handleChange}
          autoComplete="off"
        />

        <button type="submit" className="ask-bar__send" aria-label="Send">
          <Icon name="send" size={20} />
        </button>
      </form>

      {showNotice && (
        <p className="ask-bar__notice" role="status">
          {notice}
        </p>
      )}
    </div>
  )
}
