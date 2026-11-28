import { useState } from 'react'
import { useSearchParams } from 'react-router-dom'

import { confirmPasswordReset } from '../../services/authApi.js'

import { ArrowRightIcon, LockIcon } from './AuthIcons.jsx'
import { AuthLink, useAuth } from './authContext.jsx'
import {
  AuthField,
  FormHeading,
  Note,
  passwordChecks,
  PasswordRules,
  SubmitButton,
} from './authForm.jsx'

export default function ResetPassword() {
  const { t, go } = useAuth()
  const text = t.reset
  const [params] = useSearchParams()

  // The e-mailed link looks like /reset-password?token=...
  const token = params.get('token') || ''

  const [values, setValues] = useState({ password: '', confirm: '' })
  const [errors, setErrors] = useState({})
  const [failed, setFailed] = useState('')
  const [loading, setLoading] = useState(false)

  const update = (field) => (event) => {
    const value = event.target.value
    setValues((current) => ({ ...current, [field]: value }))
    setErrors((current) => ({ ...current, [field]: undefined }))
    setFailed('')
  }

  const validate = () => {
    const next = {}
    const checks = passwordChecks(values.password)

    if (!values.password) next.password = t.msg.passwordRules
    else if (!checks.length || !checks.letter || !checks.number) next.password = t.msg.passwordRules
    else if (!checks.upper) next.password = t.msg.passwordUpper

    if (!values.confirm) next.confirm = t.msg.confirmRequired
    else if (values.confirm !== values.password) next.confirm = t.msg.passwordMatch

    return next
  }

  const handleSubmit = async (event) => {
    event.preventDefault()

    const found = validate()
    setErrors(found)
    setFailed('')

    if (Object.keys(found).length) return

    setLoading(true)

    try {
      await confirmPasswordReset({ token, password: values.password })
      go('/sign-in', { state: { notice: 'passwordUpdated' } })
    } catch (problem) {
      setFailed(problem.hasServerMessage ? problem.message : t.msg.failed)
    } finally {
      setLoading(false)
    }
  }

  return (
    <form className="au-form au-form--reset" onSubmit={handleSubmit} noValidate>
      <FormHeading
        eyebrow={text.eyebrow}
        titleA={text.titleA}
        titleB={text.titleB}
        subtitle={text.subtitle}
      />

      <div className="au-form__fields">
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
          openEyeWhenHidden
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
          openEyeWhenHidden
        />
      </div>

      {failed ? (
        <Note tone="error" live>
          {failed}
        </Note>
      ) : (
        <Note tone="info">{text.hint}</Note>
      )}

      <PasswordRules
        value={values.password}
        labels={{
          title: text.hint,
          upper: text.ruleUpper,
          number: text.ruleNumber,
          length: text.ruleLength,
        }}
      />

      <SubmitButton loading={loading} icon={<ArrowRightIcon className="au-arrow" />}>
        {text.submit}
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
