import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useMemo, useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { StatRow } from '../parts.jsx'

import { CASE_STATS, COUNTRIES, allTradeCases } from './wsData.js'
import { Pill, Toast, WsHead, WsPanel, downloadCsv } from './wsParts.jsx'

import './workspace.css'

const PER_PAGE = 5
const SORTS = ['Recently Updated', 'Oldest First', 'Case ID', 'Most Documents']

function FilterSelect({ label, value, options, onChange }) {
  return (
    <label className="ws-filter">
      <span>{label}:</span>
      <span className="ws-filter__box">
        {value}
        <Icon name="chevronDown" size={16} strokeWidth={2.2} />
        <StyledSelect value={value} onChange={(event) => onChange(event.target.value)} aria-label={label}>
          {options.map((option) => (
            <option key={option}>{option}</option>
          ))}
        </StyledSelect>
      </span>
    </label>
  )
}

// ------------------------------------------------------------
// Company Workspace -> Trade Cases: numbers, filters and the cases table
// ------------------------------------------------------------
export default function TradeCases() {
  const navigate = useNavigate()
  const location = useLocation()
  const [toast, setToast] = useState(location.state?.created ? `Trade case ${location.state.created} created.` : '')
  const [query, setQuery] = useState('')
  const [flow, setFlow] = useState('All')
  const [status, setStatus] = useState('All')
  const [country, setCountry] = useState('All')
  const [sort, setSort] = useState(SORTS[0])
  const [page, setPage] = useState(1)

  const cases = useMemo(() => allTradeCases(), [])

  const rows = useMemo(() => {
    const q = query.trim().toLowerCase()
    const list = cases.filter(
      (item) =>
        (flow === 'All' || item.flow === flow) &&
        (status === 'All' || item.status === status) &&
        (country === 'All' || item.country === country) &&
        (!q || `${item.id} ${item.title} ${item.detail} ${item.partner} ${item.country}`.toLowerCase().includes(q)),
    )
    if (sort === 'Oldest First') return [...list].reverse()
    if (sort === 'Case ID') return [...list].sort((a, b) => a.id.localeCompare(b.id))
    if (sort === 'Most Documents') return [...list].sort((a, b) => b.docs - a.docs)
    return list
  }, [cases, query, flow, status, country, sort])

  const pages = Math.max(1, Math.ceil(rows.length / PER_PAGE))
  const current = Math.min(page, pages)
  const visible = rows.slice((current - 1) * PER_PAGE, current * PER_PAGE)
  const set = (setter) => (value) => {
    setter(value)
    setPage(1)
  }

  const reset = () => {
    setQuery('')
    setFlow('All')
    setStatus('All')
    setCountry('All')
    setSort(SORTS[0])
    setPage(1)
  }

  const exportList = () => {
    downloadCsv(
      'globiq-trade-cases.csv',
      ['Case ID', 'Trade Case', 'Trade Flow', 'Partner', 'Country', 'Documents', 'Status', 'Last Updated'],
      rows.map((item) => [item.id, `${item.title} ${item.detail}`, item.flow, item.partner, item.country, item.docs, item.status, item.updated]),
    )
    setToast(`${rows.length} trade cases exported.`)
  }

  return (
    <>
      <WsHead kicker="Global Trade Operations" titleA="Manage Your" titleB="Trade Cases" text="Track import and export cases, documents, reviews, and next actions in one place." />

      <div className="ws-body">

      <div className="ws-stats">
        <StatRow stats={CASE_STATS} />
      </div>

      <div className="ws-actions">
        <Link to="/dashboard/workspace/new" className="sr-btn sr-btn--primary ws-btn-lg">
          <Icon name="plus" size={22} strokeWidth={2.2} /> Create Trade Case
        </Link>
        <button type="button" className="sr-btn sr-btn--outline-green ws-btn-lg" onClick={exportList}>
          <Icon name="download" size={22} strokeWidth={2} /> Export List
        </button>
      </div>

      <div className="ws-filters">
        <label className="ws-search">
          <Icon name="search" size={20} strokeWidth={2} />
          <span className="sr-only">Search cases</span>
          <input value={query} onChange={(event) => set(setQuery)(event.target.value)} placeholder="Search cases by ID, company, product, or partner..." />
        </label>
        <FilterSelect label="Trade Flow" value={flow} options={['All', 'Export', 'Import']} onChange={set(setFlow)} />
        <FilterSelect label="Case Status" value={status} options={['All', 'Active', 'Needs Attention', 'In Review', 'Closed']} onChange={set(setStatus)} />
        <FilterSelect label="Country" value={country} options={['All', ...COUNTRIES]} onChange={set(setCountry)} />
        <FilterSelect label="Sort" value={sort} options={SORTS} onChange={set(setSort)} />
        <button type="button" className="ws-reset" onClick={reset}>
          <Icon name="refresh" size={20} strokeWidth={2} /> Reset Filters
        </button>
      </div>

      <WsPanel icon="list" title="My Trade Cases" sub="An organized view of your company's international trade activity." className="ws-cases" delay={0.3}>
        <div className="ws-table-wrap" role="region" aria-label="Trade cases, scroll horizontally to view all columns" tabIndex={0}>
          <table className="ws-table ws-table--cases">
            <thead>
              <tr>
                <th>Case ID</th>
                <th>Trade Case</th>
                <th>Trade Flow</th>
                <th>Partner</th>
                <th>Documents</th>
                <th>Status</th>
                <th>Last Updated</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {visible.map((item, index) => (
                <tr key={item.id} className={item.status === 'Needs Attention' && index === 0 ? 'is-hot' : ''} onDoubleClick={() => navigate(`/dashboard/workspace/case/${item.id}`)}>
                  <td>
                    <span className="ws-id">
                      <Icon name="fileText" size={22} strokeWidth={1.6} />
                      {item.id}
                    </span>
                  </td>
                  <td className="ws-case-name">
                    {item.title} {item.detail}
                  </td>
                  <td>
                    <Pill>{item.flow}</Pill>
                  </td>
                  <td>{item.partner}</td>
                  <td className="ws-num">{item.docs}</td>
                  <td>
                    <Pill className="ws-pill--wide">{item.status}</Pill>
                  </td>
                  <td>{item.updated}</td>
                  <td>
                    <Link to={`/dashboard/workspace/case/${item.id}`} className="ws-view">
                      View Case <Icon name="arrowRight" size={16} strokeWidth={2.2} />
                    </Link>
                  </td>
                </tr>
              ))}
              {visible.length === 0 && (
                <tr>
                  <td colSpan={8} className="ws-empty">
                    No trade cases match these filters.{' '}
                    <button type="button" onClick={reset}>
                      Reset filters
                    </button>
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        <footer className="ws-pager">
          <span>
            Showing {rows.length ? (current - 1) * PER_PAGE + 1 : 0}–{Math.min(current * PER_PAGE, rows.length)} of {rows.length} trade cases
          </span>
          <button type="button" className="ws-pager__btn" disabled={current === 1} onClick={() => setPage(current - 1)}>
            Previous
          </button>
          {Array.from({ length: pages }, (_, index) => index + 1).map((n) => (
            <button key={n} type="button" className={`ws-pager__num${n === current ? ' is-active' : ''}`} aria-current={n === current ? 'page' : undefined} onClick={() => setPage(n)}>
              {n}
            </button>
          ))}
          <button type="button" className="ws-pager__btn" disabled={current === pages} onClick={() => setPage(current + 1)}>
            Next <Icon name="arrowRight" size={14} strokeWidth={2.2} />
          </button>
        </footer>
      </WsPanel>

      </div>

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
