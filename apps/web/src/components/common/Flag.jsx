// ------------------------------------------------------------
// Small flags drawn as SVG (no emoji, works on every device).
//   code: EU | UAE | KSA | UK | CN | EG | NL | US
// ------------------------------------------------------------

const STAR_RING = Array.from({ length: 12 }, (_, index) => {
  const angle = (index / 12) * Math.PI * 2
  return [18 + Math.sin(angle) * 6.2, 12 - Math.cos(angle) * 6.2]
})

const FLAGS = {
  US: (
    <>
      <rect width="36" height="24" fill="#ffffff" />
      {[0, 1, 2, 3, 4, 5, 6].map((i) => (
        <rect key={i} y={i * 3.7} width="36" height="1.85" fill="#c4202f" />
      ))}
      <rect width="16" height="13" fill="#2b3f86" />
    </>
  ),

  EG: (
    <>
      <rect width="36" height="8" fill="#ce1126" />
      <rect y="8" width="36" height="8" fill="#ffffff" />
      <rect y="16" width="36" height="8" fill="#111111" />
      <circle cx="18" cy="12" r="2.2" fill="#c09300" />
    </>
  ),

  NL: (
    <>
      <rect width="36" height="8" fill="#ae1c28" />
      <rect y="8" width="36" height="8" fill="#ffffff" />
      <rect y="16" width="36" height="8" fill="#21468b" />
    </>
  ),

  EU: (
    <>
      <rect width="36" height="24" fill="#1f4e9e" />
      {STAR_RING.map(([x, y], index) => (
        <circle key={index} cx={x} cy={y} r="0.9" fill="#f9d749" />
      ))}
    </>
  ),

  UAE: (
    <>
      <rect width="36" height="8" fill="#0a8a3c" />
      <rect y="8" width="36" height="8" fill="#ffffff" />
      <rect y="16" width="36" height="8" fill="#1b1b1b" />
      <rect width="9" height="24" fill="#d52b1e" />
    </>
  ),

  KSA: (
    <>
      <rect width="36" height="24" fill="#0d7a3e" />
      <path d="M9 9H27M9 11H24" stroke="#ffffff" strokeWidth="1.3" strokeLinecap="round" />
      <path d="M10 17.5H26" stroke="#ffffff" strokeWidth="1.2" strokeLinecap="round" />
      <path d="M26 17.5l-3 -1.2v2.4Z" fill="#ffffff" />
    </>
  ),

  UK: (
    <>
      <rect width="36" height="24" fill="#1c3a80" />
      <path d="M0 0L36 24M36 0L0 24" stroke="#ffffff" strokeWidth="4.2" />
      <path d="M0 0L36 24M36 0L0 24" stroke="#cf142b" strokeWidth="1.6" />
      <path d="M18 0V24M0 12H36" stroke="#ffffff" strokeWidth="7" />
      <path d="M18 0V24M0 12H36" stroke="#cf142b" strokeWidth="4" />
    </>
  ),

  CN: (
    <>
      <rect width="36" height="24" fill="#d8241f" />
      <path
        d="M8 3.2l1.4 4.2h4.4l-3.6 2.6 1.4 4.2L8 11.7l-3.6 2.5 1.4-4.2L2.2 7.4h4.4Z"
        fill="#f9d749"
      />
      <circle cx="16" cy="4" r="0.9" fill="#f9d749" />
      <circle cx="18.5" cy="7" r="0.9" fill="#f9d749" />
      <circle cx="18.5" cy="10.5" r="0.9" fill="#f9d749" />
      <circle cx="16" cy="13.5" r="0.9" fill="#f9d749" />
    </>
  ),
}

export default function Flag({ code, className = '' }) {
  return (
    <svg
      className={`flag ${className}`}
      width="24"
      height="16"
      viewBox="0 0 36 24"
      aria-hidden="true"
      focusable="false"
    >
      <clipPath id={`flag-clip-${code}`}>
        <rect width="36" height="24" rx="3" />
      </clipPath>

      <g clipPath={`url(#flag-clip-${code})`}>{FLAGS[code]}</g>
      <rect width="36" height="24" rx="3" fill="none" stroke="rgba(0,0,0,0.18)" />
    </svg>
  )
}
