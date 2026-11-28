import { useSyncExternalStore } from 'react'

// ------------------------------------------------------------
// Demo data and one shared store for Notifications & Messaging.
// ------------------------------------------------------------

export const TYPES = ['Compliance', 'Document', 'Shipment', 'Security', 'Policy', 'Trade Case']
export const CATEGORY_TONE = { Compliance: 'rose', Document: 'green', Shipment: 'blue', Security: 'rose', Policy: 'gold', 'Trade Case': 'violet' }
export const TYPE_ICON = { Compliance: 'alert', Document: 'fileText', Shipment: 'ship', Security: 'users', Policy: 'shieldCheck', 'Trade Case': 'briefcase' }

// ---------- notifications ----------
const N = (id, title, text, priority, when, status, type, extra = {}) => ({ id, title, text, priority, when, status, type, tc: extra.tc || 'TC-1032', inv: extra.inv || 'INV-88421', ...extra })

const SEED = [
  N('n1', 'Document Compliance Issue – TC-1032', 'Invoice INV-88421 has compliance issues that require your review.', 'High', 'Today, 10:24 AM', 'Unread', 'Compliance', {
    summary: 'The invoice INV-88421 in trade case TC-1032 has compliance issues based on current trade compliance rules. Please review the findings below and take the necessary action to resolve them.',
    findings: ['HS code (8471.30) does not match the product description.', 'Declared value is inconsistent with the purchase order (variance of 12%).', 'Missing required certificate of origin.'],
    primary: 'Review Document',
    detailId: 'n6',
  }),
  N('n2', 'Document Validated – TC-1019', 'Bill of Lading BOL-77841 has been successfully validated.', 'Medium', 'Today, 09:17 AM', 'Unread', 'Document', {
    tc: 'TC-1019',
    inv: 'BOL-77841',
    summary: 'Bill of Lading BOL-77841 for trade case TC-1019 passed all validation checks and is ready for the next step.',
    findings: ['All required fields were extracted.', 'Consignee and shipper match the purchase order.', 'No discrepancies were found.'],
    primary: 'Review Document',
  }),
  N('n6', 'Document Mismatch Detected', 'A mismatch was found between Commercial Invoice INV-88421 and Packing List PL-88421.', 'High', 'Today, 08:58 AM', 'Unread', 'Document', {
    summary: 'Key data in Commercial Invoice INV-88421 does not match the corresponding values in Packing List PL-88421 for shipment SHP-88421.',
    findings: ['Item quantity differs by 200 pcs (+4.17%).', 'Gross weight differs by 500.00 kg (+4.03%).'],
    primary: 'Review Document',
    mismatch: true,
  }),
  N('n3', 'Shipment Update – TC-1028', 'Shipment has departed from Port of Shanghai.', 'Medium', 'Yesterday, 05:46 PM', 'Read', 'Shipment', {
    tc: 'TC-1028',
    inv: 'INV-88102',
    summary: 'The shipment linked to trade case TC-1028 has departed from the Port of Shanghai. The estimated arrival date was updated.',
    findings: ['Vessel departed on schedule.', 'ETA is February 3.', 'No customs holds are reported.'],
    primary: 'Track Shipment',
  }),
  N('n4', 'Unauthorized Access Attempt', 'Multiple failed login attempts detected for your account.', 'High', 'Yesterday, 03:21 PM', 'Read', 'Security', {
    tc: '—',
    inv: '—',
    summary: 'Several failed sign-in attempts were detected for your account from an unrecognized device. The attempts were blocked.',
    findings: ['5 failed attempts in 10 minutes.', 'Source location: unknown device.', 'Two-factor authentication blocked the sign-in.'],
    primary: 'Review Security',
  }),
  N('n5', 'Compliance Rule Update', 'Trade compliance rules have been updated (v3.2).', 'Low', 'Yesterday, 11:09 AM', 'Read', 'Policy', {
    tc: '—',
    inv: '—',
    summary: 'The trade compliance rule set was updated to version 3.2. Open cases will be re-checked against the new rules.',
    findings: ['New sanctions screening thresholds.', 'Updated HS code mapping.', 'Revised certificate of origin requirements.'],
    primary: 'View Rules',
  }),
]

