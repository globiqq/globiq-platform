// ------------------------------------------------------------
// Example data for the dashboard (taken from the designs).
// Replace with the real Backend responses when the API is ready:
// every page only reads from these objects.
// ------------------------------------------------------------

export const USER = {
  name: 'Mohamed Ragab',
  firstName: 'Mohamed',
  initials: 'MR',
  role: 'Trade Manager',
}

// tone: green | maroon | gold | neutral  (colour of the icon circle and of the trend chip)
export const OVERVIEW_STATS = [
  { icon: 'layers', label: 'Total Documents', value: '48', trend: '+20%', up: true, tone: 'green' },
  { icon: 'shieldCheck', label: 'Compliance Rate', value: '96%', trend: '+4%', up: true, tone: 'maroon' },
  { icon: 'clock', label: 'Pending Reviews', value: '5', tone: 'gold' },
  { icon: 'boxes', label: 'Active Trade Cases', value: '12', trend: '+3%', up: true, tone: 'green' },
]

export const QUICK_ACTIONS = [
  { icon: 'upload', title: 'Review Documents', text: 'Upload & analyze trade documents', to: '/dashboard/documents', primary: true },
  { icon: 'search', title: 'Find Suppliers & Buyers', text: 'Search global trade partners', to: '/dashboard/search' },
  { icon: 'briefcasePlus', title: 'Create Trade Case', text: 'Start a new operation', to: '/dashboard/workspace' },
  { icon: 'sparkle', title: 'Ask Globiq AI', text: 'Get trade and compliance guidance', to: '/dashboard/search' },
]

// kind: ok (green) | warn (gold) | case (maroon)
export const RECENT_SHORT = [
  { kind: 'ok', icon: 'fileText', title: 'Commercial Invoice reviewed', meta: 'TC-1024', note: 'Compliant', time: 'Today, 10:24 AM' },
  { kind: 'warn', icon: 'alert', title: 'Discrepancy detected in Bill of Lading', meta: 'TC-1023', note: 'Needs Review', noteTone: 'gold', time: 'Today, 09:17 AM' },
  { kind: 'case', icon: 'users', title: 'New trade case created', meta: 'TC-1024', note: 'Export – Italy', time: 'Yesterday, 04:32 PM' },
  { kind: 'ok', icon: 'fileText', title: 'Packing List uploaded', meta: 'TC-1024', time: 'Yesterday, 02:11 PM' },
]

export const DOC_STATUS = {
  total: 48,
  label: 'Documents',
  parts: [
    { label: 'Compliant', value: 42, color: '#4d7326' },
    { label: 'Needs Review', value: 5, color: '#f2b225' },
    { label: 'Non-Compliant', value: 1, color: '#8a1630' },
  ],
}

// ---------------- Recent activity ----------------

export const ACTIVITY_STATS = [
  { icon: 'layers', label: "Today's Actions", value: '28', trend: '+27%', up: true, tone: 'green' },
  { icon: 'shieldAlert', label: 'Open Alerts', value: '5', trend: '−29%', up: false, tone: 'maroon' },
  { icon: 'checkCircle', label: 'Completed Reviews', value: '19', trend: '+36%', up: true, tone: 'green' },
  { icon: 'users', label: 'Team Mentions', value: '7', trend: '+17%', up: true, tone: 'gold' },
]

export const ACTIVITY_TYPES = ['All Activity Types', 'Documents', 'Reviews', 'Trade Cases', 'Team', 'Alerts']
export const ACTIVITY_STATUSES = ['All Statuses', 'Compliant', 'Completed', 'Approved', 'Needs Review', 'Pending']

