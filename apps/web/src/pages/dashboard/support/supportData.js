// ------------------------------------------------------------
// Demo data for Settings and Help & Support.
// ------------------------------------------------------------

// ---------- settings ----------
export const WORKSPACE_INFO = [
  { icon: 'building', label: 'Current Workspace', value: 'Globiq Trading Co.', tile: true },
  { icon: 'users', label: 'Workspace Members', value: '12 Users' },
  { icon: 'briefcase', label: 'Your Role', value: 'Trade Manager' },
  { icon: 'calendar', label: 'Workspace Since', value: 'Mar 10, 2026' },
]

export const DEFAULT_SETTINGS = {
  name: 'Globiq Trading Co.',
  region: 'Global',
  currency: 'USD – US Dollar',
  units: 'Kilogram (kg)',
  dateFormat: 'MMM DD, YYYY (Mar 10, 2026)',
  email: true,
  inApp: true,
  autoSave: true,
  timeout: '30 Minutes',
  docLanguage: 'English',
  autoValidate: true,
  versions: true,
  landing: 'Overview',
  refresh: '5 Minutes',
  exportFormat: 'Excel (.xlsx)',
}

export const SETTING_OPTIONS = {
  region: ['Global', 'Middle East & Africa', 'Europe', 'Asia Pacific', 'Americas'],
  currency: ['USD – US Dollar', 'EUR – Euro', 'EGP – Egyptian Pound', 'SAR – Saudi Riyal', 'AED – UAE Dirham'],
  units: ['Kilogram (kg)', 'Metric Ton (t)', 'Pound (lb)'],
  dateFormat: ['MMM DD, YYYY (Mar 10, 2026)', 'DD/MM/YYYY (10/03/2026)', 'YYYY-MM-DD (2026-03-10)'],
  timeout: ['15 Minutes', '30 Minutes', '1 Hour', '4 Hours'],
  docLanguage: ['English', 'Arabic', 'French', 'German'],
  landing: ['Overview', 'Intelligent Search', 'Document Agent', 'Company Workspace'],
  refresh: ['1 Minute', '5 Minutes', '15 Minutes', 'Manual'],
  exportFormat: ['Excel (.xlsx)', 'CSV (.csv)', 'PDF (.pdf)'],
}

// ---------- help articles ----------
export const ARTICLES = [
  { slug: 'upload-review-documents', title: 'How to upload and review trade documents', text: 'A step-by-step guide to upload, extract, and validate invoices and packing lists.', short: 'A step-by-step guide to use the Document Agent.', cat: 'Getting Started', date: 'Nov 22, 2026' },
  { slug: 'intelligent-search', title: 'How the Intelligent Search works?', text: 'Find HS codes, regulations and trade information faster.', cat: 'Core Features', date: 'Nov 21, 2026' },
  { slug: 'review-results-alerts', title: 'Understanding review results and alerts', text: 'Learn how to interpret AI checks and recommendation.', cat: 'Documents & Trade', date: 'Nov 20, 2026' },
  { slug: 'company-workspace', title: 'How to manage your company workspace?', text: 'Invite your team, set roles and organize trade cases.', cat: 'Security & Account', date: 'Nov 19, 2026' },
  { slug: 'pricing-limits', title: 'Pricing plans and usage limits', text: 'Explore available plans and feature limits.', cat: 'Getting Started', date: 'Nov 18, 2026' },
  { slug: 'lc-compliance', title: 'Understanding L/C compliance (UCP 600 & ISBP 821)', text: 'Key checks and practical examples.', cat: 'Documents & Trade', date: 'Nov 18, 2026' },
  { slug: 'invoice-vs-packing', title: 'How to analyze and compare an Invoice with a Packing List?', text: 'A step-by-step guide using the Document Agent', cat: 'Documents & Trade', date: 'Nov 17, 2026' },
  { slug: 'trade-case', title: 'Create and manage a trade case', text: 'Build a complete trade case and track its status.', cat: 'Trade Operations', date: 'Nov 17, 2026' },
  { slug: 'agent-extraction', title: 'Document agent: Automatic data extraction', text: 'How Globiq reads, extracts, and verifies document fields.', cat: 'Documents & Trade', date: 'Nov 16, 2026' },
  { slug: 'incoterms-2020', title: 'Incoterms 2020: Quick reference guide', text: 'A clear summary of the most used Incoterms in international trade.', cat: 'Trade Operations', date: 'Nov 22, 2026' },
  { slug: 'security-policies', title: 'Security policies and data protection', text: 'How we keep your trade data safe on Globiq.', cat: 'Security & Access', date: 'Nov 21, 2026' },
  { slug: 'team-access', title: 'Team access and role management', text: 'Add members, set permissions, and manage access.', cat: 'Security & Access', date: 'Nov 20, 2026' },
  { slug: 'upload-ocr-issues', title: 'Resolve common upload and OCR issues', text: 'Troubleshooting guide for the most frequent issues.', cat: 'Troubleshooting', date: 'Nov 19, 2026' },
  { slug: 'setup-workspace', title: 'Setting up your company workspace and inviting your team', text: 'Create, customize, and manage your workspace', cat: 'Getting Started', date: 'Nov 15, 2026' },
]

