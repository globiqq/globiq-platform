import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { DotsMenu } from '../support/supportParts.jsx'

import { DEPARTMENTS, actions, useTeam } from './teamData.js'
import { Card, TeamHead } from './teamParts.jsx'

import './team.css'

const ROLE_OPTIONS = [
  ['Trade Manager', 'users', 'rose'],
  ['Trade Specialist', 'tag', 'green'],
  ['Compliance Analyst', 'shieldCheck', 'gold'],
  ['Document Reviewer', 'fileText', 'rose'],
  ['Data Analyst', 'barChart', 'violet'],
  ['System Administrator', 'settings', 'green'],
]

const PREVIEW = {
  'Trade Manager': ['View and manage trade cases', 'Access company documents and invoices', 'Use Intelligent Search and Document Agent', 'Assign and review trade cases', 'Collaborate with team members', 'View trade case analytics', 'Invite team members (based on policy)', 'Request and manage access roles', 'View team activity and audit log'],
  'Trade Specialist': ['View and manage trade cases', 'Upload and edit trade documents', 'Use Intelligent Search and Document Agent', 'Comment on trade cases', 'Collaborate with team members', 'View shipment status', 'Request access roles', 'View own activity', 'Export case summaries'],
  'Compliance Analyst': ['Review compliance checks', 'Access sanctions and policy data', 'Use SentinelX analysis', 'Approve or flag documents', 'Collaborate with team members', 'View compliance analytics', 'Request access roles', 'View audit log', 'Export compliance reports'],
  'Document Reviewer': ['Review and validate documents', 'Annotate trade documents', 'Use Document Agent', 'Approve or reject documents', 'Collaborate with team members', 'View review history', 'Request access roles', 'View own activity', 'Export review results'],
  'Data Analyst': ['View trade analytics', 'Build and export reports', 'Use Intelligent Search', 'Access shared datasets', 'Collaborate with team members', 'View dashboards', 'Request access roles', 'View own activity', 'Schedule report exports'],
  'System Administrator': ['Manage system settings', 'Manage users and roles', 'Configure integrations', 'Review audit log', 'Approve access requests', 'Manage security policies', 'Invite team members', 'View all trade cases', 'Export system reports'],
}

