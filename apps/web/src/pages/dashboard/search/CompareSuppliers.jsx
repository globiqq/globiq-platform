import { useState } from 'react'
import { Link } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { SUPPLIERS } from '../../../data/exploreMock.js'
import { PageHead, Panel } from '../parts.jsx'

import { COMPARE, COMPARE_AI, COMPARE_ROWS } from './searchData.js'
import { CompanyLogo, MarketChips, Tags, Verified } from './searchParts.jsx'

import './search.css'

function Cell({ supplier, row }) {
  const facts = COMPARE[supplier.slug]
  const best = facts.best.includes(row.id)

  let content
  switch (row.id) {
    case 'type':
      content = 'Supplier & Exporter'
      break
    case 'products':
      content = <Tags items={facts.products} />
      break
    case 'certs':
      content = (
        <span className="cmp-certs">
          {facts.certs.map((cert, i) => (
            <span key={cert}>
              <Icon name={i === 0 ? 'checkCircle' : 'target'} size={16} strokeWidth={2} className="db-text--green" />
              {cert}
            </span>
          ))}
        </span>
      )
      break
    case 'markets':
      content = <MarketChips markets={facts.markets} more={facts.more} />
      break
    case 'readiness':
      content = (
        <span className="cmp-score">
          <b>{facts.readiness}%</b>
          <i>
            <em style={{ width: `${facts.readiness}%` }} />
          </i>
        </span>
      )
      break
    default:
      content = facts[row.id]
  }

  return (
    <td className={best ? 'is-best' : ''}>
      {best ? (
        <span className="cmp-best">
          <span className="sr-tick">
            <Icon name="check" size={12} strokeWidth={3.4} />
          </span>
          {content}
        </span>
      ) : (
        content
      )}
    </td>
  )
}

