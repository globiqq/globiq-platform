import { useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'

import { signIn } from '../../services/authApi.js'

import { ArrowRightIcon, LockIcon, MailIcon } from './AuthIcons.jsx'
import { AuthLink, useAuth } from './authContext.jsx'
import {
  AuthField,
  FormHeading,
  isEmail,
  Note,
  SocialButtons,
  SubmitButton,
} from './authForm.jsx'

export default function SignIn() {
  const { t } = useAuth()
  const text = t.signin
  const navigate = useNavigate()
  const { state } = useLocation()

  const [values, setValues] = useState({ email: '', password: '', keep: false })
  const [errors, setErrors] = useState({})
  const [status, setStatus] = useState(null)
  const [loading, setLoading] = useState(false)

  // Message passed by the page we came from (account created, password changed ...)
  const notice = state && state.notice && t.msg[state.notice] ? t.msg[state.notice] : null

  const update = (field) => (event) => {
    const value = event.target.type === 'checkbox' ? event.target.checked : event.target.value
    setValues((current) => ({ ...current, [field]: value }))
    setErrors((current) => ({ ...current, [field]: undefined }))
    setStatus(null)
  }

  const validate = () => {
    const next = {}

    if (!values.email.trim()) next.email = t.msg.emailRequired
    else if (!isEmail(values.email)) next.email = t.msg.emailInvalid

    if (!values.password) next.password = t.msg.passwordRequired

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
      const result = await signIn({
        email: values.email.trim(),
        password: values.password,
        remember: values.keep,
      })

      if (result.demo) {
        setStatus({ tone: 'info', text: t.msg.demoSignIn })
      } else {
        navigate('/dashboard')
      }
    } catch (error) {
      setStatus({ tone: 'error', text: error.hasServerMessage ? error.message : t.msg.failed })
    } finally {
      setLoading(false)
    }
  }

  return (
    <form className="au-form au-form--signin" onSubmit={handleSubmit} noValidate>
      <FormHeading
        eyebrow={text.eyebrow}
        titleA={text.titleA}
        titleB={text.titleB}
        subtitle={text.subtitle}
      />

      {notice && <Note tone="success" live>{notice}</Note>}

      <div className="au-form__fields">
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
          name="password"
          type="password"
          label={text.password}
          value={values.password}
          onChange={update('password')}
          error={errors.password}
          autoComplete="current-password"
          toggle
        />
      </div>

      <div className="au-form__options">
        <label className="au-check">
          <input type="checkbox" checked={values.keep} onChange={update('keep')} />
          <span className="au-check__box" aria-hidden="true">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3.200" strokeLinecap="round" strokeLinejoin="round">
              <path d="m5 12.500 4.500 4.500L19 7.500" />
            </svg>
          </span>
          <span>{text.keep}</span>
        </label>

        <AuthLink to="/forgot-password" className="au-form__forgot">
          {text.forgot}
        </AuthLink>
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

      <p className="au-form__switch">
        {text.noAccount}
        <AuthLink to="/sign-up" className="au-form__switch-link">
          {text.signUp}
          <ArrowRightIcon className="au-arrow" />
        </AuthLink>
      </p>
    </form>
  )
}
