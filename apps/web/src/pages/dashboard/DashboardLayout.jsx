import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import { Link, NavLink, Outlet, useLocation } from 'react-router-dom'

import { authSession } from '../../auth/authSession.js'
import Icon from '../../components/common/Icon.jsx'
import DashboardThemeToggle from './DashboardThemeToggle.jsx'

import { tabs as sentinelTabs } from './sentinel/data.js'
import { DotGlobe } from './Charts.jsx'
import { USER } from './dashboardData.js'
import { useNotif } from './notifications/notifData.js'

import '@fontsource/dm-serif-display/latin-400.css'
import '@fontsource/roboto-condensed/latin-400.css'
import '@fontsource/roboto-condensed/latin-500.css'
import '@fontsource/roboto-condensed/latin-600.css'
import '@fontsource/roboto-condensed/latin-700.css'

import globiqLogo from './globiq-logo.png'
import './dashboard.css'
import sourceReferenceLayouts from './referenceLayout.json'
import './reference-layout.css'
import './overview-layout.css'
import './overview-night.css'
import './overview-reference-match.css'
import './search/search-layout.css'
import './search/search-night.css'
import './documents/documents-layout.css'
import './documents/documents-night.css'
import './team/team-layout.css'
import './team/team-night.css'
import './notifications/notifications-layout.css'
import './workspace/workspace-layout.css'
import './support/settings-layout.css'
import './support/help-layout.css'
import './shared-sidebar.css'

// Keep the visible sidebar width identical while each page retains its own canvas.
const referenceLayouts = Object.fromEntries(Object.entries(sourceReferenceLayouts).map(([key, layout]) => [key, { ...layout, rail: layout.width * 278 / 1586 }]))

// ------------------------------------------------------------
// Frame of every dashboard page:
//   maroon side menu (logo, sections, dotted globe)
//   top bar (section title, tabs, notifications, language, user)
//   the page itself
// ------------------------------------------------------------

const MENU = [
  { icon: 'home', label: 'Overview', to: '/dashboard', overview: true },
  { icon: 'search', label: 'Intelligent Search', to: '/dashboard/search' },
  { icon: 'layers', label: 'Document Agent', to: '/dashboard/documents' },
  { icon: 'briefcase', label: 'Company Workspace', sub: 'Trade Cases', to: '/dashboard/workspace' },
  { icon: 'users', label: 'Team Access', to: '/dashboard/team' },
  { icon: 'bell', label: 'Notifications', to: '/dashboard/notifications', count: 3 },
  { icon: 'shieldPlus', label: 'SentinelX', to: '/dashboard/sentinelx', badge: 'Beta' },
]

const MENU_BOTTOM = [
  { icon: 'settings', label: 'Settings', to: '/dashboard/settings' },
  { icon: 'help', label: 'Help & Support', to: '/dashboard/help' },
]

// The four tabs of "Overview"
export const OVERVIEW_TABS = [
  { label: 'Dashboard', to: '/dashboard', title: 'Dashboard' },
  { label: 'Recent Activity', to: '/dashboard/activity', title: 'Recent Activity' },
  { label: 'My Tasks', to: '/dashboard/tasks', title: 'My Tasks' },
  { label: 'Insights', to: '/dashboard/insights', title: 'Insights' },
]

const OVERVIEW_PATHS = OVERVIEW_TABS.map((tab) => tab.to)

// The four tabs of "Intelligent Search"
export const SEARCH_TABS = [
  { label: 'Search Workspace', to: '/dashboard/search', title: 'Search Workspace', end: true },
  { label: 'Results', to: '/dashboard/search/results', title: 'Search Results' },
  { label: 'Company Profile', to: '/dashboard/search/company', title: 'Company Profile' },
  { label: 'Compare Suppliers', to: '/dashboard/search/compare', title: 'Compare Suppliers' },
]

