import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useMemo, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { Toast } from '../workspace/wsParts.jsx'
import { FilterSelect, SearchField, StatTiles, TeamHead } from '../team/teamParts.jsx'

import { TYPES, TYPE_ICON, notifActions, useNotif } from './notifData.js'

import './notif.css'

const RANGES = ['Last 30 Days', 'Last 7 Days', 'Today']
const fmt = (n) => n.toLocaleString('en-US')

// ------------------------------------------------------------
// Notifications -> Notification Center
// ------------------------------------------------------------
export default function NotificationCenter() {
  const detailPanel = useRef(null)
  const navigate = useNavigate()
  const { notifications, totalBase, resolvedBase } = useNotif()
  const [query, setQuery] = useState('')
  const [type, setType] = useState('All Types')
  const [priority, setPriority] = useState('All Priorities')
  const [status, setStatus] = useState('All Statuses')
  const [range, setRange] = useState(RANGES[0])
  const [selectedId, setSelectedId] = useState('n1')
  const [toast, setToast] = useState('')

  const list = useMemo(() => {
    const q = query.trim().toLowerCase()
    return notifications.filter(
      (n) =>
        n.status !== 'Archived' &&
        (type === 'All Types' || n.type === type) &&
        (priority === 'All Priorities' || n.priority === priority) &&
        (status === 'All Statuses' || n.status === status) &&
        (range === RANGES[0] || (range === 'Today' ? n.when.startsWith('Today') : /^(Today|Yesterday)/.test(n.when))) &&
        (!q || `${n.title} ${n.text} ${n.tc} ${n.inv}`.toLowerCase().includes(q)),
    )
  }, [notifications, query, type, priority, status, range])

  const selected = notifications.find((n) => n.id === selectedId) || list[0] || notifications[0]
  const unread = notifications.filter((n) => n.status === 'Unread').length
  const filtered = query || type !== 'All Types' || priority !== 'All Priorities' || status !== 'All Statuses' || range !== RANGES[0]

  return (
    <>
      <TeamHead height={205} overlay="bellshield" titleSize={42} subSize={19} titleA="Notification" titleB="Center" text="Stay updated on shipments, documents, compliance, and trade operations." />

      <div className="ws-body tm-body">
        <StatTiles
          className="tm-stats--big"
          items={[
            ['Total Notifications', fmt(totalBase), 'mail', 'green', { text: '+8%' }],
            ['Unread', unread, 'mail', 'rose', { text: '-70%', down: true }],
            ['High Priority', 14, 'alert', 'gold', { text: '+17%' }],
            ['Resolved', fmt(resolvedBase), 'checkCircle', 'green', { text: '+9%' }],
          ]}
        />

        <div className="nt-center">
          <section className="db-card nt-list" style={{ '--d': '0.12s' }}>
            <header>
              <h3>
                <Icon name="list" size={26} strokeWidth={1.7} /> All Notifications
              </h3>
              <span>{filtered ? `${list.length} Notifications` : `${fmt(totalBase)} Notifications`}</span>
            </header>
            <SearchField value={query} onChange={setQuery} placeholder="Search notifications (e.g., trade case, invoice, document)" />
            <div className="nt-selects">
              <FilterSelect label="" value={type} options={['All Types', ...TYPES]} onChange={setType} />
              <FilterSelect label="" value={priority} options={['All Priorities', 'High', 'Medium', 'Low']} onChange={setPriority} />
              <FilterSelect label="" value={status} options={['All Statuses', 'Unread', 'Read', 'Resolved']} onChange={setStatus} />
              <label className="tm-filter">
                <span className="tm-filter__box">
                  <Icon name="calendar" size={18} strokeWidth={1.7} /> {range}
                  <Icon name="chevronDown" size={15} strokeWidth={2.4} />
                  <StyledSelect value={range} onChange={(event) => setRange(event.target.value)} aria-label="Date range">
                    {RANGES.map((r) => (
                      <option key={r}>{r}</option>
                    ))}
                  </StyledSelect>
                </span>
              </label>
            </div>

            <ul className="nt-items">
              {list.map((n) => (
                <li key={n.id}>
                  <button type="button" className={`nt-item${selected && selected.id === n.id ? ' is-selected' : ''}`} onClick={() => {
                    setSelectedId(n.id)
                    if (window.matchMedia('(max-width: 1099px)').matches) {
                      requestAnimationFrame(() => detailPanel.current?.scrollIntoView({ block: 'start' }))
                    }
                  }} aria-pressed={selected && selected.id === n.id}>
                    <span className={`nt-item__icon nt-tone--${n.priority === 'High' ? 'rose' : 'green'}`}>
                      <Icon name={TYPE_ICON[n.type] || 'bell'} size={26} strokeWidth={1.5} />
                    </span>
                    <span className="nt-item__text">
                      <b>{n.title}</b>
                      <small>{n.text}</small>
                    </span>
                    <span className={`nt-prio nt-prio--${n.priority.toLowerCase()}`}>{n.priority}</span>
                    <time>{n.when}</time>
                    <i className={`nt-dot${n.status === 'Unread' ? ' is-on' : ''}`} aria-label={n.status === 'Unread' ? 'Unread' : undefined} />
                  </button>
                </li>
              ))}
              {list.length === 0 && <li className="ws-empty">No notifications match these filters.</li>}
            </ul>
          </section>

          {selected && (
            <section ref={detailPanel} className="db-card nt-detail" style={{ '--d': '0.18s' }} key={selected.id}>
              <header>
                <span className="nt-detail__icon">
                  <Icon name={TYPE_ICON[selected.type] || 'bell'} size={34} strokeWidth={1.5} />
                </span>
                <h3>{selected.title}</h3>
                <span className={`nt-prio nt-prio--${selected.priority.toLowerCase()} nt-prio--big`}>{selected.priority} Priority</span>
              </header>
              <div className="nt-meta">
                <span>
                  <Icon name="briefcase" size={22} strokeWidth={1.5} /> Trade Case: <b className="nt-chip">{selected.tc}</b>
                </span>
                <span>
                  <Icon name="fileText" size={22} strokeWidth={1.5} /> Invoice: <b className="nt-chip">{selected.inv}</b>
                </span>
                <span>
                  <Icon name="clock" size={22} strokeWidth={1.5} /> {selected.when}
                </span>
              </div>
              <h4>Summary</h4>
              <p className="nt-summary">{selected.summary}</p>
              <div className="nt-findings">
                <h5>
                  <Icon name="clipboardCheck" size={26} strokeWidth={1.5} /> Findings Summary
                </h5>
                <ul>
                  {selected.findings.map((f) => (
                    <li key={f}>{f}</li>
                  ))}
                </ul>
              </div>
              <div className="nt-actions">
                <button type="button" className="tm-btn tm-btn--solid nt-solid" onClick={() => (notifActions.markRead(selected.id), navigate(`/dashboard/notifications/view/${selected.detailId || selected.id}`))}>
                  <Icon name="fileText" size={22} strokeWidth={1.6} /> {selected.primary} <Icon name="arrowRight" size={20} strokeWidth={2.2} />
                </button>
                <button type="button" className="tm-btn nt-outline" onClick={() => navigate(`/dashboard/workspace/case/${selected.tc}`)} disabled={selected.tc === '—'}>
                  <Icon name="briefcase" size={22} strokeWidth={1.6} /> Open Trade Case <Icon name="arrowRight" size={20} strokeWidth={2.2} />
                </button>
                <button
                  type="button"
                  className="tm-btn nt-outline"
                  onClick={() => {
                    if (selected.status === 'Unread') {
                      notifActions.markRead(selected.id)
                      setToast('Marked as read.')
                    } else {
                      notifActions.markUnread(selected.id)
                      setToast('Marked as unread.')
                    }
                  }}
                >
                  <Icon name="checkCircle" size={22} strokeWidth={1.6} /> {selected.status === 'Unread' ? 'Mark as Read' : 'Mark as Unread'}
                </button>
              </div>
            </section>
          )}
        </div>
      </div>

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
