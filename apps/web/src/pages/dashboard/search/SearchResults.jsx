import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useMemo, useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'

import Flag from '../../../components/common/Flag.jsx'
import Icon from '../../../components/common/Icon.jsx'
import Picture from '../../../components/common/Picture.jsx'
import { SUPPLIERS } from '../../../data/exploreMock.js'
import { PageHead, StatRow } from '../parts.jsx'

import { COMPARE, REFINE_GROUPS, RESULT_STATS, RESULTS_TOTAL } from './searchData.js'
import { SearchBox, Tags, useToggleSet, Verified } from './searchParts.jsx'

import './search.css'

const DEFAULT_FILTERS = { country: 'Egypt', product: 'Citrus', cert: 'GlobalG.A.P', markets: 'EU/GCC' }

function RefineGroup({ group, checked, onToggle }) {
  const [open, setOpen] = useState(true)

  return (
    <div className="sr-refine__group">
      <button type="button" className="sr-refine__head" aria-expanded={open} onClick={() => setOpen((v) => !v)}>
        {group.title}
        <Icon name="chevronDown" size={16} className={open ? 'is-open' : ''} />
      </button>

      {open && (
        <ul>
          {group.items.map(([label, count]) => {
            const id = `${group.id}:${label}`
            return (
              <li key={label}>
                <label>
                  <input type="checkbox" checked={checked.has(id)} onChange={() => onToggle(id)} />
                  <span className="db-check db-check--sm" aria-hidden="true">
                    <Icon name="check" size={11} strokeWidth={3.2} />
                  </span>
                  {label} ({count})
                </label>
              </li>
            )
          })}
        </ul>
      )}
    </div>
  )
}

