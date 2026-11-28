import { Link, useParams } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { WsHead } from '../workspace/wsParts.jsx'

import './support.css'

const TABS = {
  profile: ['My Profile', 'user', 'Manage your personal information and how you appear to your team.'],
  security: ['Account & Security', 'shieldCheck', 'Password, two-step verification and active sessions.'],
  language: ['Language & Appearance', 'globe', 'Choose your language, theme and display density.'],
  workspace: ['Workspace Settings', 'building', 'Members, roles and workspace details.'],
  integrations: ['Integrations', 'link', 'Connect Globiq with your ERP, email and storage tools.'],
  privacy: ['Data & Privacy', 'lock', 'Control exports, retention and privacy options.'],
}

// The other tabs of Settings: their designs come next.
export default function SettingsTab() {
  const { tab } = useParams()
  const [title, icon, text] = TABS[tab] || ['Settings', 'settings', 'Manage your workspace.']

  return (
    <>
      <WsHead className="ws-head--settings" headHeight={134} icon={icon} titleA={title} text={text} />
      <div className="ws-body">
        <section className="db-card db-soon">
          <span className="db-stat__icon db-tone--maroon">
            <Icon name={icon} size={38} strokeWidth={1.5} />
          </span>
          <h2>{title}</h2>
          <p>This settings page is coming next. Its screen will be added as soon as the design is ready.</p>
          <Link to="/dashboard/settings" className="db-btn">
            <Icon name="settings" size={18} /> Back to General Settings
          </Link>
        </section>
      </div>
    </>
  )
}