export const HELP_CATEGORIES = [
  { icon: 'rocket', title: 'Getting Started', text: 'Set up your account and workspace', tone: 'green' },
  { icon: 'layers', title: 'Core Features', text: 'Learn how to use Globiq features', tone: 'rose' },
  { icon: 'fileText', title: 'Documents & Trade', text: 'Upload, review and validate trade documents', tone: 'gold' },
  { icon: 'shieldCheck', title: 'Security & Account', text: 'Manage your account and keep it secure', tone: 'green' },
  { icon: 'sliders', title: 'Troubleshooting', text: 'Fix common issues and errors', tone: 'rose' },
]

export const QUICK_ASSIST = [
  { icon: 'video', title: 'Get Started', text: 'Set up your account and workspace', cat: 'Getting Started' },
  { icon: 'layers', title: 'Use Key Features', text: 'Search, document agent, and trade cases', cat: 'Core Features' },
  { icon: 'shieldCheck', title: 'Security & Compliance', text: 'Account security, data protection, and policies', cat: 'Security & Access' },
  { icon: 'wrench', title: 'Troubleshoot Issues', text: 'Fix common problems and errors', cat: 'Troubleshooting' },
]

export const BROWSE_CATEGORIES = [
  { icon: 'fileText', title: 'Documents & Verification', count: 18, cat: 'Documents & Trade' },
  { icon: 'cube', title: 'Trade Operations', count: 14, cat: 'Trade Operations' },
  { icon: 'shieldCheck', title: 'Compliance & Regulations', count: 12, cat: 'Documents & Trade' },
  { icon: 'users', title: 'Account & User Management', count: 10, cat: 'Security & Access' },
  { icon: 'settings', title: 'Integrations & APIs', count: 8, cat: 'Troubleshooting' },
  { icon: 'bulb', title: 'Tips & Best Practices', count: 9, cat: 'Getting Started' },
]

export const KB_CATEGORIES = [
  { icon: 'fileText', title: 'Getting Started', text: 'Setup, onboarding, and first steps', cat: 'Getting Started' },
  { icon: 'fileText', title: 'Documents & Compliance', text: 'Invoice, Packing List, L/C, UCP 600 & ISBP 821', cat: 'Documents & Trade' },
  { icon: 'workflow', title: 'Trade Operations', text: 'Shipments, parties, Incoterms and workflows', cat: 'Trade Operations' },
  { icon: 'shieldCheck', title: 'Security & Access', text: 'Account, roles, permissions and data', cat: 'Security & Access' },
]

export const LEARNING = [
  ['playCircle', 'Video Tutorials'],
  ['fileText', 'User Guide (PDF)'],
  ['book', 'Quick Reference Sheets'],
  ['megaphone', 'Release Notes'],
]

export const ARTICLE_TOC = ['Overview', 'What is an L/C?', 'UCP 600 vs. ISBP 821', 'Key Compliance Checks', 'Common Discrepancies', 'Best Practices', 'Summary']

export const LC_FLOW = [
  { icon: 'handshake', title: 'Buyer', note: '(Importer) requests an L/C' },
  { icon: 'building', title: 'Issuing Bank', note: 'opens the L/C' },
  { icon: 'ship', title: 'Seller (Exporter)', note: 'ships goods & submits documents' },
  { icon: 'fileText', title: 'Bank', note: 'examines documents (UCP 600 & ISBP 821)' },
  { icon: 'database', title: 'Payment', note: 'is released if compliant' },
]

export const DOWNLOADS = ['UCP 600 – Official Rules (Summary)', 'ISBP 821 – Practical Guidance', 'L/C Document Checklist (Template)']
export const RELATED = ['Key Trade Documents and Their Purpose', 'How to Check Invoice & Packing List Consistency', 'Common Discrepancies in L/C Documents', 'Incoterms Explained for Global Trade']

export const SUPPORT_HOURS = 'Sun – Thu | 9:00 AM – 6:00 PM (EET)'

// ---------- tickets ----------
export const TICKET_CATEGORIES = [
  ['Document Agent', 'layers'],
  ['Team Access', 'users'],
  ['Compliance', 'shieldCheck'],
  ['Integrations', 'link'],
  ['Platform Usage', 'laptop'],
]