// ------------------------------------------------------------
// Intelligent Search -> Results
// Search box, numbers, "refine results" filters and the matching suppliers.
// (The example list always shows the three example suppliers; with the
//  Backend the checked filters are sent with the search.)
// ------------------------------------------------------------
export default function SearchResults() {
  const navigate = useNavigate()
  const [params] = useSearchParams()
  const initialQuery = params.get('q') || 'Egyptian citrus exporters in Egypt'
  const [query, setQuery] = useState(initialQuery)
  const [filters, setFilters] = useState(() => {
    const fromUrl = {}
    ;['country', 'product', 'cert', 'markets'].forEach((key) => params.get(key) && (fromUrl[key] = params.get(key)))
    return Object.keys(fromUrl).length ? fromUrl : DEFAULT_FILTERS
  })
  const [checked, setChecked] = useState(
    () => new Set(REFINE_GROUPS.flatMap((group) => group.items.filter((item) => item[2]).map(([label]) => `${group.id}:${label}`))),
  )
  const [sort, setSort] = useState('relevance')
  const [view, setView] = useState('list')
  const [saved, toggleSaved] = useToggleSet()
  const [compare, toggleCompare] = useToggleSet()

  const toggleCheck = (id) =>
    setChecked((current) => {
      const next = new Set(current)
      if (next.has(id)) next.delete(id)
      else next.add(id)
      return next
    })

  const list = useMemo(() => {
    const items = [...SUPPLIERS]
    if (sort === 'name') items.sort((a, b) => a.name.localeCompare(b.name))
    if (sort === 'match') items.sort((a, b) => COMPARE[b.slug].match - COMPARE[a.slug].match)
    return items
  }, [sort])

  const title = initialQuery.replace(/\s+in egypt$/i, '')

  return (
    <>
      <PageHead
        compact
        titleA="Search results for"
        titleB={title}
        text="Verified suppliers with AI-powered discovery, screening, and trade intelligence."
      />

      <SearchBox
        withLabels
        query={query}
        onQuery={setQuery}
        onSubmit={() => navigate(`/dashboard/search/results?q=${encodeURIComponent(query || 'All suppliers')}`)}
        filters={filters}
        onFilter={(id, value) => setFilters((current) => ({ ...current, [id]: value }))}
      />

      <StatRow stats={RESULT_STATS} />

      <div className="sr-results">
        <aside className="db-card sr-refine" style={{ '--d': '0.3s' }}>
          <h3 className="db-panel__title">
            <Icon name="filter" size={24} strokeWidth={1.8} /> Refine Results
          </h3>
          {REFINE_GROUPS.map((group) => (
            <RefineGroup key={group.id} group={group} checked={checked} onToggle={toggleCheck} />
          ))}
          <button type="button" className="sr-btn sr-btn--soft sr-refine__reset" onClick={() => setChecked(new Set())}>
            <Icon name="refresh" size={16} /> Reset Filters
          </button>
        </aside>

        <section className="sr-list-wrap">
          <div className="sr-list-head">
            <p>
              <strong>{RESULTS_TOTAL}</strong> suppliers found
            </p>
            <label className="sr-sort">
              Sort by:
              <span className="db-mini-select">
                <StyledSelect value={sort} onChange={(event) => setSort(event.target.value)}>
                  <option value="relevance">Relevance</option>
                  <option value="match">Match score</option>
                  <option value="name">Name (A–Z)</option>
                </StyledSelect>
                <Icon name="chevronDown" size={14} />
              </span>
            </label>
            <div className="sr-view" role="group" aria-label="View">
              <button type="button" className={view === 'grid' ? 'is-active' : ''} aria-pressed={view === 'grid'} onClick={() => setView('grid')} aria-label="Grid view">
                <Icon name="gridView" size={18} />
              </button>
              <button type="button" className={view === 'list' ? 'is-active' : ''} aria-pressed={view === 'list'} onClick={() => setView('list')} aria-label="List view">
                <Icon name="list" size={18} />
              </button>
            </div>
          </div>

          <ul className={`sr-list sr-list--${view}`}>
            {list.map((supplier, index) => {
              const facts = COMPARE[supplier.slug]
              return (
                <li key={supplier.slug} className="db-card sr-item" style={{ '--d': `${0.35 + index * 0.07}s` }}>
                  <Link to={`/dashboard/search/company/${supplier.slug}`} className="sr-item__photo" tabIndex={-1}>
                    <Picture src={supplier.photo} alt="" sizes="200px" />
                  </Link>

                  <div className="sr-item__body">
                    <h3 className="sr-item__name">
                      <Link to={`/dashboard/search/company/${supplier.slug}`}>{supplier.name}</Link> <Verified />
                    </h3>
                    <p className="sr-item__meta">
                      <Icon name="pin" size={15} strokeWidth={2} /> {supplier.city}, {supplier.country}
                      <i aria-hidden="true" />
                      {supplier.role}
                    </p>
                    <p className="sr-item__products">
                      <b>Main Products:</b> {facts.products.join(', ')}
                    </p>
                    <Tags items={facts.products} />
                    <p className="sr-item__facts">
                      <b>Export Markets:</b>
                      {supplier.markets.map((market) => (
                        <span key={market.label} className="sr-item__flag">
                          <Flag code={market.flag} /> {market.label}
                        </span>
                      ))}
                      <i aria-hidden="true" />
                      <b>Certifications:</b>
                      <Icon name="checkCircle" size={15} strokeWidth={2} className="db-text--green" />
                      {supplier.certifications.map((cert) => (
                        <span key={cert} className="sr-tag sr-tag--gold">
                          {cert.replace(/\.$/, '')}
                        </span>
                      ))}
                    </p>
                  </div>

                  <div className="sr-item__actions">
                    <Link to={`/dashboard/search/company/${supplier.slug}`} className="sr-btn sr-btn--outline">
                      View Profile <Icon name="arrowRight" size={17} strokeWidth={2.2} />
                    </Link>
                    <div>
                      <button type="button" className={`sr-btn sr-btn--ghost${saved.has(supplier.slug) ? ' is-on' : ''}`} aria-pressed={saved.has(supplier.slug)} onClick={() => toggleSaved(supplier.slug)}>
                        <Icon name="bookmark" size={16} /> {saved.has(supplier.slug) ? 'Saved' : 'Save'}
                      </button>
                      <button type="button" className={`sr-btn sr-btn--ghost${compare.has(supplier.slug) ? ' is-on' : ''}`} aria-pressed={compare.has(supplier.slug)} onClick={() => toggleCompare(supplier.slug)}>
                        <Icon name="scale" size={16} /> Compare
                      </button>
                    </div>
                  </div>
                </li>
              )
            })}
          </ul>

          {compare.size > 0 && (
            <div className="sr-compare-bar">
              <span>
                {compare.size} supplier{compare.size > 1 ? 's' : ''} selected to compare
              </span>
              <Link to="/dashboard/search/compare" className="sr-btn sr-btn--primary sr-btn--sm">
                Compare now <Icon name="arrowRight" size={15} strokeWidth={2.2} />
              </Link>
            </div>
          )}

          <div className="sr-ai-banner" style={{ '--d': '0.6s' }}>
            <Icon name="sparkle" size={36} strokeWidth={1.4} />
            <div className="sr-ai-banner__text">
              <strong>AI Recommendation</strong>
              <small>
                Top matches for “{title}” based on supplier fit, certifications, and export readiness.
              </small>
            </div>
            <div className="sr-ai-banner__chips">
              {SUPPLIERS.map((supplier) => (
                <Link key={supplier.slug} to={`/dashboard/search/company/${supplier.slug}`} className="sr-ai-chip">
                  <Verified size={18} /> {supplier.name}
                </Link>
              ))}
            </div>
            <Link to="/dashboard/search/compare" className="sr-btn sr-btn--light sr-btn--sm">
              View All 6 <Icon name="arrowRight" size={15} strokeWidth={2.2} />
            </Link>
          </div>
        </section>
      </div>
    </>
  )
}