const MORE = [
  ['Policy Update Applied', 'Trade Compliance Policy v3.2 is now in effect.', 'Low', 'Policy'],
  ['Document Reminder – TC-1030', 'Commercial invoice is pending submission.', 'Medium', 'Document'],
  ['Document Tampering Check Completed', 'No issues detected for Invoice INV-88421.', 'Low', 'Security'],
  ['Compliance Violation Detected', 'Sanctions screening flag for Party: BlueWave Trading.', 'High', 'Compliance'],
  ['Trade Case Created – TC-1026', 'A new trade case has been created and assigned to your team.', 'Low', 'Trade Case'],
  ['Shipment Delayed – TC-1024', 'Vessel arrival was delayed by 2 days.', 'Medium', 'Shipment'],
  ['Certificate Expiring Soon', 'Certificate of Origin for TC-1022 expires in 5 days.', 'Medium', 'Compliance'],
  ['New Login From Cairo', 'A new device signed in to your account.', 'Low', 'Security'],
]
const DAYS = ['Mar 30', 'Mar 29', 'Mar 28', 'Mar 27', 'Mar 26', 'Mar 25']
const GENERATED = Array.from({ length: 24 }, (_, i) => {
  const [title, text, priority, type] = MORE[i % MORE.length]
  return N(`n${10 + i}`, title, text, priority, `${DAYS[Math.floor(i / 4)]}, ${String(9 + (i % 8)).padStart(2, '0')}:${String((i * 11) % 60).padStart(2, '0')} ${i % 2 ? 'PM' : 'AM'}`, i % 5 === 0 ? 'Resolved' : 'Read', type, {
    tc: `TC-${1030 - (i % 9)}`,
    summary: `${text} This notification was generated by an automated rule.`,
    findings: ['Review the related trade case for details.', 'No further action is required if this was expected.'],
    primary: 'Open Trade Case',
  })
})

// ---------- conversations (partners) ----------
const C = (id, name, subject, time, status, extra = {}) => ({ id, name, subject, time, status, unread: 0, tc: 'TC-1032', inv: 'INV-88421', commodity: 'Industrial Valves', shipment: 'SHP-77841', ...extra })

const CONVERSATION_SEED = [
  C('c1', 'BlueWave Trading', 'Re: Trade Case TC-1032 – Compliance Docs', '10:24 AM', 'Open', {
    unread: 2,
    icon: 'workflow',
    messages: [
      { from: 'them', name: 'BlueWave Trading', time: 'Today, 09:17 AM', text: "Hi team, we've completed the required updates to the compliance documents for Trade Case TC-1032. Please find the revised Commercial Invoice and Certificate of Origin attached for your review.", files: [['Commercial_Invoice_INV-88421.pdf', '1.2 MB'], ['Certificate_of_Origin_TC-1032.pdf', '820 KB']] },
      { from: 'me', name: 'You', time: 'Today, 10:04 AM', text: "Thanks, BlueWave. We're reviewing the documents now. The invoice looks good. We just need a minor update to the product description (variance of 12%). Could you please revise and resend the invoice?" },
      { from: 'them', name: 'BlueWave Trading', time: 'Today, 10:24 AM', text: "Understood. We've updated the product description and reissued the invoice. Please find the revised version attached.", files: [['Commercial_Invoice_INV-88421_v2.pdf', '1.2 MB']] },
    ],
  }),
  C('c2', 'OceanLink Logistics', 'Shipment update – TC-1028', 'Yesterday, 05:46 PM', 'Open', { icon: 'truck', tc: 'TC-1028', inv: 'INV-88102', commodity: 'Textiles', shipment: 'SHP-77712' }),
  C('c3', 'HarborGate Ltd.', 'Invoice INV-88421 – Confirmation', 'Yesterday, 03:21 PM', 'Pending', { icon: 'building' }),
  C('c4', 'TransEast Shipping', 'Document validation – TC-1019', 'Jan 23, 11:09 AM', 'Resolved', { icon: 'ship', tc: 'TC-1019', inv: 'BOL-77841', commodity: 'Machinery Parts', shipment: 'SHP-77650' }),
  C('c5', 'Regal Marine Supply', 'COO requirements – TC-1027', 'Jan 22, 04:18 PM', 'Open', { icon: 'cube', tc: 'TC-1027', commodity: 'Marine Equipment', shipment: 'SHP-77703' }),
  C('c6', 'Global Trade Compliance', 'Policy update – Export controls', 'Jan 22, 10:07 AM', 'Info', { icon: 'shieldCheck', tc: '—', inv: '—', commodity: '—', shipment: '—' }),
]