const BASE = [
  { id: 'GLB-1045', subject: 'Issue with Invoice Data Extraction', text: 'The system is not extracting item quantities correctly.', category: 'Document Agent', status: 'Open', priority: 'High', created: 'Nov 20, 2026 10:24 AM', updated: 'Nov 20, 2026 10:24 AM' },
  { id: 'GLB-1044', subject: 'Request to Enable New User', text: 'Please add a new team member to our workspace.', category: 'Team Access', status: 'In Progress', priority: 'Medium', created: 'Nov 19, 2026 03:11 PM', updated: 'Nov 21, 2026 09:37 AM' },
  { id: 'GLB-1043', subject: 'Document Validation Error (UCP 600)', text: 'L/C document check shows a compliance error.', category: 'Compliance', status: 'In Progress', priority: 'High', created: 'Nov 18, 2026 11:02 AM', updated: 'Nov 20, 2026 04:26 PM' },
  { id: 'GLB-1042', subject: 'Integration with ERP System', text: 'Need guidance to connect Globiq with our ERP (SAP).', category: 'Integrations', status: 'Resolved', priority: 'Medium', created: 'Nov 17, 2026 02:15 PM', updated: 'Nov 18, 2026 01:20 PM' },
  { id: 'GLB-1041', subject: 'Unable to Upload Large Files', text: 'File upload fails for documents larger than 50 MB.', category: 'Platform Usage', status: 'Resolved', priority: 'Low', created: 'Nov 16, 2026 09:48 AM', updated: 'Nov 17, 2026 10:05 AM' },
  { id: 'GLB-1040', subject: 'Packing List Totals Mismatch', text: 'Totals differ between the PDF and the extracted fields.', category: 'Document Agent', status: 'Open', priority: 'Medium', created: 'Nov 15, 2026 01:30 PM', updated: 'Nov 16, 2026 08:12 AM' },
  { id: 'GLB-1039', subject: 'Change Default Currency', text: 'We need EUR as the default currency for new cases.', category: 'Platform Usage', status: 'Resolved', priority: 'Low', created: 'Nov 14, 2026 10:00 AM', updated: 'Nov 14, 2026 12:40 PM' },
  { id: 'GLB-1038', subject: 'Role Permissions for Reviewers', text: 'How can a reviewer be limited to read-only access?', category: 'Team Access', status: 'Open', priority: 'Medium', created: 'Nov 13, 2026 04:05 PM', updated: 'Nov 14, 2026 09:30 AM' },
  { id: 'GLB-1037', subject: 'Certificate of Origin Not Recognized', text: 'The agent marks a valid certificate as missing.', category: 'Compliance', status: 'In Progress', priority: 'High', created: 'Nov 12, 2026 11:20 AM', updated: 'Nov 13, 2026 03:15 PM' },
  { id: 'GLB-1036', subject: 'API Token Expired', text: 'Our integration token expired earlier than expected.', category: 'Integrations', status: 'Resolved', priority: 'Medium', created: 'Nov 10, 2026 09:10 AM', updated: 'Nov 10, 2026 11:45 AM' },
  { id: 'GLB-1035', subject: 'Export List Opens Empty', text: 'The exported CSV file contains only the header row.', category: 'Platform Usage', status: 'Resolved', priority: 'Low', created: 'Nov 9, 2026 02:40 PM', updated: 'Nov 10, 2026 08:50 AM' },
  { id: 'GLB-1034', subject: 'Search Results Not Loading', text: 'Intelligent Search shows a spinner for a long time.', category: 'Platform Usage', status: 'Open', priority: 'Low', created: 'Nov 8, 2026 10:55 AM', updated: 'Nov 9, 2026 09:05 AM' },
]

const created = []
export function allTickets() {
  return [...created, ...BASE]
}
export function addTicket(ticket) {
  created.unshift(ticket)
}
export function nextTicketId() {
  return `GLB-${1046 + created.length}`
}
export function findTicket(id) {
  return allTickets().find((item) => item.id === id)
}

// the ticket shown in the Ticket Details design
export const SAMPLE_TICKET = {
  id: 'TKT-3487',
  subject: 'Unable to extract data from Packing List',
  text: "I'm facing an issue where the system cannot extract line items from the Packing List PDF.",
  category: 'Document Agent',
  sub: 'Data Extraction (OCR)',
  status: 'In Progress',
  priority: 'Medium',
  created: 'Nov 20, 2026, 10:24 AM',
  updated: 'Nov 20, 2026, 11:28 AM',
  messages: [
    {
      from: 'user',
      name: 'Mohamed Ragab',
      time: 'Nov 20, 2026, 10:24 AM',
      text: 'Hello Globiq Support Team,\nI\'m trying to process a shipment case, but the system is unable to extract the line items from the Packing List (PL-88421.pdf). The invoice was processed successfully, but the PL shows "No extractable data". Could you please check and advise?',
      file: ['PL-88421.pdf', '1.4 MB'],
    },
    {
      from: 'support',
      name: 'Globiq Support',
      time: 'Nov 20, 2026, 11:07 AM',
      text: "Hi Mohamed,\nThank you for contacting Globiq Support.\nWe've reviewed the file and found that it is a scanned document with low resolution, which can affect data extraction. Please upload a clearer version (≥ 300 DPI) or a digitally generated PL, and we'll process it for you right away.",
    },
    {
      from: 'user',
      name: 'Mohamed Ragab',
      time: 'Nov 20, 2026, 11:28 AM',
      text: "Thanks for the quick response. I've uploaded a new high-resolution version of the Packing List.\nPlease kindly reprocess it.",
      file: ['PL-88421_v2.pdf', '2.1 MB'],
    },
  ],
}

export const STATUSES = ['Open', 'In Progress', 'Resolved']
export const PRIORITIES = ['High', 'Medium', 'Low']
