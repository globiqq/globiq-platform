// Small stylized marks for the integration tiles (drawn with SVG, no images needed).
const LOGOS = {
  sap: (
    <svg viewBox="0 0 72 36" aria-hidden="true">
      <path d="M0 0h72L36 36H0z" fill="#1d7bc8" />
      <text x="9" y="24" fill="#fff" fontFamily="Arial, sans-serif" fontWeight="800" fontSize="19">
        SAP
      </text>
    </svg>
  ),
  m365: (
    <svg viewBox="0 0 40 40" aria-hidden="true">
      <rect x="2" y="2" width="17" height="17" fill="#f25022" />
      <rect x="21" y="2" width="17" height="17" fill="#7fba00" />
      <rect x="2" y="21" width="17" height="17" fill="#00a4ef" />
      <rect x="21" y="21" width="17" height="17" fill="#ffb900" />
    </svg>
  ),
  gdrive: (
    <svg viewBox="0 0 40 36" aria-hidden="true">
      <path d="M13 2h14l12 21H25z" fill="#ffc107" />
      <path d="M13 2L1 23l7 12 12-21z" fill="#1e9e5a" />
      <path d="M8 35l7-12h24l-7 12z" fill="#3b82f6" />
    </svg>
  ),
  dhl: (
    <svg viewBox="0 0 72 28" aria-hidden="true">
      <rect width="72" height="28" fill="#ffcc00" />
      <text x="6" y="21" fill="#d40511" fontFamily="Arial, sans-serif" fontStyle="italic" fontWeight="900" fontSize="19">
        DHL
      </text>
    </svg>
  ),
  maersk: (
    <svg viewBox="0 0 40 40" aria-hidden="true">
      <rect width="40" height="40" rx="4" fill="#42b0d5" />
      <path d="M20 6l2.4 9.6L32 13l-7 7 7 7-9.6-2.6L20 34l-2.4-9.6L8 27l7-7-7-7 9.6 2.6z" fill="#fff" />
    </svg>
  ),
  oracle: (
    <svg viewBox="0 0 80 18" aria-hidden="true">
      <text x="0" y="14" fill="#e0301e" fontFamily="Arial, sans-serif" fontWeight="700" fontSize="14" letterSpacing="1">
        ORACLE
      </text>
    </svg>
  ),
  quickbooks: (
    <svg viewBox="0 0 40 40" aria-hidden="true">
      <circle cx="20" cy="20" r="19" fill="#2ca01c" />
      <text x="20" y="26" textAnchor="middle" fill="#fff" fontFamily="Arial, sans-serif" fontWeight="800" fontSize="17">
        qb
      </text>
    </svg>
  ),
  slack: (
    <svg viewBox="0 0 40 40" aria-hidden="true">
      <rect x="15" y="3" width="7" height="16" rx="3.5" fill="#36c5f0" />
      <rect x="21" y="15" width="16" height="7" rx="3.5" fill="#2eb67d" />
      <rect x="18" y="21" width="7" height="16" rx="3.5" fill="#ecb22e" />
      <rect x="3" y="18" width="16" height="7" rx="3.5" fill="#e01e5a" />
    </svg>
  ),
  teams: (
    <svg viewBox="0 0 40 40" aria-hidden="true">
      <rect x="3" y="6" width="34" height="30" rx="6" fill="#5059c9" />
      <rect x="9" y="11" width="22" height="6" rx="1" fill="#fff" />
      <rect x="17" y="11" width="6" height="19" rx="1" fill="#fff" />
    </svg>
  ),
}

export default function IntegrationLogo({ id, className = '' }) {
  return <span className={`ig-logo ig-logo--${id} ${className}`}>{LOGOS[id]}</span>
}