// status tone: green | gold | maroon
export const ACTIVITY_FEED = [
  { kind: 'ok', icon: 'fileText', type: 'Documents', title: 'Document Uploaded', detail: 'Bill of Lading (BL-88421.pdf)', ref: 'TC-1027', who: 'Ahmed Ali', initials: 'AA', time: 'Today, 10:42 AM', status: 'Compliant' },
  { kind: 'warn', icon: 'alert', type: 'Reviews', title: 'Invoice Reviewed', detail: 'Commercial Invoice (INV-77520)', ref: 'TC-1024', who: 'Mohamed Ragab', initials: 'MR', time: 'Today, 09:58 AM', status: 'Needs Review' },
  { kind: 'ok', icon: 'search', type: 'Reviews', title: 'Supplier Search Completed', detail: 'Found 12 matching suppliers', ref: 'SUP-0398', who: 'Sara Nabil', initials: 'SN', time: 'Today, 09:21 AM', status: 'Completed' },
  { kind: 'case', icon: 'briefcase', type: 'Trade Cases', title: 'Trade Case Updated', detail: 'Case status changed to "Under Review"', ref: 'TC-1023', who: 'Mostafa Khaled', initials: 'MK', time: 'Yesterday, 04:37 PM', status: 'Pending' },
  { kind: 'ok', icon: 'users', type: 'Team', title: 'Team Assignment', detail: 'Assigned to Compliance Team', ref: 'TC-1024', who: 'Hala Ahmed', initials: 'HA', time: 'Yesterday, 03:56 PM', status: 'Completed' },
  { kind: 'warn', icon: 'shieldAlert', type: 'Alerts', title: 'Compliance Alert', detail: 'Sanctions screening match (Low Risk)', ref: 'TC-1022', who: 'Sherif Youssef', initials: 'SY', time: 'Yesterday, 11:48 AM', status: 'Needs Review' },
  { kind: 'ok', icon: 'checkCircle', type: 'Reviews', title: 'Approval Granted', detail: 'Packing List (PL-55671) approved', ref: 'TC-1024', who: 'Mohamed Ragab', initials: 'MR', time: 'Yesterday, 10:15 AM', status: 'Approved' },
  { kind: 'ok', icon: 'fileText', type: 'Documents', title: 'Document Uploaded', detail: 'Packing List (PL-55671.pdf)', ref: 'TC-1024', who: 'Ahmed Ali', initials: 'AA', time: 'Jan 21, 2025, 04:02 PM', status: 'Completed' },
]

export const ACTIVITY_BREAKDOWN = {
  total: 28,
  label: 'Actions',
  parts: [
    { label: 'Document Uploads', value: 8, color: '#4d7326' },
    { label: 'Reviews', value: 6, color: '#f2b225' },
    { label: 'Trade Case Updates', value: 5, color: '#5f8f33' },
    { label: 'Team & Other', value: 9, color: '#8a1630' },
  ],
}

export const ACTIVITY_TREND = {
  labels: ['Jan 17', 'Jan 18', 'Jan 19', 'Jan 20', 'Jan 21', 'Jan 22', 'Jan 23'],
  values: [14, 17, 13, 20, 28, 25, 28],
  max: 40,
  step: 10,
}

// ---------------- Tasks ----------------

export const TASK_STATS = [
  { icon: 'clock', label: 'Due Today', value: '3', trend: '+1 vs. yesterday', up: false, alert: true, tone: 'gold' },
  { icon: 'layers', label: 'In Progress', value: '8', trend: '+25%', up: true, tone: 'green' },
  { icon: 'shieldCheck', label: 'Awaiting Approval', value: '4', trend: '−20%', up: true, tone: 'maroon' },
  { icon: 'checkSquare', label: 'Completed This Week', value: '12', trend: '+33%', up: true, tone: 'green' },
]

// priority: High | Medium | Low      status tone is picked from the status text
export const TASKS = [
  { id: 1, title: 'Review Bill of Lading', meta: 'TC-1023 • Import – Electronics', priority: 'High', who: 'Mohamed Ragab', initials: 'MR', role: 'Trade Manager', due: 'Due Today', dueTone: 'maroon', status: 'Needs Review', done: false },
  { id: 2, title: 'Approve Commercial Invoice', meta: 'TC-1024 • Export – Machinery', priority: 'High', who: 'Sara Ahmed', initials: 'SA', role: 'Trade Specialist', due: 'Due Today', dueTone: 'maroon', status: 'Awaiting Approval', done: false },
  { id: 3, title: 'Validate Packing List', meta: 'TC-1025 • Import – Raw Materials', priority: 'Medium', who: 'Omar Mostafa', initials: 'OM', role: 'Operations Analyst', due: 'Due Tomorrow', dueTone: 'gold', status: 'In Progress', done: false },
  { id: 4, title: 'Check L/C Compliance', meta: 'TC-1022 • Export – Chemicals', priority: 'Medium', who: 'Nour Mahmoud', initials: 'NM', role: 'Trade Compliance', due: 'Due Oct 31', status: 'In Progress', done: false },
  { id: 5, title: 'Assign Supplier Follow-up', meta: 'TC-1026 • Import – Packaging', priority: 'Low', who: 'Mona Khaled', initials: 'MK', role: 'Procurement Lead', due: 'Due Nov 03', status: 'Not Started', done: false },
  { id: 6, title: 'Resolve Discrepancy Alert', meta: 'TC-1023 • Import – Electronics', priority: 'High', who: 'Mohamed Ragab', initials: 'MR', role: 'Trade Manager', due: 'Completed Oct 27', status: 'Completed', done: true },
]

