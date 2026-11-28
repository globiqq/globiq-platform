// ------------------------------------------------------------
// Demo data for the Settings tabs (profile, security, appearance,
// workspace, integrations).
// ------------------------------------------------------------

export const PROFILE_DEFAULT = {
  name: 'Mohamed Ragab',
  email: 'mohamed.ragab@globiq.com',
  title: 'Trade Manager',
  phone: '+20 106 569 2895',
  department: 'Trade Operations',
  location: 'Mansoura, Egypt',
  linkedin: 'linkedin.com/in/mohamedragab',
  website: 'www.globiq.com',
  language: 'English (EN)',
  emailNotify: true,
  pushNotify: true,
}

export const SECURITY_DEFAULT = {
  twofa: true,
  loginAlerts: true,
  suspicious: true,
  locationCheck: false,
  autoLogout: '30 Minutes',
  password: 'Gl0biq#2026!',
  changed: 'Nov 10, 2026 at 02:14 PM',
}

export const SESSIONS = [
  { id: 1, icon: 'laptop', device: 'Windows · Chrome', place: 'Cairo, Egypt · Current Session', current: true },
  { id: 2, icon: 'phone', device: 'Android · Globiq Mobile', place: 'Mansoura, Egypt · Nov 20, 2026, 10:24 AM' },
  { id: 3, icon: 'laptop', device: 'Windows · Edge', place: 'Alexandria, Egypt · Nov 18, 2026, 04:37 PM' },
]

export const ACTIVITY = [
  { icon: 'checkCircle', tone: 'green', title: 'Successful Login', text: 'Cairo, Egypt', time: 'Today, 11:02 AM' },
  { icon: 'shieldCheck', tone: 'rose', title: '2FA Enabled', text: 'Account security updated', time: 'Nov 20, 2026, 09:48 AM' },
  { icon: 'key', tone: 'gold', title: 'Password Changed', text: 'Login credentials updated', time: 'Nov 10, 2026, 02:14 PM' },
  { icon: 'laptop', tone: 'green', title: 'New Device Login', text: 'Windows · Edge', time: 'Nov 08, 2026, 04:37 PM' },
  { icon: 'shieldAlert', tone: 'rose', title: 'Blocked Login Attempt', text: 'From an unusual location', time: 'Nov 07, 2026, 11:26 PM' },
]

export const OLDER_ACTIVITY = [
  { icon: 'checkCircle', tone: 'green', title: 'Successful Login', text: 'Cairo, Egypt', time: 'Nov 06, 2026, 09:10 AM' },
  { icon: 'laptop', tone: 'green', title: 'New Device Login', text: 'Android · Globiq Mobile', time: 'Nov 04, 2026, 08:02 PM' },
  { icon: 'key', tone: 'gold', title: 'Password Reset Requested', text: 'Reset link sent by email', time: 'Nov 02, 2026, 01:30 PM' },
  { icon: 'shieldAlert', tone: 'rose', title: 'Blocked Login Attempt', text: 'From an unknown device', time: 'Oct 29, 2026, 03:44 AM' },
  { icon: 'checkCircle', tone: 'green', title: 'Successful Login', text: 'Mansoura, Egypt', time: 'Oct 27, 2026, 10:18 AM' },
]

export const APPEARANCE_DEFAULT = {
  language: 'English (EN)',
  region: 'Egypt',
  timezone: '(GMT+02:00) Cairo',
  density: 'Comfort',
  fontSize: 'A',
  dateFormat: 'DD/MM/YYYY',
  timeFormat: '12-hour (AM/PM)',
  contrast: false,
  motion: false,
}

export const APPEARANCE_OPTIONS = {
  language: ['English (EN)', 'Arabic (AR)', 'French (FR)'],
  region: ['Egypt', 'Netherlands', 'Saudi Arabia', 'United States'],
  timezone: ['(GMT+02:00) Cairo', '(GMT+01:00) Amsterdam', '(GMT+03:00) Riyadh', '(GMT-05:00) New York'],
  dateFormat: ['DD/MM/YYYY', 'MM/DD/YYYY', 'YYYY-MM-DD'],
  timeFormat: ['12-hour (AM/PM)', '24-hour'],
}

export const REGION_FLAGS = { Egypt: 'EG', Netherlands: 'NL', 'Saudi Arabia': 'KSA', 'United States': 'US' }

export const WORKSPACE_DEFAULT = {
  name: 'Globiq Trade Co.',
  desc: 'Your company workspace for global trade operations',
  orgName: 'Globiq Trade Co.',
  orgType: 'Importer & Exporter',
  industry: 'International Trade & Logistics',
  country: 'Egypt',
  website: 'www.globiqtrade.com',
  notify: true,
  autoAssign: true,
  docLanguage: 'English',
  sla: '48 Hours',
}

export const MEMBERS = [
  { initials: 'MR', name: 'Mohamed Ragab', email: 'm.ragab@globiq.com', role: 'Workspace Admin', perms: 'Full Access', active: true },
  { initials: 'AA', name: 'Aya Nassar', email: 'a.nassar@globiq.com', role: 'Trade Manager', perms: 'Trade Cases, Documents, Reports', active: true },
  { initials: 'MM', name: 'Mostafa Mohamed', email: 'm.mostafa@globiq.com', role: 'Document Specialist', perms: 'Document Agent, Validation, Export', active: true },
  { initials: 'MA', name: 'Mohamed Aymen', email: 'm.aymen@globiq.com', role: 'Analyst', perms: 'Analytics, Reports, Read-Only', active: true },
]

export const ROLES = ['Workspace Admin', 'Trade Manager', 'Document Specialist', 'Analyst']

export const USAGE = [
  ['Documents', 'fileText', 1248, 2000, '1,248 / 2,000'],
  ['Trade Cases', 'folder', 312, 500, '312 / 500'],
  ['Members', 'users', 24, 50, '24 / 50'],
  ['Storage', 'layers', 128, 200, '128 GB / 200 GB'],
]

export const CONNECTED = [
  { id: 'sap', name: 'SAP Business One', text: 'Sync trade data, orders, and supplier information', sync: 'Today, 10:24 AM' },
  { id: 'm365', name: 'Microsoft 365', text: 'Access documents from OneDrive, SharePoint, and Teams', sync: 'Today, 09:17 AM' },
  { id: 'gdrive', name: 'Google Drive', text: 'Import and store trade documents securely', sync: 'Yesterday, 06:32 PM' },
  { id: 'dhl', name: 'DHL Connect', text: 'Track shipments and get real-time logistics updates', sync: 'Yesterday, 04:11 PM' },
]

export const AVAILABLE = [
  { id: 'maersk', name: 'Maersk', text: 'Shipping & tracking' },
  { id: 'oracle', name: 'Oracle ERP', text: 'Business data sync' },
  { id: 'quickbooks', name: 'QuickBooks', text: 'Accounting & finance' },
  { id: 'slack', name: 'Slack', text: 'Team notifications' },
  { id: 'teams', name: 'Microsoft Teams', text: 'Collaboration & alerts' },
]

export const CONNECT_TEXT = {
  maersk: 'Track container bookings and vessel schedules',
  oracle: 'Sync orders and master data with Oracle ERP',
  quickbooks: 'Send invoices and payments to QuickBooks',
  slack: 'Get case and document alerts in Slack',
  teams: 'Collaborate on trade cases inside Teams',
}
