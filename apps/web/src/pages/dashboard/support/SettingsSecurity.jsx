import { useState } from 'react'

import Icon from '../../../components/common/Icon.jsx'
import { Toast, WsHead, WsPanel } from '../workspace/wsParts.jsx'

import { ACTIVITY, OLDER_ACTIVITY, SECURITY_DEFAULT, SESSIONS } from './settingsData.js'
import { DotsMenu, PillSelect, Toggle, usePersist } from './supportParts.jsx'

import './support.css'
import './settings.css'

const TIMEOUTS = ['15 Minutes', '30 Minutes', '1 Hour', '4 Hours']

// ------------------------------------------------------------
// Settings -> Account & Security
// ------------------------------------------------------------
export default function SettingsSecurity() {
  const [sec, setSec] = usePersist('globiq-security', SECURITY_DEFAULT)
  const [sessions, setSessions] = useState(SESSIONS)
  const [reveal, setReveal] = useState(false)
  const [changing, setChanging] = useState(false)
  const [pw, setPw] = useState({ current: '', next: '', confirm: '' })
  const [errors, setErrors] = useState({})
  const [fullLog, setFullLog] = useState(false)
  const [toast, setToast] = useState('')

  const note = (message) => setToast(message)
  const toggle = (key, label) => (value) => {
    setSec({ [key]: value })
    note(`${label} ${value ? 'enabled' : 'disabled'}.`)
  }

  const submitPassword = (event) => {
    event.preventDefault()
    const next = {}
    if (pw.current !== sec.password) next.current = 'Current password is not correct'
    if (pw.next.length < 8 || !/\d/.test(pw.next) || !/[A-Za-z]/.test(pw.next)) next.next = 'Use at least 8 characters with letters and a number'
    if (pw.confirm !== pw.next) next.confirm = 'Passwords do not match'
    setErrors(next)
    if (Object.keys(next).length) return
    setSec({ password: pw.next, changed: 'Just now' })
    setPw({ current: '', next: '', confirm: '' })
    setChanging(false)
    note('Password changed.')
  }

  const signOut = (id) => {
    setSessions((list) => list.filter((s) => s.id !== id))
    note('Device signed out.')
  }

  const log = fullLog ? [...ACTIVITY, ...OLDER_ACTIVITY] : ACTIVITY

  return (
    <>
      <WsHead titleSize={40} subSize={18.3} subWidth={540} className="ws-head--settings" headHeight={137} overlay="shield" icon="shieldCheck" titleA="Account &" titleB="Security" text="Manage your account, password, authentication, and security preferences to keep your Globiq account safe." />

      <div className="ws-body">
        <div className="sc-grid">
          <WsPanel icon="lock" title="Password Management" sub="Update your password regularly to keep your account secure." delay={0.08} className="sc-password">
            {changing ? (
              <form className="sc-pwform" onSubmit={submitPassword} noValidate>
                {[
                  ['current', 'Current password'],
                  ['next', 'New password'],
                  ['confirm', 'Confirm new password'],
                ].map(([key, label]) => (
                  <label key={key} className={errors[key] ? 'has-error' : ''}>
                    <span>{label}</span>
                    <input type="password" autoComplete={key === 'current' ? 'current-password' : 'new-password'} value={pw[key]} onChange={(event) => (setPw({ ...pw, [key]: event.target.value }), setErrors({ ...errors, [key]: undefined }))} />
                    {errors[key] && <em className="ws-error">{errors[key]}</em>}
                  </label>
                ))}
                <span className="sc-pwform__actions">
                  <button type="button" className="pf-btn" onClick={() => (setChanging(false), setErrors({}))}>
                    Cancel
                  </button>
                  <button type="submit" className="sc-change">
                    Update Password
                  </button>
                </span>
              </form>
            ) : (
              <>
                <span className="sc-label">Password</span>
                <div className="sc-pwrow">
                  <span className="sc-pwfield">
                    <span>{reveal ? sec.password : '•'.repeat(sec.password.length + 2)}</span>
                    <button type="button" aria-label={reveal ? 'Hide password' : 'Show password'} aria-pressed={reveal} onClick={() => setReveal(!reveal)}>
                      <Icon name="eye" size={22} strokeWidth={1.6} />
                    </button>
                  </span>
                  <button type="button" className="sc-change" onClick={() => setChanging(true)}>
                    Change Password
                  </button>
                </div>
                <p className="sc-changed">
                  <Icon name="checkCircle" size={26} strokeWidth={1.8} /> Last changed: {sec.changed}
                </p>
              </>
            )}
          </WsPanel>

          <WsPanel icon="shieldCheck" title="Two-Factor Authentication (2FA)" sub="Add an extra layer of security to your account." delay={0.12} className="sc-2fa">
            <div className={`sc-2fa__box${sec.twofa ? '' : ' is-off'}`}>
              <span className="sc-2fa__icon">
                <Icon name="phone" size={30} strokeWidth={1.5} />
              </span>
              <span>
                <strong>{sec.twofa ? '2FA is Enabled' : '2FA is Disabled'}</strong>
                <small>{sec.twofa ? 'Your account is protected with two-factor authentication.' : 'Turn it on to protect your account with a second step.'}</small>
              </span>
              <Toggle checked={sec.twofa} onChange={toggle('twofa', 'Two-factor authentication')} label="Two-factor authentication" />
            </div>
            <div className="sc-method">
              <strong>Authentication Method</strong>
              <span>
                <Icon name="grid" size={24} strokeWidth={1.5} /> Authenticator App (TOTP)
              </span>
              <button type="button" className="pf-btn pf-btn--round" onClick={() => note('Your authenticator app is linked to this account.')}>
                <Icon name="settings" size={20} strokeWidth={1.7} /> Manage 2FA
              </button>
            </div>
          </WsPanel>

          <WsPanel
            icon="laptop"
            title="Active Sessions"
            sub="Devices currently signed in to your Globiq account."
            delay={0.16}
            className="sc-sessions"
            action={
              <button
                type="button"
                className="ws-more-link ws-more-link--inline"
                onClick={() => {
                  setSessions((list) => list.filter((s) => s.current))
                  note('Signed out of all other devices.')
                }}
              >
                Sign Out All <Icon name="arrowRight" size={16} strokeWidth={2.4} />
              </button>
            }
          >
            <ul className="sc-list">
              {sessions.map((s) => (
                <li key={s.id}>
                  <span className="sc-device">
                    <Icon name={s.icon} size={28} strokeWidth={1.4} />
                  </span>
                  <span className="sc-list__text">
                    <strong>{s.device}</strong>
                    <small>{s.place}</small>
                  </span>
                  <span className="sc-active">Active</span>
                  <DotsMenu vertical label={`Options for ${s.device}`} items={[{ label: s.current ? 'Current session' : 'Sign out this device', disabled: s.current, danger: true, onClick: () => signOut(s.id) }]} />
                </li>
              ))}
            </ul>
          </WsPanel>

          <WsPanel icon="shieldCheck" title="Account Protection" sub="Configure additional security controls for your account." delay={0.2} className="sc-protect">
            <ul className="sc-rows">
              <li>
                <Icon name="key" size={30} strokeWidth={1.4} />
                <span>
                  <strong>Login Alerts</strong>
                  <small>Get notified when a new device signs in.</small>
                </span>
                <Toggle checked={sec.loginAlerts} onChange={toggle('loginAlerts', 'Login alerts')} label="Login alerts" />
              </li>
              <li>
                <Icon name="users" size={30} strokeWidth={1.4} />
                <span>
                  <strong>Suspicious Activity Detection</strong>
                  <small>Automatically flag unusual login attempts.</small>
                </span>
                <Toggle checked={sec.suspicious} onChange={toggle('suspicious', 'Suspicious activity detection')} label="Suspicious activity detection" />
              </li>
              <li>
                <Icon name="pin" size={30} strokeWidth={1.4} />
                <span>
                  <strong>Login Location Verification</strong>
                  <small>Confirm sign-ins from new locations.</small>
                </span>
                <Toggle checked={sec.locationCheck} onChange={toggle('locationCheck', 'Login location verification')} label="Login location verification" />
              </li>
              <li>
                <Icon name="clock" size={30} strokeWidth={1.4} />
                <span>
                  <strong>Auto Logout</strong>
                  <small>Automatically sign out after inactivity.</small>
                </span>
                <PillSelect value={sec.autoLogout} options={TIMEOUTS} onChange={(v) => (setSec({ autoLogout: v }), note('Auto logout updated.'))} label="Auto logout" className="sc-select" />
              </li>
            </ul>
          </WsPanel>
        </div>

        <WsPanel
          icon="list"
          title="Security Activity"
          sub="Recent security-related actions on your account."
          delay={0.24}
          className="sc-activity"
          action={
            <button type="button" className="ws-more-link ws-more-link--inline" onClick={() => setFullLog(!fullLog)}>
              {fullLog ? 'Show Less' : 'View Full Log'} <Icon name="arrowRight" size={16} strokeWidth={2.4} />
            </button>
          }
        >
          <ul className="sc-log">
            {log.map((item, index) => (
              <li key={`${item.title}-${index}`}>
                <span className={`sc-log__icon sc-log__icon--${item.tone}`}>
                  <Icon name={item.icon} size={26} strokeWidth={1.5} />
                </span>
                <span>
                  <strong>{item.title}</strong>
                  <small>{item.text}</small>
                  <small>{item.time}</small>
                </span>
              </li>
            ))}
          </ul>
        </WsPanel>
      </div>

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
