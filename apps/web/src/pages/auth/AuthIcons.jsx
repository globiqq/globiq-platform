// ------------------------------------------------------------
// Icons of the auth pages. Stroke icons use `currentColor`;
// size and colour come from CSS.
// ------------------------------------------------------------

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

const solid = {
  viewBox: '0 0 24 24',
  fill: 'currentColor',
  'aria-hidden': true,
  focusable: 'false',
}

/* ---------- Fields and small controls ---------- */

export const MailIcon = (props) => (
  <svg {...line} {...props}>
    <rect x="2.8" y="5" width="18.4" height="14" rx="2.4" />
    <path d="M3.6 7.2 12 13.2l8.4-6" />
  </svg>
)

export const LockIcon = (props) => (
  <svg {...line} {...props}>
    <rect x="4.6" y="10.4" width="14.8" height="10.2" rx="2.4" />
    <path d="M8 10.4V8a4 4 0 0 1 8 0v2.4" />
    <path d="M12 14.4v2.4" strokeWidth="2" />
  </svg>
)

export const UserIcon = (props) => (
  <svg {...line} {...props}>
    <circle cx="12" cy="8" r="4" />
    <path d="M4.2 20.4c.9-3.9 3.9-5.9 7.8-5.9s6.900 2 7.800 5.900" />
  </svg>
)

export const EyeIcon = (props) => (
  <svg {...line} {...props}>
    <path d="M2 12s3.7-6.600 10-6.600S22 12 22 12s-3.700 6.600-10 6.600S2 12 2 12Z" />
    <circle cx="12" cy="12" r="3" />
  </svg>
)

export const EyeOffIcon = (props) => (
  <svg {...line} {...props}>
    <path d="M2 12s3.7-6.600 10-6.600S22 12 22 12s-3.700 6.600-10 6.600S2 12 2 12Z" />
    <circle cx="12" cy="12" r="3" />
    <path d="M3.500 20.500 20.500 3.500" strokeWidth="2" />
  </svg>
)

export const InfoIcon = (props) => (
  <svg {...line} {...props}>
    <circle cx="12" cy="12" r="9.200" />
    <path d="M12 11v5.400" strokeWidth="2" />
    <circle cx="12" cy="7.800" r="1.100" fill="currentColor" stroke="none" />
  </svg>
)

export const CheckIcon = (props) => (
  <svg {...line} strokeWidth={2.4} {...props}>
    <path d="m5 12.800 4.600 4.600L19.200 7.200" />
  </svg>
)

export const GlobeIcon = (props) => (
  <svg {...line} {...props}>
    <circle cx="12" cy="12" r="9.200" />
    <path d="M2.800 12h18.400" />
    <path d="M12 2.800c2.900 2.700 4.300 5.800 4.300 9.200s-1.400 6.500-4.300 9.200c-2.900-2.700-4.300-5.800-4.300-9.200S9.100 5.500 12 2.800Z" />
  </svg>
)

export const ChevronDownIcon = (props) => (
  <svg {...line} strokeWidth={2.200} {...props}>
    <path d="m6 9.500 6 6 6-6" />
  </svg>
)

export const ArrowRightIcon = (props) => (
  <svg {...line} strokeWidth={2} {...props}>
    <path d="M4 12h15.500" />
    <path d="m13.500 5.800 6.200 6.200-6.200 6.200" />
  </svg>
)

/* ---------- Left panel highlights ---------- */

export const UsersSolidIcon = (props) => (
  <svg {...solid} {...props}>
    <circle cx="12" cy="7" r="3.300" />
    <path d="M5.800 19.500c0-3.500 2.700-5.800 6.200-5.800s6.200 2.300 6.200 5.800c0 .6-.4 1-1 1H6.800c-.6 0-1-.4-1-1Z" />
    <circle cx="4.700" cy="9.300" r="2.300" />
    <path d="M.6 17.200c0-2.400 1.700-4 4.100-4 .9 0 1.700.2 2.300.6-1.400 1.100-2.300 2.800-2.400 4.800H1.600c-.6 0-1-.4-1-1.400Z" />
    <circle cx="19.300" cy="9.300" r="2.300" />
    <path d="M23.400 17.200c0-2.400-1.700-4-4.100-4-.9 0-1.700.2-2.300.6 1.400 1.100 2.300 2.800 2.400 4.800h1.100c.6 0 1-.4.900-1.400Z" />
  </svg>
)

export const CubeIcon = (props) => (
  <svg {...line} strokeWidth={1.900} {...props}>
    <path d="M12 2.800 20.200 7.400v9.200L12 21.200 3.800 16.600V7.400L12 2.800Z" />
    <path d="M3.800 7.400 12 12l8.200-4.600M12 12v9.200" />
    <path d="M14.400 15.200c1.400-.5 2.400-1.500 2.800-3" strokeWidth="1.600" />
  </svg>
)

