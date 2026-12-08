import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useMemo, useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { Toast, WsHead } from '../workspace/wsParts.jsx'

import { PRIORITIES, STATUSES, TICKET_CATEGORIES, allTickets } from './supportData.js'
import { PriorityPill, StatusPill } from './supportParts.jsx'

import './support.css'

const PER_PAGE = 5
const RANGES = ['Last 30 Days', 'Last 7 Days']
const CAT_ICON = Object.fromEntries(TICKET_CATEGORIES)
const dayOf = (text) => Number((text.match(/Nov (\d+)/) || [0, 21])[1])

function Filter({ value, all, options, onChange, icon, label }) {
  return (
    <label className="hl-filter">
      {icon && <Icon name={icon} size={22} strokeWidth={1.6} />}
      <span>{value}</span>
      <Icon name="chevronDown" size={18} strokeWidth={2} />
      <StyledSelect value={value} onChange={(event) => onChange(event.target.value)} aria-label={label}>
        {[all, ...options].filter(Boolean).map((option) => (
          <option key={option}>{option}</option>
        ))}
      </StyledSelect>
    </label>
  )
}

// ------------------------------------------------------------
// Help & Support -> My Tickets
// ------------------------------------------------------------
export default function MyTickets() {
  const navigate = useNavigate()
  const location = useLocation()
  const [toast, setToast] = useState(location.state?.created ? `Ticket ${location.state.created} created. We will reply soon.` : '')
  const [query, setQuery] = useState('')
  const [status, setStatus] = useState('All Statuses')
  const [priority, setPriority] = useState('All Priorities')
  const [range, setRange] = useState(RANGES[0])
  const [page, setPage] = useState(1)

  const tickets = useMemo(() => allTickets(), [])
  const counts = {
    total: tickets.length,
    open: tickets.filter((t) => t.status === 'Open').length,
    progress: tickets.filter((t) => t.status === 'In Progress').length,
    resolved: tickets.filter((t) => t.status === 'Resolved').length,
  }

  const rows = useMemo(() => {
    const q = query.trim().toLowerCase()
    return tickets.filter(
      (t) =>
        (status === 'All Statuses' || t.status === status) &&
        (priority === 'All Priorities' || t.priority === priority) &&
        (range === RANGES[0] || dayOf(t.created) >= 14) &&
        (!q || `${t.id} ${t.subject} ${t.text} ${t.category}`.toLowerCase().includes(q)),
    )
  }, [tickets, query, status, priority, range])

  const pages = Math.max(1, Math.ceil(rows.length / PER_PAGE))
  const current = Math.min(page, pages)
  const visible = rows.slice((current - 1) * PER_PAGE, current * PER_PAGE)
  const set = (setter) => (value) => (setter(value), setPage(1))
  const split = (text) => text.replace(/(\d{4}) /, '$1\n')

  return (
    <>
      <WsHead className="ws-head--help" headHeight={141} headset icon="ticket" titleA="My Support" titleB="Tickets" text="Track, manage, and follow up on all your support requests with Globiq." />

      <div className="ws-body hl-body">
        <div className="hl-tstats">
          {[
            ['Total Tickets', counts.total, 'ticket', 'green'],
            ['Open', counts.open, 'hourglass', 'gold'],
            ['In Progress', counts.progress, 'refresh', 'rose'],
            ['Resolved', counts.resolved, 'checkCircle', 'green'],
          ].map(([label, value, icon, tone], index) => (
            <article key={label} className="db-card hl-tstat" style={{ '--d': `${0.06 + index * 0.05}s` }}>
              <span className={`hl-tstat__icon hl-tone--${tone}`}>
                <Icon name={icon} size={36} strokeWidth={1.4} />
              </span>
              <span>
                <small>{label}</small>
                <strong>{value}</strong>
              </span>
            </article>
          ))}
          <Link to="/dashboard/help/contact" className="hl-create">
            <Icon name="plus" size={22} strokeWidth={2.2} /> Create New Ticket
          </Link>
        </div>

        <div className="hl-filters">
          <label className="hl-filters__search">
            <Icon name="search" size={22} strokeWidth={1.8} />
            <input value={query} onChange={(event) => set(setQuery)(event.target.value)} placeholder="Search by Ticket ID, subject, or keyword..." aria-label="Search tickets" />
          </label>
          <Filter value={status} all="All Statuses" options={STATUSES} onChange={set(setStatus)} label="Status" />
          <Filter value={priority} all="All Priorities" options={PRIORITIES} onChange={set(setPriority)} label="Priority" />
          <Filter value={range} options={RANGES} onChange={set(setRange)} icon="calendar" label="Date range" />
        </div>

        <section className="db-card hl-tickets" style={{ '--d': '0.3s' }}>
          <div className="ws-table-wrap" role="region" aria-label="Support tickets, scroll horizontally to view all columns" tabIndex={0}>
            <table className="hl-table">
              <thead>
                <tr>
                  <th>Ticket ID</th>
                  <th>Subject</th>
                  <th>Category</th>
                  <th>Status</th>
                  <th>Priority</th>
                  <th>Created On</th>
                  <th>Last Update</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {visible.map((t) => (
                  <tr key={t.id}>
                    <td>
                      <span className="hl-id">{t.id}</span>
                    </td>
                    <td className="hl-subject">
                      <strong>{t.subject}</strong>
                      <small>{t.text}</small>
                    </td>
                    <td>
                      <span className="hl-cat-cell">
                        <Icon name={CAT_ICON[t.category] || 'layers'} size={24} strokeWidth={1.5} /> {t.category}
                      </span>
                    </td>
                    <td>
                      <StatusPill status={t.status} />
                    </td>
                    <td>
                      <PriorityPill priority={t.priority} />
                    </td>
                    <td className="hl-when">{split(t.created)}</td>
                    <td className="hl-when">{split(t.updated)}</td>
                    <td>
                      <span className="hl-actions">
                        <Link to={`/dashboard/help/tickets/${t.id}`} className="hl-round" aria-label={`View ${t.id}`}>
                          <Icon name="eye" size={20} strokeWidth={1.8} />
                        </Link>
                        <button type="button" className="hl-round hl-round--ghost" aria-label={`Open ${t.id}`} onClick={() => navigate(`/dashboard/help/tickets/${t.id}`)}>
                          <Icon name="arrowRight" size={20} strokeWidth={2} />
                        </button>
                      </span>
                    </td>
                  </tr>
                ))}
                {visible.length === 0 && (
                  <tr>
                    <td colSpan={8} className="ws-empty">
                      No tickets match these filters.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

          <footer className="hl-pager">
            <span>
              Showing {rows.length ? (current - 1) * PER_PAGE + 1 : 0} – {Math.min(current * PER_PAGE, rows.length)} of {rows.length} tickets
            </span>
            <button type="button" className="hl-pager__arrow" aria-label="Previous page" disabled={current === 1} onClick={() => setPage(current - 1)}>
              <Icon name="arrowLeft" size={18} strokeWidth={2.2} />
            </button>
            {Array.from({ length: pages }, (_, i) => i + 1).map((n) => (
              <button key={n} type="button" className={`hl-pager__num${n === current ? ' is-active' : ''}`} aria-current={n === current ? 'page' : undefined} onClick={() => setPage(n)}>
                {n}
              </button>
            ))}
            <button type="button" className="hl-pager__arrow" aria-label="Next page" disabled={current === pages} onClick={() => setPage(current + 1)}>
              <Icon name="arrowRight" size={18} strokeWidth={2.2} />
            </button>
          </footer>
        </section>
      </div>

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
