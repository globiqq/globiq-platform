// ------------------------------------------------------------
// Example data for "Intelligent Search" (taken from the designs).
// The suppliers themselves come from data/exploreMock.js, so the public
// Explore pages and the dashboard show the same companies.
// Replace with the Backend responses when the API is ready.
// ------------------------------------------------------------

export const SEARCH_KINDS = [
  { id: 'suppliers', label: 'Suppliers', icon: 'building' },
  { id: 'buyers', label: 'Buyers', icon: 'users' },
  { id: 'products', label: 'Products', icon: 'cube' },
  { id: 'markets', label: 'Markets', icon: 'globe' },
]

export const DEFAULT_QUERY = 'Egyptian citrus exporters with GlobalG.A.P certification'

// drop-down filters under the search box
export const FILTERS = [
  { id: 'country', icon: 'pin', label: 'Country', options: ['Egypt', 'Turkey', 'Spain', 'Morocco'] },
  { id: 'product', icon: 'leaf', label: 'Product Category', short: 'Product', options: ['Citrus', 'Fruits', 'Fresh Produce', 'Vegetables'] },
  { id: 'cert', icon: 'award', label: 'Certifications', short: 'Certification', options: ['GlobalG.A.P', 'HACCP', 'ISO 22000', 'BRC'] },
  { id: 'markets', icon: 'refresh', label: 'Export Markets', options: ['EU/GCC', 'EU', 'GCC', 'UK', 'Asia'] },
  { id: 'size', icon: 'users', label: 'Company Size', options: ['Small (1 – 50)', 'Medium (51 – 200)', 'Large (200+)'] },
]

export const WORKSPACE_STATS = [
  { icon: 'bookmark', label: 'Saved Searches', value: '14', trend: '+27%', up: true, tone: 'green' },
  { icon: 'shieldCheck', label: 'Verified Suppliers', value: '1,248', trend: '+12%', up: true, tone: 'maroon' },
  { icon: 'briefcase', label: 'Open Trade Cases from Search', value: '18', trend: '+50%', up: true, tone: 'gold' },
  { icon: 'sparkle', label: 'AI Recommendations', value: '36', trend: '+20%', up: true, tone: 'maroon' },
]

export const RECENT_SEARCHES = [
  { text: 'Egyptian citrus exporters with GlobalG.A.P certification', time: 'Today, 10:24 AM' },
  { text: 'Fresh fruit suppliers in Egypt', time: 'Today, 09:17 AM' },
  { text: 'Pomegranate exporters to Europe', time: 'Yesterday, 04:32 PM' },
  { text: 'Organic fruit suppliers HACCP', time: 'Yesterday, 02:11 PM' },
]

export const RECOMMENDED_FILTERS = [
  { icon: 'leaf', label: 'Fresh Produce' },
  { icon: 'layers', label: 'Textiles' },
  { icon: 'globe', label: 'Europe' },
  { flag: 'UAE', label: 'GCC' },
  { icon: 'shieldCheck', label: 'HACCP' },
  { icon: 'award', label: 'ISO 22000' },
]

export const SAVED_COLLECTIONS = [
  { title: 'Egyptian Citrus Suppliers', meta: '12 companies • Updated 2 days ago' },
  { title: 'EU Verified Fruit Exporters', meta: '7 companies • Updated 5 days ago' },
]

export const SEARCH_TIPS = [
  'Use specific product names (e.g., oranges, grapes).',
  'Add certifications (e.g., GlobalG.A.P, HACCP, ISO 22000).',
  'Include target markets (e.g., Europe, GCC) for better results.',
]

// ---------------- Results ----------------

export const RESULT_STATS = [
  { icon: 'bookmark', label: 'Suppliers Found', value: '42', trend: '+27%', up: true, tone: 'green' },
  { icon: 'shieldCheck', label: 'Verified Suppliers', value: '18', trend: '+50%', up: true, tone: 'maroon' },
  { icon: 'sparkle', label: 'High-Match Recommendations', value: '6', trend: '+100%', up: true, tone: 'maroon' },
  { icon: 'briefcase', label: 'Saved to Shortlist', value: '3', trend: '+50%', up: true, tone: 'gold' },
]

