import useThemeReveal from '../../components/theme/useThemeReveal.js'
import './dashboard-theme-toggle.css'

function ModeIcon({ moon = false, className }) {
  return <svg className={className} viewBox="0 0 24 24" aria-hidden="true" focusable="false">
    {moon ? <path fill="currentColor" d="M20.9 14.2A8.9 8.9 0 0 1 9.8 3.1a9 9 0 1 0 11.1 11.1Z" /> : <g fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round"><circle cx="12" cy="12" r="4" fill="currentColor" /><path d="M12 1v2m0 18v2M1 12h2m18 0h2M4.2 4.2l1.5 1.5m12.6 12.6 1.5 1.5M4.2 19.8l1.5-1.5M18.3 5.7l1.5-1.5" /></g>}
  </svg>
}

export default function DashboardThemeToggle() {
  const { isDark, switchFrom } = useThemeReveal()
  return <button type="button" className="db-mode" role="switch" aria-checked={isDark}
    aria-label="Dark mode" title={isDark ? 'Switch to light mode' : 'Switch to dark mode'} onClick={switchFrom}>
    <ModeIcon className="db-mode__track-icon db-mode__track-icon--sun" />
    <ModeIcon moon className="db-mode__track-icon db-mode__track-icon--moon" />
    <i className="db-mode__thumb" aria-hidden="true">
      <ModeIcon className="db-mode__face db-mode__face--sun" />
      <ModeIcon moon className="db-mode__face db-mode__face--moon" />
    </i>
  </button>
}
