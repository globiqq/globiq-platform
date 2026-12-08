import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { Toast, downloadCsv } from '../workspace/wsParts.jsx'
import { DotsMenu } from '../support/supportParts.jsx'
import { SearchField, StatTiles, TeamHead } from '../team/teamParts.jsx'

import { ACTIVITY_SEED, CATEGORY_TONE, HISTORY, HISTORY_TOTAL, TYPE_ICON } from './notifData.js'

import './notif.css'

const PER_PAGE = 10
const RANGES = ['Mar 1, 2025 – Mar 31, 2025', 'Today', 'Today & Yesterday']
const STATUS_ICON = { Delivered: 'checkCircle', Opened: 'eye', Clicked: 'play', Failed: 'xCircle' }
const fmt = (n) => n.toLocaleString('en-US')
const COLUMNS = [
  ['when', 'Date & Time'],
  ['title', 'Notification'],
  ['category', 'Category'],
  ['status', 'Status'],
  ['channel', 'Channel'],
]

// ------------------------------------------------------------
// Notifications -> History
// ------------------------------------------------------------
export default function History() {
  const navigate = useNavigate()
  const [query, setQuery] = useState('')
  const [range, setRange] = useState(RANGES[0])
  const [category, setCategory] = useState('All Categories')
  const [status, setStatus] = useState('All Statuses')
  const [page, setPage] = useState(1)
  const [sort, setSort] = useState(null)
  const [toast, setToast] = useState('')

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase()
    const list = HISTORY.filter(
      (h) =>
        (category === 'All Categories' || h.category === category) &&
        (status === 'All Statuses' || h.status === status) &&
        (range === RANGES[0] || (range === 'Today' ? h.when.startsWith('Today') : /^(Today|Yesterday)/.test(h.when))) &&
        (!q || `${h.title} ${h.text} ${h.category}`.toLowerCase().includes(q)),
    )
    if (!sort) return list
    const sorted = [...list].sort((a, b) => (sort.key === 'when' ? a.id - b.id : String(a[sort.key]).localeCompare(String(b[sort.key]))))
    return sort.dir === 'desc' ? sorted.reverse() : sorted
  }, [query, range, category, status, sort])

  const pages = Math.max(1, Math.ceil(filtered.length / PER_PAGE))
  const current = Math.min(page, pages)
  const from = filtered.length ? (current - 1) * PER_PAGE + 1 : 0
  const rows = filtered.slice((current - 1) * PER_PAGE, current * PER_PAGE)
  const reset = (setter) => (value) => (setter(value), setPage(1))
  const toggleSort = (key) => setSort((s) => (s && s.key === key ? (s.dir === 'asc' ? { key, dir: 'desc' } : null) : { key, dir: 'asc' }))
  const clearAll = () => {
    setQuery('')
    setRange(RANGES[0])
    setCategory('All Categories')
    setStatus('All Statuses')
    setSort(null)
    setPage(1)
  }

  const exportCsv = () => {
    downloadCsv('globiq-notification-history.csv', ['Date & Time', 'Notification', 'Details', 'Category', 'Status', 'Channel'], filtered.slice(0, 1000).map((h) => [h.when, h.title, h.text, h.category, h.status, h.channel]))
    setToast(`${Math.min(filtered.length, 1000).toLocaleString('en-US')} rows exported.`)
  }

  return (
    <>
      <TeamHead height={156} overlay="bellshield" titleSize={37} subSize={17.5} titleA="Notification" titleB="History" text="View and analyze past notifications, track delivery status, and audit communication history." />

      <div className="ws-body tm-body">
        <StatTiles
          cols={5}
          className="tm-stats--five"
          items={[
            ['Total Notifications', fmt(HISTORY_TOTAL), 'layers', 'green', { text: '+8%' }],
            ['Delivered', fmt(4145), 'checkCircle', 'green', { text: '+9%' }],
            ['Failed', 36, 'alert', 'rose', { text: '-18%', down: true }],
            ['Opened', fmt(3286), 'mail', 'rose', { text: '+12%' }],
            ['Clicked', fmt(2427), 'play', 'green', { text: '+15%' }],
          ]}
        />

        <div className="nt-hfilters">
          <SearchField value={query} onChange={reset(setQuery)} placeholder="Search notification history (e.g., TC-1032, invoice, compliance)..." />
          <label className="nt-hselect">
            <Icon name="calendar" size={20} strokeWidth={1.6} /> {range}
            <Icon name="chevronDown" size={16} strokeWidth={2.4} />
            <StyledSelect value={range} onChange={(event) => reset(setRange)(event.target.value)} aria-label="Date range">
              {RANGES.map((r) => (
                <option key={r}>{r}</option>
              ))}
            </StyledSelect>
          </label>
          <label className="nt-hselect">
            {category}
            <Icon name="chevronDown" size={16} strokeWidth={2.4} />
            <StyledSelect value={category} onChange={(event) => reset(setCategory)(event.target.value)} aria-label="Category">
              {['All Categories', ...Object.keys(CATEGORY_TONE)].map((c) => (
                <option key={c}>{c}</option>
              ))}
            </StyledSelect>
          </label>
          <label className="nt-hselect">
            {status}
            <Icon name="chevronDown" size={16} strokeWidth={2.4} />
            <StyledSelect value={status} onChange={(event) => reset(setStatus)(event.target.value)} aria-label="Status">
              {['All Statuses', 'Delivered', 'Opened', 'Clicked', 'Failed'].map((c) => (
                <option key={c}>{c}</option>
              ))}
            </StyledSelect>
          </label>
          <button type="button" className="nt-export" onClick={exportCsv}>
            <Icon name="download" size={20} strokeWidth={1.8} /> Export History
          </button>
        </div>

        <div className="nt-hgrid">
          <section className="db-card nt-htable" style={{ '--d': '0.12s' }}>
            <header>
              <h3>
                <Icon name="list" size={26} strokeWidth={1.7} /> Notification History
              </h3>
              <span>
                Showing {from}–{Math.min(current * PER_PAGE, filtered.length)} of {fmt(filtered.length)}
              </span>
              <button type="button" className="nt-arrow" aria-label="Previous page" disabled={current === 1} onClick={() => setPage(current - 1)}>
                <Icon name="chevronDown" size={18} strokeWidth={2.4} className="is-left" />
              </button>
              <button type="button" className="nt-arrow" aria-label="Next page" disabled={current === pages} onClick={() => setPage(current + 1)}>
                <Icon name="chevronDown" size={18} strokeWidth={2.4} className="is-right" />
              </button>
            </header>
            <div className="nt-table-scroll" role="region" aria-label="Notification history, scroll horizontally to view all columns" tabIndex={0}>
            <table>
              <thead>
                <tr>
                  {COLUMNS.map(([key, label]) => (
                    <th key={key} aria-sort={sort && sort.key === key ? (sort.dir === 'asc' ? 'ascending' : 'descending') : 'none'}>
                      <button type="button" onClick={() => toggleSort(key)}>
                        {label}
                        <Icon name="arrowRight" size={14} strokeWidth={2.4} className={`nt-sorticon${sort && sort.key === key ? (sort.dir === 'asc' ? ' is-up' : ' is-down') : ' is-down'}`} />
                      </button>
                    </th>
                  ))}
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {rows.map((h) => (
                  <tr key={h.id}>
                    <td>{h.when}</td>
                    <td>
                      <span className="nt-hn">
                        <span className={`nt-hn__icon nt-tone--${h.category === 'Document' || h.category === 'Trade Case' || h.status === 'Delivered' ? 'green' : 'rose'}`}>
                          <Icon name={TYPE_ICON[h.category] || 'bell'} size={20} strokeWidth={1.6} />
                        </span>
                        <span>
                          <b>{h.title}</b>
                          <small>{h.text}</small>
                        </span>
                      </span>
                    </td>
                    <td>
                      <span className={`nt-cat-pill nt-cat-pill--${CATEGORY_TONE[h.category]}`}>{h.category}</span>
                    </td>
                    <td>
                      <span className={`nt-hstatus nt-hstatus--${h.status.toLowerCase()}`}>
                        <Icon name={STATUS_ICON[h.status]} size={18} strokeWidth={1.8} /> {h.status}
                      </span>
                    </td>
                    <td>
                      <span className="nt-channel">
                        <Icon name={h.channel === 'Email' ? 'mail' : 'laptop'} size={18} strokeWidth={1.6} /> {h.channel}
                      </span>
                    </td>
                    <td>
                      <DotsMenu
                        label="Row options"
                        items={[
                          { label: 'Open notification', onClick: () => navigate('/dashboard/notifications') },
                          { label: 'Copy details', onClick: () => (navigator.clipboard?.writeText(`${h.title}: ${h.text}`).catch(() => {}), setToast('Details copied.')) },
                        ]}
                      />
                    </td>
                  </tr>
                ))}
                {rows.length === 0 && (
                  <tr>
                    <td colSpan={6} className="ws-empty">
                      No history matches these filters.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
            </div>
          </section>

          <section className="db-card nt-hactivity" style={{ '--d': '0.18s' }}>
            <h3>
              <Icon name="clock" size={26} strokeWidth={1.7} /> Recent Activity Timeline
            </h3>
            <ol>
              {ACTIVITY_SEED.map((a, i) => (
                <li key={a.title} className={i === 3 ? 'is-warn' : i === 4 ? 'is-rose' : ''}>
                  <i />
                  <span className="nt-hactivity__icon">
                    <Icon name={a.icon} size={22} strokeWidth={1.5} />
                  </span>
                  <span className="nt-hactivity__text">
                    <b>{a.title}</b>
                    <small>{a.text}</small>
                  </span>
                  <time>{a.time}</time>
                </li>
              ))}
            </ol>
            <button type="button" className="nt-full" onClick={() => (clearAll(), setToast('Showing the full history.'))}>
              <Icon name="list" size={22} strokeWidth={1.7} /> View Full History <Icon name="arrowRight" size={20} strokeWidth={2.2} />
            </button>
          </section>
        </div>
      </div>

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