export const TASKS_SHORT = [
  { id: 'a', title: 'Review Bill of Lading (TC-1023)', due: 'Due Today', tone: 'maroon', done: false },
  { id: 'b', title: 'Approve Commercial Invoice (TC-1024)', due: 'Due Tomorrow', tone: 'gold', done: false },
  { id: 'c', title: 'Check L/C compliance (TC-1022)', due: 'Due Oct 31', tone: 'neutral', done: false },
  { id: 'd', title: 'Review Packing List (TC-1024)', due: 'Completed', tone: 'green', done: true },
]

export const TASK_PROGRESS = {
  total: 27,
  label: 'Total Tasks',
  parts: [
    { label: 'Completed', value: 12, color: '#4d7326' },
    { label: 'In Progress', value: 8, color: '#f2b225' },
    { label: 'Awaiting Approval', value: 4, color: '#8a1630' },
    { label: 'Not Started', value: 3, color: '#c9c4bf' },
  ],
}

export const DEADLINES = [
  { title: 'Review Bill of Lading', ref: 'TC-1023', due: 'Due Today', tone: 'maroon' },
  { title: 'Approve Commercial Invoice', ref: 'TC-1024', due: 'Due Today', tone: 'maroon' },
  { title: 'Validate Packing List', ref: 'TC-1025', due: 'Due Tomorrow', tone: 'gold' },
]

// ---------------- Insights ----------------

export const INSIGHT_STATS = [
  { icon: 'layers', label: 'Documents Processed', value: '1,842', trend: '+18%', up: true, tone: 'green' },
  { icon: 'shieldCheck', label: 'Compliance Trend', value: '96.4%', trend: '+2.7 pp', up: true, tone: 'maroon' },
  { icon: 'alert', label: 'Open Risks', value: '14', trend: '−36%', up: true, down: true, tone: 'gold' },
  { icon: 'boxes', label: 'Supplier Matches', value: '327', trend: '+12%', up: true, tone: 'green' },
]

export const DOCS_OVER_TIME = {
  labels: ['Jan 1', 'Jan 5', 'Jan 9', 'Jan 13', 'Jan 17', 'Jan 21', 'Jan 25', 'Jan 29'],
  values: [180, 380, 450, 520, 680, 560, 1000, 960, 1050, 1140, 1060, 1300, 1420, 1460, 1580, 1842],
  max: 2100,
  step: 300,
  highlight: '1,842',
}

export const CASES_BY_REGION = [
  { label: 'Asia', value: 548 },
  { label: 'Europe', value: 412 },
  { label: 'North America', value: 326 },
  { label: 'Middle East', value: 288 },
  { label: 'Africa', value: 168 },
  { label: 'South America', value: 100 },
]

export const COMPLIANCE = {
  total: '96.4%',
  label: 'Compliance',
  parts: [
    { label: 'Compliant', value: 1776, text: '1,776 (96.4%)', color: '#4d7326' },
    { label: 'Needs Review', value: 52, text: '52 (2.8%)', color: '#f2b225' },
    { label: 'Non-Compliant', value: 14, text: '14 (0.8%)', color: '#8a1630' },
  ],
}

export const OPPORTUNITIES = [
  { title: 'New supplier match: EastStar Logistics', text: 'High match score (98%) • Electronics', value: 'Est. Value: $2.4M' },
  { title: 'Expand trade in EMEA market', text: '+24% demand growth • Machinery', value: 'Est. Value: $1.8M' },
  { title: 'Follow up on 5 high-potential trade cases', text: 'RFQs pending response • Multiple categories', value: 'Est. Value: $1.2M' },
]

export const TAKEAWAYS = [
  'Document processing increased by 18% (1,842) with a 96.4% compliance rate.',
  'Trade activity is highest in Asia (30% of cases).',
  'Open risks decreased by 36% (from 22 to 14).',
]

export const ALERTS = [
  { tone: 'maroon', title: '3 documents need compliance review', text: 'Potential L/C discrepancies detected.' },
  { tone: 'gold', title: '2 trade cases at risk of delay', text: 'Pending supplier documents (> 48 hours).' },
]

export const CHANGES = [
  { up: true, value: '+18%', text: 'Documents processed (vs. last month)' },
  { up: true, value: '+12%', text: 'Supplier matches (vs. last month)' },
  { up: false, value: '−36%', text: 'Open risks (vs. last month)' },
]