CONVERSATION_SEED.slice(1).forEach((c) => {
  c.messages = [
    { from: 'them', name: c.name, time: c.time.includes(',') ? c.time : `Today, ${c.time}`, text: `Hello, this is an update regarding "${c.subject}". Please let us know if you need anything else from our side.` },
    { from: 'me', name: 'You', time: 'Today, 10:30 AM', text: 'Thank you for the update. We will review it and come back to you shortly.' },
  ]
})

// ---------- threads (internal conversations, the detailed view) ----------
const THREAD_SEED = [
  { id: 't1', title: 'Shipment INV-88421 – Document Clarification', short: 'Shipment INV-88421 – Doc...', text: 'Document clarification for trade case...', time: '10:24 AM', tc: 'TC-1032', priority: 'High', icon: 'cube' },
  { id: 't2', title: 'Trade Certificate – TC-1019', short: 'Trade Certificate – TC-1019', text: 'Please confirm the certificate version.', time: '09:17 AM', tc: 'TC-1019', priority: 'Medium', icon: 'fileText' },
  { id: 't3', title: 'Shipment Update – TC-1028', short: 'Shipment Update – TC-1028', text: 'ETA has been revised to Feb 3.', time: 'Yesterday', tc: 'TC-1028', priority: 'Medium', icon: 'ship' },
  { id: 't4', title: 'Access Request – Export Docs', short: 'Access Request – Export Docs', text: 'Request access to the export documents.', time: 'Yesterday', tc: '—', priority: 'Low', icon: 'users' },
  { id: 't5', title: 'Compliance Review – INV-87330', short: 'Compliance Review – INV-87330', text: 'Additional information required.', time: 'Yesterday', tc: 'TC-1017', priority: 'High', icon: 'shieldCheck' },
]

export const THREAD_MESSAGES = [
  { from: 'me', name: 'Mohamed Ragab', initials: 'MR', time: '10:02 AM', text: 'Hi team, could you please clarify the discrepancy in the commercial invoice (INV-88421)? The purchase order shows 12% variance, and we need confirmation before proceeding.' },
  { from: 'them', name: 'Sara Khaled', initials: 'SK', time: '10:08 AM', text: "Thanks, Mohamed. The variance is due to a revised unit price. I've attached the updated commercial invoice and the price confirmation from the supplier." },
  { from: 'me', name: 'Mohamed Ragab', initials: 'MR', time: '10:19 AM', text: "Great, thanks. I'll review the documents now and update the trade case accordingly." },
  { from: 'them', name: 'Sara Khaled', initials: 'SK', time: '10:24 AM', text: 'Perfect. Let me know if you need any further information.' },
]

export const SHARED_FILES = [
  ['Commercial Invoice – INV-88421.pdf', '1.2 MB', 'Today, 10:08 AM', 'PDF'],
  ['Price Confirmation – Supplier.pdf', '823 KB', 'Today, 10:08 AM', 'PDF'],
  ['Purchase Order – PO-7741.xlsx', '401 KB', 'Yesterday, 04:31 PM', 'XLSX'],
]

