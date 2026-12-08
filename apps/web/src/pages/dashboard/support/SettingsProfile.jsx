import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useRef, useState } from 'react'
import { useTheme } from '../../../context/ThemeContext.jsx'

import Icon from '../../../components/common/Icon.jsx'
import { Toast, WsHead, WsPanel } from '../workspace/wsParts.jsx'

import { PROFILE_DEFAULT } from './settingsData.js'
import { Ring, Toggle, usePersist } from './supportParts.jsx'

import './support.css'
import './settings.css'

const DEPARTMENTS = ['Trade Operations', 'Compliance', 'Finance', 'Logistics', 'Management']
const LANGUAGES = ['English (EN)', 'Arabic (AR)', 'French (FR)']
const THEMES = ['Light (Daytime)', 'Dark (Night)', 'Follow System']

const COMPLETION = [
  ['Personal Information', true],
  ['Contact Details', true],
  ['Company & Role', true],
  ['Account Security', true],
  ['Preferences', false],
]

function Labeled({ label, required, icon, children, error }) {
  return (
    <label className={`pf-field${error ? ' has-error' : ''}`}>
      <span className="pf-field__label">
        {label}
        {required && <b> *</b>}
      </span>
      <span className="pf-input">
        {icon && <Icon name={icon} size={22} strokeWidth={1.5} />}
        {children}
      </span>
      {error && <span className="ws-error">{error}</span>}
    </label>
  )
}

