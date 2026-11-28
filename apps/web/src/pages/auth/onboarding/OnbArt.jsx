// ------------------------------------------------------------
// Small illustrations at the top of each onboarding page, and the
// icons used inside the fields. Flat shapes in the brand colours.
// ------------------------------------------------------------

const M = '#7c0819' // maroon
const G = '#2f6b1f' // green
const L = '#4f8a2e' // light green

function Frame({ children }) {
  return (
    <svg className="onb-art" viewBox="0 0 220 150" aria-hidden="true" focusable="false">
      <defs>
        <radialGradient id="onb-glow" cx="50%" cy="60%" r="60%">
          <stop offset="0" stopColor="#fdf1e6" />
          <stop offset="1" stopColor="#f8d9c6" />
        </radialGradient>
      </defs>

      <circle cx="110" cy="92" r="62" fill="url(#onb-glow)" />

      {/* sparkle lines */}
      <g className="onb-art__spark" stroke={M} strokeWidth="3.2" strokeLinecap="round">
        <path d="M158 22l-3 14" />
        <path d="M172 34l-12 8" />
        <path d="M178 52l-14 2" />
      </g>

      <g className="onb-art__body">{children}</g>
    </svg>
  )
}

function Windows({ x, y, cols, rows, size = 6, gap = 5 }) {
  const items = []
  for (let r = 0; r < rows; r += 1) {
    for (let c = 0; c < cols; c += 1) {
      items.push(
        <rect
          key={`${r}-${c}`}
          x={x + c * (size + gap)}
          y={y + r * (size + gap)}
          width={size}
          height={size}
          rx="1"
          fill="#fff3ea"
        />,
      )
    }
  }
  return items
}

const ART = {
  setup: (
    <>
      <rect x="62" y="70" width="30" height="62" rx="3" fill={M} />
      <rect x="96" y="46" width="38" height="86" rx="3" fill={M} />
      <rect x="138" y="76" width="28" height="56" rx="3" fill={M} />
      <Windows x={68} y={78} cols={2} rows={4} />
      <Windows x={103} y={54} cols={3} rows={5} />
      <Windows x={144} y={84} cols={2} rows={3} />
      <rect x="109" y="112" width="12" height="20" rx="2" fill="#fff3ea" />
      <circle cx="62" cy="124" r="14" fill={G} />
      <circle cx="170" cy="124" r="14" fill={G} />
      <circle cx="56" cy="120" r="6" fill={L} />
      <circle cx="176" cy="120" r="6" fill={L} />
    </>
  ),
  create: (
    <>
      <path d="M72 132V74l36-20 36 14v64z" fill={M} />
      <rect x="82" y="82" width="9" height="9" rx="1" fill="#fff3ea" />
      <rect x="98" y="76" width="9" height="9" rx="1" fill="#fff3ea" />
      <rect x="82" y="98" width="9" height="9" rx="1" fill="#fff3ea" />
      <rect x="98" y="92" width="9" height="9" rx="1" fill="#fff3ea" />
      <rect x="116" y="88" width="9" height="9" rx="1" fill="#fff3ea" />
      <rect x="116" y="104" width="9" height="9" rx="1" fill="#fff3ea" />
      <circle cx="140" cy="118" r="20" fill={L} stroke="#fff" strokeWidth="4" />
      <path d="M140 108v20M130 118h20" stroke="#fff" strokeWidth="5" strokeLinecap="round" />
    </>
  ),
  mail: (
    <>
      <path d="M70 80l40-34 40 34v50a6 6 0 0 1-6 6H76a6 6 0 0 1-6-6z" fill={M} />
      <rect x="82" y="58" width="56" height="48" rx="5" fill="#fffaf5" />
      <circle cx="110" cy="84" r="16" fill="#fffaf5" stroke={G} strokeWidth="5" />
      <path d="M102 84l6 6 11-13" fill="none" stroke={G} strokeWidth="5" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M70 80l40 30 40-30v50a6 6 0 0 1-6 6H76a6 6 0 0 1-6-6z" fill="#8f0f24" />
      <path d="M70 132l34-24M150 132l-34-24" stroke="#e8c27a" strokeWidth="2" />
    </>
  ),
  profile: (
    <>
      <circle cx="110" cy="76" r="20" fill="#f6cfb8" />
      <path d="M90 74c0-14 9-22 20-22s20 8 20 20c-6-8-14-12-20-12s-14 4-20 14z" fill={M} />
      <path d="M72 138c2-22 18-34 38-34s36 12 38 34z" fill={G} />
      <path d="M100 104l10 22 10-22z" fill="#fff" />
      <circle cx="150" cy="116" r="18" fill={L} stroke="#fff" strokeWidth="4" />
      <path d="M143 123l2-7 9-9 5 5-9 9z" fill="#fff" />
    </>
  ),
  join: (
    <>
      <rect x="92" y="48" width="38" height="84" rx="3" fill={M} />
      <Windows x={99} y={58} cols={3} rows={4} />
      <circle cx="74" cy="104" r="11" fill={G} />
      <path d="M56 136c1-14 8-22 18-22s17 8 18 22z" fill={G} />
      <circle cx="148" cy="104" r="11" fill={G} />
      <path d="M130 136c1-14 8-22 18-22s17 8 18 22z" fill={G} />
    </>
  ),
  done: (
    <>
      <path d="M70 70a40 40 0 0 1 56-26" fill="none" stroke={G} strokeWidth="3" />
      <path d="M96 46c10 8 14 22 12 36M76 56c14 6 28 6 46 0" fill="none" stroke={G} strokeWidth="3" />
      <rect x="62" y="96" width="30" height="34" rx="2" fill={M} />
      <path d="M68 96v34M76 96v34M84 96v34" stroke="#fff3ea" strokeWidth="2" />
      <rect x="86" y="62" width="76" height="52" rx="5" fill="#fffaf5" stroke={M} strokeWidth="5" />
      <path d="M72 122h104l-6 8H78z" fill={M} />
      <path d="M102 98h24l-3-8h-18z" fill={M} />
      <rect x="132" y="82" width="6" height="16" rx="1" fill={L} />
      <rect x="142" y="76" width="6" height="22" rx="1" fill={G} />
      <circle cx="166" cy="110" r="20" fill={L} stroke="#fff" strokeWidth="4" />
      <path d="M157 110l7 7 12-14" fill="none" stroke="#fff" strokeWidth="5" strokeLinecap="round" strokeLinejoin="round" />
    </>
  ),
}