// ---------- history ----------
const HISTORY_TEMPLATES = [
  ['Document Compliance Issue – TC-1032', 'Invoice INV-88421 has compliance issues that require your review.', 'Compliance', 'Delivered', 'Email'],
  ['Document Validated – TC-1019', 'Bill of Lading BOL-77841 has been successfully validated.', 'Document', 'Delivered', 'In-App'],
  ['Shipment Update – TC-1028', 'Shipment has departed from Port of Shanghai.', 'Shipment', 'Opened', 'Email'],
  ['Unauthorized Access Attempt', 'Multiple failed login attempts detected for your account.', 'Security', 'Opened', 'In-App'],
  ['Compliance Rule Update', 'Trade compliance rules have been updated (v3.2).', 'Compliance', 'Delivered', 'Email'],
  ['Policy Update Applied', 'Trade Compliance Policy v3.2 is now in effect.', 'Policy', 'Delivered', 'In-App'],
  ['Document Reminder – TC-1030', 'Commercial invoice is pending submission.', 'Document', 'Delivered', 'Email'],
  ['Document Tampering Check Completed', 'No issues detected for Invoice INV-88421.', 'Security', 'Clicked', 'Email'],
  ['Compliance Violation Detected', 'Sanctions screening flag for Party: BlueWave Trading.', 'Compliance', 'Failed', 'Email'],
  ['Trade Case Created – TC-1026', 'A new trade case has been created and assigned to your team.', 'Trade Case', 'Delivered', 'In-App'],
]
const HISTORY_FIXED = ['Today, 10:24 AM', 'Today, 09:17 AM', 'Yesterday, 05:46 PM', 'Yesterday, 03:21 PM', 'Yesterday, 11:09 AM']
const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

export const HISTORY_TOTAL = 4238
export function historyItem(i) {
  const [title, text, category, status, channel] = HISTORY_TEMPLATES[i % HISTORY_TEMPLATES.length]
  let when = HISTORY_FIXED[i]
  if (!when) {
    const d = new Date(2025, 2, 30 - Math.floor((i - 5) / 3))
    const hour = 4 - ((i * 7) % 12)
    when = `${MONTHS[d.getMonth()]} ${d.getDate()}, ${d.getFullYear()}, ${String(((hour + 12) % 12) || 12).padStart(2, '0')}:${String((i * 17) % 60).padStart(2, '0')} ${i % 2 ? 'PM' : 'AM'}`
  }
  return { id: i, title, text, category, status: i % 53 === 8 ? 'Failed' : status, channel, when }
}
export const HISTORY = Array.from({ length: HISTORY_TOTAL }, (_, i) => historyItem(i))

export const ACTIVITY_SEED = [
  { title: 'Notification Delivered', text: 'Document Compliance Issue – TC-1032 was delivered via Email.', time: 'Today, 10:24 AM', icon: 'eye' },
  { title: 'Notification Opened', text: 'The notification was opened by export.ops@globiq.com.', time: 'Today, 10:30 AM', icon: 'eye' },
  { title: 'Link Clicked', text: 'The review document link was clicked (Trade Case TC-1032).', time: 'Today, 10:31 AM', icon: 'play' },
  { title: 'Acknowledged', text: 'The notification was acknowledged by Mohamed Ragab.', time: 'Today, 10:36 AM', icon: 'fileText' },
  { title: 'Preference Updated', text: 'Email notifications for Compliance were updated to "High Priority Only."', time: 'Today, 11:02 AM', icon: 'settings' },
]

// ---------- rules ----------
const RULE_SEED = [
  { id: 'r1', name: 'Document Compliance Alert', text: 'Notify on compliance issues (e.g., TC-1032)', trigger: 'Compliance issue', recipient: 'Trade Team', channel: 'Email', status: 'Active', last: 'Today, 10:24 AM', severity: 'High', icon: 'alert' },
  { id: 'r2', name: 'Document Validation Reminder', text: 'Remind when a document is pending validation', trigger: 'Validation pending', recipient: 'Document Team', channel: 'Email', status: 'Active', last: 'Today, 09:17 AM', severity: 'Medium', icon: 'fileText' },
  { id: 'r3', name: 'Shipment Status Update', text: 'Notify on shipment status changes', trigger: 'Shipment update', recipient: 'Operations Team', channel: 'Email', status: 'Active', last: 'Yesterday, 05:46 PM', severity: 'Medium', icon: 'ship' },
  { id: 'r4', name: 'Unauthorized Access Attempt', text: 'Alert on multiple failed login attempts', trigger: 'Security event', recipient: 'Security Team', channel: 'In-App', status: 'Active', last: 'Yesterday, 03:21 PM', severity: 'High', icon: 'users' },
  { id: 'r5', name: 'Trade Case SLA Reminder', text: 'Remind when a trade case nears its SLA', trigger: 'SLA approaching', recipient: 'Case Owner', channel: 'Email', status: 'Paused', last: 'Yesterday, 11:09 AM', severity: 'Low', icon: 'shieldCheck' },
  { id: 'r6', name: 'Certificate Expiry Warning', text: 'Warn when a certificate is about to expire', trigger: 'Compliance issue', recipient: 'Trade Team', channel: 'Email', status: 'Active', last: 'Jan 23, 09:00 AM', severity: 'Medium', icon: 'alert' },
  { id: 'r7', name: 'New Trade Case Assigned', text: 'Notify when a case is assigned to a team', trigger: 'Case created', recipient: 'Trade Team', channel: 'In-App', status: 'Active', last: 'Jan 23, 08:12 AM', severity: 'Low', icon: 'briefcase' },
  { id: 'r8', name: 'Document Mismatch Alert', text: 'Alert when two documents do not match', trigger: 'Document mismatch', recipient: 'Document Team', channel: 'Email', status: 'Active', last: 'Jan 22, 04:40 PM', severity: 'High', icon: 'fileText' },
  { id: 'r9', name: 'Weekly Policy Digest', text: 'Send a weekly summary of policy changes', trigger: 'Policy update', recipient: 'Management', channel: 'Email', status: 'Paused', last: 'Jan 20, 09:00 AM', severity: 'Low', icon: 'shieldCheck' },
  { id: 'r10', name: 'Shipment Delay Notice', text: 'Notify when a shipment is delayed', trigger: 'Shipment update', recipient: 'Operations Team', channel: 'In-App', status: 'Active', last: 'Jan 19, 02:30 PM', severity: 'Medium', icon: 'ship' },
]

