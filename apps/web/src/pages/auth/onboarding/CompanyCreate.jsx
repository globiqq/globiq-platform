import { useState } from 'react'

import { saveCompany } from '../../../services/authApi.js'

import { GlobeIcon, MailIcon } from '../AuthIcons.jsx'
import { useAuth } from '../authContext.jsx'

import { BuildingIcon, FactoryIcon, OnbArt, PhoneIcon, PinIcon, UsersIcon } from './OnbArt.jsx'
import {
  BackLink,
  ChoiceCards,
  Field,
  FormMessage,
  isEmail,
  isPhone,
  PageHeading,
  PrimaryButton,
} from './onbForm.jsx'
import { useOnbOptions } from './useOnbOptions.js'

// Step 3: the company profile.
export default function CompanyCreate() {
  const { t, go } = useAuth()
  const text = t.onb.create
  const options = useOnbOptions()

  const [values, setValues] = useState({
    name: '',
    type: '',
    country: '',
    industry: '',
    email: '',
    phone: '',
    website: '',
    size: '',
  })
  const [errors, setErrors] = useState({})
  const [failed, setFailed] = useState('')
  const [loading, setLoading] = useState(false)

  const set = (field) => (event) => {
    setValues((current) => ({ ...current, [field]: event.target.value }))
    setErrors((current) => ({ ...current, [field]: undefined }))
    setFailed('')
  }

  const validate = () => {
    const found = {}

    if (!values.name.trim()) found.name = t.onb.pleaseFill
    if (!values.type) found.type = t.onb.pleaseChoose
    if (!values.country) found.country = t.onb.pleaseChoose
    if (!values.industry) found.industry = t.onb.pleaseChoose
    if (!values.size) found.size = t.onb.pleaseChoose

    if (!values.email.trim()) found.email = t.onb.pleaseFill
    else if (!isEmail(values.email)) found.email = t.onb.emailInvalid

    if (!values.phone.trim()) found.phone = t.onb.pleaseFill
    else if (!isPhone(values.phone)) found.phone = t.onb.phoneInvalid

    return found
  }

  const submit = async (event) => {
    event.preventDefault()

    const found = validate()
    setErrors(found)
    setFailed('')

    if (Object.keys(found).length) return

    setLoading(true)

    try {
      await saveCompany({ ...values, name: values.name.trim(), email: values.email.trim() })
      go('/complete-profile')
    } catch (error) {
      setFailed(error.hasServerMessage ? error.message : t.onb.failed)
    } finally {
      setLoading(false)
    }
  }

  return (
    <form className="onb-form onb-form--create" onSubmit={submit} noValidate>
      <PageHeading
        art={<OnbArt kind="create" />}
        titleA={text.titleA}
        titleB={text.titleB}
        subtitle={text.subtitle}
      />

      <div className="onb-grid">
        <Field label={text.name} required icon={<BuildingIcon />} value={values.name} onChange={set('name')} placeholder={text.namePh} error={errors.name} autoComplete="organization" />
        <Field label={text.type} required icon={<FactoryIcon />} kind="select" value={values.type} onChange={set('type')} placeholder={text.typePh} options={options.types} error={errors.type} />
        <Field label={text.country} required icon={<PinIcon />} kind="select" value={values.country} onChange={set('country')} placeholder={text.countryPh} options={options.countries} error={errors.country} />
        <Field label={text.industry} required icon={<FactoryIcon />} kind="select" value={values.industry} onChange={set('industry')} placeholder={text.industryPh} options={options.industries} error={errors.industry} />
        <Field label={text.email} required icon={<MailIcon />} type="email" value={values.email} onChange={set('email')} placeholder={text.emailPh} error={errors.email} autoComplete="email" />
        <Field label={text.phone} required icon={<PhoneIcon />} type="tel" value={values.phone} onChange={set('phone')} placeholder={text.phonePh} error={errors.phone} autoComplete="tel" />
        <Field label={text.website} optional optionalLabel={t.onb.optional} icon={<GlobeIcon />} type="url" value={values.website} onChange={set('website')} placeholder={text.websitePh} autoComplete="url" />
        <Field label={text.size} required icon={<UsersIcon />} kind="select" value={values.size} onChange={set('size')} placeholder={text.sizePh} options={options.sizes} error={errors.size} />
      </div>

      <ChoiceCards
        value="create"
        onChange={(key) => key === 'join' && go('/company/join')}
        texts={t.onb.choice}
        label={t.onb.setup.choose}
      />

      <FormMessage>{failed}</FormMessage>

      <PrimaryButton loading={loading}>{t.onb.continue}</PrimaryButton>

      <BackLink to="/company-setup">{text.back}</BackLink>
    </form>
  )
}