// ------------------------------------------------------------
// Settings -> My Profile
// ------------------------------------------------------------
export default function SettingsProfile() {
  const { appearance, setTheme } = useTheme()
  const themeLabel = THEMES[{ light: 0, dark: 1, system: 2 }[appearance.theme]]
  const [saved, setSaved] = usePersist('globiq-profile', PROFILE_DEFAULT)
  const [form, setForm] = useState(saved)
  const [editing, setEditing] = useState(false)
  const [errors, setErrors] = useState({})
  const [toast, setToast] = useState('')
  const [photo, setPhoto] = useState('')
  const [contactEdit, setContactEdit] = useState(null)
  const [draft, setDraft] = useState('')
  const photoInput = useRef(null)
  const set = (key) => (event) => {
    setForm((f) => ({ ...f, [key]: event.target.value }))
    setErrors((e) => ({ ...e, [key]: undefined }))
  }

  const initials = form.name
    .split(' ')
    .filter(Boolean)
    .map((w) => w[0])
    .slice(0, 2)
    .join('')
    .toUpperCase()

  const save = () => {
    const next = {}
    if (!form.name.trim()) next.name = 'Required'
    if (!/^\S+@\S+\.\S+$/.test(form.email)) next.email = 'Enter a valid email'
    if (!/^[+\d][\d\s-]{6,}$/.test(form.phone)) next.phone = 'Enter a valid phone'
    setErrors(next)
    if (Object.keys(next).length) return
    setSaved(form)
    setEditing(false)
    setToast('Profile saved.')
  }

  const cancel = () => {
    setForm(saved)
    setErrors({})
    setEditing(false)
  }

  const contacts = [
    ['mail', 'email', saved.email, 'Primary'],
    ['phone', 'phone', saved.phone],
    ['linkedin', 'linkedin', saved.linkedin],
    ['link', 'website', saved.website],
  ]

  const saveContact = (key) => {
    const value = draft.trim()
    if (!value) return
    const next = { ...saved, [key]: value }
    setSaved(next)
    setForm((f) => ({ ...f, [key]: value }))
    setContactEdit(null)
    setToast('Contact detail updated.')
  }

  const onPhoto = (event) => {
    const file = event.target.files[0]
    if (!file) return
    if (!file.type.startsWith('image/')) {
      setToast('Please choose an image file.')
      return
    }
    setPhoto(URL.createObjectURL(file))
    setToast('Profile photo updated.')
    event.target.value = ''
  }

  const readonly = !editing

  return (
    <>
      <WsHead titleSize={38} subSize={15.4} subWidth={640}
        className="ws-head--settings"
        headHeight={166}
        crumbs={[
          ['Settings', '/dashboard/settings'],
          ['My Profile', ''],
        ]}
        noHome
        iconLeft="user"
        titleA="My"
        titleB="Profile"
        text="View and manage your personal information, contact details, and account preferences."
      />

      <div className="ws-body">
        <div className="pf-grid">
          <div className="pf-left">
            <section className="db-card pf-card" style={{ '--d': '0.08s' }}>
              <span className="pf-avatar">
                {photo ? <img src={photo} alt="" /> : <b>{initials}</b>}
                <button type="button" className="pf-avatar__cam" aria-label="Change profile photo" onClick={() => photoInput.current?.click()}>
                  <Icon name="laptop" size={20} strokeWidth={1.8} />
                </button>
                <input ref={photoInput} type="file" accept="image/*" hidden onChange={onPhoto} />
              </span>
              <h3>{saved.name}</h3>
              <p>{saved.title}</p>
              <span className="pf-active">
                <i /> Active Account
              </span>
              <ul className="pf-facts">
                <li>
                  <Icon name="building" size={24} strokeWidth={1.4} /> Globiq Trading Co.
                </li>
                <li>
                  <Icon name="briefcase" size={24} strokeWidth={1.4} /> {saved.department}
                </li>
                <li>
                  <Icon name="pin" size={24} strokeWidth={1.4} /> {saved.location}
                </li>
              </ul>
            </section>

            <WsPanel icon="target" title="Profile Completion" delay={0.14} className="pf-completion">
              <div className="pf-completion__body">
                <Ring value={92} size={110} stroke={13}>
                  <strong>92%</strong>
                </Ring>
                <ul>
                  {COMPLETION.map(([label, done]) => (
                    <li key={label} className={done ? 'is-done' : ''}>
                      <span>{done && <Icon name="check" size={12} strokeWidth={3.4} />}</span>
                      {label}
                    </li>
                  ))}
                </ul>
              </div>
            </WsPanel>
          </div>

          <div className="pf-right">
            <WsPanel
              icon="user"
              title="Personal Information"
              delay={0.1}
              action={
                editing ? (
                  <span className="pf-edit-actions">
                    <button type="button" className="pf-btn" onClick={cancel}>
                      Cancel
                    </button>
                    <button type="button" className="pf-btn pf-btn--solid" onClick={save}>
                      <Icon name="check" size={18} strokeWidth={2.4} /> Save
                    </button>
                  </span>
                ) : (
                  <button type="button" className="pf-btn" onClick={() => setEditing(true)}>
                    <Icon name="pen" size={18} strokeWidth={1.9} /> Edit Profile
                  </button>
                )
              }
            >
              <div className="pf-form">
                <Labeled label="Full Name" required icon="user" error={errors.name}>
                  <input value={form.name} onChange={set('name')} readOnly={readonly} />
                </Labeled>
                <Labeled label="Email Address" required icon="mail" error={errors.email}>
                  <input type="email" value={form.email} onChange={set('email')} readOnly={readonly} />
                </Labeled>
                <Labeled label="Job Title" icon="building">
                  <input value={form.title} onChange={set('title')} readOnly={readonly} />
                </Labeled>
                <Labeled label="Phone Number" icon="phone" error={errors.phone}>
                  <input type="tel" value={form.phone} onChange={set('phone')} readOnly={readonly} />
                </Labeled>
                <Labeled label="Department" icon="briefcase">
                  <span className="pf-select">
                    {form.department}
                    <Icon name="chevronDown" size={20} strokeWidth={2} />
                    <StyledSelect value={form.department} onChange={set('department')} disabled={readonly} aria-label="Department">
                      {DEPARTMENTS.map((d) => (
                        <option key={d}>{d}</option>
                      ))}
                    </StyledSelect>
                  </span>
                </Labeled>
                <Labeled label="Location" icon="pin">
                  <input value={form.location} onChange={set('location')} readOnly={readonly} />
                </Labeled>
              </div>
            </WsPanel>

            <div className="pf-row">
              <WsPanel icon="phone" title="Contact Details" delay={0.16}>
                <ul className="pf-contacts">
                  {contacts.map(([icon, key, value, tag]) => (
                    <li key={key}>
                      <Icon name={icon} size={26} strokeWidth={1.5} className="pf-contacts__icon" />
                      {contactEdit === key ? (
                        <input
                          className="pf-contacts__input"
                          autoFocus
                          value={draft}
                          aria-label={`Edit ${key}`}
                          onChange={(event) => setDraft(event.target.value)}
                          onBlur={() => saveContact(key)}
                          onKeyDown={(event) => {
                            if (event.key === 'Enter') saveContact(key)
                            if (event.key === 'Escape') setContactEdit(null)
                          }}
                        />
                      ) : (
                        <span className="pf-contacts__value">{value}</span>
                      )}
                      {tag && <span className="pf-primary">{tag}</span>}
                      <button
                        type="button"
                        className="pf-pencil"
                        aria-label={`Edit ${key}`}
                        onMouseDown={(event) => event.preventDefault()}
                        onClick={() => {
                          setDraft(value)
                          setContactEdit(key)
                        }}
                      >
                        <Icon name="pen" size={18} strokeWidth={1.8} />
                      </button>
                    </li>
                  ))}
                </ul>
              </WsPanel>

              <WsPanel icon="sliders" title="Account Preferences" delay={0.22}>
                <ul className="pf-prefs">
                  <li>
                    <Icon name="globe" size={28} strokeWidth={1.4} />
                    <strong>Language</strong>
                    <label className="pf-select pf-select--box">
                      {saved.language}
                      <Icon name="chevronDown" size={20} strokeWidth={2} />
                      <StyledSelect value={saved.language} onChange={(event) => (setSaved({ language: event.target.value }), setForm((f) => ({ ...f, language: event.target.value })), setToast('Language preference saved.'))} aria-label="Language">
                        {LANGUAGES.map((l) => (
                          <option key={l}>{l}</option>
                        ))}
                      </StyledSelect>
                    </label>
                  </li>
                  <li>
                    <Icon name="lightning" size={28} strokeWidth={1.4} />
                    <strong>Theme</strong>
                    <label className="pf-select pf-select--box">
                      {themeLabel}
                      <Icon name="chevronDown" size={20} strokeWidth={2} />
                      <StyledSelect
                        value={themeLabel}
                        onChange={event => { setTheme(['light', 'dark', 'system'][THEMES.indexOf(event.target.value)]); setToast('Theme saved on this device.') }}
                        aria-label="Theme"
                      >
                        {THEMES.map((t) => (
                          <option key={t}>{t}</option>
                        ))}
                      </StyledSelect>
                    </label>
                  </li>
                  <li>
                    <Icon name="bell" size={28} strokeWidth={1.4} />
                    <strong>Email Notifications</strong>
                    <Toggle checked={saved.emailNotify} onChange={(v) => (setSaved({ emailNotify: v }), setToast('Notification preference saved.'))} label="Email notifications" />
                  </li>
                  <li>
                    <Icon name="phone" size={28} strokeWidth={1.4} />
                    <strong>Push Notifications</strong>
                    <Toggle checked={saved.pushNotify} onChange={(v) => (setSaved({ pushNotify: v }), setToast('Notification preference saved.'))} label="Push notifications" />
                  </li>
                </ul>
              </WsPanel>
            </div>
          </div>
        </div>
      </div>

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
