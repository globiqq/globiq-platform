import { useState } from 'react'

import { signUp } from '../../services/authApi.js'

import { ArrowRightIcon, LockIcon, MailIcon, UserIcon } from './AuthIcons.jsx'
import { useAuth } from './authContext.jsx'
import {
  AuthField,
  FormHeading,
  isEmail,
  Note,
  passwordChecks,
  SocialButtons,
  SubmitButton,
} from './authForm.jsx'

export default function SignUp() {
  const { t, go } = useAuth()
  const text = t.signup

  const [values, setValues] = useState({
    name: '',
    email: '',
    password: '',
    confirm: '',
    agree: false,
  })
  const [errors, setErrors] = useState({})
  const [status, setStatus] = useState(null)
  const [loading, setLoading] = useState(false)

  const update = (field) => (event) => {
    const value = event.target.type === 'checkbox' ? event.target.checked : event.target.value
    setValues((current) => ({ ...current, [field]: value }))
    setErrors((current) => ({ ...current, [field]: undefined }))
    setStatus(null)
  }

  const validate = () => {
    const next = {}
    const checks = passwordChecks(values.password)

    if (values.name.trim().length < 2) next.name = t.msg.nameRequired

    if (!values.email.trim()) next.email = t.msg.emailRequired
    else if (!isEmail(values.email)) next.email = t.msg.emailInvalid

    if (!checks.length || !checks.letter || !checks.number) next.password = t.msg.passwordRules

    if (!values.confirm) next.confirm = t.msg.confirmRequired
    else if (values.confirm !== values.password) next.confirm = t.msg.passwordMatch

    if (!values.agree) next.agree = t.msg.termsRequired

    return next
  }

  const handleSubmit = async (event) => {
    event.preventDefault()

    const found = validate()
    setErrors(found)
    setStatus(null)

    if (Object.keys(found).length) return

    setLoading(true)

    try {
      await signUp({
        fullName: values.name.trim(),
        email: values.email.trim(),
        password: values.password,
      })

      // next step: the 6-digit code that was e-mailed
      try {
        window.sessionStorage.setItem('globiq-onboarding', JSON.stringify({ email: values.email.trim(), name: values.name.trim() }))
      } catch (error) {
        // the next page then simply does not show the address
      }

      go('/verify-email', { state: { email: values.email.trim() } })
    } catch (problem) {
      setStatus({ tone: 'error', text: problem.hasServerMessage ? problem.message : t.msg.failed })
    } finally {
      setLoading(false)
    }
  }

  return (
    <form className="au-form au-form--signup" onSubmit={handleSubmit} noValidate>
      <FormHeading
        eyebrow={text.eyebrow}
        titleA={text.titleA}
        titleB={text.titleB}
        subtitle={text.subtitle}
      />

      <div className="au-form__fields">
        <AuthField
          icon={<UserIcon />}
          name="name"
          label={text.fullName}
          value={values.name}
          onChange={update('name')}
          error={errors.name}
          autoComplete="name"
        />

        <AuthField
          icon={<MailIcon />}
          name="email"
          type="email"
          label={text.email}
          value={values.email}
          onChange={update('email')}
          error={errors.email}
          autoComplete="email"
          inputMode="email"
        />

        <AuthField
          icon={<LockIcon />}
          name="new-password"
          type="password"
          label={text.password}
          value={values.password}
          onChange={update('password')}
          error={errors.password}
          autoComplete="new-password"
          toggle
        />

        <AuthField
          icon={<LockIcon />}
          name="confirm-password"
          type="password"
          label={text.confirm}
          value={values.confirm}
          onChange={update('confirm')}
          error={errors.confirm}
          autoComplete="new-password"
          toggle
        />
      </div>

      <Note tone="info">{text.hint}</Note>

      <div className={`au-agree${errors.agree ? ' au-agree--error' : ''}`}>
        <label className="au-check">
          <input
            type="checkbox"
            checked={values.agree}
            onChange={update('agree')}
            aria-invalid={errors.agree ? 'true' : undefined}
          />
          <span className="au-check__box" aria-hidden="true">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3.200" strokeLinecap="round" strokeLinejoin="round">
              <path d="m5 12.500 4.500 4.500L19 7.500" />
            </svg>
          </span>
          <span>
            {text.agreeBefore}{' '}
            <a href="/legal/terms" target="_blank" rel="noopener noreferrer" className="au-agree__link">
              {text.terms}
            </a>{' '}
            {text.and}{' '}
            <a href="/legal/privacy" target="_blank" rel="noopener noreferrer" className="au-agree__link">
              {text.privacy}
            </a>
            .
          </span>
        </label>

        {errors.agree && (
          <p className="au-field__error" role="alert">
            {errors.agree}
          </p>
        )}
      </div>

      {status && <Note tone={status.tone} live>{status.text}</Note>}

      <SubmitButton loading={loading} icon={<ArrowRightIcon className="au-arrow" />}>
        {text.submit}
      </SubmitButton>

      <div className="au-divider">
        <span>{text.or}</span>
      </div>

      <SocialButtons
        google={text.google}
        microsoft={text.microsoft}
        onClick={() => setStatus({ tone: 'info', text: t.msg.socialSoon })}
      />
    </form>
  )
}