export const TRIGGERS = ['Compliance issue', 'Validation pending', 'Shipment update', 'Security event', 'SLA approaching', 'Case created', 'Document mismatch', 'Policy update']
export const RECIPIENTS = ['Trade Team', 'Document Team', 'Operations Team', 'Security Team', 'Case Owner', 'Management']
export const CHANNELS = ['Email', 'In-App', 'Push']
export const SEVERITIES = ['High', 'Medium', 'Low']

// ---------- preferences ----------
export const PREF_CATEGORIES = [
  { id: 'trade', name: 'Trade Case Updates', text: 'Status changes, actions, and key milestones for your trade cases.', icon: 'briefcase', tone: 'green' },
  { id: 'docs', name: 'Document Processing', text: 'Validation results, document status, and processing updates.', icon: 'fileText', tone: 'rose' },
  { id: 'security', name: 'Security Alerts', text: 'Suspicious activity, access attempts, and security-related events.', icon: 'alert', tone: 'rose' },
  { id: 'compliance', name: 'Compliance & Policy', text: 'Policy changes, compliance findings, and regulatory updates.', icon: 'shieldCheck', tone: 'green' },
  { id: 'team', name: 'Team & Workspace', text: 'Invites, role changes, workspace updates, and team activities.', icon: 'users', tone: 'rose' },
  { id: 'system', name: 'System Updates', text: 'Product updates, new features, maintenance, and service notifications.', icon: 'settings', tone: 'green' },
]
export const PREF_DEFAULT = {
  trade: { email: true, inApp: true, push: true, freq: 'Real-time' },
  docs: { email: true, inApp: true, push: false, freq: 'Real-time' },
  security: { email: true, inApp: true, push: true, freq: 'Real-time' },
  compliance: { email: true, inApp: true, push: false, freq: 'Daily Digest' },
  team: { email: true, inApp: true, push: false, freq: 'Daily Digest' },
  system: { email: true, inApp: true, push: false, freq: 'Weekly Digest' },
}
export const FREQUENCIES = ['Real-time', 'Hourly Digest', 'Daily Digest', 'Weekly Digest']

function loadPrefs() {
  try {
    const saved = JSON.parse(localStorage.getItem('globiq-notif-prefs'))
    return saved ? { ...PREF_DEFAULT, ...saved } : PREF_DEFAULT
  } catch {
    return PREF_DEFAULT
  }
}

// ---------- the store ----------
let state = {
  notifications: [...SEED, ...GENERATED],
  conversations: CONVERSATION_SEED,
  threads: THREAD_SEED,
  rules: RULE_SEED,
  prefs: loadPrefs(),
  muted: false,
  quiet: { on: false, from: '10:00 PM', to: '07:00 AM' },
  totalBase: 4238,
  resolvedBase: 4145,
}
const listeners = new Set()
const set = (patch) => {
  state = { ...state, ...patch }
  listeners.forEach((l) => l())
}