// The five tabs of "Document Agent"
export const DOC_TABS = [
  { label: 'Overview', to: '/dashboard/documents', title: 'Document Agent', end: true },
  { label: 'Processing', to: '/dashboard/documents/processing', title: 'Document Processing' },
  { label: 'Validation Results', to: '/dashboard/documents/validation', title: 'Validation Results' },
  { label: 'My Documents', to: '/dashboard/documents/library', title: 'My Documents' },
  { label: 'Review History', to: '/dashboard/documents/history', title: 'Review History' },
]

// The three tabs of "Company Workspace" (a tab can cover several pages)
export const WORKSPACE_TABS = [
  { label: 'Trade Cases', to: '/dashboard/workspace', title: 'Trade Cases', match: (p) => p === '/dashboard/workspace' || p === '/dashboard/workspace/new' },
  { label: 'Case Details', to: '/dashboard/workspace/case/TC-024', title: 'Case Details', match: (p) => p.startsWith('/dashboard/workspace/case') },
  { label: 'Company Profile', to: '/dashboard/workspace/company', title: 'Company Profile', match: (p) => p.startsWith('/dashboard/workspace/company') },
]

// The seven tabs of "Settings" (only General Settings is designed so far)
export const SETTINGS_TABS = [
  { label: 'General Settings', to: '/dashboard/settings', title: 'General Settings', match: (p) => p === '/dashboard/settings' },
  { label: 'My Profile', to: '/dashboard/settings/profile', title: 'My Profile', match: (p) => p === '/dashboard/settings/profile' },
  { label: 'Account & Security', to: '/dashboard/settings/security', title: 'Account & Security', match: (p) => p === '/dashboard/settings/security' },
  { label: 'Language & Appearance', to: '/dashboard/settings/language', title: 'Language & Appearance', match: (p) => p === '/dashboard/settings/language' },
  { label: 'Workspace Settings', to: '/dashboard/settings/workspace', title: 'Workspace Settings', match: (p) => p === '/dashboard/settings/workspace' },
  { label: 'Integrations', to: '/dashboard/settings/integrations', title: 'Integrations', match: (p) => p === '/dashboard/settings/integrations' },
  { label: 'Data & Privacy', to: '/dashboard/settings/privacy', title: 'Data & Privacy', match: (p) => p === '/dashboard/settings/privacy' },
]

// The four tabs of "Help & Support"; on a ticket the last one becomes "Ticket Details"
export const HELP_TABS = [
  { label: 'Help Center', to: '/dashboard/help', title: 'Help Center', match: (p) => p === '/dashboard/help' || p === '/dashboard/help/center' },
  { label: 'Knowledge Base', to: '/dashboard/help/knowledge', title: 'Knowledge Base', match: (p) => p.startsWith('/dashboard/help/knowledge') || p.startsWith('/dashboard/help/article') },
  { label: 'My Tickets', to: '/dashboard/help/tickets', title: 'My Tickets', match: (p) => p === '/dashboard/help/tickets' },
  { label: 'Contact Support', to: '/dashboard/help/contact', title: 'Contact Support', match: (p) => p === '/dashboard/help/contact' },
]

// The five tabs of "Team Access"
export const TEAM_TABS = [
  { label: 'Team Members', to: '/dashboard/team', title: 'Team Members', match: (p) => p === '/dashboard/team' || p === '/dashboard/team/invite' || p.startsWith('/dashboard/team/member') },
  { label: 'Access Requests', to: '/dashboard/team/requests', title: 'Access Requests', match: (p) => p.startsWith('/dashboard/team/requests') },
  { label: 'Roles & Permissions', to: '/dashboard/team/roles', title: 'Roles & Permissions', match: (p) => p.startsWith('/dashboard/team/roles') },
  { label: 'Teams', to: '/dashboard/team/teams', title: 'Teams', match: (p) => p === '/dashboard/team/teams' },
  { label: 'Audit Log', to: '/dashboard/team/audit', title: 'Audit Log', match: (p) => p === '/dashboard/team/audit' },
]

