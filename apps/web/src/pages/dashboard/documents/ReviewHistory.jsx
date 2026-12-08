import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { Avatar, PageHead, StatRow } from '../parts.jsx'

import { HISTORY_STATS, REVIEWERS, REVIEWS } from './docData.js'

import './documents.css'

const DECISION_STYLE = {
  Approved: ['green', 'check'],
  'Needs Revision': ['gold', 'alert'],
  Rejected: ['maroon', 'xCircle'],
}

function LabeledSelect({ label, icon, value, options, onChange }) {
  return (
    <div className="dc-lsel">
      <span className="dc-lsel__label">{label}</span>
      <label className="dc-select">
        <Icon name={icon} size={20} strokeWidth={1.7} />
        <span>{value}</span>
        <Icon name="chevronDown" size={16} />
        <StyledSelect value={value} onChange={(event) => onChange(event.target.value)} aria-label={label}>
          {options.map((option) => (
            <option key={option}>{option}</option>
          ))}
        </StyledSelect>
      </label>
    </div>
  )
}

// ------------------------------------------------------------
// Document Agent -> Review History
// ------------------------------------------------------------
export default function ReviewHistory() {
  const [query, setQuery] = useState('')
  const [type, setType] = useState('All Types')
  const [decision, setDecision] = useState('All Decisions')
  const [reviewer, setReviewer] = useState('All Reviewers')
  const [range, setRange] = useState('Last 30 Days')
  const [open, setOpen] = useState(null)

  const types = ['All Types', ...new Set(REVIEWS.map((r) => r.type))]
  const rows = useMemo(() => {
    const q = query.trim().toLowerCase()
    return REVIEWS.filter(
      (r) =>
        (type === 'All Types' || r.type === type) &&
        (decision === 'All Decisions' || r.decision === decision) &&
        (reviewer === 'All Reviewers' || REVIEWERS[r.reviewer][0] === reviewer) &&
        (!q || `${r.file} ${r.ref} ${r.case} ${r.comment}`.toLowerCase().includes(q)),
    )
  }, [query, type, decision, reviewer])

  const reset = () => {
    setQuery('')
    setType('All Types')
    setDecision('All Decisions')
    setReviewer('All Reviewers')
    setRange('Last 30 Days')
  }

  const exportCsv = () => {
    const header = ['#', 'Document', 'Reference', 'Trade Case', 'Reviewer', 'Decision', 'Comment', 'Reviewed At']
    const lines = rows.map((r, i) => [i + 1, r.file, r.ref, r.case, REVIEWERS[r.reviewer][0], r.decision, r.comment, r.at])
    const csv = [header, ...lines].map((line) => line.map((cell) => `"${String(cell).replace(/"/g, '""')}"`).join(',')).join('\n')
    const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' }))
    const a = document.createElement('a')
    a.href = url
    a.download = 'globiq-review-history.csv'
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <>
      <PageHead
        titleA="Review"
        titleB="History"
        extra={<Icon name="history" size={36} strokeWidth={1.8} className="db-head__after" />}
        text="Track all previous human review actions, decisions, and comments on your trade documents."
      />

      <StatRow stats={HISTORY_STATS} />

      <div className="db-card dc-filters" style={{ '--d': '0.25s' }}>
        <label className="sr-input sr-input--small">
          <Icon name="search" size={20} strokeWidth={1.9} />
          <span className="sr-only">Search reviews</span>
          <input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search documents, cases, or comments..." />
        </label>
        <LabeledSelect label="Document Type" icon="fileText" value={type} options={types} onChange={setType} />
        <LabeledSelect label="Decision" icon="checkSquare" value={decision} options={['All Decisions', 'Approved', 'Needs Revision', 'Rejected']} onChange={setDecision} />
        <LabeledSelect label="Reviewer" icon="user" value={reviewer} options={['All Reviewers', ...REVIEWERS.map((r) => r[0])]} onChange={setReviewer} />
        <LabeledSelect label="Date Range" icon="calendar" value={range} options={['Last 30 Days', 'Last 7 Days', 'This Year']} onChange={setRange} />
        <button type="button" className="dc-reset" onClick={reset}>
          <Icon name="refresh" size={18} /> Reset
        </button>
      </div>

      <section className="db-card dc-history" style={{ '--d': '0.32s' }}>
        <header className="db-panel__head">
          <h3 className="db-panel__title">
            <Icon name="fileText" size={26} strokeWidth={1.8} /> Review History <span className="dc-light">({128 - REVIEWS.length + rows.length})</span>
          </h3>
          <button type="button" className="sr-btn sr-btn--ghost sr-btn--sm" onClick={exportCsv}>
            <Icon name="download" size={16} /> Export History
          </button>
        </header>

        <div className="dc-table-wrap" role="region" aria-label="Review history, scroll horizontally to view all columns" tabIndex={0}>
          <table className="dc-table dc-table--history">
            <thead>
              <tr>
                <th>#</th>
                <th>Document</th>
                <th>Trade Case</th>
                <th>Reviewer</th>
                <th>Decision</th>
                <th>Comments</th>
                <th>Reviewed At</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((r, index) => {
                const [name, initials, role] = REVIEWERS[r.reviewer]
                const [tone, icon] = DECISION_STYLE[r.decision]
                return (
                  <tr key={r.id} className={`dc-row dc-hrow dc-hrow--${tone}`}>
                    <td className="dc-hrow__num">{index + 1}</td>
                    <td>
                      <span className="dc-file">
                        <span className="dc-pdf">PDF</span>
                        <span>
                          <strong>{r.file}</strong>
                          <small>
                            {r.type} • {r.ref}
                          </small>
                        </span>
                      </span>
                    </td>
                    <td>
                      <span className="sr-tag sr-tag--green">{r.case}</span>
                    </td>
                    <td>
                      <span className="dc-owner">
                        <Avatar initials={initials} />
                        <span>
                          <b>{name}</b>
                          <small>{role}</small>
                        </span>
                      </span>
                    </td>
                    <td>
                      <span className={`db-status db-status--${tone}`}>
                        <Icon name={icon} size={15} strokeWidth={2.4} /> {r.decision}
                      </span>
                    </td>
                    <td className="dc-comment">
                      <Icon name="comment" size={18} strokeWidth={1.6} />
                      <span>{r.comment}</span>
                    </td>
                    <td className="dc-muted dc-nowrap">
                      <Icon name="calendar" size={16} strokeWidth={1.7} /> {r.at}
                    </td>
                    <td className="dc-menu-cell">
                      <button type="button" className="dc-dots" aria-expanded={open === r.id} aria-label="Actions" onClick={() => setOpen(open === r.id ? null : r.id)}>
                        <Icon name="dots" size={20} />
                      </button>
                      {open === r.id && (
                        <ul className="db-pop dc-pop">
                          <li>
                            <Link to="/dashboard/documents/validation">
                              <Icon name="eye" size={16} /> Open document
                            </Link>
                          </li>
                          <li>
                            <Link to="/dashboard/documents/validation">
                              <Icon name="refresh" size={16} /> Review again
                            </Link>
                          </li>
                        </ul>
                      )}
                    </td>
                  </tr>
                )
              })}
              {rows.length === 0 && (
                <tr>
                  <td colSpan={8} className="db-empty">
                    No reviews match these filters.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </section>
    </>
  )
}
