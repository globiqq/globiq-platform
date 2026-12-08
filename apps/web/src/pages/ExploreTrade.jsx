import StyledSelect from '../components/common/StyledSelect.jsx'
import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'

import Button from '../components/common/Button.jsx'
import Chip from '../components/common/Chip.jsx'
import Flag from '../components/common/Flag.jsx'
import Icon from '../components/common/Icon.jsx'
import Reveal from '../components/common/Reveal.jsx'
import VerifiedBadge from '../components/common/VerifiedBadge.jsx'
import Hero, {
  HeroTag,
  HeroText,
  HeroTitle,
} from '../components/illustrations/Hero.jsx'
import PageShell from '../components/layout/PageShell.jsx'
import { FEATURES } from '../config/features.js'
import {
  COUNTRY_OPTIONS,
  EXPLORE_TABS,
  SORT_OPTIONS,
  SUPPLIERS,
} from '../data/exploreMock.js'

import Picture from '../components/common/Picture.jsx'

import './ExploreTrade.css'

const DEFAULT_QUERY = 'Fruits suppliers in Egypt'

// One row of the result list.
function SupplierRow({ supplier, view, delay }) {
  return (
    <Reveal delay={delay}>
      <article className={`supplier supplier--${view}`}>
        <Link to={`/explore/${supplier.slug}`} className="supplier__photo" aria-label={supplier.name}>
          <Picture src={supplier.photo} alt="" sizes="(max-width: 700px) 92vw, 340px" />
        </Link>

        <div className="supplier__main">
          <div className="supplier__head">
            <h3>
              <Link to={`/explore/${supplier.slug}`}>{supplier.name}</Link>
            </h3>

            {FEATURES.verifiedBadges ? (
              <VerifiedBadge size={22} />
            ) : (
              <Chip variant="outline">Demo</Chip>
            )}
          </div>

          <p className="supplier__meta">
            <span>
              <Icon name="pin" size={16} />
              {supplier.city}, {supplier.country}
            </span>

            <span className="supplier__sep" aria-hidden="true" />

            <span>{supplier.role}</span>
          </p>

          <p className="supplier__products">
            <strong>Main Products:</strong> {supplier.mainProducts}
          </p>

          <div className="supplier__tags">
            {supplier.tags.map((tag) => (
              <Chip key={tag} variant="gold">
                {tag}
              </Chip>
            ))}
          </div>

          <div className="supplier__facts">
            <div className="supplier__fact">
              <strong>Export Markets:</strong>

              {supplier.markets.map((market) => (
                <span key={market.label} className="supplier__market">
                  <Flag code={market.flag} />
                  {market.label}
                </span>
              ))}
            </div>

            <span className="supplier__sep supplier__sep--tall" aria-hidden="true" />

            <div className="supplier__fact">
              <strong>Certifications:</strong>

              <Icon name="checkCircle" size={16} className="supplier__tick" />

              {supplier.certifications.map((item) => (
                <Chip key={item} variant="gold">
                  {item}
                </Chip>
              ))}
            </div>
          </div>
        </div>

        <div className="supplier__action">
          <Button to={`/explore/${supplier.slug}`} variant="outlineMaroon" iconRight="arrowRight">
            View Profile
          </Button>
        </div>
      </article>
    </Reveal>
  )
}

