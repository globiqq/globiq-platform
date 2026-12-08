import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { Toast } from '../workspace/wsParts.jsx'
import { DotsMenu } from '../support/supportParts.jsx'

import { actions, useTeam } from './teamData.js'
import { Avatar, Card, Dialog, DialogField, TeamHead } from './teamParts.jsx'

import './team.css'

const PERMISSIONS = ['Create and manage trade cases', 'View and update case documents', 'Add case comments and internal notes', 'Coordinate with external stakeholders', 'Track case milestones and status', 'Generate case reports and exports']
const SIMILAR = [
  ['AH', 'Trade Case Manager Access', 'Amina Hassan • Trade Operations', 'Jan 20, 04:05 PM', 'Approved'],
  ['YS', 'Role Access – Trade Case Manager', 'Youssef Salem • Trade Operations', 'Jan 18, 11:40 AM', 'Approved'],
  ['MK', 'Team Access – Trade Operations', 'Mostafa Khaled • Trade Operations', 'Jan 15, 02:17 PM', 'Declined'],
]

// ------------------------------------------------------------
// Team Access -> Access Requests -> one request
// ------------------------------------------------------------
export default function RequestDetails() {
  const { id = 'r6' } = useParams()
  const navigate = useNavigate()
  const { requests, members } = useTeam()
  const r = requests.find((x) => x.id === id) || requests[5]
  const [note, setNote] = useState('')
  const [dialog, setDialog] = useState(false)
  const [reviewer, setReviewer] = useState(r.reviewer)
  const [toast, setToast] = useState('')
  const pending = r.status === 'Pending' || r.status === 'Urgent'
  const statusLabel = r.status === 'Approved' ? 'Approved' : r.status === 'Declined' ? 'Declined' : 'Pending Review'
  const decided = !pending

  const addNote = (event) => {
    event.preventDefault()
    if (!note.trim()) return
    actions.addNote(r.id, note.trim())
    setNote('')
  }

  const notes = [
    { name: 'Mostafa Khaled', initials: 'MK', text: 'Assigned as reviewer for this request.', time: 'Today, 09:32 AM' },
    { name: 'Mohamed Ragab', initials: 'MR', text: "Request is aligned with the team's current needs. Please review and take action.", time: 'Today, 10:05 AM' },
    ...r.notes,
  ]

  const history = [
    ['Request Created', `Access request submitted by ${r.name}.`, 'Today, 09:28 AM', true],
    ['Reviewer Assigned', `${r.reviewer} assigned as reviewer.`, 'Today, 09:32 AM', true],
    decided ? [r.status === 'Approved' ? 'Request Approved' : 'Request Declined', `Decision recorded for ${r.name}.`, 'Just now', true] : ['In Review', 'Request is currently under review.', 'Today, 09:32 AM', false],
  ]

  const timeline = [
    ['Request Submitted', `${r.name} submitted the access request.`, 'Today, 09:28 AM', true],
    ['Under Review', `Awaiting reviewer action (${r.reviewer}).`, 'Today, 09:28 AM', true],
    ['Decision Pending', decided ? `Request ${r.status.toLowerCase()}.` : 'Request awaiting approval or decline.', decided ? 'Just now' : '—', decided],
  ]

  const choose = (event) => {
    event.preventDefault()
    const member = members.find((m) => m.name === reviewer)
    actions.assignReviewer(r.id, reviewer, member?.role || 'Reviewer')
    setDialog(false)
    setToast(`${reviewer} assigned as reviewer.`)
  }

  return (
    <>
      <TeamHead height={139} crumbs={[['Access Requests', '/dashboard/team/requests'], ['Request Details', '']]} noHome titleSize={40} subSize={18} titleA="Request" titleB="Details" text="Review the access request details, proposed permissions, and take the appropriate action." />

      <div className="ws-body tm-body">
        <div className="tm-rgrid">
          <div className="tm-rmain">
            <section className="db-card tm-rhead" style={{ '--d': '0.06s' }}>
              <div className="tm-rhead__top">
                <Avatar name={r.name} initials={r.initials} size={58} tone="#f9e8c1" />
                <span className="tm-rhead__who">
                  <b>{r.name}</b>
                  <small>{r.email}</small>
                </span>
                {[
                  ['layers', 'Request Type', r.type],
                  ['briefcase', 'Requested Role', r.role],
                  ['users', 'Requested Team', r.department],
                  ['calendar', 'Request Date', r.date.startsWith('Today') ? 'Today, 09:28 AM' : r.date],
                ].map(([icon, label, value]) => (
                  <span key={label} className="tm-rhead__cell">
                    <Icon name={icon} size={26} strokeWidth={1.4} />
                    <span>
                      <b>{label}</b>
                      <small>{value}</small>
                    </span>
                  </span>
                ))}
                <span className="tm-rhead__status">
                  <Icon name="clock" size={22} strokeWidth={1.5} />
                  <b>Status</b>
                  <span className={`tm-status tm-status--${r.status === 'Approved' ? 'green' : r.status === 'Declined' ? 'rose' : 'gold'}`}>{statusLabel}</span>
                </span>
              </div>

              <div className="tm-rhead__body">
                <div className="tm-just">
                  <h4>
                    <Icon name="fileText" size={26} strokeWidth={1.5} /> Justification
                  </h4>
                  <p>
                    I need {r.role} access to manage and track trade cases for our new shipments. This will allow me to update case milestones, coordinate with internal and external stakeholders, and ensure timely documentation and approvals.
                  </p>
                </div>
                <div className="tm-rinfo">
                  <h4>
                    <Icon name="user" size={24} strokeWidth={1.5} /> Requester Information
                  </h4>
                  <dl>
                    <dt>Department:</dt>
                    <dd>{r.department}</dd>
                    <dt>Job Title:</dt>
                    <dd>{r.role}</dd>
                    <dt>Reporting To:</dt>
                    <dd>Sheren Ahmad (Trade Specialist)</dd>
                  </dl>
                  <h4>
                    <Icon name="userCheck" size={24} strokeWidth={1.5} /> Reviewer Assignment
                  </h4>
                  <dl>
                    <dt>Assigned Reviewer:</dt>
                    <dd>{r.reviewer}</dd>
                    <dt>Role:</dt>
                    <dd>{r.reviewerRole}</dd>
                  </dl>
                </div>
              </div>

              <div className="tm-rhead__actions">
                <button
                  type="button"
                  className="tm-btn tm-btn--solid"
                  disabled={r.status === 'Approved'}
                  onClick={() => (actions.decide(r.id, 'Approved'), setToast('Request approved.'))}
                >
                  <Icon name="checkCircle" size={22} strokeWidth={1.7} /> Approve Request
                </button>
                <button type="button" className="tm-btn tm-btn--outline tm-btn--neutral" disabled={r.status === 'Declined'} onClick={() => (actions.decide(r.id, 'Declined'), setToast('Request declined.'))}>
                  <Icon name="xCircle" size={22} strokeWidth={1.7} /> Decline Request
                </button>
                <button type="button" className="tm-btn tm-btn--outline" onClick={() => setDialog(true)}>
                  <Icon name="users" size={22} strokeWidth={1.6} /> Assign Reviewer
                </button>
              </div>
            </section>

            <div className="tm-rrow">
              <Card icon="layers" title="Requested Permissions" link={{ label: 'View Role Details', to: '/dashboard/team/roles' }} delay={0.1} className="tm-rperms">
                <p className="tm-rperms__lead">Access permissions included in the requested role ({r.role}).</p>
                <ul>
                  {PERMISSIONS.map((p) => (
                    <li key={p}>
                      <Icon name="checkCircle" size={18} strokeWidth={2} /> {p}
                    </li>
                  ))}
                </ul>
              </Card>

              <Card icon="workflow" title="Approval Timeline" delay={0.14} className="tm-rtimeline">
                <ol className="tm-timeline tm-timeline--steps">
                  {timeline.map(([title, text, time, done]) => (
                    <li key={title} className={done ? '' : 'is-todo'}>
                      <i />
                      <span className="tm-timeline__text">
                        <strong>{title}</strong>
                        <small>{text}</small>
                      </span>
                      <time>{time}</time>
                    </li>
                  ))}
                </ol>
              </Card>
            </div>

            <div className="tm-rrow">
              <Card icon="users" title="Related Stakeholders" link={{ label: 'Manage Stakeholders', onClick: () => setToast('Stakeholders are taken from the requester and the assigned reviewer.') }} delay={0.18} className="tm-stake">
                <ul>
                  <li>
                    <Avatar name="Sheren Ahmad" initials="SA" size={40} />
                    <span className="tm-stake__text">
                      <b>Sheren Ahmad</b>
                      <small>Trade Specialist • Trade Operations</small>
                    </span>
                    <span className="tm-pill tm-pill--green">Reporting Manager</span>
                    <button type="button" className="tm-roundbtn" aria-label="Email Sheren Ahmad" onClick={() => setToast('Email to s.ahmad@globiq.com opened.')}>
                      <Icon name="mail" size={18} strokeWidth={1.7} />
                    </button>
                    <button type="button" className="tm-roundbtn" aria-label="Message Sheren Ahmad" onClick={() => setToast('Message sent to Sheren Ahmad.')}>
                      <Icon name="comment" size={18} strokeWidth={1.7} />
                    </button>
                  </li>
                  <li>
                    <Avatar name={r.reviewer} size={40} />
                    <span className="tm-stake__text">
                      <b>{r.reviewer}</b>
                      <small>{r.reviewerRole} • Compliance</small>
                    </span>
                    <span className="tm-pill tm-pill--rose">Assigned Reviewer</span>
                    <button type="button" className="tm-roundbtn" aria-label={`Email ${r.reviewer}`} onClick={() => setToast(`Email to ${r.reviewer} opened.`)}>
                      <Icon name="mail" size={18} strokeWidth={1.7} />
                    </button>
                    <button type="button" className="tm-roundbtn" aria-label={`Message ${r.reviewer}`} onClick={() => setToast(`Message sent to ${r.reviewer}.`)}>
                      <Icon name="comment" size={18} strokeWidth={1.7} />
                    </button>
                  </li>
                </ul>
              </Card>

              <Card
                icon="comment"
                title="Internal Notes"
                delay={0.22}
                className="tm-notes"
                action={
                  <span className="tm-notes__tools">
                    <span className="tm-notes__count">Notes ({notes.length})</span>
                    <button type="button" className="tm-link" onClick={() => document.getElementById('tm-note-input')?.focus()}>
                      Add Note <Icon name="plus" size={14} strokeWidth={2.6} />
                    </button>
                  </span>
                }
              >
                <ul>
                  {notes.slice(-2).map((n, i) => (
                    <li key={`${n.text}-${i}`}>
                      <Avatar name={n.name} initials={n.initials} size={38} />
                      <span className="tm-notes__text">
                        <b>{n.name}</b>
                        <small>{n.text}</small>
                      </span>
                      <time>{n.time}</time>
                      <DotsMenu label="Note options" items={[{ label: 'Copy note', onClick: () => (navigator.clipboard?.writeText(n.text).catch(() => {}), setToast('Note copied.')) }]} />
                    </li>
                  ))}
                </ul>
                <form className="tm-notes__form" onSubmit={addNote}>
                  <Icon name="comment" size={20} strokeWidth={1.5} />
                  <input id="tm-note-input" value={note} onChange={(event) => setNote(event.target.value)} placeholder="Add an internal note..." aria-label="Add an internal note" />
                  <button type="submit" aria-label="Send note">
                    <Icon name="arrowRight" size={18} strokeWidth={2.6} />
                  </button>
                </form>
              </Card>
            </div>
          </div>

          <aside className="tm-rside">
            <Card icon="alert" title="Similar Requests" link={{ label: 'View All', to: '/dashboard/team/requests' }} delay={0.1} className="tm-similar">
              <ul>
                {SIMILAR.map(([ini, title, text, time, status]) => (
                  <li key={title}>
                    <Avatar name={ini} initials={ini} size={38} />
                    <span className="tm-similar__text">
                      <b>{title}</b>
                      <small>{text}</small>
                    </span>
                    <span className="tm-similar__meta">
                      <time>{time}</time>
                      <span className={`tm-status tm-status--${status === 'Approved' ? 'green' : 'rose'}`}>{status}</span>
                    </span>
                  </li>
                ))}
              </ul>
            </Card>

            <Card icon="clock" title="Request History" delay={0.16} className="tm-history">
              <ol className="tm-timeline">
                {history.map(([title, text, time, done]) => (
                  <li key={title} className={done ? '' : 'is-todo'}>
                    <i />
                    <span className="tm-timeline__text">
                      <strong>{title}</strong>
                      <small>{text}</small>
                    </span>
                    <time>{time}</time>
                  </li>
                ))}
              </ol>
            </Card>

            <Link to="/dashboard/team/requests" className="tm-back">
              <Icon name="arrowLeft" size={18} strokeWidth={2.2} /> Back to Access Requests
            </Link>
          </aside>
        </div>
      </div>

      {dialog && (
        <Dialog title="Assign Reviewer" onClose={() => setDialog(false)}>
          <form className="tm-dform" onSubmit={choose}>
            <DialogField label="Reviewer">
              <StyledSelect value={reviewer} onChange={(event) => setReviewer(event.target.value)}>
                {members
                  .filter((m) => m.status === 'Active')
                  .map((m) => (
                    <option key={m.id}>{m.name}</option>
                  ))}
              </StyledSelect>
            </DialogField>
            <div className="tm-dform__actions">
              <button type="button" className="tm-btn tm-btn--outline tm-btn--neutral" onClick={() => setDialog(false)}>
                Cancel
              </button>
              <button type="submit" className="tm-btn tm-btn--solid">
                Assign
              </button>
            </div>
          </form>
        </Dialog>
      )}

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
