import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { Avatar, PageHead, StatRow, Status } from '../parts.jsx'

import { DOC_STATUSES, DOC_TYPES, DOCUMENTS, LIBRARY_STATS } from './docData.js'

import './documents.css'

const RANGES = ['Date Range', 'Last 7 Days', 'Last 30 Days']

function ToolSelect({ icon, value, options, onChange, label }) {
  return (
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
  )
}

const STATUS_ICON = { Processed: 'checkCircle', 'In Processing': 'refresh', 'Needs Review': 'alert', 'Issues Found': 'xCircle' }

// ------------------------------------------------------------
// Document Agent -> My Documents: searchable, filterable table with pages.
// ------------------------------------------------------------
export default function MyDocuments() {
  const [query, setQuery] = useState('')
  const [type, setType] = useState('Document Type')
  const [status, setStatus] = useState('Status')
  const [range, setRange] = useState(RANGES[0])
  const [perPage, setPerPage] = useState(6)
  const [page, setPage] = useState(1)
  const [picked, setPicked] = useState(() => new Set())

  const rows = useMemo(() => {
    const q = query.trim().toLowerCase()
    return DOCUMENTS.filter(
      (doc) =>
        (type === 'Document Type' || doc.type === type) &&
        (status === 'Status' || doc.status === status) &&
        (range === 'Date Range' || range === 'Last 30 Days' || /Nov (1[4-9]|20)/.test(doc.date)) &&
        (!q || `${doc.file} ${doc.ref} ${doc.type} ${doc.owner}`.toLowerCase().includes(q)),
    )
  }, [query, type, status, range])

  const pages = Math.max(1, Math.ceil(rows.length / perPage))
  const current = Math.min(page, pages)
  const visible = rows.slice((current - 1) * perPage, current * perPage)
  const allPicked = visible.length > 0 && visible.every((doc) => picked.has(doc.id))

  const reset = () => {
    setQuery('')
    setType('Document Type')
    setStatus('Status')
    setRange(RANGES[0])
    setPage(1)
  }

  const togglePick = (id) =>
    setPicked((set) => {
      const next = new Set(set)
      if (next.has(id)) next.delete(id)
      else next.add(id)
      return next
    })

  return (
    <>
      <PageHead icon="fileText" titleA="My" titleB="Documents" text="Manage, search, and track all your trade documents in one place." />

      <StatRow stats={LIBRARY_STATS} />

      <div className="dc-toolbar">
        <label className="sr-input sr-input--small dc-toolbar__search">
          <Icon name="search" size={22} strokeWidth={1.9} />
          <span className="sr-only">Search documents</span>
          <input
            value={query}
            onChange={(event) => {
              setQuery(event.target.value)
              setPage(1)
            }}
            placeholder="Search by file name, invoice number, or PO number..."
          />
        </label>
        <ToolSelect icon="fileText" label="Document type" value={type} options={['Document Type', ...DOC_TYPES]} onChange={(v) => (setType(v), setPage(1))} />
        <ToolSelect icon="activity" label="Status" value={status} options={['Status', ...DOC_STATUSES]} onChange={(v) => (setStatus(v), setPage(1))} />
        <ToolSelect icon="calendar" label="Date range" value={range} options={RANGES} onChange={(v) => (setRange(v), setPage(1))} />
        <button type="button" className="dc-reset" onClick={reset}>
          Reset
        </button>
        <Link to="/dashboard/documents/processing" className="sr-btn sr-btn--primary dc-toolbar__upload">
          <Icon name="plus" size={20} strokeWidth={2.2} /> Upload Documents
        </Link>
      </div>

      <section className="db-card dc-library" style={{ '--d': '0.3s' }}>
        <div className="dc-table-wrap" role="region" aria-label="Trade documents, scroll horizontally to view all columns" tabIndex={0}>
          <table className="dc-table dc-table--library">
            <thead>
              <tr>
                <th>
                  <label className="dc-check">
                    <input
                      type="checkbox"
                      checked={allPicked}
                      onChange={() =>
                        setPicked((set) => {
                          const next = new Set(set)
                          visible.forEach((doc) => (allPicked ? next.delete(doc.id) : next.add(doc.id)))
                          return next
                        })
                      }
                    />
                    <span className="db-check db-check--sm" aria-hidden="true">
                      <Icon name="check" size={11} strokeWidth={3.2} />
                    </span>
                    <span className="sr-only">Select all</span>
                  </label>
                </th>
                <th>File Name</th>
                <th>Document Type</th>
                <th>Invoice / Reference</th>
                <th>Upload Date</th>
                <th>Processing Status</th>
                <th>Owner</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {visible.map((doc) => (
                <tr key={doc.id} className="dc-row">
                  <td>
                    <label className="dc-check">
                      <input type="checkbox" checked={picked.has(doc.id)} onChange={() => togglePick(doc.id)} />
                      <span className="db-check db-check--sm" aria-hidden="true">
                        <Icon name="check" size={11} strokeWidth={3.2} />
                      </span>
                      <span className="sr-only">Select {doc.file}</span>
                    </label>
                  </td>
                  <td>
                    <span className="dc-file">
                      <span className="dc-pdf">PDF</span>
                      <span>
                        <strong>{doc.file}</strong>
                        <small>{doc.size}</small>
                      </span>
                    </span>
                  </td>
                  <td>
                    <span className="dc-type">
                      <Icon name="fileText" size={17} strokeWidth={1.7} /> {doc.type}
                    </span>
                  </td>
                  <td>{doc.ref}</td>
                  <td className="dc-date">
                    {doc.date}
                    <small>{doc.time}</small>
                  </td>
                  <td>
                    <span className={`db-status db-status--${doc.status === 'Processed' ? 'green' : doc.status === 'In Processing' ? 'gold' : 'maroon'}`}>
                      <Icon name={STATUS_ICON[doc.status]} size={16} strokeWidth={2} /> {doc.status}
                    </span>
                  </td>
                  <td>
                    <span className="dc-owner">
                      <Avatar initials={doc.initials} />
                      {doc.owner}
                    </span>
                  </td>
                  <td>
                    <span className="dc-icons">
                      <Link to="/dashboard/documents/validation" aria-label={`View ${doc.file}`}>
                        <Icon name="eye" size={20} />
                      </Link>
                      <button type="button" aria-label={`Download ${doc.file}`}>
                        <Icon name="download" size={20} />
                      </button>
                      <button type="button" aria-label="More actions">
                        <Icon name="dots" size={20} />
                      </button>
                    </span>
                  </td>
                </tr>
              ))}
              {visible.length === 0 && (
                <tr>
                  <td colSpan={8} className="db-empty">
                    No documents match these filters.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        <footer className="dc-pager">
          <span>
            Showing {rows.length ? (current - 1) * perPage + 1 : 0} – {Math.min(current * perPage, rows.length)} of {rows.length} documents
          </span>
          <span className="db-mini-select dc-pager__size">
            <StyledSelect value={perPage} onChange={(event) => (setPerPage(Number(event.target.value)), setPage(1))} aria-label="Documents per page">
              <option value={6}>6 per page</option>
              <option value={10}>10 per page</option>
              <option value={20}>20 per page</option>
            </StyledSelect>
            <Icon name="chevronDown" size={14} />
          </span>
          <nav className="dc-pager__pages" aria-label="Pages">
            <button type="button" disabled={current === 1} onClick={() => setPage(current - 1)} aria-label="Previous page">
              <Icon name="chevronDown" size={16} className="dc-left" />
            </button>
            {Array.from({ length: pages }, (_, i) => i + 1)
              .slice(Math.max(0, Math.min(current - 3, pages - 5)), Math.max(0, Math.min(current - 3, pages - 5)) + 5)
              .map((n) => (
                <button key={n} type="button" className={n === current ? 'is-active' : ''} aria-current={n === current ? 'page' : undefined} onClick={() => setPage(n)}>
                  {n}
                </button>
              ))}
            <button type="button" disabled={current === pages} onClick={() => setPage(current + 1)} aria-label="Next page">
              <Icon name="chevronDown" size={16} className="dc-right" />
            </button>
          </nav>
        </footer>
      </section>
    </>
  )
}