// The five tabs of "Notifications & Messaging"
export const NOTIF_TABS = [
  { label: 'Notification Center', to: '/dashboard/notifications', title: 'Notification Center', match: (p) => p === '/dashboard/notifications' || p.startsWith('/dashboard/notifications/view') },
  { label: 'Messages', to: '/dashboard/notifications/messages', title: 'Messages', match: (p) => p.startsWith('/dashboard/notifications/messages') },
  { label: 'Preferences', to: '/dashboard/notifications/preferences', title: 'Preferences', match: (p) => p === '/dashboard/notifications/preferences' },
  { label: 'History', to: '/dashboard/notifications/history', title: 'History', match: (p) => p === '/dashboard/notifications/history' },
  { label: 'Rules', to: '/dashboard/notifications/rules', title: 'Rules', match: (p) => p === '/dashboard/notifications/rules' },
]

// Which tab bar (if any) the current page belongs to
const referenceHeaders = new Set(["activity","insights","overview","tasks","settings","settings-profile","settings-security","settings-language","settings-workspace","settings-integrations","documents-library","documents-history","documents","documents-processing","documents-validation","search-company","search-results","search","search-compare","team","team-invite","team-member","team-requests","team-requests-detail","team-roles","team-roles-edit","team-teams","team-audit","workspace","workspace-new","workspace-case","workspace-case-edit","workspace-case-documents","workspace-case-activity","workspace-company","workspace-company-edit"])
function headerArtwork(path) {
  const [, , section, page, subpage] = path.split('/')
  if (section === 'sentinelx') return 'sentinelx-' + (page || 'overview')
  if (section !== 'notifications') {
    const key = path.replace(/^\/dashboard\/?/, '')
      .replace(/^workspace\/case\/[^/]+/, 'workspace/case')
      .replace(/^team\/member\/[^/]+$/, 'team/member')
      .replace(/^team\/requests\/[^/]+$/, 'team/requests/detail')
      .replace(/^team\/roles\/[^/]+\/edit$/, 'team/roles/edit')
      .replace(/^search\/company\/[^/]+$/, 'search/company')
      .replaceAll('/', '-') || 'overview'
    return referenceHeaders.has(key) ? key : undefined
  }
  if (page === 'messages') {
    if (subpage === 'new') return 'notifications-compose'
    if (subpage === 'thread') return 'notifications-thread'
  }
  return 'notifications-' + (page === 'view' ? 'detail' : page || 'center')
}
function tabGroup(pathname) {
  if (pathname.startsWith('/dashboard/sentinelx')) return { title: 'SentinelX', tabs: sentinelTabs, label: 'SentinelX', brand: true }
  if (OVERVIEW_PATHS.includes(pathname)) return { title: 'Overview', tabs: OVERVIEW_TABS, label: 'Overview' }
  if (pathname.startsWith('/dashboard/documents')) return { title: 'Document Agent', tabs: DOC_TABS, label: 'Document Agent' }
  if (pathname.startsWith('/dashboard/notifications')) return { title: 'Notifications & Messaging', tabs: NOTIF_TABS, label: 'Notifications & Messaging', brand: true }
  if (pathname.startsWith('/dashboard/team')) return { title: 'Team Access', tabs: TEAM_TABS, label: 'Team Access', brand: true }
  if (pathname.startsWith('/dashboard/workspace')) return { title: 'Company Workspace', tabs: WORKSPACE_TABS, label: 'Company Workspace', brand: true }
  if (pathname.startsWith('/dashboard/settings')) return { title: 'Settings', tabs: SETTINGS_TABS, label: 'Settings', brand: true }
  if (pathname.startsWith('/dashboard/help/tickets/')) {
    const tabs = [...HELP_TABS.slice(0, 3), { label: 'Ticket Details', to: pathname, title: 'Ticket Details', match: () => true }]
    return { title: 'Help & Support', tabs, label: 'Help & Support', brand: true }
  }
  if (pathname.startsWith('/dashboard/help')) return { title: 'Help & Support', tabs: HELP_TABS, label: 'Help & Support', brand: true }
  if (pathname.startsWith('/dashboard/search')) return { title: 'Globiq', tabs: SEARCH_TABS, label: 'Intelligent Search', brand: true }
  return null
}