export const GlobeSolidIcon = (props) => (
  <svg {...line} strokeWidth={1.900} {...props}>
    <circle cx="12" cy="12" r="9.400" />
    <path d="M2.600 12h18.800" />
    <path d="M12 2.600c2.900 2.700 4.400 5.900 4.400 9.400s-1.500 6.700-4.400 9.400c-2.900-2.700-4.400-5.900-4.400-9.400S9.100 5.300 12 2.600Z" />
    <path d="M12 2.600v18.800M4.300 7.200h15.400M4.300 16.800h15.400" strokeWidth="1.400" />
  </svg>
)

export const ShieldCheckIcon = (props) => (
  <svg {...line} strokeWidth={1.900} {...props}>
    <path d="M12 2.800 19.400 5.600v6c0 4.400-3.100 7.600-7.400 9.200-4.300-1.600-7.400-4.800-7.400-9.200v-6L12 2.800Z" />
    <path d="m8.600 12 2.600 2.600 4.400-5" strokeWidth="2" />
  </svg>
)

export const ShieldIcon = (props) => (
  <svg {...line} strokeWidth={1.900} {...props}>
    <path d="M12 2.800 19.400 5.600v6c0 4.400-3.100 7.600-7.400 9.200-4.300-1.600-7.400-4.800-7.400-9.200v-6L12 2.800Z" />
  </svg>
)

export const EnvelopeIcon = (props) => (
  <svg {...line} strokeWidth={1.900} {...props}>
    <rect x="2.600" y="4.800" width="18.800" height="14.400" rx="2.200" />
    <path d="M3.400 7 12 13l8.600-6" />
  </svg>
)

export const RefreshIcon = (props) => (
  <svg {...line} strokeWidth={1.900} {...props}>
    <path d="M20 12a8 8 0 0 0-13.600-5.700L4.200 8.500" />
    <path d="M4.200 4v4.500h4.500" />
    <path d="M4 12a8 8 0 0 0 13.600 5.700l2.200-2.200" />
    <path d="M19.800 20v-4.500h-4.500" />
  </svg>
)

export const PadlockIcon = (props) => (
  <svg {...line} strokeWidth={1.900} {...props}>
    <rect x="4.600" y="10.200" width="14.800" height="10.600" rx="2.400" />
    <path d="M8 10.200V7.800a4 4 0 0 1 8 0v2.400" />
    <circle cx="12" cy="15" r="1.300" fill="currentColor" stroke="none" />
    <path d="M12 15.600v2" strokeWidth="1.700" />
  </svg>
)

export const CheckCircleIcon = (props) => (
  <svg {...line} strokeWidth={1.900} {...props}>
    <circle cx="12" cy="12" r="9.400" />
    <path d="m7.800 12.300 3 3 5.600-6.300" strokeWidth="2" />
  </svg>
)

export const LayersIcon = (props) => (
  <svg {...line} strokeWidth={1.900} {...props}>
    <path d="m12 3 9 4.800-9 4.800-9-4.800L12 3Z" />
    <path d="m3 12.200 9 4.800 9-4.800" />
    <path d="m3 16.600 9 4.800 9-4.800" />
  </svg>
)

export const BarsSolidIcon = (props) => (
  <svg {...solid} {...props}>
    <rect x="3" y="12.500" width="4.800" height="8.500" rx="1" />
    <rect x="9.600" y="7.500" width="4.800" height="13.500" rx="1" />
    <rect x="16.200" y="3" width="4.800" height="18" rx="1" />
  </svg>
)

/* ---------- Brand logos (keep their own colours) ---------- */

export const GoogleIcon = (props) => (
  <svg viewBox="0 0 48 48" aria-hidden="true" focusable="false" {...props}>
    <path fill="#EA4335" d="M24 9.500c3.500 0 6.600 1.200 9.100 3.600l6.800-6.800C35.800 2.400 30.300 0 24 0 14.600 0 6.500 5.400 2.600 13.200l7.900 6.100C12.400 13.600 17.700 9.500 24 9.500z" />
    <path fill="#4285F4" d="M46.100 24.500c0-1.600-.1-3.100-.4-4.500H24v9h12.400c-.5 2.900-2.200 5.300-4.600 6.900l7.400 5.700c4.300-4 6.900-9.900 6.900-17.100z" />
    <path fill="#FBBC05" d="M10.500 28.700a14.500 14.500 0 0 1 0-9.400l-7.900-6.100a24 24 0 0 0 0 21.600l7.900-6.100z" />
    <path fill="#34A853" d="M24 48c6.500 0 11.900-2.100 15.900-5.800l-7.400-5.700c-2 1.400-4.700 2.300-8.500 2.300-6.300 0-11.600-4.100-13.500-9.800l-7.900 6.100C6.500 42.600 14.600 48 24 48z" />
  </svg>
)

export const MicrosoftIcon = (props) => (
  <svg viewBox="0 0 24 24" aria-hidden="true" focusable="false" {...props}>
    <path fill="#F25022" d="M2 2h9.500v9.500H2z" />
    <path fill="#7FBA00" d="M12.500 2H22v9.500h-9.500z" />
    <path fill="#00A4EF" d="M2 12.500h9.500V22H2z" />
    <path fill="#FFB900" d="M12.500 12.500H22V22h-9.500z" />
  </svg>
)
