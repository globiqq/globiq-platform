import { useState } from 'react'

import { requestPasswordReset } from '../../services/authApi.js'

import { ArrowRightIcon, MailIcon } from './AuthIcons.jsx'
import { AuthLink, useAuth } from './authContext.jsx'
import { AuthField, FormHeading, isEmail, Lines, Note, SubmitButton } from './authForm.jsx'

export default function ForgotPassword() {
  const { t } = useAuth()
  const text = t.forgot

  const [email, setEmail] = useState('')
  const [error, setError] = useState('')
  const [sentTo, setSentTo] = useState('')
  const [failed, setFailed] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (event) => {
    event.preventDefault()
    setFailed('')

    if (!email.trim()) {
      setError(t.msg.emailRequired)
      return
    }

    if (!isEmail(email)) {
      setError(t.msg.emailInvalid)
      return
    }

    setError('')
    setLoading(true)

    try {
      await requestPasswordReset({ email: email.trim() })
      setSentTo(email.trim())
    } catch (problem) {
      setFailed(problem.hasServerMessage ? problem.message : t.msg.failed)
    } finally {
      setLoading(false)
    }
  }

  return (
    <form className="au-form au-form--forgot" onSubmit={handleSubmit} noValidate>
      <FormHeading
        eyebrow={text.eyebrow}
        titleA={text.titleA}
        titleB={text.titleB}
        subtitle={text.subtitle}
        inline
      />

      <div className="au-form__fields">
        <AuthField
          icon={<MailIcon />}
          name="email"
          type="email"
          label={text.email}
          value={email}
          onChange={(event) => {
            setEmail(event.target.value)
            setError('')
            setFailed('')
          }}
          error={error}
          autoComplete="email"
          inputMode="email"
        />
      </div>

      {failed ? (
        <Note tone="error" live>
          {failed}
        </Note>
      ) : sentTo ? (
        <Note tone="success" live>
          {text.sent.replace('{email}', sentTo)}
        </Note>
      ) : (
        <Note tone="info">
          <Lines text={text.info} />
        </Note>
      )}

      <SubmitButton loading={loading} icon={<ArrowRightIcon className="au-arrow" />}>
        {sentTo ? text.submitAgain : text.submit}
      </SubmitButton>

      <p className="au-form__switch au-form__switch--ruled">
        {text.remembered}
        <AuthLink to="/sign-in" className="au-form__switch-link">
          {text.signIn}
          <ArrowRightIcon className="au-arrow" />
        </AuthLink>
      </p>
    </form>
  )
}
