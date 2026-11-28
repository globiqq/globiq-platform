// ------------------------------------------------------------
// Site navigation (header + footer)
// ------------------------------------------------------------

export const NAV_ITEMS = [
  {
    label: 'Home',
    to: '/',
    exact: true,
  },
  {
    label: 'Solutions',
    to: '/solutions',
    children: [
      { label: 'For Importers', to: '/solutions/importers' },
      { label: 'For Exporters', to: '/solutions/exporters' },
      { label: 'For Trade Teams', to: '/solutions/trade-teams' },
      { label: 'All Solutions', to: '/solutions' },
    ],
  },
  {
    label: 'Features',
    to: '/features',
    activeFor: ['/features', '/security'],
  },
  {
    label: 'How It Works',
    to: '/how-it-works',
  },
  {
    label: 'Resources',
    to: '/resources',
    children: [
      { label: 'Help Center', to: '/resources/help' },
      { label: 'Guides & Tutorials', to: '/resources/guides' },
      { label: 'Document Knowledge Base', to: '/resources/documents' },
      { label: 'Trade Insights', to: '/resources/insights' },
      { label: 'All Resources', to: '/resources' },
    ],
  },
  {
    label: 'Company',
    to: '/about',
    activeFor: ['/about', '/contact'],
    children: [
      { label: 'About Globiq', to: '/about' },
      { label: 'Careers', to: '/about#join' },
      { label: 'Partnerships', to: '/contact#partnerships' },
      { label: 'Contact Us', to: '/contact' },
    ],
  },
]

export const FOOTER_COLUMNS = [
  {
    title: 'Solutions',
    links: [
      { label: 'For Importers', to: '/solutions/importers' },
      { label: 'For Exporters', to: '/solutions/exporters' },
      { label: 'For Trade Teams', to: '/solutions/trade-teams' },
    ],
  },
  {
    title: 'Features',
    links: [
      { label: 'AI Search', to: '/features' },
      { label: 'Document Agent', to: '/features' },
      { label: 'Trade Intelligence', to: '/features' },
      { label: 'Security & Compliance', to: '/security' },
    ],
  },
  {
    title: 'Resources',
    links: [
      { label: 'Help Center', to: '/resources/help' },
      { label: 'Guides & Tutorials', to: '/resources/guides' },
      { label: 'Trade Insights', to: '/resources/insights' },
      { label: 'Document Knowledge Base', to: '/resources/documents' },
    ],
  },
  {
    title: 'Company',
    links: [
      { label: 'About Globiq', to: '/about' },
      { label: 'Careers', to: '/about#join' },
      { label: 'News & Updates', to: '/resources/insights' },
      { label: 'Contact Us', to: '/contact' },
    ],
  },
]

export const SOCIAL_LINKS = [
  { label: 'LinkedIn', icon: 'linkedin', href: 'https://www.linkedin.com' },
  { label: 'YouTube', icon: 'youtube', href: 'https://www.youtube.com' },
  { label: 'X', icon: 'xSocial', href: 'https://x.com' },
]

export const LEGAL_LINKS = [
  { label: 'Privacy Policy', to: '/legal/privacy' },
  { label: 'Terms of Service', to: '/legal/terms' },
  { label: 'Cookie Preferences', to: '/legal/cookies' },
]