export function OnbArt({ kind }) {
  return <Frame>{ART[kind]}</Frame>
}

/* ---------- Icons used inside the fields and cards ---------- */

const line = {
  viewBox: '0 0 24 24',
  fill: 'none',
  stroke: 'currentColor',
  strokeWidth: 1.7,
  strokeLinecap: 'round',
  strokeLinejoin: 'round',
  'aria-hidden': true,
  focusable: 'false',
}

export const BuildingIcon = (p) => (
  <svg {...line} {...p}>
    <rect x="5" y="3.5" width="9.5" height="17" rx="1.2" />
    <path d="M14.5 9.5H19v11h-4.5M8 7.5h3M8 11h3M8 14.5h3M16.5 13h.01M16.5 16.5h.01" />
  </svg>
)

export const PinIcon = (p) => (
  <svg {...line} {...p}>
    <path d="M12 21s6.5-5.6 6.5-11a6.5 6.5 0 0 0-13 0C5.5 15.400 12 21 12 21Z" />
    <circle cx="12" cy="10" r="2.400" />
  </svg>
)

export const FactoryIcon = (p) => (
  <svg {...line} {...p}>
    <path d="M3.500 20.500v-9l5 3v-3l5 3v-3l5 3V5h2.500v15.500zM3.500 20.500h17" />
  </svg>
)

export const PhoneIcon = (p) => (
  <svg {...line} {...p}>
    <path d="M6 3.500h3l1.600 4.200-2 1.300a11 11 0 0 0 6.400 6.400l1.300-2 4.200 1.600v3a2 2 0 0 1-2 2C10.600 20 4 13.400 4 5.500a2 2 0 0 1 2-2Z" />
  </svg>
)

export const UsersIcon = (p) => (
  <svg {...line} {...p}>
    <circle cx="9" cy="8.500" r="3.200" />
    <circle cx="17.200" cy="9.500" r="2.500" />
    <path d="M2.800 19.500c.4-3.600 3-5.500 6.200-5.500s5.800 1.900 6.200 5.500M15.800 14.300c3-.4 5.300 1.200 5.600 4.700" />
  </svg>
)

export const BriefcaseIcon = (p) => (
  <svg {...line} {...p}>
    <rect x="3.500" y="7" width="17" height="12.500" rx="2" />
    <path d="M9 7V5.200A1.200 1.200 0 0 1 10.200 4h3.600A1.200 1.200 0 0 1 15 5.200V7M3.500 12.500h17" />
  </svg>
)

export const KeyIcon = (p) => (
  <svg {...line} {...p}>
    <circle cx="8" cy="15.500" r="4" />
    <path d="m11 12.600 8-8M16 7.600l2.600 2.600M14 9.600l1.800 1.800" />
  </svg>
)

export const ChatIcon = (p) => (
  <svg {...line} {...p}>
    <path d="M4 5.500h16v11H10l-4.500 3.500v-3.500H4z" />
    <path d="M8 10h8M8 13h5" />
  </svg>
)

export const ImageIcon = (p) => (
  <svg {...line} {...p}>
    <rect x="3.500" y="4.500" width="17" height="15" rx="2" />
    <circle cx="9" cy="10" r="1.600" />
    <path d="m4 17 5-4.500 3.500 3 3-2.500 4.500 4" />
  </svg>
)

export const ChevronIcon = (p) => (
  <svg {...line} strokeWidth={2.200} {...p}>
    <path d="m6 9.500 6 6 6-6" />
  </svg>
)

export const HandshakeIcon = (p) => (
  <svg {...line} {...p}>
    <path d="M2.500 11 7 7l4 1.500L15 7l4.500 4M2.500 11l5 5 2-1.500M21.500 11l-5 5-3 .5M9.500 15l2.500 2.500a1.500 1.500 0 0 0 2 0L17 14.500" />
  </svg>
)

export const DocCheckIcon = (p) => (
  <svg {...line} {...p}>
    <path d="M7 3.500h7l4.500 4.500v12.500H7zM14 3.500V8h4.500M10 12h5M10 15h3" />
    <circle cx="17" cy="17.500" r="3.500" fill="currentColor" stroke="none" opacity="0" />
  </svg>
)

export const ChartIcon = (p) => (
  <svg {...line} {...p}>
    <path d="M4 20h16M6.500 17v-4M11 17V9.500M15.500 17v-6M20 17V6" />
    <path d="m4 9 4.500-3.500L12 8l6.500-5" />
  </svg>
)
