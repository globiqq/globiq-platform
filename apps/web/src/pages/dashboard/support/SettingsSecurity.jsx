import { useEffect, useState } from 'react'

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
  const [fullLog, setFullLog] = useState(false)
  const [toast, setToast] = useState('')

  // Purge plaintext password values stored by older versions of this demo.
  // Browser storage is never an authentication authority.
  useEffect(() => {
    if (Object.prototype.hasOwnProperty.call(sec, 'password') && sec.password !== undefined) {
      setSec({ password: undefined })
    }
  }, [sec, setSec])

  const note = (message) => setToast(message)
  const toggle = (key, label) => (value) => {
    setSec({ [key]: value })
    note(`${label} ${value ? 'enabled' : 'disabled'}.`)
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
          <WsPanel icon="lock" title="Password Management" sub="Password changes require backend authentication and are unavailable in this demo." delay={0.08} className="sc-password">
            <span className="sc-label">Password</span>
            <div className="sc-pwrow">
              <span className="sc-pwfield">Password not available in this preview</span>
              <button type="button" className="sc-change" disabled title="Requires secure backend authentication">
                Change Password
              </button>
            </div>
            <p className="sc-changed">
              <Icon name="shieldCheck" size={24} strokeWidth={1.8} /> Demo only — no password is stored, displayed, or changed on this page.
            </p>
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
