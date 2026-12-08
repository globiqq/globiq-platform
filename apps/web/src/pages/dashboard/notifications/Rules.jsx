import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useMemo, useRef, useState } from 'react'

import Icon from '../../../components/common/Icon.jsx'
import { Toast } from '../workspace/wsParts.jsx'
import { DotsMenu } from '../support/supportParts.jsx'
import { FilterSelect, SearchField, StatTiles, TeamHead } from '../team/teamParts.jsx'

import { CHANNELS, RECIPIENTS, RULE_SEED_COUNT, SEVERITIES, TRIGGERS, notifActions, useNotif } from './notifData.js'

import './notif.css'

const BLANK = { id: '', name: '', trigger: 'Compliance issue', recipient: 'Trade Team', channel: 'Email', severity: 'High' }

function Select({ value, options, onChange, label, pill }) {
  return (
    <label className={`nt-bselect${pill ? ` nt-bselect--${pill}` : ''}`}>
      <span>{value}</span>
      <Icon name="chevronDown" size={18} strokeWidth={2.2} />
      <StyledSelect value={value} onChange={(event) => onChange(event.target.value)} aria-label={label}>
        {options.map((o) => (
          <option key={o}>{o}</option>
        ))}
      </StyledSelect>
    </label>
  )
}

// ------------------------------------------------------------
// Notifications -> Rules (list + IF / THEN builder)
// ------------------------------------------------------------
export default function Rules() {
  const { rules } = useNotif()
  const [query, setQuery] = useState('')
  const [trigger, setTrigger] = useState('All Triggers')
  const [recipient, setRecipient] = useState('All Recipients')
  const [channel, setChannel] = useState('All Channels')
  const [status, setStatus] = useState('All Statuses')
  const [draft, setDraft] = useState({ ...BLANK, id: 'new' })
  const [error, setError] = useState('')
  const [toast, setToast] = useState('')
  const nameInput = useRef(null)

  const list = useMemo(() => {
    const q = query.trim().toLowerCase()
    return rules.filter(
      (r) =>
        (trigger === 'All Triggers' || r.trigger === trigger) &&
        (recipient === 'All Recipients' || r.recipient === recipient) &&
        (channel === 'All Channels' || r.channel === channel) &&
        (status === 'All Statuses' || r.status === status) &&
        (!q || `${r.name} ${r.text} ${r.trigger}`.toLowerCase().includes(q)),
    )
  }, [rules, query, trigger, recipient, channel, status])

  const active = rules.filter((r) => r.status === 'Active').length
  const paused = rules.filter((r) => r.status === 'Paused').length
  const editing = draft.id !== 'new'

  const edit = (rule) => {
    setDraft({ id: rule.id, name: rule.name, text: rule.text, trigger: rule.trigger, recipient: rule.recipient, channel: rule.channel, severity: rule.severity })
    setError('')
    setToast(`Editing "${rule.name}".`)
  }

  const save = () => {
    const name = draft.name.trim() || `${draft.trigger} → ${draft.recipient}`
    if (rules.some((r) => r.id !== draft.id && r.name.toLowerCase() === name.toLowerCase())) return setError('A rule with this name already exists')
    setError('')
    notifActions.saveRule({ id: editing ? draft.id : `r${Date.now()}`, name, text: draft.text || `Notify ${draft.recipient} on ${draft.trigger.toLowerCase()}`, trigger: draft.trigger, recipient: draft.recipient, channel: draft.channel, severity: draft.severity })
    setToast(editing ? 'Rule updated.' : 'Rule saved and activated.')
    setDraft({ ...BLANK, id: 'new' })
  }

  return (
    <>
      <TeamHead height={173} overlay="bellshield" titleSize={40} subSize={18} titleA="Notification" titleB="Rules" text="Create and manage automated notification rules to stay informed about critical trade events." />

      <div className="ws-body tm-body">
        <StatTiles
          className="tm-stats--big"
          items={[
            ['Total Rules', 36 + (rules.length - RULE_SEED_COUNT.total), 'layers', 'green', { text: '+20%' }],
            ['Active Rules', 28 + (active - RULE_SEED_COUNT.active), 'mail', 'rose', { text: '+22%' }],
            ['Paused Rules', 8 + (paused - RULE_SEED_COUNT.paused), 'hourglass', 'gold', { text: '-11%', down: true }],
            ['Delivery Success', '99.2%', 'checkCircle', 'green', { text: '+0.6%' }],
          ]}
        />

        <div className="nt-rgrid">
          <section className="db-card nt-rules" style={{ '--d': '0.12s' }}>
            <header>
              <h3>
                <Icon name="list" size={26} strokeWidth={1.7} /> Notification Rules
              </h3>
              <button
                type="button"
                className="nt-new nt-new--maroon"
                onClick={() => {
                  setDraft({ ...BLANK, id: 'new' })
                  setError('')
                  nameInput.current?.focus()
                }}
              >
                <Icon name="plus" size={20} strokeWidth={2.4} /> New Rule
              </button>
            </header>
            <SearchField value={query} onChange={setQuery} placeholder="Search rules (e.g., shipment, document, compliance)" />
            <div className="nt-selects nt-selects--four">
              <FilterSelect label="" value={trigger} options={['All Triggers', ...TRIGGERS]} onChange={setTrigger} />
              <FilterSelect label="" value={recipient} options={['All Recipients', ...RECIPIENTS]} onChange={setRecipient} />
              <FilterSelect label="" value={channel} options={['All Channels', ...CHANNELS]} onChange={setChannel} />
              <FilterSelect label="" value={status} options={['All Statuses', 'Active', 'Paused']} onChange={setStatus} />
            </div>
            <div className="nt-rtable nt-table-scroll" role="region" aria-label="Notification rules, scroll horizontally to view all columns" tabIndex={0}>
              <table>
                <thead>
                  <tr>
                    <th>Rule Name</th>
                    <th>Trigger</th>
                    <th>Recipient</th>
                    <th>Channel</th>
                    <th>Status</th>
                    <th>Last Run</th>
                    <th />
                  </tr>
                </thead>
                <tbody>
                  {list.map((r) => (
                    <tr key={r.id} className={draft.id === r.id ? 'is-editing' : ''}>
                      <td>
                        <button type="button" className="nt-rname" onClick={() => edit(r)}>
                          <span className="nt-rname__icon">
                            <Icon name={r.icon || 'alert'} size={24} strokeWidth={1.5} />
                          </span>
                          <span>
                            <b>{r.name}</b>
                            <small>{r.text}</small>
                          </span>
                        </button>
                      </td>
                      <td>{r.trigger}</td>
                      <td>{r.recipient}</td>
                      <td>
                        <span className="nt-channel">
                          <Icon name={r.channel === 'Email' ? 'mail' : r.channel === 'Push' ? 'phone' : 'bell'} size={18} strokeWidth={1.6} /> {r.channel}
                        </span>
                      </td>
                      <td>
                        <span className={`nt-rstatus nt-rstatus--${r.status.toLowerCase()}`}>{r.status}</span>
                      </td>
                      <td>{r.last}</td>
                      <td>
                        <DotsMenu
                          vertical
                          label={`Options for ${r.name}`}
                          items={[
                            { label: 'Edit rule', onClick: () => edit(r) },
                            { label: r.status === 'Active' ? 'Pause rule' : 'Activate rule', onClick: () => (notifActions.toggleRule(r.id), setToast(`${r.name} ${r.status === 'Active' ? 'paused' : 'activated'}.`)) },
                            { label: 'Delete rule', danger: true, onClick: () => (notifActions.deleteRule(r.id), setToast(`${r.name} deleted.`)) },
                          ]}
                        />
                      </td>
                    </tr>
                  ))}
                  {list.length === 0 && (
                    <tr>
                      <td colSpan={7} className="ws-empty">
                        No rules match these filters.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </section>

          <section className="db-card nt-builder" style={{ '--d': '0.18s' }}>
            <h3>
              <Icon name="settings" size={28} strokeWidth={1.7} /> Rule Builder
            </h3>
            <p className="nt-builder__lead">Configure IF/THEN logic to automate notifications and alerts.</p>

            <label className={`nt-bname${error ? ' has-error' : ''}`}>
              <span>Rule name</span>
              <input ref={nameInput} value={draft.name} onChange={(event) => (setDraft({ ...draft, name: event.target.value }), setError(''))} placeholder={editing ? '' : 'e.g. Customs hold alert'} />
              {error && <em className="ws-error">{error}</em>}
            </label>

            <div className="nt-logic">
              <div className="nt-logic__if">
                <span className="nt-badge nt-badge--if">IF</span>
                <div className="nt-logic__fields">
                  <div className="nt-logic__two">
                    <Select value="Trigger" options={['Trigger']} onChange={() => {}} label="Condition field" />
                    <Select value="is" options={['is']} onChange={() => {}} label="Operator" />
                  </div>
                  <Select value={draft.trigger} options={TRIGGERS} onChange={(v) => setDraft({ ...draft, trigger: v })} label="Trigger" />
                </div>
              </div>
              <div className="nt-logic__then">
                <span className="nt-badge nt-badge--then">THEN</span>
                <dl>
                  <dt>Send notification to</dt>
                  <dd>
                    <Select value={draft.recipient} options={RECIPIENTS} onChange={(v) => setDraft({ ...draft, recipient: v })} label="Recipient" />
                  </dd>
                  <dt>Via channel</dt>
                  <dd>
                    <Select value={draft.channel} options={CHANNELS} onChange={(v) => setDraft({ ...draft, channel: v })} label="Channel" />
                  </dd>
                  <dt>With severity</dt>
                  <dd>
                    <Select value={draft.severity} options={SEVERITIES} onChange={(v) => setDraft({ ...draft, severity: v })} label="Severity" pill={draft.severity.toLowerCase()} />
                  </dd>
                </dl>
              </div>
            </div>

            <div className="nt-builder__actions">
              <button type="button" className="tm-btn tm-btn--solid nt-solid" onClick={save}>
                <Icon name="fileText" size={20} strokeWidth={1.7} /> {editing ? 'Update Rule' : 'Save Rule'}
              </button>
              <button type="button" className="tm-btn nt-outline" onClick={() => setToast(`Test notification sent to ${draft.recipient} via ${draft.channel}.`)}>
                <Icon name="play" size={20} strokeWidth={1.7} /> Test Rule
              </button>
              <button type="button" className="tm-btn nt-outline" onClick={() => (setDraft({ ...BLANK, id: 'new' }), setError(''))}>
                <Icon name="refresh" size={20} strokeWidth={1.8} /> Reset
              </button>
            </div>
          </section>
        </div>
      </div>

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
