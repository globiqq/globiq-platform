import { Link, useLocation } from 'react-router-dom'

import Icon from '../../components/common/Icon.jsx'

const NAMES = {
  '/dashboard/search': ['search', 'Intelligent Search'],
  '/dashboard/documents': ['layers', 'Document Agent'],
  '/dashboard/workspace': ['briefcase', 'Company Workspace'],
  '/dashboard/team': ['users', 'Team Access'],
  '/dashboard/notifications': ['bell', 'Notifications'],
  '/dashboard/sentinelx': ['shieldPlus', 'SentinelX'],
  '/dashboard/settings': ['settings', 'Settings'],
  '/dashboard/help': ['help', 'Help & Support'],
}

// Sections of the menu whose screens are not designed yet.
export default function ComingSoon() {
  const { pathname } = useLocation()
  const [icon, name] = NAMES[pathname] || ['grid', 'This section']

  return (
    <section className="db-card db-soon">
      <span className="db-stat__icon db-tone--maroon">
        <Icon name={icon} size={38} strokeWidth={1.5} />
      </span>
      <h2>{name}</h2>
      <p>This part of the dashboard is coming next. Its screens will be added as soon as the designs are ready.</p>
      <Link to="/dashboard" className="db-btn">
        <Icon name="home" size={18} /> Back to Overview
      </Link>
    </section>
  )
}