export default function ExploreTrade() {
  const [tab, setTab] = useState('suppliers')
  const [query, setQuery] = useState(DEFAULT_QUERY)
  const [countries, setCountries] = useState(['Egypt'])
  const [sort, setSort] = useState('relevance')
  const [view, setView] = useState('list')

  const toggleCountry = (id) =>
    setCountries((current) =>
      current.includes(id) ? current.filter((item) => item !== id) : [...current, id],
    )

  const reset = () => {
    setQuery(DEFAULT_QUERY)
    setCountries(['Egypt'])
    setSort('relevance')
  }

  const results = useMemo(() => {
    if (tab !== 'suppliers') {
      return []
    }

    // Words such as "fruits suppliers in Egypt" should still match.
    const words = query
      .toLowerCase()
      .split(/\s+/)
      .filter((word) => word.length > 3 && !['suppliers', 'supplier', 'fruits', 'fruit'].includes(word))

    const list = SUPPLIERS.filter((supplier) => {
      if (countries.length > 0 && !countries.includes(supplier.country)) {
        return false
      }

      if (!FEATURES.tradeSearch || words.length === 0) {
        return true
      }

      const haystack = `${supplier.name} ${supplier.city} ${supplier.country} ${supplier.mainProducts}`.toLowerCase()

      return words.every((word) => haystack.includes(word))
    })

    if (sort === 'name') {
      return [...list].sort((a, b) => a.name.localeCompare(b.name))
    }

    return list
  }, [tab, query, countries, sort])

  const activeTab = EXPLORE_TABS.find((item) => item.id === tab)

  // Only three sample suppliers are listed, but the country counts
  // (Egypt 42 ...) are placeholders for the full database.
  const inCountries = SUPPLIERS.filter(
    (supplier) => countries.length === 0 || countries.includes(supplier.country),
  )
  const narrowed = results.length < inCountries.length
  const totalFound = narrowed
    ? results.length
    : COUNTRY_OPTIONS.filter((option) => countries.includes(option.id)).reduce(
        (sum, option) => sum + option.count,
        0,
      ) || results.length

  return (
    <PageShell>
      <Hero photo="/img/hero-explore.webp" align="left" short>
        <HeroTag icon={<Icon name="search" size={16} />}>Explore Trade</HeroTag>

        <HeroTitle tone="green">
          Discover Global
          <br />
          <span className="hero__title-accent">Trade Opportunities</span>
        </HeroTitle>

        <HeroText>
          Find suppliers, buyers, products, and markets worldwide with an
          AI-powered search.
        </HeroText>
      </Hero>

      <div className="container explore">
        {/* ---------------- Tabs + search ---------------- */}
        {FEATURES.tradeSearch && (
          <Reveal className="explore-search-card">
            <div className="explore-tabs" role="tablist" aria-label="Explore sections">
              {EXPLORE_TABS.map((item) => (
                <button
                  key={item.id}
                  type="button"
                  role="tab"
                  aria-selected={tab === item.id}
                  className={`explore-tab ${tab === item.id ? 'is-active' : ''}`}
                  onClick={() => setTab(item.id)}
                >
                  <Icon name={item.icon} size={22} />
                  {item.label}
                </button>
              ))}
            </div>

            <form
              className="explore-search"
              role="search"
              onSubmit={(event) => event.preventDefault()}
            >
              <div className="explore-search__field">
                <Icon name="search" size={22} />

                <label className="sr-only" htmlFor="explore-query">
                  Search
                </label>

                <input
                  id="explore-query"
                  type="text"
                  value={query}
                  onChange={(event) => setQuery(event.target.value)}
                  placeholder="Search suppliers, buyers, products, or markets"
                />

                {query && (
                  <button
                    type="button"
                    className="explore-search__clear"
                    aria-label="Clear search"
                    onClick={() => setQuery('')}
                  >
                    <Icon name="x" size={18} />
                  </button>
                )}
              </div>

              <Button type="submit" variant="primary" size="lg" icon="search">
                Search
              </Button>
            </form>
          </Reveal>
        )}

        {/* ---------------- Refine results ---------------- */}
        {FEATURES.tradeSearch && (
          <Reveal className="refine">
            <h2 className="refine__title">
              <Icon name="filter" size={22} />
              Refine Results
            </h2>

            <div className="refine__grid">
              <fieldset className="refine__group">
                <legend>
                  Country / Region
                  <Icon name="chevronDown" size={16} />
                </legend>

                {COUNTRY_OPTIONS.map((option) => (
                  <label key={option.id} className="check">
                    <input
                      type="checkbox"
                      checked={countries.includes(option.id)}
                      onChange={() => toggleCountry(option.id)}
                    />
                    <span className="check__box" aria-hidden="true">
                      <Icon name="check" size={14} strokeWidth={3} />
                    </span>
                    {option.id} ({option.count})
                  </label>
                ))}
              </fieldset>

              <div className="refine__selects">
                {['Fruit Type', 'Certifications', 'Export Markets'].map((label) => (
                  <button key={label} type="button" className="refine__select">
                    {label}
                    <Icon name="chevronDown" size={16} />
                  </button>
                ))}
              </div>

              <div className="refine__reset">
                <button type="button" className="btn-gold" onClick={reset}>
                  <Icon name="reset" size={18} />
                  Reset Filters
                </button>
              </div>
            </div>
          </Reveal>
        )}

        {/* ---------------- Results ---------------- */}
        <section className="results" aria-live="polite">
          <div className="results__head">
            <div>
              <h2>
                Search Results for: <span>&ldquo;{query || activeTab?.label}&rdquo;</span>
              </h2>

              <p>
                {results.length === 0
                  ? 'No results'
                  : `${totalFound} suppliers found`}
              </p>
            </div>

            <div className="results__tools">
              {FEATURES.tradeSearch && (
                <label className="sort">
                  <span>Sort by:</span>

                  <StyledSelect value={sort} onChange={(event) => setSort(event.target.value)}>
                    {SORT_OPTIONS.map((option) => (
                      <option key={option.id} value={option.id}>
                        {option.label}
                      </option>
                    ))}
                  </StyledSelect>

                  <Icon name="chevronDown" size={16} />
                </label>
              )}

              <div className="view-toggle" role="group" aria-label="Layout">
                <button
                  type="button"
                  className={view === 'grid' ? 'is-active' : ''}
                  aria-pressed={view === 'grid'}
                  aria-label="Grid view"
                  onClick={() => setView('grid')}
                >
                  <Icon name="grid" size={20} />
                </button>

                <button
                  type="button"
                  className={view === 'list' ? 'is-active' : ''}
                  aria-pressed={view === 'list'}
                  aria-label="List view"
                  onClick={() => setView('list')}
                >
                  <Icon name="list" size={20} />
                </button>
              </div>
            </div>
          </div>

          {results.length > 0 ? (
            <div className={`results__list results__list--${view}`}>
              {results.map((supplier, index) => (
                <SupplierRow key={supplier.slug} supplier={supplier} view={view} delay={index * 0.08} />
              ))}
            </div>
          ) : (
            <div className="results__empty">
              <Icon name="search" size={40} strokeWidth={1.4} />
              <h3>{tab === 'suppliers' ? 'No suppliers match your search' : 'Nothing to show here yet'}</h3>
              <p>{tab === 'suppliers' ? 'Try a different keyword or reset the filters.' : 'This section is coming soon.'}</p>
            </div>
          )}

          {results.length > 0 && (
            <nav className="pagination" aria-label="Pagination">
              <button type="button" disabled aria-label="Previous page">
                &lsaquo;
              </button>

              {[1, 2, 3, 4, 5].map((page) => (
                <button
                  key={page}
                  type="button"
                  className={page === 1 ? 'is-active' : ''}
                  aria-current={page === 1 ? 'page' : undefined}
                >
                  {page}
                </button>
              ))}

              <button type="button" aria-label="Next page">
                &rsaquo;
              </button>
            </nav>
          )}
        </section>

        {/* ---------------- Banner ---------------- */}
        <Reveal direction="zoom" className="trade-banner">
          <div>
            <h2>Ready to Start Your Trade Journey?</h2>
            <p>Create a free account and unlock advanced trade tools, market insights, and document services.</p>
          </div>

          <Button to="/sign-up" variant="light" size="lg" iconRight="arrowRight">
            Get Started Free
          </Button>
        </Reveal>
      </div>
    </PageShell>
  )
}
