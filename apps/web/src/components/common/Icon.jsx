// ------------------------------------------------------------
// Icon set (24x24, stroke based)
// Usage: <Icon name="search" size={20} />
// ------------------------------------------------------------

const ICONS = {
  search: (
    <>
      <circle cx="11" cy="11" r="7" />
      <path d="M20 20l-4-4" />
    </>
  ),

  arrowRight: (
    <>
      <path d="M5 12h14" />
      <path d="M13 6l6 6-6 6" />
    </>
  ),

  chevronDown: <path d="M6 9l6 6 6-6" />,

  check: <path d="M5 12.5l4.5 4.5L19 7.5" />,

  checkCircle: (
    <>
      <circle cx="12" cy="12" r="9" />
      <path d="M8 12.5l2.7 2.7L16 9.5" />
    </>
  ),

  play: (
    <>
      <circle cx="12" cy="12" r="9" />
      <path d="M10.2 8.6l5.2 3.4-5.2 3.4z" fill="currentColor" />
    </>
  ),

  send: (
    <>
      <path d="M21 3L3 10.5l7 2.5 2.5 7z" />
      <path d="M10 13l11-10" />
    </>
  ),

  user: (
    <>
      <circle cx="12" cy="8" r="4" />
      <path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7" />
    </>
  ),

  userPlus: (
    <>
      <circle cx="10" cy="8" r="4" />
      <path d="M2.5 21c0-4.2 3.3-7 7.5-7s7.5 2.8 7.5 7" />
      <path d="M19 6v6M16 9h6" />
    </>
  ),

  users: (
    <>
      <circle cx="8" cy="8" r="3.5" />
      <circle cx="17" cy="9" r="2.8" />
      <path d="M1.5 20c0-3.6 2.9-6 6.5-6s6.5 2.4 6.5 6" />
      <path d="M15.5 14.3c3.3-.5 6.5 1.2 6.5 4.7" />
    </>
  ),

  globe: (
    <>
      <circle cx="12" cy="12" r="9" />
      <path d="M3 12h18" />
      <path d="M12 3c3.2 3 3.2 15 0 18" />
      <path d="M12 3c-3.2 3-3.2 15 0 18" />
    </>
  ),

  document: (
    <>
      <path d="M7 3h7l5 5v13H7z" />
      <path d="M14 3v5h5" />
      <path d="M10 13h6M10 17h6" />
    </>
  ),

  documentCheck: (
    <>
      <path d="M7 3h7l5 5v13H7z" />
      <path d="M14 3v5h5" />
      <path d="M10 14.5l2 2 3.5-4" />
    </>
  ),

  clipboardCheck: (
    <>
      <rect x="5" y="5" width="14" height="16" rx="2" />
      <path d="M9 3h6v4H9z" />
      <path d="M9 14l2.2 2.2L15.5 12" />
    </>
  ),

  chat: (
    <>
      <path d="M4 5h16v11H9.5L5 20v-4H4z" />
      <path d="M8.5 10.5h.01M12 10.5h.01M15.5 10.5h.01" strokeWidth="2.6" />
    </>
  ),

  shield: (
    <>
      <path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z" />
      <path d="M8.5 12l2.5 2.5 4.5-5" />
    </>
  ),

  chartUp: (
    <>
      <path d="M4 20h16" />
      <path d="M6.5 16v-3M11 16V9.5M15.5 16v-5M20 16V6" />
      <path d="M4 9l5-4 3.5 3L19 3" />
    </>
  ),

  layers: (
    <>
      <path d="M12 3l9 5-9 5-9-5z" />
      <path d="M3 12.5l9 5 9-5" />
      <path d="M3 16.5l9 5 9-5" />
    </>
  ),

  handshake: (
    <>
      <path d="M2 12l4.5-4.5L11 9l4-1.5L19.5 12" />
      <path d="M2 12l5 5 2-1.5M22 12l-5 5-3 .5" />
      <path d="M9 16l2.5 2.5a1.5 1.5 0 0 0 2.1 0L17 15" />
      <path d="M11 9l3.5 3.5" />
    </>
  ),

  mail: (
    <>
      <rect x="3" y="5" width="18" height="14" rx="2" />
      <path d="M3 7l9 6 9-6" />
    </>
  ),

  phone: (
    <path d="M5.5 4h3.2l1.8 4.6-2.2 1.4a11 11 0 0 0 5.7 5.7l1.4-2.2 4.6 1.8v3.2a2 2 0 0 1-2 2C10.3 20.5 3.5 13.7 3.5 6a2 2 0 0 1 2-2z" />
  ),

  pin: (
    <>
      <path d="M12 21s7-6 7-11.2a7 7 0 0 0-14 0C5 15 12 21 12 21z" />
      <circle cx="12" cy="9.8" r="2.5" />
    </>
  ),

  clock: (
    <>
      <circle cx="12" cy="12" r="9" />
      <path d="M12 7v5l3 2" />
    </>
  ),

  headset: (
    <>
      <path d="M4 14v-2a8 8 0 0 1 16 0v2" />
      <rect x="3" y="14" width="4" height="6" rx="1.5" />
      <rect x="17" y="14" width="4" height="6" rx="1.5" />
      <path d="M19 20c0 1.4-2 2-5 2" />
    </>
  ),

  calendar: (
    <>
      <rect x="3" y="5" width="18" height="16" rx="2" />
      <path d="M3 10h18M8 3v4M16 3v4" />
    </>
  ),

  bookmark: <path d="M6 3h12v18l-6-4-6 4z" />,

  tag: (
    <>
      <path d="M3 12V4h8l10 10-8 8z" />
      <circle cx="7.5" cy="8.5" r="1.3" />
    </>
  ),

  filter: <path d="M3 5h18l-7 8v6l-4 2v-8z" />,

  reset: (
    <>
      <path d="M4 4v6h6" />
      <path d="M4.6 14a8 8 0 1 0 1.9-8.2L4 10" />
    </>
  ),

  grid: (
    <>
      <rect x="4" y="4" width="7" height="7" rx="1.5" />
      <rect x="13" y="4" width="7" height="7" rx="1.5" />
      <rect x="4" y="13" width="7" height="7" rx="1.5" />
      <rect x="13" y="13" width="7" height="7" rx="1.5" />
    </>
  ),

  list: (
    <>
      <path d="M9 6h11M9 12h11M9 18h11" />
      <path d="M4.5 6h.01M4.5 12h.01M4.5 18h.01" strokeWidth="3" />
    </>
  ),

  x: <path d="M6 6l12 12M18 6L6 18" />,

  menu: <path d="M4 7h16M4 12h16M4 17h16" />,

  lightning: <path d="M13 2L4 14h7l-1 8 9-12h-7z" />,

  eye: (
    <>
      <path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z" />
      <circle cx="12" cy="12" r="3" />
    </>
  ),

  target: (
    <>
      <circle cx="12" cy="12" r="9" />
      <circle cx="12" cy="12" r="5" />
      <circle cx="12" cy="12" r="1.5" fill="currentColor" />
    </>
  ),

  bell: (
    <>
      <path d="M6 16v-5a6 6 0 0 1 12 0v5l2 2H4z" />
      <path d="M10 21h4" />
    </>
  ),

  briefcase: (
    <>
      <rect x="3" y="7" width="18" height="13" rx="2" />
      <path d="M9 7V5h6v2M3 13h18" />
    </>
  ),

  cube: (
    <>
      <path d="M12 3l8 4.5v9L12 21l-8-4.5v-9z" />
      <path d="M4 7.5l8 4.5 8-4.5M12 12v9" />
    </>
  ),

  boxes: (
    <>
      <rect x="3" y="12" width="8" height="8" rx="1" />
      <rect x="13" y="12" width="8" height="8" rx="1" />
      <rect x="8" y="3" width="8" height="8" rx="1" />
    </>
  ),

  sparkle: (
    <>
      <path d="M11 3l1.9 5.1L18 10l-5.1 1.9L11 17l-1.9-5.1L4 10l5.1-1.9z" />
      <path d="M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z" />
    </>
  ),

  book: (
    <>
      <path d="M4 5a2 2 0 0 1 2-2h6v16H6a2 2 0 0 0-2 2z" />
      <path d="M20 5a2 2 0 0 0-2-2h-6v16h6a2 2 0 0 1 2 2z" />
    </>
  ),

  code: (
    <>
      <path d="M8 7l-5 5 5 5M16 7l5 5-5 5" />
      <path d="M14 5l-4 14" />
    </>
  ),

  video: (
    <>
      <rect x="3" y="6" width="14" height="12" rx="2" />
      <path d="M17 10.5l4-2.5v8l-4-2.5" />
    </>
  ),

  ship: (
    <>
      <path d="M3 15h18l-2.2 4.5H5.2z" />
      <path d="M6 15v-5h12v5M9 10V6h6v4" />
    </>
  ),

  external: (
    <>
      <path d="M14 4h6v6" />
      <path d="M20 4l-9 9" />
      <path d="M18 14v5H5V6h5" />
    </>
  ),

  sliders: (
    <>
      <path d="M4 7h9M17 7h3M4 17h3M11 17h9" />
      <circle cx="15" cy="7" r="2" />
      <circle cx="9" cy="17" r="2" />
    </>
  ),

  workflow: (
    <>
      <rect x="9" y="3" width="6" height="5" rx="1" />
      <rect x="3" y="16" width="6" height="5" rx="1" />
      <rect x="15" y="16" width="6" height="5" rx="1" />
      <path d="M12 8v4M6 16v-4h12v4" />
    </>
  ),

  award: (
    <>
      <circle cx="12" cy="9" r="6" />
      <path d="M8.5 14L7 21l5-2.8 5 2.8-1.5-7" />
      <path d="M9.5 9l1.8 1.8L15 7.5" />
    </>
  ),

  building: (
    <>
      <rect x="5" y="3" width="14" height="18" rx="1" />
      <path d="M9 7h.01M12 7h.01M15 7h.01M9 11h.01M12 11h.01M15 11h.01M10 21v-4h4v4" strokeWidth="2.2" />
    </>
  ),

  leaf: (
    <>
      <path d="M5 19c0-8 5-14 15-14 0 10-6 15-14 15" />
      <path d="M5 19c3-5 6-8 10-10" />
    </>
  ),
  lock: (
    <>
      <rect x="5" y="11" width="14" height="9.5" rx="2.2" />
      <path d="M8 11V8a4 4 0 0 1 8 0v3" />
      <path d="M12 15v2" />
    </>
  ),

  cookie: (
    <>
      <path d="M12 3a9 9 0 1 0 9 9 4 4 0 0 1-4-4 4 4 0 0 1-5-5z" />
      <circle cx="9" cy="10" r="1" />
      <circle cx="13.5" cy="14.5" r="1" />
      <circle cx="8.5" cy="15" r="0.8" />
    </>
  ),

  scale: (
    <>
      <path d="M12 4v16M8 20h8M5 7h14" />
      <path d="M5 7l-2.5 6a3 3 0 0 0 5 0z" />
      <path d="M19 7l-2.5 6a3 3 0 0 0 5 0z" />
    </>
  ),

  database: (
    <>
      <ellipse cx="12" cy="6" rx="7" ry="3" />
      <path d="M5 6v6c0 1.7 3.1 3 7 3s7-1.3 7-3V6" />
      <path d="M5 12v6c0 1.7 3.1 3 7 3s7-1.3 7-3v-6" />
    </>
  ),

  rocket: (
    <>
      <path d="M14 4c3 0 5.5 0 6 .5s.5 3 .5 6c-1.5 3-4 5.5-7 7l-4-4c1.5-3 4-5.5 7-7" />
      <circle cx="15.5" cy="8.5" r="1.3" />
      <path d="M9.5 13.5L6 14l-2 3 3.5-.5M10.5 14.5L10 18l-3 2 .5-3.5" />
    </>
  ),

  settings: (
    <>
      <circle cx="12" cy="12" r="3.2" />
      <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z" transform="translate(0 0) scale(0.94) translate(0.7 0.7)" />
    </>
  ),

  refresh: (
    <>
      <path d="M20 11a8 8 0 0 0-14-4.5L4 9" />
      <path d="M4 4v5h5" />
      <path d="M4 13a8 8 0 0 0 14 4.5L20 15" />
      <path d="M20 20v-5h-5" />
    </>
  ),

  download: (
    <>
      <path d="M12 4v11" />
      <path d="M7.5 11L12 15.5 16.5 11" />
      <path d="M5 20h14" />
    </>
  ),

  laptop: (
    <>
      <rect x="5" y="5" width="14" height="10" rx="1.5" />
      <path d="M3 19h18" />
    </>
  ),

  megaphone: (
    <>
      <path d="M4 10v4h3l8 4V6L7 10z" />
      <path d="M18 9a4 4 0 0 1 0 6" />
    </>
  ),

  graduation: (
    <>
      <path d="M2.5 9L12 4.5 21.5 9 12 13.5z" />
      <path d="M6 11.5v4c0 1.5 2.7 3 6 3s6-1.5 6-3v-4" />
    </>
  ),

  key: (
    <>
      <circle cx="8" cy="15" r="4" />
      <path d="M11 12l8-8M16 7l3 3M14 9l2 2" />
    </>
  ),

  fileText: (
    <>
      <path d="M7 3h7l4 4v14H7z" />
      <path d="M14 3v4h4M9.5 12h5M9.5 15.5h5" />
    </>
  ),

  trendUp: (
    <>
      <path d="M3 17l6-6 4 4 8-8" />
      <path d="M15 7h6v6" />
    </>
  ),

  info: (
    <>
      <circle cx="12" cy="12" r="9" />
      <path d="M12 11v5M12 8v.1" />
    </>
  ),

  cloudUpload: (
    <>
      <path d="M7 18a4.5 4.5 0 0 1-.5-9A6 6 0 0 1 18 9.5 4 4 0 0 1 17 18" />
      <path d="M12 12v7M9 14.5l3-3 3 3" />
    </>
  ),

  home: (
    <>
      <path d="M3.5 11L12 4l8.5 7" />
      <path d="M5.5 10v9.500h13V10" />
      <path d="M10 19.500v-5h4v5" />
    </>
  ),

  help: (
    <>
      <circle cx="12" cy="12" r="9" />
      <path d="M9.5 9.3a2.6 2.6 0 0 1 5 .9c0 1.8-2.5 2.3-2.5 3.8" />
      <path d="M12 17v.1" />
    </>
  ),

  alert: (
    <>
      <path d="M12 4l9 16H3z" />
      <path d="M12 10v4.5M12 17.2v.1" />
    </>
  ),

  shieldAlert: (
    <>
      <path d="M12 3l7 3v6c0 4.2-3 7.4-7 9-4-1.6-7-4.8-7-9V6z" />
      <path d="M12 8.5v4.5M12 15.8v.1" />
    </>
  ),

  shieldCheck: (
    <>
      <path d="M12 3l7 3v6c0 4.2-3 7.4-7 9-4-1.6-7-4.8-7-9V6z" />
      <path d="M8.8 12.2l2.2 2.2 4.2-4.4" />
    </>
  ),

  shieldPlus: (
    <>
      <path d="M12 3l7 3v6c0 4.2-3 7.4-7 9-4-1.6-7-4.8-7-9V6z" />
      <path d="M12 9v6M9 12h6" />
    </>
  ),

  flag: (
    <>
      <path d="M6 21V4" />
      <path d="M6 4h11l-2 4 2 4H6" />
    </>
  ),

  flame: (
    <path d="M12 21c-3.6 0-6-2.4-6-5.6 0-3 2.2-4.6 3.2-7.4.6 1.4 1.4 2.2 2.4 2.6-.4-3 .9-5.6 3-7.6.2 3.4 3.4 5.4 3.4 9.6 0 4.4-2.6 8.4-6 8.4z" />
  ),

  upload: (
    <>
      <path d="M12 16V4" />
      <path d="M7.5 8.5L12 4l4.5 4.5" />
      <path d="M4 15v4.5h16V15" />
    </>
  ),

  activity: <path d="M3 12h4l2.5-6 5 12 2.5-6H21" />,

  trendDown: (
    <>
      <path d="M3 7l6 6 4-4 8 8" />
      <path d="M15 17h6v-6" />
    </>
  ),

  briefcasePlus: (
    <>
      <rect x="3.5" y="7" width="17" height="12.5" rx="2" />
      <path d="M9 7V5.5A1.5 1.5 0 0 1 10.5 4h3A1.5 1.5 0 0 1 15 5.5V7" />
      <path d="M12 10.5v5.5M9.2 13.2h5.6" />
    </>
  ),

  calendarCheck: (
    <>
      <rect x="4" y="5.5" width="16" height="14.5" rx="2" />
      <path d="M8 3.5v4M16 3.5v4M4 10h16" />
      <path d="M9 14.8l2 2 4-4" />
    </>
  ),

  checkSquare: (
    <>
      <rect x="4" y="4" width="16" height="16" rx="3" />
      <path d="M8.5 12.2l2.5 2.5 4.6-5" />
    </>
  ),

  logout: (
    <>
      <path d="M14 4h4.5A1.5 1.5 0 0 1 20 5.5v13a1.5 1.5 0 0 1-1.5 1.5H14" />
      <path d="M10 8l-4 4 4 4M6 12h10" />
    </>
  ),

  barChart: (
    <>
      <path d="M5 20v-6M10 20V9M15 20v-8M20 20V5" />
      <path d="M3 20.5h18" />
    </>
  ),

  swap: (
    <>
      <path d="M4 8h15M15 4l4 4-4 4" />
      <path d="M20 16H5M9 12l-4 4 4 4" />
    </>
  ),

  bulb: (
    <>
      <path d="M9 18h6M10 21h4" />
      <path d="M12 3a6 6 0 0 0-3.6 10.8c.7.6 1.1 1.3 1.1 2.2h5c0-.9.4-1.6 1.1-2.2A6 6 0 0 0 12 3z" />
    </>
  ),

  folder: (
    <path d="M3.5 7.5A1.5 1.5 0 0 1 5 6h4.2l2 2.2H19a1.5 1.5 0 0 1 1.5 1.5v8.3A1.5 1.5 0 0 1 19 19.5H5A1.5 1.5 0 0 1 3.5 18z" />
  ),

  gridView: (
    <>
      <rect x="4" y="4" width="7" height="7" rx="1.5" />
      <rect x="13" y="4" width="7" height="7" rx="1.5" />
      <rect x="4" y="13" width="7" height="7" rx="1.5" />
      <rect x="13" y="13" width="7" height="7" rx="1.5" />
    </>
  ),

  robot: (
    <>
      <rect x="4.5" y="8" width="15" height="11" rx="3" />
      <path d="M12 4v4M9.5 13v.1M14.5 13v.1M9.5 16h5M2.5 12.5v3M21.5 12.5v3" />
      <circle cx="12" cy="3.5" r="1" />
    </>
  ),

  hourglass: (
    <>
      <path d="M6.5 3.5h11M6.5 20.5h11" />
      <path d="M7.5 3.5c0 4.5 4.5 5.5 4.5 8.5s-4.5 4-4.5 8.5M16.5 3.5c0 4.5-4.5 5.5-4.5 8.5s4.5 4 4.5 8.5" />
    </>
  ),

  xCircle: (
    <>
      <circle cx="12" cy="12" r="9" />
      <path d="M9 9l6 6M15 9l-6 6" />
    </>
  ),

  shieldX: (
    <>
      <path d="M12 3l7 3v6c0 4.2-3 7.4-7 9-4-1.6-7-4.8-7-9V6z" />
      <path d="M9.5 9.5l5 5M14.5 9.5l-5 5" />
    </>
  ),

  cpu: (
    <>
      <rect x="6.5" y="6.5" width="11" height="11" rx="1.5" />
      <rect x="9.5" y="9.5" width="5" height="5" rx="0.5" />
      <path d="M9.5 3v3.5M14.5 3v3.5M9.5 17.5V21M14.5 17.5V21M3 9.5h3.5M3 14.5h3.5M17.5 9.5H21M17.5 14.5H21" />
    </>
  ),

  brain: (
    <>
      <path d="M9 4.5a3 3 0 0 0-3 3v.2A3 3 0 0 0 4 10.5a3 3 0 0 0 1 2.3A3 3 0 0 0 6 18a3 3 0 0 0 3 1.5 2.5 2.5 0 0 0 3-1V5.6A2.6 2.6 0 0 0 9 4.5z" />
      <path d="M15 4.5a3 3 0 0 1 3 3v.2a3 3 0 0 1 2 2.8 3 3 0 0 1-1 2.3 3 3 0 0 1-1 5.2 3 3 0 0 1-3 1.5 2.5 2.5 0 0 1-3-1V5.6a2.6 2.6 0 0 1 3-1.1z" />
    </>
  ),

  userCheck: (
    <>
      <circle cx="10" cy="8" r="3.5" />
      <path d="M3.5 19.5c.6-3.4 3.2-5.5 6.5-5.5 1.3 0 2.5.3 3.5.9" />
      <path d="M15 17.5l2 2 4-4.5" />
    </>
  ),

  history: (
    <>
      <path d="M3.5 12a8.5 8.5 0 1 0 2.5-6L3.5 8.5" />
      <path d="M3.5 4v4.5H8" />
      <path d="M12 7.5V12l3 2" />
    </>
  ),

  pen: (
    <>
      <path d="M15.5 4.5l4 4L8.5 19.5 4 20l.5-4.5z" />
      <path d="M13.5 6.5l4 4" />
    </>
  ),

  plus: <path d="M12 5v14M5 12h14" />,

  paperclip: <path d="M20 11.5l-7.8 7.8a5 5 0 0 1-7.1-7.1l8.1-8.1a3.4 3.4 0 0 1 4.8 4.8l-8.1 8.1a1.7 1.7 0 0 1-2.4-2.4l7.4-7.4" />,

  trash: (
    <>
      <path d="M4 7h16" />
      <path d="M9.5 7V4.5h5V7" />
      <path d="M6 7l1 13h10l1-13" />
      <path d="M10 11v6M14 11v6" />
    </>
  ),

  editBox: (
    <>
      <path d="M11 4H5a1 1 0 0 0-1 1v14a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-6" />
      <path d="M17.5 3.5l3 3L12 15l-3.5.5L9 12z" />
    </>
  ),

  receipt: (
    <>
      <path d="M6 3h12v18l-2-1.4-2 1.4-2-1.4-2 1.4-2-1.4L6 21z" />
      <path d="M9 8h6M9 12h6M9 16h4" />
    </>
  ),

  listCheck: (
    <>
      <path d="M4 6.5l1.5 1.5L8 5.5M4 12.5l1.5 1.5L8 11.5M4 18.5l1.5 1.5L8 17.5" />
      <path d="M11 7h9M11 13h9M11 19h9" />
    </>
  ),

  ticket: (
    <>
      <path d="M4 8a2 2 0 0 0 0 4v0a2 2 0 0 1 0 4v1.5a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1V16a2 2 0 0 1 0-4v0a2 2 0 0 0 0-4V6.5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1z" />
      <path d="M9.5 10h5M9.5 14h5" />
    </>
  ),

  wrench: (
    <>
      <path d="M14.5 6.5a4 4 0 0 0 5 5l-9 9a2.1 2.1 0 0 1-3-3z" />
      <path d="M14.5 6.5l3-3" />
    </>
  ),

  star: <path d="M12 3.5l2.6 5.4 5.9.8-4.3 4.1 1 5.9L12 16.9 6.8 19.7l1-5.9L3.5 9.7l5.9-.8z" />,

  share: (
    <>
      <circle cx="6" cy="12" r="2.4" />
      <circle cx="17.5" cy="6" r="2.4" />
      <circle cx="17.5" cy="18" r="2.4" />
      <path d="M8.2 10.8l7.1-3.6M8.2 13.2l7.1 3.6" />
    </>
  ),

  link: (
    <>
      <path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1" />
      <path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1" />
    </>
  ),

  playCircle: (
    <>
      <circle cx="12" cy="12" r="9" />
      <path d="M10.3 8.7l5 3.3-5 3.3z" />
    </>
  ),

  loader: (
    <>
      <path d="M12 3a9 9 0 1 0 9 9" />
    </>
  ),

  dots: (
    <>
      <circle cx="5.5" cy="12" r="1.3" fill="currentColor" />
      <circle cx="12" cy="12" r="1.3" fill="currentColor" />
      <circle cx="18.5" cy="12" r="1.3" fill="currentColor" />
    </>
  ),

  arrowLeft: (
    <>
      <path d="M19 12H5" />
      <path d="M11 6l-6 6 6 6" />
    </>
  ),

  comment: <path d="M4.5 5.5h15v10h-9l-4 3.5v-3.5h-2z" />,

}

