import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useId } from 'react'

import { ArrowRightIcon } from '../AuthIcons.jsx'
import { AuthLink } from '../authContext.jsx'

import { BuildingIcon, ChevronIcon, UsersIcon } from './OnbArt.jsx'

// ------------------------------------------------------------
// Small pieces shared by the onboarding forms.
// ------------------------------------------------------------

export const isEmail = (value) => /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(value.trim())
export const isPhone = (value) => /^[+()\d][\d\s().-]{6,}$/.test(value.trim())

/* ---------- Heading with the illustration above it ---------- */

export function PageHeading({ art, titleA, titleB, subtitle }) {
  return (
    <>
      <div className="onb-art-wrap">{art}</div>

      <h1 className="onb-title">
        <span className="onb-title__a">{titleA}</span> <span className="onb-title__b">{titleB}</span>
      </h1>

      <p className="onb-subtitle">{subtitle}</p>
    </>
  )
}

/* ---------- A labelled field: text, phone, e-mail, address or a select list ---------- */

export function Field({
  label,
  required = false,
  optional = false,
  optionalLabel,
  icon,
  kind = 'text',
  type = 'text',
  value,
  onChange,
  placeholder,
  options = [],
  error,
  autoComplete,
  wide = false,
}) {
  const id = useId()
  const errorId = `${id}-error`
  const isSelect = kind === 'select'

  const shared = {
    id,
    value,
    onChange,
    'aria-invalid': error ? 'true' : undefined,
    'aria-describedby': error ? errorId : undefined,
    'aria-required': required ? 'true' : undefined,
  }

  return (
    <div className={`onb-field${wide ? ' onb-field--wide' : ''}${error ? ' is-error' : ''}`}>
      <label className="onb-field__label" htmlFor={id}>
        {label}
        {required && (
          <span className="onb-field__req" aria-hidden="true">
            {' '}
            *
          </span>
        )}
        {optional && <span className="onb-field__opt"> {optionalLabel}</span>}
      </label>

      <div className={`onb-field__box${isSelect ? ' is-select' : ''}`}>
        {icon && <span className="onb-field__icon">{icon}</span>}

        {isSelect ? (
          <>
            <StyledSelect className={`onb-field__input${value ? '' : ' is-empty'}`} {...shared}>
              <option value="">{placeholder}</option>
              {options.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </StyledSelect>
            <ChevronIcon className="onb-field__chevron" />
          </>
        ) : (
          <input
            className="onb-field__input"
            type={type}
            placeholder={placeholder}
            autoComplete={autoComplete}
            spellCheck="false"
            {...shared}
          />
        )}
      </div>

      {error && (
        <p className="onb-field__error" id={errorId} role="alert">
          {error}
        </p>
      )}
    </div>
  )
}

/* ---------- "Create a company" or "Join a company" ---------- */

// big: the two large cards on the setup page. compact: the small switch under the forms.
export function ChoiceCards({ value, onChange, texts, big = false, label }) {
  const options = [
    { key: 'create', icon: <BuildingIcon />, title: texts.createTitle, text: texts.createText },
    { key: 'join', icon: <UsersIcon />, title: texts.joinTitle, text: texts.joinText },
  ]

  return (
    <div className={`onb-choices${big ? ' onb-choices--big' : ''}`} role="radiogroup" aria-label={label}>
      {options.map((option) => {
        const selected = value === option.key

        return (
          <button
            key={option.key}
            type="button"
            role="radio"
            aria-checked={selected}
            className={`onb-choice${selected ? ' is-selected' : ''}`}
            onClick={() => onChange(option.key)}
          >
            <span className="onb-choice__icon">{option.icon}</span>

            <span className="onb-choice__body">
              <strong>{option.title}</strong>
              <small>{option.text}</small>
            </span>

            <span className="onb-choice__radio" aria-hidden="true" />
          </button>
        )
      })}
    </div>
  )
}

/* ---------- Main button and the "back" link under it ---------- */

export function PrimaryButton({ children, loading = false, disabled = false, ...rest }) {
  return (
    <button className="onb-btn" type="submit" disabled={loading || disabled} {...rest}>
      {loading && <span className="onb-btn__spinner" aria-hidden="true" />}
      <span>{children}</span>
      {!loading && <ArrowRightIcon className="onb-arrow" />}
    </button>
  )
}

export function BackLink({ to, children }) {
  return (
    <div className="onb-back">
      <AuthLink to={to} className="onb-back__link">
        <ArrowRightIcon className="onb-arrow onb-arrow--back" />
        <span>{children}</span>
      </AuthLink>
    </div>
  )
}

/* ---------- Message under a form ---------- */

export function FormMessage({ children }) {
  if (!children) return null

  return (
    <p className="onb-message" role="alert">
      {children}
    </p>
  )
}
