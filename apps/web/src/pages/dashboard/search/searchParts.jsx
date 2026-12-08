import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useState } from 'react'

import Flag from '../../../components/common/Flag.jsx'
import Icon from '../../../components/common/Icon.jsx'
import Picture from '../../../components/common/Picture.jsx'
import { useTheme } from '../../../context/ThemeContext.jsx'

import { FILTERS } from './searchData.js'

// ------------------------------------------------------------
// Pieces shared by the Intelligent Search pages.
// ------------------------------------------------------------

// Green circle with a white tick, next to verified company names
export function Verified({ size = 22 }) {
  return (
    <span className="sr-verified" style={{ width: size, height: size }} title="Verified by Globiq">
      <Icon name="check" size={Math.round(size * 0.62)} strokeWidth={3.2} />
      <span className="sr-only">Verified</span>
    </span>
  )
}

// Round company logo (logo picture, or a fruit photo for companies without one)
export function CompanyLogo({ src, size = 64, square = false }) {
  const { isDark } = useTheme()
  const image = isDark && src === '/img/profile-logo.png' ? '/img/public-night/profile-logo-night.webp' : src
  return (
    <span className={`sr-logo${square ? ' sr-logo--square' : ''}`} style={{ width: size, height: size }}>
      <Picture src={image} alt="" sizes={`${size}px`} style={src.endsWith('.png') ? { objectFit: 'contain', padding: '10%' } : undefined} />
    </span>
  )
}

export function MarketChips({ markets, more }) {
  return (
    <span className="sr-markets">
      {markets.map(([flag, label]) => (
        <span key={label} className="sr-market">
          <Flag code={flag} />
          {label}
        </span>
      ))}
      {more ? <span className="sr-market sr-market--more">+{more} More</span> : null}
    </span>
  )
}

export function Tags({ items, tone = 'gold' }) {
  return (
    <span className="sr-tags">
      {items.map((item) => (
        <span key={item} className={`sr-tag sr-tag--${tone}`}>
          {item}
        </span>
      ))}
    </span>
  )
}

// The search box: input with a clear button, the Search button and the filter row.
//   withLabels: the filters show "Country: Egypt" (results page)
export function SearchBox({ query, onQuery, onSubmit, filters, onFilter, withLabels = false, kinds, kind, onKind }) {
  return (
    <form
      className="db-card sr-box"
      onSubmit={(event) => {
        event.preventDefault()
        onSubmit()
      }}
      role="search"
    >
      {kinds && (
        <div className="sr-kinds" role="tablist" aria-label="Search for">
          {kinds.map((item) => (
            <button
              key={item.id}
              type="button"
              role="tab"
              aria-selected={kind === item.id}
              className={`sr-kind${kind === item.id ? ' is-active' : ''}`}
              onClick={() => onKind(item.id)}
            >
              <Icon name={item.icon} size={24} strokeWidth={1.6} />
              {item.label}
            </button>
          ))}
        </div>
      )}

      <div className="sr-box__row">
        <label className="sr-input">
          <Icon name="search" size={24} strokeWidth={1.9} />
          <span className="sr-only">Search</span>
          <input value={query} onChange={(event) => onQuery(event.target.value)} placeholder="Search suppliers, buyers, products, or markets..." />
          {query && (
            <button type="button" className="sr-input__clear" aria-label="Clear search" onClick={() => onQuery('')}>
              <Icon name="x" size={20} strokeWidth={2.2} />
            </button>
          )}
        </label>

        <button type="submit" className="sr-btn sr-btn--primary sr-box__submit">
          <Icon name="search" size={20} strokeWidth={2} />
          Search
        </button>
      </div>

      <div className={`sr-filters${withLabels ? ' sr-filters--four' : ''}`}>
        {FILTERS.filter((filter) => !withLabels || filter.id !== 'size').map((filter) => (
          <label key={filter.id} className="sr-filter">
            <Icon name={filter.icon} size={20} strokeWidth={1.7} className="sr-filter__icon" />
            <span className="sr-filter__text">
              {withLabels ? `${filter.short || filter.label}: ${filters[filter.id] || 'Any'}` : filters[filter.id] || filter.label}
            </span>
            <Icon name="chevronDown" size={16} />
            <StyledSelect value={filters[filter.id] || ''} onChange={(event) => onFilter(filter.id, event.target.value)} aria-label={filter.label}>
              <option value="">{`Any ${filter.label.toLowerCase()}`}</option>
              {filter.options.map((option) => (
                <option key={option}>{option}</option>
              ))}
            </StyledSelect>
          </label>
        ))}
      </div>
    </form>
  )
}

// Save / Compare small toggles (remembered for this visit)
export function useToggleSet(initial = []) {
  const [set, setSet] = useState(() => new Set(initial))
  const toggle = (id) =>
    setSet((current) => {
      const next = new Set(current)
      if (next.has(id)) next.delete(id)
      else next.add(id)
      return next
    })
  return [set, toggle]
}