// ------------------------------------------------------------
// Team Access -> Invite Member
// ------------------------------------------------------------
export default function InviteMember() {
  const navigate = useNavigate()
  const { members, invites, roles } = useTeam()
  const [form, setForm] = useState({ name: '', email: '', department: '', role: 'Trade Manager', note: '' })
  const [errors, setErrors] = useState({})
  const set = (key) => (value) => {
    setForm((f) => ({ ...f, [key]: value }))
    setErrors((e) => ({ ...e, [key]: undefined }))
  }

  const send = (event) => {
    event.preventDefault()
    const next = {}
    if (!form.name.trim()) next.name = 'Enter the full name'
    if (!/^\S+@\S+\.\S+$/.test(form.email)) next.email = 'Enter a valid work email'
    else if (members.some((m) => m.email === form.email.trim().toLowerCase()) || invites.some((i) => i.email === form.email.trim().toLowerCase())) next.email = 'This email already has access or an invite'
    if (!form.department) next.department = 'Choose a department'
    if (!form.role) next.role = 'Choose a role'
    setErrors(next)
    if (Object.keys(next).length) {
      document.querySelector('.tm-iform .has-error input, .tm-iform .has-error select')?.focus()
      return
    }
    actions.invite({ name: form.name.trim(), email: form.email.trim().toLowerCase(), department: form.department, role: form.role, note: form.note.trim() })
    navigate('/dashboard/team', { state: { invited: form.name.trim() } })
  }

  const preview = PREVIEW[form.role] || PREVIEW['Trade Manager']
  const roleNames = [...new Set([...ROLE_OPTIONS.map(([n]) => n), ...roles.map((r) => r.name)])]

  return (
    <>
      <TeamHead height={156} crumbs={[['Team Access', '/dashboard/team'], ['Invite Member', '']]} noHome titleSize={42} subSize={19} titleA="Invite" titleB="Member" text="Add a new teammate to your organization and assign the right access." />

      <div className="ws-body tm-body">
        <form className="tm-iform-grid" onSubmit={send} noValidate>
          <section className="db-card tm-iform" style={{ '--d': '0.06s' }}>
            <header className="tm-iform__head">
              <span className="tm-iform__icon">
                <Icon name="userPlus" size={34} strokeWidth={1.5} />
              </span>
              <span>
                <h3>Invite a New Team Member</h3>
                <p>Fill in the details below to send an invitation and set their access.</p>
              </span>
              <DotsMenu label="More options" items={[{ label: 'Clear the form', onClick: () => (setForm({ name: '', email: '', department: '', role: 'Trade Manager', note: '' }), setErrors({})) }]} />
            </header>

            <div className="tm-iform__grid">
              <label className={`tm-ifield${errors.name ? ' has-error' : ''}`}>
                <span>
                  Full Name <b>*</b>
                </span>
                <span className="tm-input">
                  <Icon name="user" size={20} strokeWidth={1.5} />
                  <input value={form.name} onChange={(event) => set('name')(event.target.value)} placeholder="Enter full name (e.g., Amira Hassan)" />
                </span>
                {errors.name && <em className="ws-error">{errors.name}</em>}
              </label>
              <label className={`tm-ifield${errors.email ? ' has-error' : ''}`}>
                <span>
                  Work Email <b>*</b>
                </span>
                <span className="tm-input">
                  <Icon name="mail" size={20} strokeWidth={1.5} />
                  <input type="email" value={form.email} onChange={(event) => set('email')(event.target.value)} placeholder="Enter work email (e.g., amira@globiq.com)" />
                </span>
                {errors.email && <em className="ws-error">{errors.email}</em>}
              </label>
              <label className={`tm-ifield${errors.department ? ' has-error' : ''}`}>
                <span>
                  Department / Team <b>*</b>
                </span>
                <span className="tm-input tm-input--select">
                  <Icon name="workflow" size={20} strokeWidth={1.5} />
                  <span className={form.department ? '' : 'is-empty'}>{form.department || 'Select department or team'}</span>
                  <Icon name="chevronDown" size={18} strokeWidth={2} />
                  <StyledSelect value={form.department} onChange={(event) => set('department')(event.target.value)} aria-label="Department or team">
                    <option value="" disabled>
                      Select department or team
                    </option>
                    {DEPARTMENTS.map((d) => (
                      <option key={d}>{d}</option>
                    ))}
                  </StyledSelect>
                </span>
                {errors.department && <em className="ws-error">{errors.department}</em>}
              </label>
              <label className={`tm-ifield${errors.role ? ' has-error' : ''}`}>
                <span>
                  Role <b>*</b>
                </span>
                <span className="tm-input tm-input--select">
                  <Icon name="layers" size={20} strokeWidth={1.5} />
                  <span className={form.role ? '' : 'is-empty'}>{form.role || 'Select a role'}</span>
                  <Icon name="chevronDown" size={18} strokeWidth={2} />
                  <StyledSelect value={form.role} onChange={(event) => set('role')(event.target.value)} aria-label="Role">
                    <option value="" disabled>
                      Select a role
                    </option>
                    {roleNames.map((r) => (
                      <option key={r}>{r}</option>
                    ))}
                  </StyledSelect>
                </span>
              </label>
            </div>

            <div className="tm-roleopts">
              <span className="tm-roleopts__label">Role Options</span>
              <div role="radiogroup" aria-label="Role options">
                {ROLE_OPTIONS.map(([name, icon, tone]) => (
                  <button key={name} type="button" role="radio" aria-checked={form.role === name} className={`tm-chip tm-chip--${tone}${form.role === name ? ' is-on' : ''}`} onClick={() => set('role')(name)}>
                    <Icon name={icon} size={18} strokeWidth={1.7} /> {name}
                  </button>
                ))}
              </div>
            </div>

            <label className="tm-ifield tm-ifield--note">
              <span>
                Note <small>(Optional)</small>
              </span>
              <span className="tm-input tm-input--area">
                <Icon name="comment" size={20} strokeWidth={1.5} />
                <textarea maxLength={500} value={form.note} onChange={(event) => set('note')(event.target.value)} placeholder="Add a note for the invitation (e.g., team, purpose, or any specific access needs)..." />
                <small>{form.note.length} / 500</small>
              </span>
            </label>

            <section className="tm-preview">
              <header>
                <span className="tm-preview__icon">
                  <Icon name="layers" size={30} strokeWidth={1.5} />
                </span>
                <span>
                  <h4>Permissions Preview</h4>
                  <p>A summary of the access the selected role will have.</p>
                </span>
                <span className="tm-selected">
                  <Icon name="users" size={20} strokeWidth={1.6} /> Selected Role: <b>{form.role || '—'}</b>
                </span>
              </header>
              <ul>
                {preview.map((item) => (
                  <li key={item}>
                    <Icon name="checkCircle" size={20} strokeWidth={1.6} /> {item}
                  </li>
                ))}
              </ul>
            </section>

            <div className="tm-iform__actions">
              <Link to="/dashboard/team" className="tm-btn tm-btn--outline tm-btn--cancel">
                Cancel
              </Link>
              <button type="submit" className="tm-btn tm-btn--solid tm-btn--send">
                <Icon name="send" size={22} strokeWidth={1.6} /> Send Invitation
              </button>
            </div>
          </section>

          <aside className="tm-iside">
            <Card icon="bulb" title="Invitation Tips" delay={0.1} className="tm-tips">
              <ul>
                {["Use the team member's official work email.", 'Choose the most appropriate role for their responsibilities.', 'You can update their role and permissions later.', 'Add a clear note to help the new member get started.'].map((tip) => (
                  <li key={tip}>
                    <Icon name="checkCircle" size={24} strokeWidth={1.5} /> {tip}
                  </li>
                ))}
              </ul>
            </Card>

            <Card icon="users" title="Current Team Summary" sub="A quick overview of your organization's team access." delay={0.16} className="tm-summary">
              <ul>
                {[
                  ['Total Members', members.length, 'user', 'rose'],
                  ['Active Members', members.filter((m) => m.status === 'Active').length, 'checkCircle', 'green'],
                  ['Pending Invites', invites.length, 'mail', 'gold'],
                  ['Custom Roles', roles.filter((r) => r.kind === 'Custom').length + 3, 'layers', 'violet'],
                ].map(([label, value, icon, tone]) => (
                  <li key={label}>
                    <Icon name={icon} size={26} strokeWidth={1.5} />
                    <span>{label}</span>
                    <b className={`tm-count tm-tone--${tone}`}>{value}</b>
                  </li>
                ))}
              </ul>
              <Link to="/dashboard/team" className="tm-view">
                View Team Members <Icon name="arrowRight" size={18} strokeWidth={2.2} />
              </Link>
            </Card>
          </aside>
        </form>
      </div>
    </>
  )
}