// ------------------------------------------------------------
// Desktop layout:
//   - the side menu is fixed: always SIDE_W real pixels wide, full height,
//     always visible (it never zooms or scrolls with the page)
//   - the right part keeps the proportions of the designs: the designs are
//     DESIGN_W wide (side menu included), so the right part is zoomed to the
//     width the designs give it, and its content scrolls normally
// Below DESKTOP pixels wide the normal responsive layout is used.
// ------------------------------------------------------------
function layoutFor(pathname) {
  const route = pathname.replace(/^\/dashboard\/?/, '')
  const key = route
    .replace(/^(workspace\/case|team\/member|team\/requests|team\/roles|notifications\/view|notifications\/messages\/thread|help\/article|help\/tickets)\/[^/]+/, '$1/:id')
    .replace(/^search\/company\/.+/, 'search/company')
  return referenceLayouts[key] || referenceLayouts['']
}

function useCanvas(layout) {
  const [fit, setFit] = useState(null)
  useLayoutEffect(() => {
    const update = () => {
      if (window.innerWidth < 1100) return setFit(null)
      const s = window.innerWidth / layout.width
      setFit({ s, w: layout.width - layout.rail, h: window.innerHeight / s })
    }
    update()
    window.addEventListener('resize', update)
    return () => window.removeEventListener('resize', update)
  }, [layout])
  return fit
}
function MenuLink({ item, active, onNavigate }) {
  return (
    <Link
      to={item.to}
      className={`db-menu__link${active ? ' is-active' : ''}`}
      aria-current={active ? 'page' : undefined}
      onClick={onNavigate}
    >
      <Icon name={item.icon} size={24} strokeWidth={1.6} />
      <span className="db-menu__label">
        {item.label}
        {item.sub && <small>{item.sub}</small>}
      </span>
      {item.count ? <em className="db-menu__count">{item.count}</em> : null}
      {item.badge ? <em className="db-menu__badge">{item.badge}</em> : null}
    </Link>
  )
}

function UserMenu() {
  const [open, setOpen] = useState(false)
  const ref = useRef(null)

  useEffect(() => {
    if (!open) return undefined
    const close = (event) => {
      if (ref.current && !ref.current.contains(event.target)) setOpen(false)
    }
    document.addEventListener('mousedown', close)
    return () => document.removeEventListener('mousedown', close)
  }, [open])

  return (
    <div className="db-user" ref={ref}>
      <button type="button" className="db-user__button" aria-expanded={open} onClick={() => setOpen((v) => !v)}>
        <span className="db-avatar db-avatar--lg">{USER.initials}</span>
        <span className="db-user__text">
          <strong>{USER.name}</strong>
          <small>{USER.role}</small>
        </span>
        <Icon name="chevronDown" size={18} className={`db-user__chevron${open ? ' is-open' : ''}`} />
      </button>

      {open && (
        <ul className="db-pop db-user__menu">
          <li>
            <Link to="/dashboard/settings" onClick={() => setOpen(false)}>
              <Icon name="user" size={18} /> My Profile
            </Link>
          </li>
          <li>
            <Link to="/dashboard/settings" onClick={() => setOpen(false)}>
              <Icon name="settings" size={18} /> Settings
            </Link>
          </li>
          <li>
            <Link
              to="/sign-in"
              onClick={(event) => {
                // Ends the session on the server; the gate moves on when that is confirmed.
                event.preventDefault()
                setOpen(false)
                authSession.signOut()
              }}
            >
              <Icon name="logout" size={18} /> Sign Out
            </Link>
          </li>
        </ul>
      )}
    </div>
  )
}

