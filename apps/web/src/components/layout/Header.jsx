import { useEffect, useState } from 'react'
import { Link, NavLink, useLocation } from 'react-router-dom'

import { NAV_ITEMS } from '../../data/navigation.js'
import BrandLogo from '../brand/LogoMark.jsx'
import Button from '../common/Button.jsx'
import Icon from '../common/Icon.jsx'

import './Header.css'

// Is this menu item the current page?
function isItemActive(item, pathname) {
  if (item.activeFor) {
    return item.activeFor.includes(pathname)
  }

  if (item.exact) {
    return pathname === item.to
  }

  return pathname.startsWith(item.to)
}

function DesktopNavItem({ item, pathname }) {
  const active = isItemActive(item, pathname)
  const hasMenu = Boolean(item.children)

  return (
    <li className={`nav-item ${hasMenu ? 'has-menu' : ''}`}>
      <Link
        to={item.to}
        className={`nav-link ${active ? 'is-active' : ''}`}
        aria-current={active ? 'page' : undefined}
      >
        {item.label}
        {hasMenu && <Icon name="chevronDown" size={14} className="nav-link__chevron" />}
      </Link>

      {hasMenu && (
        <ul className="nav-menu">
          {item.children.map((child) => (
            <li key={child.label}>
              <Link to={child.to} className="nav-menu__link">
                {child.label}
              </Link>
            </li>
          ))}
        </ul>
      )}
    </li>
  )
}

function LanguageMenu() {
  const [open, setOpen] = useState(false)

  return (
    <div className="lang" onBlur={() => setOpen(false)}>
      <button
        type="button"
        className="lang__button"
        aria-haspopup="listbox"
        aria-expanded={open}
        onClick={() => setOpen((value) => !value)}
      >
        <Icon name="globe" size={20} />
        <span>EN</span>
        <Icon name="chevronDown" size={14} />
      </button>

      {open && (
        <ul className="nav-menu nav-menu--open lang__menu" role="listbox">
          <li role="option" aria-selected="true" className="nav-menu__link is-selected">
            English
          </li>
          <li role="option" aria-disabled="true" className="nav-menu__link is-disabled">
            العربية (soon)
          </li>
        </ul>
      )}
    </div>
  )
}

// "Company" sits in the right pill (next to Explore Trade), the other items in the left pill
const RIGHT_ITEMS = ['Company']

export default function Header() {
  const { pathname } = useLocation()
  const [menuOpen, setMenuOpen] = useState(false)

  const onExplorePage = pathname.startsWith('/explore')

  // Close the mobile menu after every navigation.
  useEffect(() => {
    setMenuOpen(false)
  }, [pathname])

  return (
    <header className="site-header">
      <div className="site-header__bar">
        {/* ---------- Left: main navigation ---------- */}
        <nav className="pill pill--nav" aria-label="Main">
          <ul className="nav-list">
            {NAV_ITEMS.filter((item) => !RIGHT_ITEMS.includes(item.label)).map((item) => (
              <DesktopNavItem key={item.label} item={item} pathname={pathname} />
            ))}
          </ul>
        </nav>

        {/* ---------- Center: logo ---------- */}
        <Link to="/" className="site-header__brand" aria-label="Globiq home">
          <span className="site-header__divider" aria-hidden="true" />
          <BrandLogo size={84} />
          <span className="site-header__divider" aria-hidden="true" />
        </Link>

        {/* ---------- Right: tools ---------- */}
        <div className="pill pill--tools">
          <LanguageMenu />

          <Button
            to="/explore"
            size="sm"
            variant={onExplorePage ? 'green' : 'outline'}
            iconRight="search"
            className="tools__explore"
          >
            Explore Trade
          </Button>

          <ul className="nav-list nav-list--tools">
            {NAV_ITEMS.filter((item) => RIGHT_ITEMS.includes(item.label)).map((item) => (
              <DesktopNavItem key={item.label} item={item} pathname={pathname} />
            ))}
          </ul>

          <Button to="/sign-in" size="sm" variant="primary" icon="user" className="tools__signin">
            Sign In
          </Button>
        </div>

        {/* ---------- Mobile controls ---------- */}
        <div className="site-header__mobile">

          <button
            type="button"
            className="menu-button"
            aria-label={menuOpen ? 'Close menu' : 'Open menu'}
            aria-expanded={menuOpen}
            aria-controls="mobile-menu"
            onClick={() => setMenuOpen((value) => !value)}
          >
            <Icon name={menuOpen ? 'x' : 'menu'} size={24} />
          </button>
        </div>
      </div>

      {/* ---------- Mobile drawer ---------- */}
      <div
        id="mobile-menu"
        className={`mobile-menu ${menuOpen ? 'is-open' : ''}`}
        aria-hidden={!menuOpen}
      >
        <ul className="mobile-menu__list">
          {NAV_ITEMS.map((item) => (
            <li key={item.label}>
              <NavLink
                to={item.to}
                className={`mobile-menu__link ${isItemActive(item, pathname) ? 'is-active' : ''}`}
                tabIndex={menuOpen ? 0 : -1}
              >
                {item.label}
              </NavLink>
            </li>
          ))}
        </ul>

        <div className="mobile-menu__actions">
          <Button to="/explore" variant="outline" iconRight="search" tabIndex={menuOpen ? 0 : -1}>
            Explore Trade
          </Button>

          <Button to="/sign-in" variant="primary" icon="user" tabIndex={menuOpen ? 0 : -1}>
            Sign In
          </Button>
        </div>
      </div>
    </header>
  )
}
