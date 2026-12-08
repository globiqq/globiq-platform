import { useEffect, useRef, useState } from 'react'
import { Link, useLocation } from 'react-router-dom'

import { NAV_ITEMS } from '../../data/navigation.js'
import BrandLogo from '../brand/LogoMark.jsx'
import Button from '../common/Button.jsx'
import Icon from '../common/Icon.jsx'

import ThemeToggle from '../theme/ThemeToggle.jsx'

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

function LanguageMenu({ compact = false }) {
  const [open, setOpen] = useState(false)

  return (
    <div className={`lang ${compact ? 'lang--compact' : ''}`} onBlur={() => setOpen(false)}>
      <button
        type="button"
        className="lang__button"
        aria-label={compact ? 'Language' : undefined}
        aria-haspopup="listbox"
        aria-expanded={open}
        onClick={() => setOpen((value) => !value)}
      >
        <Icon name="globe" size={compact ? 22 : 20} />
        {!compact && <span>EN</span>}
        {!compact && <Icon name="chevronDown" size={14} />}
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

function MobileNavItem({ item, pathname, menuOpen }) {
  const active = isItemActive(item, pathname)
  const [expanded, setExpanded] = useState(active)
  const submenuId = 'mobile-' + item.label.toLowerCase()
  return (
    <li>
      <div className="mobile-menu__row">
        <Link to={item.to} className={'mobile-menu__link' + (active ? ' is-active' : '')}
          aria-current={pathname === item.to ? 'page' : undefined} tabIndex={menuOpen ? 0 : -1}>
          {item.label}
        </Link>
        {item.children && (
          <button type="button" className="mobile-menu__expand"
            aria-label={(expanded ? 'Collapse ' : 'Expand ') + item.label}
            aria-expanded={expanded} aria-controls={submenuId}
            tabIndex={menuOpen ? 0 : -1} onClick={() => setExpanded(value => !value)}>
            <Icon name="chevronDown" size={18} />
          </button>
        )}
      </div>
      {item.children && (
        <ul id={submenuId} className="mobile-menu__children" hidden={!expanded}>
          {item.children.map(child => (
            <li key={child.label}>
              <Link to={child.to} tabIndex={menuOpen && expanded ? 0 : -1}
                aria-current={pathname === child.to ? 'page' : undefined}>{child.label}</Link>
            </li>
          ))}
        </ul>
      )}
    </li>
  )
}

export default function Header() {
  const { pathname, hash } = useLocation()
  const [menuOpen, setMenuOpen] = useState(false)
  const menuButton = useRef(null)

  const onExplorePage = pathname.startsWith('/explore')

  // Close the mobile menu after every navigation.
  useEffect(() => {
    setMenuOpen(false)
  }, [pathname, hash])

  useEffect(() => {
    if (!menuOpen) return
    const dismiss = event => {
      if (event.key === 'Escape' || (event.type === 'pointerdown' && !event.target.closest('.site-header'))) {
        setMenuOpen(false)
        if (event.key === 'Escape') menuButton.current?.focus()
      }
    }
    window.addEventListener('keydown', dismiss)
    window.addEventListener('pointerdown', dismiss)
    return () => {
      window.removeEventListener('keydown', dismiss)
      window.removeEventListener('pointerdown', dismiss)
    }
  }, [menuOpen])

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
          <ThemeToggle />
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

        {/* ---------- Mobile, left: menu, search, language ---------- */}
        <div className="site-header__mobile site-header__mobile--start">
          <button ref={menuButton} type="button" className="menu-button"
            aria-label={menuOpen ? 'Close menu' : 'Open menu'} aria-expanded={menuOpen}
            aria-controls="mobile-menu" onClick={() => setMenuOpen(value => !value)}>
            <Icon name={menuOpen ? 'x' : 'menu'} size={22} />
          </button>
          <Link to="/explore" className="mobile-explore" aria-label="Explore Trade"
            aria-current={onExplorePage ? 'page' : undefined}>
            <Icon name="search" size={22} />
          </Link>
          <LanguageMenu compact />
        </div>

        {/* ---------- Mobile, right: sign in and night mode ---------- */}
        <div className="site-header__mobile site-header__mobile--end">
          <Link to="/sign-in" className="mobile-signin" aria-label="Sign In">
            <Icon name="user" size={22} />
          </Link>
          <ThemeToggle />
        </div>
      </div>

      {/* ---------- Mobile drawer ---------- */}
      <div
        id="mobile-menu"
        className={`mobile-menu ${menuOpen ? 'is-open' : ''}`}
        aria-hidden={!menuOpen}
        onClick={event => { if (event.target.closest('a')) setMenuOpen(false) }}
      >
        <ul className="mobile-menu__list">
          {NAV_ITEMS.map(item => (
            <MobileNavItem key={item.label + pathname} item={item} pathname={pathname} menuOpen={menuOpen} />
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