export default function DashboardLayout() {
  const { pathname: routePath } = useLocation()
  const pathname = routePath.replace(/\/+$/, '')
  const [menuOpen, setMenuOpen] = useState(false)
  const wide = /^\/dashboard\/(workspace|settings|help)/.test(pathname)
  const notif = pathname.startsWith('/dashboard/notifications')
  const unread = useNotif().notifications.filter((n) => n.status === 'Unread').length
  const team = pathname.startsWith('/dashboard/team') || notif
  const layout = layoutFor(pathname)
  const fit = useCanvas(layout)
  const mainRef = useRef(null)
  const inOverview = OVERVIEW_PATHS.includes(pathname)
  const group = tabGroup(pathname)
  const inSearch = pathname === '/dashboard/search' || pathname.startsWith('/dashboard/search/')
  const inDocuments = pathname === '/dashboard/documents' || pathname.startsWith('/dashboard/documents/')
  const inTeamAccess = pathname === '/dashboard/team' || pathname.startsWith('/dashboard/team/')
  const inWorkspace = pathname === '/dashboard/workspace' || pathname.startsWith('/dashboard/workspace/')
  const inSentinel = pathname === '/dashboard/sentinelx' || pathname.startsWith('/dashboard/sentinelx/')
  const inSettings = pathname === '/dashboard/settings' || pathname.startsWith('/dashboard/settings/')
  const inHelp = pathname === '/dashboard/help' || pathname.startsWith('/dashboard/help/')
  const activity = pathname === '/dashboard/activity'

  // the page title in the browser tab
  useEffect(() => {
    const wsTab = [...WORKSPACE_TABS, ...SETTINGS_TABS, ...HELP_TABS, ...TEAM_TABS, ...NOTIF_TABS, ...sentinelTabs].find((item) => item.match(pathname))
    const tab = wsTab || [...OVERVIEW_TABS, ...SEARCH_TABS, ...DOC_TABS].find((item) => (item.end || OVERVIEW_PATHS.includes(item.to) ? item.to === pathname : pathname.startsWith(item.to)))
    const menu = [...MENU, ...MENU_BOTTOM].find((item) => item.to === pathname)
    const previous = document.title
    document.title = `${tab ? tab.title : menu ? menu.label : 'Dashboard'} | Globiq`
    setMenuOpen(false)
    window.scrollTo(0, 0)
    if (mainRef.current) mainRef.current.scrollTop = 0
    return () => {
      document.title = previous
    }
  }, [pathname])

  const current = [...MENU, ...MENU_BOTTOM].find((item) => item.to === pathname)
  const section = group ? group.title : current ? current.label : 'Overview'

  return (
    <div
      className={`db${menuOpen ? ' is-menu-open' : ''}${fit ? ' db--fit' : ''}${wide ? ' db--wide' : ''}${team ? ' db--team' : ''}${notif ? ' db--notif' : ''}${inOverview ? ' db--overview' : ''}${inSearch ? ' db--search' : ''}${inDocuments ? ' db--documents' : ''}${inTeamAccess ? ' db--team-access' : ''}${inWorkspace ? ' db--workspace' : ''}${inSentinel ? ' db--sentinel' : ''}${inSettings ? ' db--settings' : ''}${inHelp ? ' db--help' : ''}${activity ? ' db--overview-activity' : ''}`}
    >
      {/* ---------- Side menu ---------- */}
      <aside
        className="db-side"
        data-dashboard-rail="" data-reference={layout.art}
        aria-label="Dashboard"
        style={{
          '--rail-art-height': layout.bottom + '%',
          '--rail-left': layout.colors[0], '--rail-right': layout.colors[1],

          ...(fit && { zoom: fit.s, width: layout.rail, height: fit.h }),
        }}
      >
        <Link to="/" className="db-brand" aria-label="Globiq home">
          <span style={{ position: 'relative', display: 'block', width: '100%', height: '100%' }}>
            <img className="db-brand__logo" src={globiqLogo} alt="Globiq" draggable="false" style={{ width: '100%', height: '100%', objectFit: 'contain' }} />
            <img className="db-brand__logo" src={globiqLogo} alt="" aria-hidden="true" draggable="false" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'contain', filter: 'brightness(0) invert(1)', clipPath: 'polygon(34% 0,100% 0,100% 81%,88% 81%,88% 69%,34% 69%)', pointerEvents: 'none' }} />
          </span>
        </Link>

        <nav className="db-menu">
          {MENU.map((item) => (
            <MenuLink
              key={item.label}
              item={item.to === '/dashboard/notifications' ? { ...item, count: unread } : item}
              active={item.overview ? inOverview : ['/dashboard/search', '/dashboard/documents', '/dashboard/workspace', '/dashboard/team', '/dashboard/notifications', '/dashboard/sentinelx'].includes(item.to) ? pathname.startsWith(item.to) : pathname === item.to}
              onNavigate={() => setMenuOpen(false)}
            />
          ))}

          <span className="db-menu__rule" aria-hidden="true" />

          {MENU_BOTTOM.map((item) => (
            <MenuLink key={item.label} item={item} active={pathname === item.to || pathname.startsWith(`${item.to}/`)} onNavigate={() => setMenuOpen(false)} />
          ))}
        </nav>

        <div className="db-side__art" aria-hidden="true">
          <DotGlobe />
          <svg className="db-side__waves" viewBox="0 0 280 120" preserveAspectRatio="none">
            <path d="M0 40C80 70 170 98 280 104V120H0Z" fill="#f2e6d8" />
            <path d="M0 64C90 92 180 110 280 112V120H0Z" fill="#3d6119" />
          </svg>
        </div>
      </aside>

      <button type="button" className="db-scrim" aria-label="Close menu" onClick={() => setMenuOpen(false)} />

      {/* ---------- Main ---------- */}
      <div
        className="db-main"
        ref={mainRef}
        data-lenis-prevent
        style={fit ? { '--db-content-zoom': fit.s, zoom: fit.s, width: `${fit.w}px`, height: `${fit.h}px` } : undefined}
      >
        <header className="db-top" style={fit ? { height: layout.top, minHeight: layout.top } : undefined}>
          <button type="button" className="db-top__menu" aria-label="Open menu" onClick={() => setMenuOpen(true)}>
            <Icon name="menu" size={24} />
          </button>

          <h1 className={`db-top__title${group && group.brand ? ' db-top__title--brand' : ''}`}>{section}</h1>

          {group && (
            <>
              <span className="db-top__rule" aria-hidden="true" />
              <nav className={`db-tabs${group.tabs.length > 4 ? " db-tabs--many" : ""}`} aria-label={group.label}>
                {group.tabs.map((tab) => (
                  <NavLink
                    key={tab.to}
                    to={tab.to}
                    end={tab.end || OVERVIEW_PATHS.includes(tab.to)}
                    className={({ isActive }) => `db-tabs__tab${(tab.match ? tab.match(pathname) : isActive) ? ' is-active' : ''}`}
                  >
                    {tab.label}
                  </NavLink>
                ))}
              </nav>
            </>
          )}

          <div className="db-top__tools">
            <Link to="/dashboard/notifications" className="db-icon-btn" aria-label={`Notifications (${unread} unread)`}>
              <Icon name="bell" size={24} strokeWidth={1.7} />
              <i className="db-icon-btn__dot" />
            </Link>

            <DashboardThemeToggle />
            <button type="button" className="db-lang" aria-label="Language">
              <Icon name="globe" size={22} strokeWidth={1.7} />
              <span>EN</span>
              <Icon name="chevronDown" size={16} />
            </button>

            <span className="db-top__rule" aria-hidden="true" />

            <UserMenu />
          </div>
        </header>

        <main className="db-page" data-design={layout.art} data-header-art={headerArtwork(pathname)} key={pathname}>
          <Outlet />
        </main>

        {/* soft waves and the green swoosh at the bottom of every page (from the designs) */}
        <svg className="db-foot" viewBox="0 0 1300 90" preserveAspectRatio="none" aria-hidden="true" focusable="false">
          <path d="M0 52C180 30 360 64 560 46S930 20 1120 44 1300 40 1300 40V90H0Z" fill="#f3e8df" />
          <path d="M0 70C220 52 420 80 640 66S1000 48 1300 58V90H0Z" fill="#efe2d8" />
          <path d="M860 90C1010 72 1160 44 1300 16V90Z" fill="#3d6119" />
        </svg>
      </div>
    </div>
  )
}