export function useNotif() {
  return useSyncExternalStore(
    (listener) => {
      listeners.add(listener)
      return () => listeners.delete(listener)
    },
    () => state,
  )
}

const mapNotif = (id, patch) => state.notifications.map((n) => (n.id === id ? { ...n, ...(typeof patch === 'function' ? patch(n) : patch) } : n))

export const notifActions = {
  markRead(id) {
    set({ notifications: mapNotif(id, { status: 'Read' }) })
  },
  markUnread(id) {
    set({ notifications: mapNotif(id, { status: 'Unread' }) })
  },
  archive(id) {
    set({ notifications: mapNotif(id, { status: 'Archived' }) })
  },
  resolve(id) {
    const n = state.notifications.find((x) => x.id === id)
    if (!n || n.status === 'Resolved') return
    set({ notifications: mapNotif(id, { status: 'Resolved' }), resolvedBase: state.resolvedBase + 1 })
  },
  markAllRead() {
    set({ notifications: state.notifications.map((n) => (n.status === 'Unread' ? { ...n, status: 'Read' } : n)) })
  },
  sendReply(id, text, files = []) {
    set({
      conversations: state.conversations.map((c) => (c.id === id ? { ...c, unread: 0, time: 'Just now', messages: [...c.messages, { from: 'me', name: 'You', time: 'Just now', text, files: files.map((f) => [f.name, `${Math.max(1, Math.round(f.size / 1024))} KB`]) }] } : c)),
    })
  },
  readConversation(id) {
    set({ conversations: state.conversations.map((c) => (c.id === id ? { ...c, unread: 0 } : c)) })
  },
  setConversationStatus(id, status) {
    set({ conversations: state.conversations.map((c) => (c.id === id ? { ...c, status } : c)) })
  },
  newConversation({ recipients, subject, text, files }) {
    const name = recipients[0] || 'New conversation'
    const id = `c${Date.now()}`
    const conversation = {
      id,
      name: recipients.length > 1 ? `${name} +${recipients.length - 1}` : name,
      subject,
      time: 'Just now',
      status: 'Open',
      unread: 0,
      tc: 'TC-1032',
      inv: 'INV-88421',
      commodity: 'Industrial Valves',
      shipment: 'SHP-77841',
      icon: 'users',
      messages: [{ from: 'me', name: 'You', time: 'Just now', text, files: files.map((f) => [f.name, f.size]) }],
    }
    set({ conversations: [conversation, ...state.conversations] })
    return conversation
  },
  setPref(category, patch) {
    const prefs = { ...state.prefs, [category]: { ...state.prefs[category], ...patch } }
    try {
      localStorage.setItem('globiq-notif-prefs', JSON.stringify(prefs))
    } catch {
      /* storage blocked */
    }
    set({ prefs })
  },
  muteAll(on) {
    const prefs = Object.fromEntries(Object.entries(state.prefs).map(([k, v]) => [k, on ? { ...v, email: false, inApp: false, push: false } : PREF_DEFAULT[k]]))
    try {
      localStorage.setItem('globiq-notif-prefs', JSON.stringify(prefs))
    } catch {
      /* storage blocked */
    }
    set({ prefs, muted: on })
  },
  setQuiet(quiet) {
    set({ quiet })
  },
  saveRule(rule) {
    const exists = state.rules.some((r) => r.id === rule.id)
    set({ rules: exists ? state.rules.map((r) => (r.id === rule.id ? { ...r, ...rule } : r)) : [{ ...rule, status: 'Active', last: 'Never', icon: 'alert' }, ...state.rules] })
  },
  toggleRule(id) {
    set({ rules: state.rules.map((r) => (r.id === id ? { ...r, status: r.status === 'Active' ? 'Paused' : 'Active' } : r)) })
  },
  deleteRule(id) {
    set({ rules: state.rules.filter((r) => r.id !== id) })
  },
}

export const RULE_SEED_COUNT = { total: RULE_SEED.length, active: RULE_SEED.filter((r) => r.status === 'Active').length, paused: RULE_SEED.filter((r) => r.status === 'Paused').length }
