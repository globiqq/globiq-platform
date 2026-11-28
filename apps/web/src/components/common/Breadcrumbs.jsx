import { Link } from 'react-router-dom'

import Icon from './Icon.jsx'

// ------------------------------------------------------------
// items: [{ label, to? }]  (the last item is the current page)
// A small home icon is always shown first.
// ------------------------------------------------------------
export default function Breadcrumbs({ items }) {
  return (
    <nav className="breadcrumbs" aria-label="Breadcrumb">
      <ol className="breadcrumbs__list">
        <li className="breadcrumbs__item">
          <Link to="/" className="breadcrumbs__home" aria-label="Home">
            <Icon name="globe" size={18} />
          </Link>
        </li>

        {items.map((item, index) => {
          const isLast = index === items.length - 1

          return (
            <li key={item.label} className="breadcrumbs__item">
              <span className="breadcrumbs__separator" aria-hidden="true">
                &rsaquo;
              </span>

              {item.to && !isLast ? (
                <Link to={item.to} className="breadcrumbs__link">
                  {item.label}
                </Link>
              ) : (
                <span
                  className="breadcrumbs__current"
                  aria-current={isLast ? 'page' : undefined}
                >
                  {item.label}
                </span>
              )}
            </li>
          )
        })}
      </ol>
    </nav>
  )
}
