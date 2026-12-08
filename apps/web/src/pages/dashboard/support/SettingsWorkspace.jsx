import { useState } from 'react'
import { Link } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { Toast, WsHead, WsPanel } from '../workspace/wsParts.jsx'

import { MEMBERS, ROLES, USAGE, WORKSPACE_DEFAULT } from './settingsData.js'
import { DotsMenu, PillSelect, Ring, Toggle, usePersist } from './supportParts.jsx'

import './support.css'
import './settings.css'

const roleTone = (role) => (role === 'Workspace Admin' ? 'rose' : role === 'Trade Manager' ? 'gold' : role === 'Document Specialist' ? 'green' : 'sand')
const ORG_ROWS = [
  ['orgName', 'Workspace Name', 'briefcase'],
  ['orgType', 'Organization Type', 'fileText'],
  ['industry', 'Industry', 'building'],
  ['country', 'Country / Region', 'pin'],
  ['website', 'Website', 'globe'],
]

// ------------------------------------------------------------
// Settings -> Workspace Settings
// ------------------------------------------------------------
export default function SettingsWorkspace() {
  const [ws, setWs] = usePersist('globiq-workspace', WORKSPACE_DEFAULT)
  const [members, setMembers] = useState(MEMBERS)
  const [editHead, setEditHead] = useState(false)
  const [head, setHead] = useState({ name: ws.name, desc: ws.desc })
  const [editOrg, setEditOrg] = useState(false)
  const [org, setOrg] = useState(ws)
  const [toast, setToast] = useState('')
  const note = (message) => setToast(message)

  const saveHead = () => {
    if (!head.name.trim()) return note('Workspace name is required.')
    setWs({ name: head.name.trim(), desc: head.desc.trim() })
    setEditHead(false)
    note('Workspace updated.')
  }

  const saveOrg = () => {
    if (!org.orgName.trim()) return note('Workspace name is required.')
    setWs({ orgName: org.orgName, orgType: org.orgType, industry: org.industry, country: org.country, website: org.website })
    setEditOrg(false)
    note('Organization details saved.')
  }

  const setRole = (name, role) => {
    setMembers((list) => list.map((m) => (m.name === name ? { ...m, role } : m)))
    note(`${name} is now ${role}.`)
  }
  const setActive = (name, active) => {
    setMembers((list) => list.map((m) => (m.name === name ? { ...m, active } : m)))
    note(`${name} ${active ? 'activated' : 'deactivated'}.`)
  }

  return (
    <>
      <WsHead titleSize={41} subSize={18.6} subWidth={640} className="ws-head--settings" headHeight={101} iconLeft="settings" titleA="Workspace" titleB="Settings" text="Manage your company workspace, members, permissions, and preferences." />

      <div className="ws-body">
        <section className="db-card wk-top" style={{ '--d': '0.06s' }}>
          <span className="wk-top__logo">
            <Icon name="building" size={52} strokeWidth={1.3} />
          </span>
          <div className="wk-top__text">
            {editHead ? (
              <>
                <input aria-label="Workspace name" value={head.name} onChange={(event) => setHead({ ...head, name: event.target.value })} />
                <input aria-label="Workspace description" value={head.desc} onChange={(event) => setHead({ ...head, desc: event.target.value })} />
              </>
            ) : (
              <>
                <h3>
                  {ws.name} <Icon name="shieldCheck" size={30} strokeWidth={1.7} className="wk-verified" />
                </h3>
                <p>{ws.desc}</p>
              </>
            )}
          </div>
          <ul className="wk-stats">
            {[
              ['users', '24', 'Members'],
              ['layers', '6', 'Teams'],
              ['folder', '312', 'Trade Cases'],
              ['fileText', '1,248', 'Documents'],
            ].map(([icon, value, label]) => (
              <li key={label}>
                <Icon name={icon} size={38} strokeWidth={1.4} />
                <span>
                  <strong>{value}</strong>
                  <small>{label}</small>
                </span>
              </li>
            ))}
          </ul>
          {editHead ? (
            <span className="pf-edit-actions">
              <button type="button" className="pf-btn" onClick={() => (setEditHead(false), setHead({ name: ws.name, desc: ws.desc }))}>
                Cancel
              </button>
              <button type="button" className="pf-btn pf-btn--solid" onClick={saveHead}>
                <Icon name="check" size={18} strokeWidth={2.4} /> Save
              </button>
            </span>
          ) : (
            <button type="button" className="pf-btn pf-btn--round wk-edit" onClick={() => (setHead({ name: ws.name, desc: ws.desc }), setEditHead(true))}>
              <Icon name="pen" size={20} strokeWidth={1.8} /> Edit Workspace
            </button>
          )}
        </section>

        <div className="wk-grid">
          <WsPanel
            icon="building"
            title="Organization Details"
            delay={0.1}
            action={
              editOrg ? (
                <span className="pf-edit-actions">
                  <button type="button" className="ws-more-link" onClick={() => (setEditOrg(false), setOrg(ws))}>
                    Cancel
                  </button>
                  <button type="button" className="ws-more-link ws-more-link--inline" onClick={saveOrg}>
                    Save <Icon name="check" size={16} strokeWidth={2.6} />
                  </button>
                </span>
              ) : (
                <button type="button" className="ws-more-link ws-more-link--inline" onClick={() => (setOrg(ws), setEditOrg(true))}>
                  Edit <Icon name="arrowRight" size={16} strokeWidth={2.4} />
                </button>
              )
            }
          >
            <dl className="wk-org">
              {ORG_ROWS.map(([key, label, icon]) => (
                <div key={key}>
                  <dt>
                    <Icon name={icon} size={26} strokeWidth={1.4} /> {label}
                  </dt>
                  <dd>
                    {editOrg ? (
                      <input aria-label={label} value={org[key]} onChange={(event) => setOrg({ ...org, [key]: event.target.value })} />
                    ) : key === 'website' ? (
                      <a href={`https://${ws.website}`} target="_blank" rel="noreferrer">
                        {ws.website} <Icon name="external" size={16} strokeWidth={1.8} />
                      </a>
                    ) : (
                      ws[key]
                    )}
                  </dd>
                </div>
              ))}
            </dl>
          </WsPanel>

          <WsPanel
            icon="users"
            title="Member Permissions"
            delay={0.14}
            action={
              <Link to="/dashboard/team" className="ws-more-link ws-more-link--inline">
                Manage Members <Icon name="arrowRight" size={16} strokeWidth={2.4} />
              </Link>
            }
          >
            <div className="settings-table-scroll" role="region" aria-label="Workspace member permissions, scroll horizontally to view all columns" tabIndex={0}>
            <table className="wk-table">
              <thead>
                <tr>
                  <th>Member</th>
                  <th>Role</th>
                  <th>Permissions</th>
                  <th>Status</th>
                  <th />
                </tr>
              </thead>
              <tbody>
                {members.map((m) => (
                  <tr key={m.name} className={m.active ? '' : 'is-off'}>
                    <td>
                      <span className="wk-member">
                        <span className="wk-member__ava">{m.initials}</span>
                        <span>
                          <b>{m.name}</b>
                          <small>{m.email}</small>
                        </span>
                      </span>
                    </td>
                    <td>
                      <span className={`wk-role wk-role--${roleTone(m.role)}`}>{m.role}</span>
                    </td>
                    <td>{m.perms}</td>
                    <td>
                      <span className={`wk-status${m.active ? '' : ' is-off'}`}>{m.active ? 'Active' : 'Inactive'}</span>
                    </td>
                    <td>
                      <DotsMenu
                        vertical
                        label={`Options for ${m.name}`}
                        items={[
                          ...ROLES.filter((r) => r !== m.role).map((r) => ({ label: `Make ${r}`, onClick: () => setRole(m.name, r) })),
                          { label: m.active ? 'Deactivate' : 'Activate', danger: m.active, onClick: () => setActive(m.name, !m.active) },
                        ]}
                      />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            </div>
          </WsPanel>

          <WsPanel icon="settings" title="Workspace Preferences" delay={0.18}>
            <ul className="wk-prefs">
              <li>
                <Icon name="bell" size={30} strokeWidth={1.4} />
                <span>
                  <strong>Case & Document Notifications</strong>
                  <small>Receive updates on trade cases and documents</small>
                </span>
                <Toggle checked={ws.notify} onChange={(v) => (setWs({ notify: v }), note('Preference saved.'))} label="Case and document notifications" />
              </li>
              <li>
                <Icon name="users" size={30} strokeWidth={1.4} />
                <span>
                  <strong>Auto-Assign New Cases</strong>
                  <small>Automatically assign cases to the relevant team</small>
                </span>
                <Toggle checked={ws.autoAssign} onChange={(v) => (setWs({ autoAssign: v }), note('Preference saved.'))} label="Auto-assign new cases" />
              </li>
              <li>
                <Icon name="folder" size={30} strokeWidth={1.4} />
                <span>
                  <strong>Default Document Language</strong>
                </span>
                <PillSelect value={ws.docLanguage} options={['English', 'Arabic', 'French', 'German']} onChange={(v) => (setWs({ docLanguage: v }), note('Preference saved.'))} label="Default document language" className="wk-select" />
              </li>
              <li>
                <Icon name="clock" size={30} strokeWidth={1.4} />
                <span>
                  <strong>Case Review SLA</strong>
                  <small>Default review time for new cases</small>
                </span>
                <PillSelect value={ws.sla} options={['24 Hours', '48 Hours', '72 Hours', '5 Days']} onChange={(v) => (setWs({ sla: v }), note('Preference saved.'))} label="Case review SLA" className="wk-select" />
              </li>
            </ul>
          </WsPanel>

          <WsPanel
            icon="layers"
            title="Workspace Usage & Limits"
            delay={0.22}
            action={
              <button type="button" className="ws-more-link ws-more-link--inline" onClick={() => note('Plan changes are handled by your account manager.')}>
                Upgrade Plan <Icon name="arrowRight" size={16} strokeWidth={2.4} />
              </button>
            }
          >
            <div className="wk-usage">
              <Ring value={68} size={168} stroke={16} label="68% used">
                <strong>68%</strong>
                <small>Used</small>
              </Ring>
              <ul>
                {USAGE.map(([label, icon, used, total, text], index) => (
                  <li key={label}>
                    <Icon name={icon} size={26} strokeWidth={1.4} />
                    <span>{label}</span>
                    <span className="wk-bar">
                      <i style={{ width: `${(used / total) * 100}%`, '--d': `${0.4 + index * 0.1}s` }} />
                    </span>
                    <b>{text}</b>
                  </li>
                ))}
              </ul>
            </div>
          </WsPanel>
        </div>
      </div>

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
