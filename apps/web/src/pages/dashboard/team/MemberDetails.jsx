import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { Toast } from '../workspace/wsParts.jsx'
import { DotsMenu } from '../support/supportParts.jsx'

import { DEPARTMENTS, actions, useTeam } from './teamData.js'
import { Avatar, Card, Dialog, DialogField, RolePill, TeamHead, Timeline } from './teamParts.jsx'

import './team.css'

const MODULES = [
  ['agent', 'Document Agent', 'Search, analyze, and extract trade document information.', 'fileText', 'green'],
  ['workspace', 'Company Workspace', 'Access company documents, trade cases, and shared resources.', 'folder', 'rose'],
  ['cases', 'Trade Cases', 'Create, manage, and track trade cases.', 'users', 'violet'],
  ['sentinel', 'SentinelX', 'Receive alerts and view risk insights.', 'shieldPlus', 'gold'],
  ['admin', 'Administration (Limited)', 'Manage team members (non-admin) and view access details.', 'settings', 'blue'],
]
const EXTRA_TEAMS = [
  ['Compliance', 'scale'],
  ['Document Review', 'fileText'],
  ['Trade Analytics', 'barChart'],
  ['IT & Security', 'shieldCheck'],
]

// ------------------------------------------------------------
// Team Access -> Member Details
// ------------------------------------------------------------
export default function MemberDetails() {
  const { id = 'm2' } = useParams()
  const navigate = useNavigate()
  const { members, roles, permissions } = useTeam()
  const member = members.find((m) => m.id === id) || members[1]
  const [dialog, setDialog] = useState(null)
  const [toast, setToast] = useState('')
  const [draft, setDraft] = useState({})
  const first = member.name.split(' ')[0]
  const granted = (key) => (permissions[member.id] || {})[key] !== false
  const extra = EXTRA_TEAMS.filter(([name]) => name !== member.department.replace('Operations Support', 'x')).slice(0, 2)
  const teams = [
    [member.department, 'ship', 'rose', true],
    ...extra.map(([name, icon], i) => [name, icon, i ? 'gold' : 'violet', false]),
  ]
  const inactive = member.status === 'Inactive'

  const open = (kind) => {
    setDraft(kind === 'edit' ? { name: member.name, phone: member.phone, department: member.department, location: member.location } : { role: member.role })
    setDialog(kind)
  }

  const saveEdit = (event) => {
    event.preventDefault()
    if (!draft.name.trim()) return
    actions.updateMember(member.id, { name: draft.name.trim(), initials: draft.name.trim().split(' ').map((w) => w[0]).slice(0, 2).join('').toUpperCase(), phone: draft.phone, department: draft.department, location: draft.location })
    setDialog(null)
    setToast('Member details saved.')
  }

  const saveRole = (event) => {
    event.preventDefault()
    actions.updateMember(member.id, { role: draft.role })
    setDialog(null)
    setToast(`${first}'s role changed to ${draft.role}.`)
  }

  return (
    <>
      <TeamHead
        height={158}
        crumbs={[['Team Members', '/dashboard/team'], ['Member Details', '']]}
        titleSize={40}
        subSize={19}
        titleA="Member"
        titleB="Details"
        text="Review the user's profile, role, and access across Globiq."
      />

      <div className="ws-body tm-body">
        <section className="db-card tm-mhead" style={{ '--d': '0.06s' }}>
          <div className="tm-mhead__top">
            <Avatar name={member.name} initials={member.initials} size={100} tone="#e3efd0" />
            <div className="tm-mhead__who">
              <h3>{member.name}</h3>
              <p>
                <Icon name="mail" size={22} strokeWidth={1.5} /> {member.email}
              </p>
              <p>
                <Icon name="phone" size={22} strokeWidth={1.5} /> {member.phone}
              </p>
            </div>
            <div className="tm-mhead__cell">
              <Icon name="building" size={30} strokeWidth={1.4} />
              <span>
                <b>Department</b>
                <small>{member.department}</small>
              </span>
            </div>
            <div className="tm-mhead__cell">
              <Icon name="layers" size={30} strokeWidth={1.4} />
              <span>
                <b>Role</b>
                <RolePill role={member.role} />
              </span>
            </div>
            <div className="tm-mhead__cell">
              <Icon name={inactive ? 'xCircle' : 'checkCircle'} size={30} strokeWidth={1.4} />
              <span>
                <b>Status</b>
                <span className={`tm-status tm-status--${inactive ? 'grey' : 'green'}`}>
                  <i /> {member.status}
                </span>
              </span>
            </div>
            <DotsMenu
              label="More options"
              items={[
                { label: 'Copy email address', onClick: () => (navigator.clipboard?.writeText(member.email).catch(() => {}), setToast('Email address copied.')) },
                { label: 'Back to all members', onClick: () => navigate('/dashboard/team') },
              ]}
            />
          </div>
          <div className="tm-mhead__actions">
            <button type="button" className="tm-btn tm-btn--solid" onClick={() => open('edit')}>
              <Icon name="pen" size={22} strokeWidth={1.7} /> Edit Member
            </button>
            <button type="button" className="tm-btn tm-btn--outline tm-btn--neutral" onClick={() => open('role')}>
              <Icon name="layers" size={22} strokeWidth={1.6} /> Change Role
            </button>
            <button
              type="button"
              className="tm-btn tm-btn--outline"
              onClick={() => {
                actions.updateMember(member.id, { status: inactive ? 'Active' : 'Inactive' })
                setToast(`${first}'s access ${inactive ? 'restored' : 'deactivated'}.`)
              }}
            >
              <Icon name="xCircle" size={22} strokeWidth={1.6} /> {inactive ? 'Restore Access' : 'Deactivate Access'}
            </button>
          </div>
        </section>

        <div className="tm-mgrid">
          <div className="tm-mcol">
            <Card icon="layers" title="Access Permissions" sub={`Manage ${first}'s system access, modules, and capabilities.`} link={{ label: 'Manage Permissions', onClick: () => setToast('Click a status to grant or revoke access to a module.') }} delay={0.1} className="tm-perms">
              <ul>
                {MODULES.map(([key, name, text, icon, tone]) => (
                  <li key={key}>
                    <span className={`tm-mod tm-tone--${tone}`}>
                      <Icon name={icon} size={28} strokeWidth={1.5} />
                    </span>
                    <span className="tm-perms__text">
                      <b>{name}</b>
                      <small>{text}</small>
                    </span>
                    <button
                      type="button"
                      className={`tm-granted${granted(key) ? '' : ' is-off'}`}
                      aria-pressed={granted(key)}
                      onClick={() => {
                        actions.setMemberPermission(member.id, key, !granted(key))
                        setToast(`${name}: ${granted(key) ? 'access revoked' : 'access granted'}.`)
                      }}
                    >
                      <Icon name={granted(key) ? 'check' : 'x'} size={16} strokeWidth={3} /> {granted(key) ? 'Granted' : 'No access'}
                    </button>
                  </li>
                ))}
              </ul>
            </Card>

            <Card icon="mail" title="Contact Information" sub={`${first}'s contact and organizational information.`} delay={0.16} className="tm-contact">
              <ul>
                {[
                  ['mail', 'Email', member.email],
                  ['phone', 'Phone', member.phone],
                  ['pin', 'Department', member.department],
                  ['building', 'Location', member.location],
                ].map(([icon, label, value]) => (
                  <li key={label}>
                    <Icon name={icon} size={26} strokeWidth={1.4} />
                    <span>
                      <b>{label}</b>
                      <small>{value}</small>
                    </span>
                  </li>
                ))}
              </ul>
            </Card>
          </div>

          <div className="tm-mcol">
            <Card icon="users" title="Assigned Teams" sub={`Teams that ${first} is a member of and can access.`} link={{ label: 'Manage Teams', to: '/dashboard/team/teams' }} delay={0.12} className="tm-assigned">
              <ul>
                {teams.map(([name, icon, tone, primary]) => (
                  <li key={name}>
                    <span className={`tm-mod tm-mod--small tm-tone--${tone}`}>
                      <Icon name="users" size={24} strokeWidth={1.5} />
                    </span>
                    <b>{name}</b>
                    {primary && <span className="tm-pill tm-pill--green">Primary</span>}
                    <DotsMenu label={`Options for ${name}`} items={[{ label: 'Open team', onClick: () => navigate('/dashboard/team/teams') }]} />
                  </li>
                ))}
              </ul>
            </Card>

            <Card icon="activity" title="Recent Activity" link={{ label: 'View Full Activity', to: '/dashboard/team/audit' }} delay={0.18} className="tm-activity">
              <Timeline
                items={[
                  { title: 'Access permissions updated', text: 'Trade Cases access was granted.', time: 'Today, 11:02 AM' },
                  { title: 'Role confirmed', text: `Role "${member.role}" remains active.`, time: 'Today, 10:47 AM' },
                  { title: 'Added to team', text: 'Added to "Document Review" team.', time: 'Yesterday, 06:54 PM' },
                ]}
              />
            </Card>
          </div>
        </div>
      </div>

      {dialog === 'edit' && (
        <Dialog title="Edit Member" onClose={() => setDialog(null)}>
          <form className="tm-dform" onSubmit={saveEdit}>
            <DialogField label="Full name">
              <input value={draft.name} onChange={(event) => setDraft({ ...draft, name: event.target.value })} required />
            </DialogField>
            <DialogField label="Phone">
              <input value={draft.phone} onChange={(event) => setDraft({ ...draft, phone: event.target.value })} />
            </DialogField>
            <DialogField label="Department">
              <StyledSelect value={draft.department} onChange={(event) => setDraft({ ...draft, department: event.target.value })}>
                {DEPARTMENTS.map((d) => (
                  <option key={d}>{d}</option>
                ))}
              </StyledSelect>
            </DialogField>
            <DialogField label="Location">
              <input value={draft.location} onChange={(event) => setDraft({ ...draft, location: event.target.value })} />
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

      {dialog === 'role' && (
        <Dialog title="Change Role" onClose={() => setDialog(null)}>
          <form className="tm-dform" onSubmit={saveRole}>
            <DialogField label="Role">
              <StyledSelect value={draft.role} onChange={(event) => setDraft({ ...draft, role: event.target.value })}>
                {[...new Set([member.role, ...roles.map((r) => r.name), 'Trade Operations Lead'])].map((r) => (
                  <option key={r}>{r}</option>
                ))}
              </StyledSelect>
            </DialogField>
            <div className="tm-dform__actions">
              <button type="button" className="tm-btn tm-btn--outline tm-btn--neutral" onClick={() => setDialog(null)}>
                Cancel
              </button>
              <button type="submit" className="tm-btn tm-btn--solid">
                Change Role
              </button>
            </div>
          </form>
        </Dialog>
      )}

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
