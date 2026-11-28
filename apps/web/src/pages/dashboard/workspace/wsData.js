// ------------------------------------------------------------
// Demo data for Company Workspace (trade cases + company profile).
// ------------------------------------------------------------

export const CASE_STATS = [
  { icon: 'layers', label: 'Total Cases', value: '24', tone: 'green' },
  { icon: 'shieldCheck', label: 'Active Cases', value: '12', tone: 'maroon' },
  { icon: 'info', label: 'Needs Attention', value: '5', tone: 'gold' },
  { icon: 'checkCircle', label: 'Closed Cases', value: '7', tone: 'green' },
]

const PARTNERS = [
  'European Produce Buyer',
  'Anatolia Textile Supply',
  'Gulf Packaging Trading',
  'EuroParts Manufacturing',
  'Mediterranean Foods',
  'Nordic Fresh Imports',
  'Atlas Steel Works',
  'Levant Spice House',
]

const FIRST = [
  { id: 'TC-024', title: 'Fresh Fruit Export', detail: '(Egypt → Netherlands)', flow: 'Export', partner: 'European Produce Buyer', country: 'Netherlands', docs: 3, status: 'Needs Attention', updated: 'Today, 10:24 AM', sort: 24 },
  { id: 'TC-023', title: 'Textile Import', detail: '(Textiles)', flow: 'Import', partner: 'Anatolia Textile Supply', country: 'Turkey', docs: 5, status: 'Active', updated: 'Today, 09:17 AM', sort: 23 },
  { id: 'TC-022', title: 'Industrial Packaging Export', detail: '(Packaging)', flow: 'Export', partner: 'Gulf Packaging Trading', country: 'Saudi Arabia', docs: 4, status: 'In Review', updated: 'Yesterday, 04:36 PM', sort: 22 },
  { id: 'TC-021', title: 'Machinery Components Import', detail: '(Machinery Parts)', flow: 'Import', partner: 'EuroParts Manufacturing', country: 'Germany', docs: 6, status: 'Active', updated: 'Oct 30, 11:20 AM', sort: 21 },
  { id: 'TC-018', title: 'Citrus Export', detail: '(Citrus)', flow: 'Export', partner: 'Mediterranean Foods', country: 'Italy', docs: 4, status: 'Closed', updated: 'Oct 28, 02:15 PM', sort: 18 },
]

const MORE_TITLES = [
  ['Grapes Export', '(Table Grapes)', 'Export', 'Netherlands'],
  ['Steel Coils Import', '(Steel)', 'Import', 'Turkey'],
  ['Spices Export', '(Cumin & Coriander)', 'Export', 'United Arab Emirates'],
  ['Cotton Yarn Export', '(Textiles)', 'Export', 'Italy'],
  ['Mango Export', '(Fresh Mangoes)', 'Export', 'Saudi Arabia'],
  ['Pumps Import', '(Machinery Parts)', 'Import', 'Germany'],
  ['Onion Export', '(Fresh Produce)', 'Export', 'Netherlands'],
  ['Cartons Import', '(Packaging)', 'Import', 'China'],
  ['Pomegranate Export', '(Fresh Fruit)', 'Export', 'United Arab Emirates'],
  ['Olive Oil Export', '(Food)', 'Export', 'Italy'],
  ['Valves Import', '(Machinery Parts)', 'Import', 'Germany'],
  ['Strawberry Export', '(Frozen Fruit)', 'Export', 'Netherlands'],
  ['Fabric Import', '(Textiles)', 'Import', 'Turkey'],
  ['Potato Export', '(Fresh Produce)', 'Export', 'Saudi Arabia'],
  ['Labels Import', '(Packaging)', 'Import', 'China'],
  ['Dates Export', '(Dried Fruit)', 'Export', 'United Arab Emirates'],
  ['Herbs Export', '(Dried Herbs)', 'Export', 'Germany'],
  ['Bearings Import', '(Machinery Parts)', 'Import', 'Italy'],
  ['Lemon Export', '(Citrus)', 'Export', 'Netherlands'],
]

const STATUSES = ['Active', 'Closed', 'Active', 'In Review', 'Closed', 'Active', 'Needs Attention', 'Active', 'Closed', 'Active']
const DAYS = ['Oct 27', 'Oct 25', 'Oct 24', 'Oct 22', 'Oct 20', 'Oct 18', 'Oct 15', 'Oct 13', 'Oct 11', 'Oct 9']

