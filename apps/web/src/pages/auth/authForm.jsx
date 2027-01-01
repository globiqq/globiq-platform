import { useEffect, useId, useState } from 'react'

import { PASSWORD_MIN_LENGTH } from '../../config/auth.js'

import {
  CheckIcon,
  EyeIcon,
  EyeOffIcon,
  GoogleIcon,
  InfoIcon,
  MicrosoftIcon,
} from './AuthIcons.jsx'
import { useAuth } from './authContext.jsx'

// ------------------------------------------------------------
// Small pieces shared by the four auth forms.
// ------------------------------------------------------------

/* ---------- Checks ---------- */

export function isEmail(value) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(value.trim())
}

export function passwordChecks(value) {
  return {
    letter: /[A-Za-z]/.test(value),
    upper: /[A-Z]/.test(value),
    number: /\d/.test(value),
    length: value.length >= PASSWORD_MIN_LENGTH,
  }
}

/* ---------- Text with line breaks ("a\nb") ---------- */

export function Lines({ text }) {
  return String(text)
    .split('\n')
    .map((line, index, all) => (
      <span key={index}>
        {line}
        {index < all.length - 1 && <br />}
      </span>
    ))
}

/* ---------- Page heading ---------- */

export function FormHeading({ eyebrow, titleA, titleB, subtitle, inline = false }) {
  return (
    <>
      <p className="au-form__eyebrow">
        <span>{eyebrow}</span>
      </p>

      <h1 className={`au-form__title${inline ? ' au-form__title--inline' : ''}`}>
        <span className="au-form__title-a">{titleA}</span>
        {inline ? ' ' : null}
        <span className="au-form__title-b">{titleB}</span>
      </h1>

      <p className="au-form__subtitle">{subtitle}</p>
    </>
  )
}

/* ---------- Input with icon ---------- */

export function AuthField({
  icon,
  name,
  type = 'text',
  label,
  value,
  onChange,
  error,
  autoComplete,
  toggle = false,
  openEyeWhenHidden = false,
  inputMode,
  autoCapitalize,
  concealKey,
}) {
  const { t } = useAuth()
  const [visible, setVisible] = useState(false)
  const errorId = useId()

  // A shown password is hidden again when the form is sent.
  useEffect(() => setVisible(false), [concealKey])

  return (
    <div className={`au-field${error ? ' au-field--error' : ''}`}>
      <label className="au-field__box">
        <span className="au-field__icon">{icon}</span>

        <input
          className="au-field__input"
          name={name}
          type={toggle && visible ? 'text' : type}
          placeholder={label}
          aria-label={label}
          autoCapitalize={autoCapitalize}
          value={value}
          onChange={onChange}
          autoComplete={autoComplete}
          inputMode={inputMode}
          aria-invalid={error ? 'true' : undefined}
          aria-describedby={error ? errorId : undefined}
          spellCheck="false"
        />

        {toggle && (
          <button
            type="button"
            className="au-field__toggle"
            onClick={() => setVisible((current) => !current)}
            aria-label={visible ? t.hidePassword : t.showPassword}
            aria-pressed={visible}
          >
            {visible !== openEyeWhenHidden ? <EyeIcon /> : <EyeOffIcon />}
          </button>
        )}
      </label>

      {error && (
        <p className="au-field__error" id={errorId} role="alert">
          {error}
        </p>
      )}
    </div>
  )
}

/* ---------- Message boxes (hint, success, error) ---------- */

export function Note({ tone = 'info', children, live = false }) {
  const Icon = tone === 'success' ? CheckIcon : InfoIcon

  return (
    <div
      className={`au-note au-note--${tone}`}
      role={live ? (tone === 'error' ? 'alert' : 'status') : undefined}
    >
      <Icon className="au-note__icon" />
      <p>{children}</p>
    </div>
  )
}

/* ---------- Password rules (Uppercase / Number / Length) ---------- */

export function PasswordRules({ value, labels }) {
  const checks = passwordChecks(value)
  const rules = [
    { key: 'upper', label: labels.upper },
    { key: 'number', label: labels.number },
    { key: 'length', label: labels.length },
  ]

  return (
    <ul className="au-rules" aria-label={labels.title}>
      {rules.map((rule) => (
        <li key={rule.key} className={checks[rule.key] ? 'au-is-met' : undefined}>
          <CheckIcon />
          <span>{rule.label}</span>
        </li>
      ))}
    </ul>
  )
}

/* ---------- Main button ---------- */

export function SubmitButton({ children, loading, icon }) {
  return (
    <button className="au-btn-main" type="submit" disabled={loading}>
      {loading ? <span className="au-btn-main__spinner" aria-hidden="true" /> : null}
      <span>{children}</span>
      {!loading && icon}
    </button>
  )
}

/* ---------- Google / Microsoft ---------- */

export function SocialButtons({ google, microsoft, onClick }) {
  return (
    <div className="au-social">
      <button type="button" className="au-btn-social" onClick={() => onClick('google')}>
        <GoogleIcon />
        <span>{google}</span>
      </button>

      <button type="button" className="au-btn-social" onClick={() => onClick('microsoft')}>
        <MicrosoftIcon />
        <span>{microsoft}</span>
      </button>
    </div>
  )
}