// left "Refine Results" column: [label, count, checked by default]
export const REFINE_GROUPS = [
  { id: 'country', title: 'Country / Region', items: [['Egypt', 42, true], ['Turkey', 8], ['Spain', 4], ['Morocco', 3]] },
  { id: 'type', title: 'Product Type', items: [['Citrus', 42, true], ['Fruits', 58], ['Fresh Produce', 61], ['Vegetables', 26]] },
  { id: 'cert', title: 'Certifications', items: [['GlobalG.A.P', 42, true], ['HACCP', 31], ['ISO 22000', 18], ['BRC', 12]] },
  { id: 'markets', title: 'Export Markets', items: [['EU', 40, true], ['GCC', 37, true], ['UK', 19], ['Asia', 14]] },
  { id: 'size', title: 'Company Size', items: [['Small (1 – 50)', 6], ['Medium (51 – 200)', 28, true], ['Large (200+)', 8]] },
]

export const RESULTS_TOTAL = 42

// ---------------- Compare ----------------

// extra facts for the comparison, by supplier slug
export const COMPARE = {
  'nile-fresh-fruits': {
    logo: '/img/profile-logo.png',
    products: ['Oranges', 'Mandarins', 'Grapefruits'],
    certs: ['GlobalG.A.P.', 'HACCP'],
    markets: [['EU', 'EU'], ['UAE', 'GCC'], ['CN', 'Asia']],
    more: 7,
    match: 96,
    fit: 'Excellent Fit',
    size: '51 – 200 employees',
    years: '10+ years',
    response: '≤ 12 hours',
    moq: '5 metric tons',
    readiness: 97,
    best: ['years', 'response', 'moq'],
  },
  'delta-agro-export': {
    logo: '/img/fruit-apples.jpg',
    products: ['Apples', 'Pears', 'Pomegranates'],
    certs: ['GlobalG.A.P.', 'ISO 22000'],
    markets: [['UK', 'UK'], ['KSA', 'KSA'], ['EU', 'EU']],
    more: 5,
    match: 88,
    fit: 'High Fit',
    size: '51 – 200 employees',
    years: '15+ years',
    response: '≤ 24 hours',
    moq: '10 metric tons',
    readiness: 89,
    best: [],
  },
  'mediterranean-fruits': {
    logo: '/img/fruit-grapes.jpg',
    products: ['Grapes', 'Mangoes', 'Citrus'],
    certs: ['BRC', 'ISO 22000'],
    markets: [['UAE', 'UAE'], ['CN', 'China'], ['EU', 'EU']],
    more: 6,
    match: 92,
    fit: 'Excellent Fit',
    size: '201 – 500 employees',
    years: '10+ years',
    response: '≤ 12 hours',
    moq: '5 metric tons',
    readiness: 93,
    best: ['size'],
  },
}

export const COMPARE_ROWS = [
  { id: 'type', icon: 'briefcase', label: 'Business Type' },
  { id: 'products', icon: 'cube', label: 'Main Products' },
  { id: 'certs', icon: 'shieldCheck', label: 'Certifications' },
  { id: 'markets', icon: 'globe', label: 'Export Markets' },
  { id: 'size', icon: 'users', label: 'Company Size' },
  { id: 'years', icon: 'calendar', label: 'Years of Export Experience' },
  { id: 'response', icon: 'clock', label: 'Response Time' },
  { id: 'moq', icon: 'layers', label: 'Minimum Order Quantity' },
  { id: 'readiness', icon: 'barChart', label: 'Trade Readiness Score' },
]

export const COMPARE_AI = [
  { icon: 'target', title: 'Best for Citrus to EU Markets', text: 'Nile Fresh Fruits Co. — highest match (96%), strong EU export track record, and full citrus product range.' },
  { icon: 'shieldCheck', title: 'Broadest Certification Coverage', text: 'Nile Fresh Fruits Co. — GlobalG.A.P. and HACCP, with strong compliance for EU markets.' },
  { icon: 'award', title: 'Best Overall Value', text: 'Mediterranean Fruits — competitive MOQ (5 tons), fast response (≤ 12 hours), and high trade readiness (93%).' },
]

// ---------------- Company profile ----------------

export const PROFILE_AI = {
  title: 'High Confidence Supplier Match',
  text: 'Nile Fresh Fruits Co. is a strong and verified supplier for citrus sourcing, with solid export experience, valid certifications, and proven market coverage.',
  chips: ['Citrus Expertise', 'Verified', 'Export-Ready', 'Low Risk'],
}