// first id after the five cases of the design: TC-020, TC-019, TC-017 ... down to TC-001
const ids = []
for (let n = 20; ids.length < MORE_TITLES.length; n -= 1) if (n !== 18) ids.push(n)

export const TRADE_CASES = [
  ...FIRST,
  ...MORE_TITLES.map(([title, detail, flow, country], index) => ({
    id: `TC-${String(ids[index]).padStart(3, '0')}`,
    title,
    detail,
    flow,
    partner: PARTNERS[(index + 3) % PARTNERS.length],
    country,
    docs: 2 + ((index * 3) % 5),
    status: STATUSES[index % STATUSES.length],
    updated: `${DAYS[index % DAYS.length]}, ${String(9 + (index % 8)).padStart(2, '0')}:${String((index * 7) % 60).padStart(2, '0')} AM`,
    sort: ids[index],
  })),
]

export const COUNTRIES = ['Netherlands', 'Turkey', 'Saudi Arabia', 'Germany', 'Italy', 'United Arab Emirates', 'China']

// cases created in this session (kept while the app is open)
const created = []
export function addTradeCase(item) {
  created.unshift(item)
}
export function allTradeCases() {
  return [...created, ...TRADE_CASES]
}
export function nextCaseId() {
  return `TC-${String(25 + created.length).padStart(3, '0')}`
}
export function findCase(id) {
  return allTradeCases().find((item) => item.id === id) || TRADE_CASES[0]
}

// ---------- one case (TC-024) ----------
export const CASE_DETAIL = {
  origin: 'Egypt',
  destination: 'Netherlands',
  product: 'Fresh Oranges',
  created: 'Oct 28, 2026',
  owner: 'Mohamed Ragab',
  exporter: 'Nile Fresh Fruits Co., Egypt',
  exporterRole: 'Seller / Exporter',
  importer: 'European Produce Buyer, Netherlands',
  importerRole: 'Buyer / Importer',
}

export const CASE_DOCUMENTS = [
  { name: 'Commercial Invoice', file: 'INV-2026-014.pdf', processing: 'Processed', review: 'Needs Review' },
  { name: 'Packing List', file: 'PACK-2026-014.pdf', processing: 'Processed', review: 'Pending Review' },
  { name: 'Bill of Lading', file: 'BL-2026-009.pdf', processing: 'Processing', review: 'Not Available' },
  { name: 'Certificate of Origin', file: 'COO-2026-014.pdf', processing: 'Not Processed', review: 'Not Submitted' },
  { name: 'Phytosanitary Certificate', file: 'PH-2026-014.pdf', processing: 'Not Processed', review: 'Not Submitted' },
  { name: 'Health Certificate', file: 'HC-2026-014.pdf', processing: 'Not Processed', review: 'Not Submitted' },
]

export const AI_FINDINGS = [
  { label: 'Commercial Invoice:', value: 'Verified', tone: 'ok' },
  { label: 'Packing List:', value: 'Quantity mismatch (100 vs 110 cartons)', tone: 'warn' },
  { label: 'Bill of Lading:', value: 'Processing...', tone: 'wait' },
]

export const NEXT_ACTIONS = [
  { text: 'Verify the correct quantity with the supplier', tag: 'Requires Human Review' },
  { text: 'Update documents or request a revised Packing List' },
  { text: 'Approve case after resolution' },
]