// Social icons are filled shapes.
const FILLED_ICONS = {
  linkedin: (
    <path d="M4.5 3A1.9 1.9 0 1 0 4.5 6.8 1.9 1.9 0 0 0 4.5 3zM3 8.5h3V21H3zM9 8.5h2.9v1.7c.5-1 1.8-2 3.7-2 3.5 0 4.4 2.200 4.4 5.300V21h-3v-6.400c0-1.600-.3-2.800-2-2.800-1.700 0-2 1.200-2 2.800V21H9z" />
  ),

  youtube: (
    <path d="M21.600 7.200a2.500 2.500 0 0 0-1.700-1.700C18.400 5.100 12 5.100 12 5.100s-6.400 0-7.900.4A2.500 2.500 0 0 0 2.400 7.200C2 8.700 2 12 2 12s0 3.300.4 4.800a2.500 2.500 0 0 0 1.700 1.700c1.500.4 7.900.4 7.900.4s6.400 0 7.900-.4a2.500 2.500 0 0 0 1.700-1.700c.4-1.500.4-4.800.4-4.800s0-3.300-.4-4.800zM10 15V9l5.200 3z" />
  ),

  xSocial: (
    <path d="M17.800 3h3.100l-6.800 7.800L22 21h-6.200l-4.800-6.300L5.400 21H2.300l7.300-8.300L2 3h6.400l4.400 5.800zM16.700 19.100h1.700L7.300 4.800H5.500z" />
  ),

  quote: (
    <path d="M4 17.500c0-4.500 2-7.800 6-9.500l.8 1.400c-2.200 1.200-3.200 2.800-3.300 4.600H10V20H4zM14 17.500c0-4.500 2-7.800 6-9.500l.8 1.400c-2.200 1.200-3.200 2.800-3.300 4.600H20V20h-6z" />
  ),
}

export default function Icon({ name, size = 22, className = '', strokeWidth = 1.8 }) {
  const filled = FILLED_ICONS[name]
  const stroked = ICONS[name]

  if (!filled && !stroked) {
    return null
  }

  if (filled) {
    return (
      <svg
        className={className}
        width={size}
        height={size}
        viewBox="0 0 24 24"
        fill="currentColor"
        aria-hidden="true"
        focusable="false"
      >
        {filled}
      </svg>
    )
  }

  return (
    <svg
      className={className}
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={strokeWidth}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      focusable="false"
    >
      {stroked}
    </svg>
  )
}
