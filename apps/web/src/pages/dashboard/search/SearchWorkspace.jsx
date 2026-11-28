import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import Flag from '../../../components/common/Flag.jsx'
import Icon from '../../../components/common/Icon.jsx'
import { SUPPLIERS } from '../../../data/exploreMock.js'
import { PageHead, Panel, StatRow } from '../parts.jsx'

import { COMPARE, DEFAULT_QUERY, RECENT_SEARCHES, RECOMMENDED_FILTERS, SAVED_COLLECTIONS, SEARCH_KINDS, SEARCH_TIPS, WORKSPACE_STATS } from './searchData.js'
import { CompanyLogo, SearchBox, Verified } from './searchParts.jsx'

import './search.css'

// ------------------------------------------------------------
// Intelligent Search -> Search Workspace
// The search box (with what to search for and filters), recent searches,
// tips, recommended filters, saved collections and suggested companies.
// ------------------------------------------------------------
export default function SearchWorkspace() {
  const navigate = useNavigate()
  const [kind, setKind] = useState('suppliers')
  const [query, setQuery] = useState(DEFAULT_QUERY)
  const [filters, setFilters] = useState({})
  const [picked, setPicked] = useState(() => new Set(['Fresh Produce']))

  const go = (text = query) => {
    const params = new URLSearchParams({ q: text || 'All suppliers', kind })
    Object.entries(filters).forEach(([key, value]) => value && params.set(key, value))
    navigate(`/dashboard/search/results?${params}`)
  }

  const togglePick = (label) =>
    setPicked((current) => {
      const next = new Set(current)
      if (next.has(label)) next.delete(label)
      else next.add(label)
      return next
    })

  return (
    <>
      <PageHead
        compact
        titleA="Find the right"
        titleB="trade partners"
        titleC="faster"
        text="Search suppliers, buyers, products, and markets with AI-powered discovery and verified company data."
      />

      <SearchBox
        kinds={SEARCH_KINDS}
        kind={kind}
        onKind={setKind}
        query={query}
        onQuery={setQuery}
        onSubmit={() => go()}
        filters={filters}
        onFilter={(id, value) => setFilters((current) => ({ ...current, [id]: value }))}
      />

      <StatRow stats={WORKSPACE_STATS} />

      <div className="sr-grid sr-grid--workspace">
        <div className="db-stack">
          <Panel icon="clock" title="Recent Searches" link={{ label: 'View All', to: '/dashboard/search/results' }} delay={0.3}>
            <ul className="sr-recent">
              {RECENT_SEARCHES.map((item) => (
                <li key={item.text}>
                  <button type="button" onClick={() => go(item.text)}>
                    <Icon name="search" size={18} strokeWidth={2} />
                    <span>{item.text}</span>
                    <small>{item.time}</small>
                  </button>
                </li>
              ))}
            </ul>
          </Panel>

          <Panel icon="bulb" title="Search Tips" delay={0.36}>
            <ul className="sr-tips">
              {SEARCH_TIPS.map((tip) => (
                <li key={tip}>
                  <span className="sr-tick">
                    <Icon name="check" size={12} strokeWidth={3.4} />
                  </span>
                  {tip}
                </li>
              ))}
            </ul>
          </Panel>
        </div>

        <div className="db-stack">
          <Panel icon="filter" title="Recommended Filters" delay={0.34}>
            <div className="sr-chips">
              {RECOMMENDED_FILTERS.map((item) => (
                <button
                  key={item.label}
                  type="button"
                  aria-pressed={picked.has(item.label)}
                  className={`sr-chip${picked.has(item.label) ? ' is-on' : ''}`}
                  onClick={() => togglePick(item.label)}
                >
                  {item.flag ? <Flag code={item.flag} /> : <Icon name={item.icon} size={20} strokeWidth={1.7} />}
                  {item.label}
                </button>
              ))}
            </div>
          </Panel>

          <Panel icon="folder" title="Saved Collections" link={{ label: 'View All', to: '/dashboard/search/results' }} delay={0.4}>
            <ul className="sr-collections">
              {SAVED_COLLECTIONS.map((item) => (
                <li key={item.title}>
                  <Link to="/dashboard/search/results">
                    <span className="db-act-icon db-tone--gold">
                      <Icon name="folder" size={20} strokeWidth={1.7} />
                    </span>
                    <span className="sr-collections__text">
                      <strong>{item.title}</strong>
                      <small>{item.meta}</small>
                    </span>
                    <span className="db-round-go">
                      <Icon name="arrowRight" size={15} strokeWidth={2.2} />
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          </Panel>
        </div>

        <div className="db-stack">
          <Panel icon="users" title="Suggested Companies" link={{ label: 'View All', to: '/dashboard/search/results' }} delay={0.38}>
            <ul className="sr-suggested">
              {SUPPLIERS.map((supplier) => (
                <li key={supplier.slug}>
                  <CompanyLogo src={COMPARE[supplier.slug].logo} size={62} square />
                  <span className="sr-suggested__text">
                    <strong>
                      {supplier.name} <Verified size={18} />
                    </strong>
                    <small>
                      <Icon name="pin" size={13} strokeWidth={2} /> {supplier.city}, {supplier.country}
                    </small>
                    <small>
                      <b>Main Products:</b> {supplier.mainProducts}
                    </small>
                  </span>
                  <Link to={`/dashboard/search/company/${supplier.slug}`} className="sr-btn sr-btn--outline sr-btn--sm">
                    View <Icon name="arrowRight" size={15} strokeWidth={2.2} />
                  </Link>
                </li>
              ))}
            </ul>
          </Panel>

          <Link to="/dashboard/search/results" className="sr-ai-card" style={{ '--d': '0.46s' }}>
            <Icon name="sparkle" size={34} strokeWidth={1.5} />
            <span>
              <strong>Ask Globiq AI</strong>
              <small>Get search guidance, filter suggestions, and market insights.</small>
            </span>
            <span className="sr-btn sr-btn--light sr-btn--sm">
              Ask AI <Icon name="arrowRight" size={15} strokeWidth={2.2} />
            </span>
          </Link>
        </div>
      </div>
    </>
  )
}