export const TIMELINE = [
  {
    kind: 'done',
    type: 'Case',
    title: 'Case Created',
    text: 'Trade case TC-024 was created for Fresh Fruit Export (Egypt → Netherlands).',
    who: 'Mohamed Ragab',
    initials: 'MR',
    time: 'Today, 09:30 AM',
    hour: 9.5,
  },
  {
    kind: 'upload',
    type: 'Documents',
    title: 'Documents Uploaded',
    text: 'Commercial Invoice (INV-2026-014.pdf) and Packing List (PACK-2026-014.pdf) were uploaded.',
    files: ['INV-2026-014.pdf', 'PACK-2026-014.pdf'],
    who: 'Asmaa Metwally',
    initials: 'AA',
    time: 'Today, 10:15 AM',
    hour: 10.25,
  },
  {
    kind: 'system',
    type: 'Analysis',
    title: 'Document Analysis Completed',
    text: 'Documents were analyzed by Document Agent.',
    badge: '2 of 3 Validations Passed',
    who: 'System',
    whoNote: '(Document Agent)',
    time: 'Today, 11:02 AM',
    hour: 11,
  },
  {
    kind: 'issue',
    type: 'Issues',
    title: 'Issue Detected',
    text: 'Quantity discrepancy found:',
    split: ['Commercial Invoice:  100 Cartons', 'Packing List:  110 Cartons.'],
    who: 'System',
    whoNote: '(Document Agent)',
    time: 'Today, 11:05 AM',
    hour: 11.1,
  },
  {
    kind: 'comment',
    type: 'Comments',
    title: 'Comment Added',
    quote: '“Please confirm the correct quantity with the supplier.”',
    who: 'Mohamed Ragab',
    initials: 'MR',
    time: 'Today, 11:20 AM',
    hour: 11.3,
  },
  {
    kind: 'status',
    type: 'Status',
    title: 'Case Status Updated',
    text: 'Case status changed from In Review to',
    from: 'In Review',
    to: 'Needs Attention',
    who: 'Mohamed Ragab',
    initials: 'MR',
    time: 'Today, 02:15 PM',
    hour: 14.25,
  },
]

export const PARTICIPANTS = [
  { initials: 'MR', name: 'Mohamed Ragab', role: 'Trade Manager', tag: 'Owner' },
  { initials: 'AA', name: 'Asmaa Metwally', role: 'Operations Specialist', tag: 'Member' },
]

// ---------- company profile ----------
export const COMPANY = {
  name: 'Nile Fresh Export Co.',
  display: 'Nile Fresh',
  city: 'Cairo',
  country: 'Egypt',
  type: 'Exporter',
  sector: 'Agriculture & Fresh Produce',
  completion: 80,
  businessType: 'Private Company',
  year: '2018',
  website: 'www.nilefresh.com',
  email: 'contact@nilefresh.com',
  phone: '+20 10 6569 2895',
  primarySector: 'Agriculture',
  products: ['Fresh Oranges', 'Table Grapes', 'Mangoes'],
  focus: 'International Export',
  exportMarkets: [
    ['NL', 'Netherlands'],
    ['KSA', 'Saudi Arabia'],
    ['UAE', 'United Arab Emirates'],
  ],
  importMarkets: [
    ['CN', 'China'],
    ['EU', 'European Union'],
  ],
}

export const COMPANY_DOCS = [
  { name: 'Company Registration', file: 'REG-2018-001.pdf', status: 'Verified' },
  { name: 'Business License', file: 'LIC-2018-004.pdf', status: 'Under Review' },
  { name: 'Company Profile Document', file: 'PROFILE-2026.pdf', status: 'Uploaded' },
]

export const RECOMMENDED_DOCS = ['Commercial Invoice', 'Packing List', 'Bill of Lading', 'Certificate of Origin', 'Other Documents']

export const PRODUCT_OPTIONS = ['Fresh Oranges', 'Table Grapes', 'Mangoes', 'Pomegranates', 'Textiles', 'Packaging', 'Machinery Parts']
export const UOM_OPTIONS = ['Cartons', 'Pallets', 'Kilograms', 'Metric Tons', 'Pieces']
export const INCOTERMS = ['EXW', 'FCA', 'FOB', 'CFR', 'CIF', 'DAP', 'DDP']
export const CURRENCIES = ['USD', 'EUR', 'EGP', 'SAR', 'AED']
export const BUYERS = ['European Produce Buyer', 'Mediterranean Foods', 'Nordic Fresh Imports', 'Gulf Packaging Trading']

// title split for the header ("TC-024 – Fresh" + "Fruit Export") and the route text
export function caseView(item) {
  const words = item.title.split(' ')
  const cut = words.length >= 3 ? words.length - 2 : words.length - 1
  const route = item.detail.includes('→')
    ? item.detail.replace(/[()]/g, '')
    : item.flow === 'Export'
      ? `Egypt → ${item.country}`
      : `${item.country} → Egypt`
  return { ...item, route, headA: `${item.id} – ${words.slice(0, cut).join(' ')}`, headB: words.slice(cut).join(' ') }
}