// ------------------------------------------------------------
// Intelligent Search -> Compare Suppliers
// ------------------------------------------------------------
export default function CompareSuppliers() {
  const [query, setQuery] = useState('Egyptian citrus exporters')
  const [short, setShort] = useState(() => new Set())
  const [saved, setSaved] = useState(false)
  const [note, setNote] = useState('')

  const toggleShort = (slug) =>
    setShort((current) => {
      const next = new Set(current)
      if (next.has(slug)) next.delete(slug)
      else next.add(slug)
      return next
    })

  // Downloads the comparison as a CSV file (opens in Excel)
  const exportCsv = () => {
    const header = ['Criteria', ...SUPPLIERS.map((s) => s.name)]
    const rows = COMPARE_ROWS.map((row) => [
      row.label,
      ...SUPPLIERS.map((s) => {
        const f = COMPARE[s.slug]
        if (row.id === 'type') return 'Supplier & Exporter'
        if (row.id === 'products') return f.products.join(' / ')
        if (row.id === 'certs') return f.certs.join(' / ')
        if (row.id === 'markets') return `${f.markets.map((m) => m[1]).join(' / ')} +${f.more}`
        if (row.id === 'readiness') return `${f.readiness}%`
        return f[row.id]
      }),
    ])
    const csv = [header, ...rows].map((line) => line.map((cell) => `"${String(cell).replace(/"/g, '""')}"`).join(',')).join('\n')
    const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' }))
    const a = document.createElement('a')
    a.href = url
    a.download = 'globiq-supplier-comparison.csv'
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <>
      <PageHead
        compact
        titleA="Compare"
        titleB="suppliers"
        text="Evaluate suppliers side by side to find the best fit for your sourcing needs, including certifications and export readiness."
      />

      <div className="cmp-toolbar">
        <label className="sr-input sr-input--small">
          <Icon name="search" size={22} strokeWidth={1.9} />
          <span className="sr-only">Search</span>
          <input value={query} onChange={(event) => setQuery(event.target.value)} />
        </label>
        <span className="db-top__rule" aria-hidden="true" />
        <button type="button" className="sr-btn sr-btn--outline-green" onClick={exportCsv}>
          <Icon name="download" size={18} /> Export Comparison
        </button>
        <button
          type="button"
          className="sr-btn sr-btn--primary"
          onClick={() => {
            setShort(new Set(SUPPLIERS.map((s) => s.slug)))
            setNote('All three suppliers were added to your shortlist.')
          }}
        >
          <Icon name="bookmark" size={18} /> Create Shortlist
        </button>
      </div>

      <div className="cmp-layout">
        <div className="cmp-main">
          <div className="cmp-cards">
            {SUPPLIERS.map((supplier, index) => {
              const facts = COMPARE[supplier.slug]
              return (
                <article key={supplier.slug} className={`db-card cmp-card${index === 0 ? ' is-top' : ''}`} style={{ '--d': `${0.15 + index * 0.07}s` }}>
                  <div className="cmp-card__head">
                    <CompanyLogo src={facts.logo} size={76} square />
                    <div>
                      <h3>
                        <Link to={`/dashboard/search/company/${supplier.slug}`}>{supplier.name}</Link> <Verified size={20} />
                      </h3>
                      <p>
                        <Icon name="pin" size={14} strokeWidth={2} /> {supplier.city}, {supplier.country}
                      </p>
                      <p>
                        <b>Main Products:</b> {facts.products.join(', ')}
                      </p>
                    </div>
                  </div>
                  <div className="cmp-card__score">
                    <Icon name="target" size={28} strokeWidth={1.7} />
                    <span>
                      <small>Match Score</small>
                      <strong>{facts.match}%</strong>
                    </span>
                    <em>
                      <Icon name="check" size={14} strokeWidth={2.6} /> {facts.fit}
                    </em>
                  </div>
                </article>
              )
            })}
          </div>

          <div role="region" aria-label="Supplier comparison, scroll horizontally to view all suppliers" tabIndex={0} className="db-card cmp-table-wrap" style={{ '--d': '0.35s' }}>
            <table className="cmp-table">
              <thead>
                <tr>
                  <th scope="col">
                    <span className="db-panel__title">
                      <Icon name="list" size={24} strokeWidth={1.8} /> Comparison Criteria
                    </span>
                  </th>
                  {SUPPLIERS.map((supplier) => (
                    <th key={supplier.slug} scope="col">
                      <span className="cmp-table__name">
                        <img src={COMPARE[supplier.slug].logo} alt="" />
                        {supplier.name}
                      </span>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {COMPARE_ROWS.map((row) => (
                  <tr key={row.id}>
                    <th scope="row">
                      <Icon name={row.icon} size={20} strokeWidth={1.7} />
                      {row.label}
                    </th>
                    {SUPPLIERS.map((supplier) => (
                      <Cell key={supplier.slug} supplier={supplier} row={row} />
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <aside className="cmp-side">
          <Panel icon="sparkle" title="AI Recommendations" delay={0.25}>
            <ul className="cmp-ai">
              {COMPARE_AI.map((item) => (
                <li key={item.title}>
                  <Icon name={item.icon} size={28} strokeWidth={1.6} />
                  <span>
                    <strong>{item.title}</strong>
                    <small>{item.text}</small>
                  </span>
                </li>
              ))}
            </ul>
          </Panel>

          <Panel icon="bookmark" title={`Shortlist (${short.size}/3)`} delay={0.32}>
            <p className="cmp-short__hint">Select suppliers to add to your shortlist.</p>
            <ul className="cmp-short">
              {SUPPLIERS.map((supplier) => (
                <li key={supplier.slug}>
                  <label>
                    <input type="checkbox" checked={short.has(supplier.slug)} onChange={() => toggleShort(supplier.slug)} />
                    <span className="db-check" aria-hidden="true">
                      <Icon name="check" size={13} strokeWidth={3} />
                    </span>
                    <img src={COMPARE[supplier.slug].logo} alt="" />
                    {supplier.name} <Verified size={18} />
                  </label>
                </li>
              ))}
            </ul>

            <div className="cmp-short__actions">
              <Link to="/dashboard/workspace" className="sr-btn sr-btn--outline-green">
                <Icon name="briefcase" size={18} /> Add to Trade Case
              </Link>
              <button type="button" className="sr-btn sr-btn--primary" onClick={() => setNote(short.size ? 'Contact requests sent to the shortlisted suppliers.' : 'Select at least one supplier first.')}>
                <Icon name="mail" size={18} /> Request Contact
              </button>
              <button type="button" className={`sr-btn sr-btn--ghost${saved ? ' is-on' : ''}`} onClick={() => setSaved(true)}>
                <Icon name="bookmark" size={18} /> {saved ? 'Comparison Saved' : 'Save Comparison'}
              </button>
            </div>
            {note && (
              <p className="cmp-note" role="status">
                {note}
              </p>
            )}
          </Panel>
        </aside>
      </div>
    </>
  )
}
