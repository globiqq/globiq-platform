import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { Toast, downloadDemo } from '../workspace/wsParts.jsx'
import { Dialog, DialogField, TeamHead } from '../team/teamParts.jsx'

import { TYPE_ICON, notifActions, useNotif } from './notifData.js'

import './notif.css'

// ------------------------------------------------------------
// Notifications -> one notification in full
// ------------------------------------------------------------
export default function NotificationDetail() {
  const { id = 'n6' } = useParams()
  const navigate = useNavigate()
  const { notifications } = useNotif()
  const n = notifications.find((x) => x.id === id) || notifications[0]
  const [dialog, setDialog] = useState(false)
  const [email, setEmail] = useState('')
  const [toast, setToast] = useState('')
  const num = Number(String(n.id).replace(/\D/g, '')) || 0
  const state = n.status === 'Resolved' ? 'Resolved' : n.status === 'Archived' ? 'Archived' : 'Open'
  const resolved = n.status === 'Resolved'
  const headA = n.title.split(' ').slice(0, 1).join(' ')
  const headB = n.title.split(' ').slice(1).join(' ')
  const when = n.when

  const timeline = [
    ['Notification Created', n.mismatch ? 'Mismatch detected between INV-88421 and PL-88421.' : n.text, true, 'check'],
    ['Documents Analyzed', n.mismatch ? 'AI compared key fields and identified 2 mismatches (item quantity and gross weight).' : 'The related documents were analyzed automatically.', 'warn', 'fileText'],
    ['AI Recommendation Generated', 'Review and update the inconsistent document to align the values.', true, 'sparkle'],
    resolved ? ['Resolved', 'The alert was resolved by Mohamed Ragab.', true, 'checkCircle'] : ['Awaiting Review', 'Pending your action to resolve this alert.', false, 'clock'],
  ]

  const forward = (event) => {
    event.preventDefault()
    if (!/^\S+@\S+\.\S+$/.test(email)) return
    setDialog(false)
    setToast(`Notification forwarded to ${email}.`)
    setEmail('')
  }

  return (
    <>
      <TeamHead height={190} overlay="shield" titleSize={37} subSize={17.5} back={['Back to Notification Center', '/dashboard/notifications']} titleA={headA} titleB={headB} text={n.mismatch ? 'A mismatch was found between Commercial Invoice INV-88421 and Packing List PL-88421 for shipment SHP-88421.' : n.text} />

      <div className="ws-body tm-body">
        <div className="db-card nt-metabar" style={{ '--d': '0.06s' }}>
          <span className={`nt-prio nt-prio--${n.priority.toLowerCase()} nt-prio--big`}>
            <Icon name="alert" size={20} strokeWidth={1.8} /> {n.priority} Priority
          </span>
          <span className="nt-typepill">
            <Icon name={TYPE_ICON[n.type] || 'bell'} size={22} strokeWidth={1.6} /> {n.mismatch ? 'Data Mismatch' : n.type}
          </span>
          <span>
            <Icon name="ship" size={22} strokeWidth={1.5} /> Shipment: <b className="nt-chip">SHP-{n.mismatch ? '88421' : '77841'}</b>
          </span>
          <span>
            <Icon name="fileText" size={22} strokeWidth={1.5} /> Invoice: <b className="nt-chip">{n.inv}</b>
          </span>
          {n.mismatch && (
            <span>
              <Icon name="fileText" size={22} strokeWidth={1.5} /> Packing List: <b className="nt-chip">PL-88421</b>
            </span>
          )}
          <span>
            <Icon name="clock" size={22} strokeWidth={1.5} /> {when}
          </span>
        </div>

        <div className="nt-dgrid">
          <section className="db-card nt-mismatch" style={{ '--d': '0.1s' }}>
            <h3>
              <Icon name="list" size={26} strokeWidth={1.7} /> {n.mismatch ? 'Mismatch Details' : 'Details'}
            </h3>
            <p>{n.mismatch ? 'Key data in Commercial Invoice INV-88421 does not match the corresponding values in Packing List PL-88421 for shipment SHP-88421. Please review the differences below.' : n.summary}</p>

            {n.mismatch ? (
              <div className="nt-table-scroll" role="region" aria-label="Document differences, scroll horizontally to view all columns" tabIndex={0}>
              <table className="nt-diff">
                <thead>
                  <tr>
                    <th>Field</th>
                    <th>
                      Commercial Invoice
                      <br />
                      (INV-88421)
                    </th>
                    <th>
                      Packing List
                      <br />
                      (PL-88421)
                    </th>
                    <th>Difference</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td>
                      <Icon name="cube" size={22} strokeWidth={1.5} /> Item Quantity
                    </td>
                    <td>4,800 pcs</td>
                    <td>5,000 pcs</td>
                    <td>
                      <span className="nt-delta">+200 pcs (+4.17%)</span>
                    </td>
                  </tr>
                  <tr>
                    <td>
                      <Icon name="scale" size={22} strokeWidth={1.5} /> Gross Weight
                    </td>
                    <td>12,400.00 kg</td>
                    <td>12,900.00 kg</td>
                    <td>
                      <span className="nt-delta">+500.00 kg (+4.03%)</span>
                    </td>
                  </tr>
                </tbody>
              </table>
              </div>
            ) : (
              <ul className="nt-bullets">
                {n.findings.map((f) => (
                  <li key={f}>{f}</li>
                ))}
              </ul>
            )}

            <div className="nt-ai">
              <h4>
                <Icon name="sparkle" size={26} strokeWidth={1.5} /> AI Recommendation
              </h4>
              <p>
                {n.mismatch
                  ? 'The Packing List (PL-88421) shows a higher item quantity and gross weight than the Commercial Invoice (INV-88421). Review both documents to confirm the correct values, then update the inconsistent document to ensure alignment before proceeding with customs or shipment release.'
                  : 'Review the related documents and trade case. If this notification was expected, you can resolve it; otherwise open the trade case to take action.'}
              </p>
            </div>

            <h4 className="nt-attach-title">
              <Icon name="paperclip" size={24} strokeWidth={1.6} /> Attached Documents (2)
            </h4>
            <ul className="nt-files">
              {[
                [`${n.inv === '—' ? 'INV-88421' : n.inv}.pdf`, 'Commercial Invoice • 1.2 MB'],
                ['PL-88421.pdf', 'Packing List • 1.0 MB'],
              ].map(([file, info]) => (
                <li key={file}>
                  <span className="nt-pdf">
                    <Icon name="fileText" size={24} strokeWidth={1.5} />
                    <i>PDF</i>
                  </span>
                  <span>
                    <b>{file}</b>
                    <small>{info}</small>
                  </span>
                  <button type="button" aria-label={`Download ${file}`} onClick={() => (downloadDemo(file), setToast(`${file} downloaded.`))}>
                    <Icon name="download" size={22} strokeWidth={1.7} />
                  </button>
                </li>
              ))}
            </ul>
          </section>

          <aside className="nt-dside">
            <section className="db-card nt-info" style={{ '--d': '0.14s' }}>
              <h3>
                <Icon name="info" size={26} strokeWidth={1.6} /> Notification Information
              </h3>
              <dl>
                <dt>Notification ID</dt>
                <dd>NTF-{104300 + num + 27}</dd>
                <dt>Type</dt>
                <dd>{n.mismatch ? 'Document Mismatch' : n.type}</dd>
                <dt>Severity</dt>
                <dd>
                  <span className={`nt-prio nt-prio--${n.priority.toLowerCase()}`}>{n.priority}</span>
                </dd>
                <dt>Status</dt>
                <dd>
                  <span className={`nt-state nt-state--${state.toLowerCase()}`}>{state}</span>
                </dd>
                <dt>Created</dt>
                <dd>{when}</dd>
                <dt>Last Updated</dt>
                <dd>{resolved ? 'Just now' : when}</dd>
              </dl>
            </section>

            <section className="db-card nt-related" style={{ '--d': '0.18s' }}>
              <h3>
                <Icon name="link" size={26} strokeWidth={1.6} /> Related Content
              </h3>
              <ul>
                {[
                  ['ship', 'Shipment', 'SHP-88421', '/dashboard/workspace/case/TC-024'],
                  ['fileText', 'Commercial Invoice', 'INV-88421', '/dashboard/workspace/case/TC-024/documents'],
                  ['fileText', 'Packing List', 'PL-88421', '/dashboard/documents/validation'],
                ].map(([icon, label, code, to]) => (
                  <li key={label}>
                    <Link to={to}>
                      <Icon name={icon} size={24} strokeWidth={1.5} />
                      <b>{label}</b>
                      <span className="nt-chip">{code}</span>
                      <Icon name="arrowRight" size={20} strokeWidth={2} />
                    </Link>
                  </li>
                ))}
              </ul>
            </section>
          </aside>

          <section className="db-card nt-timeline" style={{ '--d': '0.2s' }}>
            <h3>
              <Icon name="list" size={26} strokeWidth={1.7} /> Activity Timeline
            </h3>
            <ol>
              {timeline.map(([title, text, done, icon], index) => (
                <li key={title} className={done === true ? 'is-done' : done === 'warn' ? 'is-warn' : 'is-todo'}>
                  <i />
                  <span className="nt-timeline__icon">
                    <Icon name={icon} size={24} strokeWidth={1.5} />
                  </span>
                  <span>
                    <b>{title}</b>
                    <small>{text}</small>
                    {index < 3 && <time>{when}</time>}
                  </span>
                </li>
              ))}
            </ol>
          </section>
        </div>

        <div className="nt-bar">
          <button type="button" className="tm-btn nt-outline" onClick={() => (n.status === 'Unread' ? (notifActions.markRead(n.id), setToast('Marked as read.')) : (notifActions.markUnread(n.id), setToast('Marked as unread.')))}>
            <Icon name="mail" size={22} strokeWidth={1.6} /> {n.status === 'Unread' ? 'Mark as Read' : 'Mark as Unread'}
          </button>
          <button type="button" className="tm-btn nt-outline" onClick={() => (notifActions.archive(n.id), navigate('/dashboard/notifications'))}>
            <Icon name="folder" size={22} strokeWidth={1.6} /> Archive
          </button>
          <button type="button" className="tm-btn nt-outline" onClick={() => setDialog(true)}>
            <Icon name="send" size={22} strokeWidth={1.6} /> Forward
          </button>
          <button type="button" className="tm-btn tm-btn--solid nt-solid nt-resolve" disabled={resolved} onClick={() => (notifActions.resolve(n.id), setToast('Alert resolved.'))}>
            <Icon name="checkCircle" size={22} strokeWidth={1.7} /> {resolved ? 'Resolved' : 'Resolve Alert'} <Icon name="arrowRight" size={20} strokeWidth={2.2} />
          </button>
        </div>
      </div>

      {dialog && (
        <Dialog title="Forward Notification" onClose={() => setDialog(false)}>
          <form className="tm-dform" onSubmit={forward} noValidate>
            <DialogField label="Send to (email)">
              <input type="email" value={email} onChange={(event) => setEmail(event.target.value)} placeholder="name@company.com" autoFocus />
            </DialogField>
            <div className="tm-dform__actions">
              <button type="button" className="tm-btn tm-btn--outline tm-btn--neutral" onClick={() => setDialog(false)}>
                Cancel
              </button>
              <button type="submit" className="tm-btn tm-btn--solid">
                Forward
              </button>
            </div>
          </form>
        </Dialog>
      )}

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
