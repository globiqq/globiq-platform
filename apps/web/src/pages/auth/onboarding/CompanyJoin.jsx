import { useState } from 'react'

import { requestCompanyAccess } from '../../../services/authApi.js'

import { MailIcon } from '../AuthIcons.jsx'
import { useAuth } from '../authContext.jsx'

import { BuildingIcon, ChatIcon, KeyIcon, OnbArt, UsersIcon } from './OnbArt.jsx'
import {
  BackLink,
  ChoiceCards,
  Field,
  FormMessage,
  isEmail,
  PageHeading,
  PrimaryButton,
} from './onbForm.jsx'
import { readOnboarding, useOnbOptions } from './useOnbOptions.js'

// Step 3 (the other way): ask to join a company that already uses Globiq.
export default function CompanyJoin() {
  const { t, go } = useAuth()
  const text = t.onb.join
  const options = useOnbOptions()

  const [values, setValues] = useState(() => ({
    code: '',
    company: '',
    email: readOnboarding().email || '',
    team: '',
    note: '',
  }))
  const [errors, setErrors] = useState({})
  const [failed, setFailed] = useState('')
  const [loading, setLoading] = useState(false)

  const set = (field) => (event) => {
    setValues((current) => ({ ...current, [field]: event.target.value }))
    setErrors((current) => ({ ...current, [field]: undefined }))
    setFailed('')
  }

  const submit = async (event) => {
    event.preventDefault()

    const found = {}
    if (!values.code.trim()) found.code = t.onb.pleaseFill
    if (!values.company.trim()) found.company = t.onb.pleaseFill
    if (!values.email.trim()) found.email = t.onb.pleaseFill
    else if (!isEmail(values.email)) found.email = t.onb.emailInvalid
    if (!values.team) found.team = t.onb.pleaseChoose

    setErrors(found)
    setFailed('')

    if (Object.keys(found).length) return

    setLoading(true)

    try {
      await requestCompanyAccess({
        invitation_code: values.code.trim(),
        company: values.company.trim(),
        email: values.email.trim(),
        team: values.team,
        note: values.note.trim(),
      })
      go('/complete-profile')
    } catch (error) {
      setFailed(error.hasServerMessage ? error.message : t.onb.failed)
    } finally {
      setLoading(false)
    }
  }

  return (
    <form className="onb-form onb-form--join" onSubmit={submit} noValidate>
      <PageHeading
        art={<OnbArt kind="join" />}
        titleA={text.titleA}
        titleB={text.titleB}
        subtitle={text.subtitle}
      />

      <div className="onb-grid">
        <Field label={text.code} required icon={<KeyIcon />} value={values.code} onChange={set('code')} placeholder={text.codePh} error={errors.code} />
        <Field label={text.company} required icon={<BuildingIcon />} value={values.company} onChange={set('company')} placeholder={text.companyPh} error={errors.company} autoComplete="organization" />
        <Field label={text.email} required icon={<MailIcon />} type="email" value={values.email} onChange={set('email')} placeholder={text.emailPh} error={errors.email} autoComplete="email" />
        <Field label={text.team} required icon={<UsersIcon />} kind="select" value={values.team} onChange={set('team')} placeholder={text.teamPh} options={options.departments} error={errors.team} />
        <Field wide label={text.note} optional optionalLabel={t.onb.optional} icon={<ChatIcon />} value={values.note} onChange={set('note')} placeholder={text.notePh} />
      </div>

      <ChoiceCards
        value="join"
        onChange={(key) => key === 'create' && go('/company/create')}
        texts={t.onb.choice}
        label={t.onb.setup.choose}
      />

      <FormMessage>{failed}</FormMessage>

      <PrimaryButton loading={loading}>{text.submit}</PrimaryButton>

      <BackLink to="/company-setup">{text.back}</BackLink>
    </form>
  )
}
