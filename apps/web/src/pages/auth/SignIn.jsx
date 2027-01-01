import { useEffect, useRef, useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'

import { authSession } from '../../auth/authSession.js'
import { isSignInEmail, passwordTooLong, trimEmail } from '../../auth/credentials.js'
import { safeDestination } from '../../auth/destination.js'

import { ArrowRightIcon, LockIcon, MailIcon } from './AuthIcons.jsx'
import { AuthLink, useAuth } from './authContext.jsx'
import {
  AuthField,
  FormHeading,
  Note,
  SocialButtons,
  SubmitButton,
} from './authForm.jsx'

export default function SignIn() {
  const { t } = useAuth()
  const text = t.signin
  const navigate = useNavigate()
  const { state } = useLocation()

  const [values, setValues] = useState({ email: '', password: '' })
  const [errors, setErrors] = useState({})
  const [status, setStatus] = useState(null)
  const [loading, setLoading] = useState(false)
  const sending = useRef(false)
  const [submits, setSubmits] = useState(0)

  // Someone whose session is still good is not asked for the password again.
  // Only the answer of this check counts, never what an earlier screen saw.
  useEffect(() => {
    let left = false

    authSession.invalidate().then(() => {
      if (left || sending.current || authSession.getSnapshot().status !== 'signed-in') return
      navigate(safeDestination(state && state.from), { replace: true })
    })

    return () => {
      left = true
    }
  }, [])

  // Message passed by the page we came from (account created, session ended ...)
  const notice = state && state.notice && t.msg[state.notice] ? t.msg[state.notice] : null

  const update = (field) => (event) => {
    const { value } = event.target
    setValues((current) => ({ ...current, [field]: value }))
    setErrors((current) => ({ ...current, [field]: undefined }))
    setStatus(null)
  }

  const validate = () => {
    const next = {}
    const email = trimEmail(values.email)

    if (!email) next.email = t.msg.emailRequired
    else if (!isSignInEmail(email)) next.email = t.msg.emailInvalid

    if (!values.password) next.password = t.msg.passwordRequired
    else if (passwordTooLong(values.password)) next.password = t.msg.passwordTooLong

    return next
  }

  // What each outcome says. Server messages are never shown.
  const show = (result) => {
    if (result.kind === 'signed-in') {
      navigate(safeDestination(state && state.from), { replace: true })
      return
    }

    const error = (key) => setStatus({ tone: 'error', text: t.msg[key] })

    switch (result.kind) {
      case 'credentials':
        return error('invalidCredentials')
      case 'invalid':
        return error('invalidRequest')
      case 'rate-limited':
        return setStatus({
          tone: 'error',
          text: result.retryAfter
            ? t.msg.rateLimitedMinutes.replace('{minutes}', Math.ceil(result.retryAfter / 60))
            : t.msg.rateLimited,
        })
      case 'unavailable':
        return error('unavailable')
      case 'csrf':
        return error('csrf')
      case 'unsupported':
        return error('insecure')
      case 'not-signed-in':
        return error('notSignedIn')
      case 'unconfirmed':
        return setStatus({ tone: 'info', text: t.msg.unconfirmed, recheck: true })
      case 'busy':
        return undefined
      default:
        return error('failed')
    }
  }

  // One request per submission, and never an automatic second attempt.
  const run = async (action) => {
    if (sending.current) return
    sending.current = true
    setLoading(true)
    setStatus(null)

    try {
      show(await action())
    } catch (error) {
      setStatus({ tone: 'error', text: t.msg.failed })
    } finally {
      sending.current = false
      setLoading(false)
    }
  }

  const handleSubmit = (event) => {
    event.preventDefault()
    setSubmits((count) => count + 1)

    const found = validate()
    setErrors(found)
    setStatus(null)

    const first = found.email ? 'email' : found.password ? 'password' : null

    if (first) {
      event.currentTarget.elements.namedItem(first).focus()
      return
    }

    run(() => authSession.signIn({ email: trimEmail(values.email), password: values.password }))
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
          autoComplete="username"
          autoCapitalize="none"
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
          concealKey={submits}
        />
      </div>

      <div className="au-form__options">
        <label className="au-check">
          {/* No "remember me" in the VS-001 contract: kept in the design, not selectable. */}
          <input type="checkbox" checked={false} disabled readOnly />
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

      {status && (
        <Note tone={status.tone} live>
          {status.text}
          {status.recheck && (
            <button type="button" className="au-note__action" onClick={() => run(authSession.confirmSignIn)}>
              {t.msg.checkAgain}
            </button>
          )}
        </Note>
      )}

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
