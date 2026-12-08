import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useState } from 'react'

import Icon from '../../../components/common/Icon.jsx'
import { Toast } from '../workspace/wsParts.jsx'
import { Toggle } from '../support/supportParts.jsx'
import { Dialog, DialogField, StatTiles, TeamHead } from '../team/teamParts.jsx'

import { FREQUENCIES, PREF_CATEGORIES, notifActions, useNotif } from './notifData.js'

import './notif.css'

// ------------------------------------------------------------
// Notifications -> Preferences
// ------------------------------------------------------------
export default function Preferences() {
  const { prefs, muted, quiet } = useNotif()
  const [dialog, setDialog] = useState(null)
  const [draft, setDraft] = useState(quiet)
  const [toast, setToast] = useState('')

  const channelOn = (key) => Object.values(prefs).some((p) => p[key])
  const channels = [
    ['email', 'Email', 'Receive notifications in your registered email.', 'mail'],
    ['inApp', 'In-App', 'Get real-time notifications inside Globiq.', 'laptop'],
    ['push', 'Push', 'Receive instant alerts on your mobile device.', 'phone'],
  ]
  const active = channels.filter(([key]) => channelOn(key)).length
  const total = PREF_CATEGORIES.length

  const set = (id, patch) => notifActions.setPref(id, patch)
  const saveQuiet = (event) => {
    event.preventDefault()
    notifActions.setQuiet(draft)
    setDialog(null)
    setToast(draft.on ? `Quiet hours set: ${draft.from} – ${draft.to}.` : 'Quiet hours are off.')
  }

  const actions = [
    ['moon', 'Set Quiet Hours', 'Pause non-critical notifications during specific hours.', 'green', () => (setDraft(quiet), setDialog('quiet'))],
    ['bell', muted ? 'Unmute All Notifications' : 'Mute All Notifications', muted ? 'Notifications are paused. Restore your saved defaults.' : 'Temporarily stop all notifications across channels.', 'rose', () => (notifActions.muteAll(!muted), setToast(muted ? 'Notifications restored to your defaults.' : 'All notifications muted.'))],
    ['sliders', 'Delivery Options', 'Manage real-time vs. digest delivery and other defaults.', 'green', () => setDialog('delivery')],
  ]

  return (
    <>
      <TeamHead height={180} overlay="bellshield" titleSize={40} subSize={18} titleA="Notification" titleB="Preferences" text="Customize how and when you receive notifications across trade, documents, security, and compliance." />

      <div className="ws-body tm-body">
        <div className="tm-stats nt-pstats">
          <article className="db-card tm-stat" style={{ '--d': '0.05s' }}>
            <span className="tm-stat__icon tm-tone--green">
              <Icon name="mail" size={30} strokeWidth={1.5} />
            </span>
            <span className="tm-stat__text">
              <small>Active Channels</small>
              <strong>
                {active} / 3
              </strong>
            </span>
            <em className="tm-trend">
              <Icon name="trendUp" size={16} strokeWidth={2.2} /> {Math.round((active / 3) * 100)}%
            </em>
          </article>
          <article className="db-card tm-stat" style={{ '--d': '0.1s' }}>
            <span className="tm-stat__icon tm-tone--rose">
              <Icon name="layers" size={30} strokeWidth={1.5} />
            </span>
            <span className="tm-stat__text">
              <small>Notification Categories</small>
              <strong>{total}</strong>
            </span>
            <em className="tm-trend">
              <Icon name="trendUp" size={16} strokeWidth={2.2} /> 0%
            </em>
          </article>
          <article className="db-card tm-stat" style={{ '--d': '0.15s' }}>
            <span className="tm-stat__icon tm-tone--gold">
              <Icon name="bell" size={30} strokeWidth={1.5} />
            </span>
            <span className="tm-stat__text">
              <small>Delivery Types</small>
              <strong className="nt-pill-value">{Object.values(prefs).some((p) => p.freq !== 'Real-time') ? 'Real-time & Scheduled' : 'Real-time'}</strong>
            </span>
          </article>
          <article className="db-card tm-stat" style={{ '--d': '0.2s' }}>
            <span className="tm-stat__icon tm-tone--green">
              <Icon name="checkCircle" size={30} strokeWidth={1.5} />
            </span>
            <span className="tm-stat__text">
              <small>Overall Status</small>
              <strong className="nt-pill-value">{muted ? 'Muted' : active === 0 ? 'Off' : 'Configured'}</strong>
            </span>
          </article>
        </div>

        <div className="nt-pgrid">
          <section className="db-card nt-ptable" style={{ '--d': '0.16s' }}>
            <h3>
              <Icon name="settings" size={26} strokeWidth={1.7} /> Notification Settings by Category
            </h3>
            <table role="table" aria-label="Notification settings by category">
              <thead>
                <tr>
                  <th>Category</th>
                  <th>
                    <Icon name="mail" size={22} strokeWidth={1.6} /> Email
                  </th>
                  <th>
                    <Icon name="laptop" size={22} strokeWidth={1.6} /> In-App
                  </th>
                  <th>
                    <Icon name="phone" size={22} strokeWidth={1.6} /> Push
                  </th>
                  <th>Frequency</th>
                </tr>
              </thead>
              <tbody>
                {PREF_CATEGORIES.map((c) => (
                  <tr key={c.id}>
                    <td>
                      <span className="nt-cat">
                        <span className={`nt-cat__icon nt-tone--${c.tone}`}>
                          <Icon name={c.icon} size={24} strokeWidth={1.5} />
                        </span>
                        <span>
                          <b>{c.name}</b>
                          <small>{c.text}</small>
                        </span>
                      </span>
                    </td>
                    {[
                      ['email', 'Email'],
                      ['inApp', 'In-App'],
                      ['push', 'Push'],
                    ].map(([key, label]) => (
                      <td key={key} data-label={label}>
                        <Toggle checked={prefs[c.id][key]} onChange={(v) => set(c.id, { [key]: v })} label={`${c.name} ${label}`} />
                      </td>
                    ))}
                    <td data-label="Frequency">
                      <label className="nt-freq">
                        {prefs[c.id].freq}
                        <Icon name="chevronDown" size={16} strokeWidth={2.2} />
                        <StyledSelect value={prefs[c.id].freq} onChange={(event) => set(c.id, { freq: event.target.value })} aria-label={`${c.name} frequency`}>
                          {FREQUENCIES.map((f) => (
                            <option key={f}>{f}</option>
                          ))}
                        </StyledSelect>
                      </label>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </section>

          <aside className="nt-pside">
            <section className="db-card nt-channels" style={{ '--d': '0.2s' }}>
              <h3>
                <Icon name="share" size={26} strokeWidth={1.7} /> Notification Channels
              </h3>
              <ul>
                {channels.map(([key, name, text, icon]) => (
                  <li key={key}>
                    <span className="nt-channels__icon">
                      <Icon name={icon} size={28} strokeWidth={1.5} />
                    </span>
                    <span>
                      <b>{name}</b>
                      <small>{text}</small>
                    </span>
                    <span className={`nt-state ${channelOn(key) ? 'nt-state--active' : 'nt-state--off'}`}>{channelOn(key) ? 'Active' : 'Off'}</span>
                  </li>
                ))}
              </ul>
            </section>

            <section className="db-card nt-quick" style={{ '--d': '0.24s' }}>
              <h3>
                <Icon name="lightning" size={26} strokeWidth={1.7} /> Quick Actions
              </h3>
              <ul>
                {actions.map(([icon, title, text, tone, onClick]) => (
                  <li key={title}>
                    <button type="button" onClick={onClick}>
                      <span className={`nt-quick__icon nt-tone--${tone}`}>
                        <Icon name={icon === 'moon' ? 'clock' : icon} size={26} strokeWidth={1.5} />
                      </span>
                      <span>
                        <b>{title}</b>
                        <small>{text}</small>
                      </span>
                      <span className="nt-quick__go">
                        <Icon name="arrowRight" size={20} strokeWidth={2.2} />
                      </span>
                    </button>
                  </li>
                ))}
              </ul>
            </section>
          </aside>
        </div>
      </div>

      {dialog === 'quiet' && (
        <Dialog title="Quiet Hours" onClose={() => setDialog(null)}>
          <form className="tm-dform" onSubmit={saveQuiet}>
            <label className="nt-switchrow">
              <span>Pause non-critical notifications</span>
              <Toggle checked={draft.on} onChange={(on) => setDraft({ ...draft, on })} label="Quiet hours" />
            </label>
            <DialogField label="From">
              <StyledSelect value={draft.from} onChange={(event) => setDraft({ ...draft, from: event.target.value })}>
                {['8:00 PM', '9:00 PM', '10:00 PM', '11:00 PM'].map((t) => (
                  <option key={t}>{t}</option>
                ))}
              </StyledSelect>
            </DialogField>
            <DialogField label="To">
              <StyledSelect value={draft.to} onChange={(event) => setDraft({ ...draft, to: event.target.value })}>
                {['6:00 AM', '7:00 AM', '8:00 AM', '9:00 AM'].map((t) => (
                  <option key={t}>{t}</option>
                ))}
              </StyledSelect>
            </DialogField>
            <div className="tm-dform__actions">
              <button type="button" className="tm-btn tm-btn--outline tm-btn--neutral" onClick={() => setDialog(null)}>
                Cancel
              </button>
              <button type="submit" className="tm-btn tm-btn--solid">
                Save
              </button>
            </div>
          </form>
        </Dialog>
      )}

      {dialog === 'delivery' && (
        <Dialog title="Delivery Options" onClose={() => setDialog(null)}>
          <div className="tm-dform">
            <p className="nt-dialog-text">Choose one delivery mode for every category. You can still fine-tune each category in the table.</p>
            {['Real-time', 'Daily Digest', 'Weekly Digest'].map((mode) => (
              <button
                key={mode}
                type="button"
                className="tm-btn tm-btn--outline tm-btn--neutral nt-delivery"
                onClick={() => {
                  PREF_CATEGORIES.forEach((c) => set(c.id, { freq: mode }))
                  setDialog(null)
                  setToast(`All categories now use ${mode}.`)
                }}
              >
                {mode}
              </button>
            ))}
          </div>
        </Dialog>
      )}

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
