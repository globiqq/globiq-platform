import { useEffect, useRef, useState } from 'react'

import { saveProfile } from '../../../services/authApi.js'

import { GlobeIcon, InfoIcon, UserIcon } from '../AuthIcons.jsx'
import { useAuth } from '../authContext.jsx'

import { BriefcaseIcon, ImageIcon, OnbArt, PhoneIcon, UsersIcon } from './OnbArt.jsx'
import {
  BackLink,
  Field,
  FormMessage,
  isPhone,
  PageHeading,
  PrimaryButton,
} from './onbForm.jsx'
import { readOnboarding, useOnbOptions } from './useOnbOptions.js'

const MAX_PHOTO_BYTES = 5 * 1024 * 1024

// Step 4: who is the person (not the company).
export default function CompleteProfile() {
  const { t, go, lang } = useAuth()
  const text = t.onb.profile
  const options = useOnbOptions()

  const [values, setValues] = useState(() => ({
    name: readOnboarding().name || '',
    job: '',
    phone: '',
    department: '',
    market: '',
    language: lang,
  }))
  const [errors, setErrors] = useState({})
  const [photo, setPhoto] = useState(null)
  const [photoUrl, setPhotoUrl] = useState('')
  const [photoError, setPhotoError] = useState('')
  const [failed, setFailed] = useState('')
  const [loading, setLoading] = useState(false)
  const fileRef = useRef(null)

  // free the preview picture when it changes or the page is left
  useEffect(() => () => photoUrl && URL.revokeObjectURL(photoUrl), [photoUrl])

  const set = (field) => (event) => {
    setValues((current) => ({ ...current, [field]: event.target.value }))
    setErrors((current) => ({ ...current, [field]: undefined }))
    setFailed('')
  }

  const pickPhoto = (event) => {
    const file = event.target.files && event.target.files[0]
    if (!file) return

    if (!/^image\/(jpeg|png)$/.test(file.type)) {
      setPhotoError(text.photoType)
      return
    }

    if (file.size > MAX_PHOTO_BYTES) {
      setPhotoError(text.photoTooBig)
      return
    }

    setPhotoError('')
    setPhoto(file)
    setPhotoUrl(URL.createObjectURL(file))
  }

  const submit = async (event) => {
    event.preventDefault()

    const found = {}
    if (!values.name.trim()) found.name = t.onb.pleaseFill
    if (!values.job.trim()) found.job = t.onb.pleaseFill
    if (!values.phone.trim()) found.phone = t.onb.pleaseFill
    else if (!isPhone(values.phone)) found.phone = t.onb.phoneInvalid
    if (!values.department) found.department = t.onb.pleaseChoose
    if (!values.market) found.market = t.onb.pleaseChoose
    if (!values.language) found.language = t.onb.pleaseChoose

    setErrors(found)
    setFailed('')

    if (Object.keys(found).length) return

    setLoading(true)

    try {
      // TODO: send the photo as multipart/form-data once the Backend accepts it.
      await saveProfile({ ...values, name: values.name.trim(), has_photo: Boolean(photo) })
      go('/all-set')
    } catch (error) {
      setFailed(error.hasServerMessage ? error.message : t.onb.failed)
    } finally {
      setLoading(false)
    }
  }

  return (
    <form className="onb-form onb-form--profile" onSubmit={submit} noValidate>
      <PageHeading
        art={<OnbArt kind="profile" />}
        titleA={text.titleA}
        titleB={text.titleB}
        subtitle={text.subtitle}
      />

      <div className="onb-grid">
        <Field label={text.name} required icon={<UserIcon />} value={values.name} onChange={set('name')} placeholder={text.namePh} error={errors.name} autoComplete="name" />
        <Field label={text.job} required icon={<BriefcaseIcon />} value={values.job} onChange={set('job')} placeholder={text.jobPh} error={errors.job} autoComplete="organization-title" />
        <Field label={text.phone} required icon={<PhoneIcon />} type="tel" value={values.phone} onChange={set('phone')} placeholder={text.phonePh} error={errors.phone} autoComplete="tel" />
        <Field label={text.department} required icon={<UsersIcon />} kind="select" value={values.department} onChange={set('department')} placeholder={text.departmentPh} options={options.departments} error={errors.department} />
        <Field label={text.market} required icon={<GlobeIcon />} kind="select" value={values.market} onChange={set('market')} placeholder={text.marketPh} options={options.markets} error={errors.market} />
        <Field label={text.language} required icon={<GlobeIcon />} kind="select" value={values.language} onChange={set('language')} placeholder={text.languagePh} options={options.languages} error={errors.language} />
      </div>

      <div className="onb-photo">
        <p className="onb-field__label">
          {text.photo} <span className="onb-field__opt">{t.onb.optional}</span>
        </p>

        <div className="onb-photo__row">
          <button type="button" className="onb-upload" onClick={() => fileRef.current && fileRef.current.click()}>
            <span className="onb-upload__icon">
              {photoUrl ? <img src={photoUrl} alt="" /> : <ImageIcon />}
            </span>
            <span className="onb-upload__text">
              <strong>{photo ? photo.name : text.upload}</strong>
              <small>{text.uploadHint}</small>
            </span>
          </button>

          <input ref={fileRef} type="file" accept="image/png,image/jpeg" hidden onChange={pickPhoto} />

          <span className="onb-photo__divider" aria-hidden="true" />

          <p className="onb-photo__info">
            <InfoIcon />
            <span>{text.photoInfo}</span>
          </p>
        </div>

        {photoError && (
          <p className="onb-field__error" role="alert">
            {photoError}
          </p>
        )}
      </div>

      <FormMessage>{failed}</FormMessage>

      <PrimaryButton loading={loading}>{text.submit}</PrimaryButton>

      <BackLink to="/company-setup">{text.back}</BackLink>
    </form>
  )
}
