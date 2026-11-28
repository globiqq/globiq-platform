import { useSyncExternalStore } from 'react'

// ------------------------------------------------------------
// Demo data and one small shared store for Team Access.
// Every action (invite, approve, change a role ...) updates the store,
// so the other pages (counts, audit log, recent activity) follow.
// ------------------------------------------------------------

const initials = (name) => name.split(' ').map((w) => w[0]).slice(0, 2).join('').toUpperCase()

// ---------- seed: members ----------
const M = (name, role, department, active, last) => ({
  name,
  email: `${name.split(' ')[0][0].toLowerCase()}.${name.split(' ')[1].toLowerCase()}@globiq.com`,
  role,
  department,
  status: active ? 'Active' : 'Inactive',
  last,
  phone: '+20 100 456 7890',
  location: 'Cairo, EG',
})

const MEMBER_SEED = [
  M('Mohamed Ragab', 'Trade Manager', 'Trade Operations', true, 'Today, 10:24 AM'),
  M('Amina Hassan', 'Trade Operations Lead', 'Trade Operations', true, 'Today, 11:02 AM'),
  M('Mostafa Khaled', 'Compliance Analyst', 'Compliance', true, 'Today, 09:56 AM'),
  M('Youssef Salem', 'Trade Case Manager', 'Trade Operations', true, 'Today, 11:18 AM'),
  M('Nour Hegazy', 'Document Reviewer', 'Operations Support', true, 'Yesterday, 04:37 PM'),
  M('Omar Abdelrahman', 'Data Analyst', 'Trade Analytics', true, 'Today, 08:50 AM'),
  M('Sara Fathy', 'Trade Specialist', 'Trade Operations', true, 'Today, 10:05 AM'),
  M('Hassan Ali', 'System Administrator', 'IT & Security', true, 'Yesterday, 06:12 PM'),
  M('Laila Mostafa', 'Trade Manager', 'Trade Operations', true, 'Today, 09:12 AM'),
  M('Karim Farouk', 'Trade Manager', 'Trade Operations', true, 'Yesterday, 03:40 PM'),
  M('Hana Samir', 'Trade Manager', 'Management', true, 'Yesterday, 11:05 AM'),
  M('Tarek Nabil', 'Trade Specialist', 'Trade Operations', true, 'Today, 08:31 AM'),
  M('Dina Wael', 'Trade Specialist', 'Trade Operations', true, 'Today, 10:47 AM'),
  M('Ahmed Zaki', 'Trade Specialist', 'Trade Operations', false, 'Jan 18, 02:15 PM'),
  M('Mariam Adel', 'Trade Specialist', 'Operations Support', true, 'Yesterday, 01:58 PM'),
  M('Khaled Osman', 'Trade Specialist', 'Trade Operations', true, 'Today, 09:40 AM'),
  M('Salma Ibrahim', 'Compliance Analyst', 'Compliance', true, 'Today, 10:15 AM'),
  M('Ziad Mansour', 'Compliance Analyst', 'Compliance', true, 'Yesterday, 05:20 PM'),
  M('Yara Ashraf', 'Document Reviewer', 'Operations Support', true, 'Today, 08:05 AM'),
  M('Adham Gamal', 'Document Reviewer', 'Operations Support', false, 'Jan 12, 11:30 AM'),
  M('Farah Hossam', 'Data Analyst', 'Trade Analytics', true, 'Today, 09:02 AM'),
  M('Ali Sherif', 'Trade Operations Lead', 'Trade Operations', true, 'Yesterday, 02:44 PM'),
  M('Nada Emad', 'Trade Case Manager', 'Trade Operations', true, 'Today, 10:33 AM'),
  M('Mahmoud Reda', 'System Administrator', 'IT & Security', false, 'Jan 09, 04:50 PM'),
].map((m, i) => ({ ...m, id: `m${i + 1}`, initials: initials(m.name) }))

export const ROLE_TONE = {
  'Trade Manager': 'rose',
  'Trade Operations Lead': 'green',
  'Compliance Analyst': 'gold',
  'Trade Case Manager': 'green',
  'Document Reviewer': 'rose',
  'Data Analyst': 'green',
  'Trade Specialist': 'gold',
  'System Administrator': 'green',
  'Trade Analyst': 'gold',
}

export const DEPARTMENTS = ['Trade Operations', 'Compliance', 'Operations Support', 'Trade Analytics', 'IT & Security', 'Management']

// ---------- seed: roles ----------
const PERMS = ['Manage Trade Cases', 'Create and Edit Documents', 'Review and Approve Documents', 'Access Company Workspace', 'Invite and Manage Team Members', 'Manage Roles & Permissions', 'View Reports & Analytics', 'Configure Trade Settings']
const perms = (n) => PERMS.map((label, i) => [label, i < n])

const ROLE_SEED = [
  { id: 'trade-manager', name: 'Trade Manager', desc: 'Full trade operations access and team oversight.', short: 'TM', scope: 'Organization-wide', scopeIcon: 'building', scopeTone: 'violet', kind: 'Default', perms: perms(8), team: 'Organization' },
  { id: 'trade-specialist', name: 'Trade Specialist', desc: 'Manage trade cases, documents, and shipments.', short: 'TS', scope: 'Trade Operations', scopeIcon: 'ship', scopeTone: 'green', kind: 'Custom', perms: perms(5), team: 'Trade Operations' },
  { id: 'compliance-analyst', name: 'Compliance Analyst', desc: 'Review compliance, sanctions, and trade policies.', short: 'CA', scope: 'Compliance', scopeIcon: 'shieldCheck', scopeTone: 'gold', kind: 'Default', perms: perms(4), team: 'Compliance' },
  { id: 'document-reviewer', name: 'Document Reviewer', desc: 'Review and validate trade documents.', short: 'DR', scope: 'Document Management', scopeIcon: 'fileText', scopeTone: 'rose', kind: 'Custom', perms: perms(3), team: 'Operations Support' },
  { id: 'data-analyst', name: 'Data Analyst', desc: 'Analyze trade data and generate operational insights.', short: 'DA', scope: 'Analytics & Reporting', scopeIcon: 'barChart', scopeTone: 'green', kind: 'Custom', perms: perms(3), team: 'Trade Analytics' },
  { id: 'system-administrator', name: 'System Administrator', desc: 'Manage system settings, users, roles, and access.', short: 'SA', scope: 'System & Security', scopeIcon: 'settings', scopeTone: 'violet', kind: 'Default', perms: perms(8), team: 'IT & Security' },
  { id: 'trade-case-manager', name: 'Trade Case Manager', desc: 'Manages trade cases, related documents, and team collaboration with operational permissions.', short: 'TC', scope: 'Trade Operations', scopeIcon: 'briefcase', scopeTone: 'green', kind: 'Custom', perms: perms(5), team: 'Trade Operations' },
]

export const MODULES = [
  { id: 'cases', title: 'Trade Cases', icon: 'briefcase', text: 'Access and manage trade cases, including creation, updates, assignment, and closure.', items: ['View', 'Create', 'Edit', 'Assign', 'Close'] },
  { id: 'documents', title: 'Documents', icon: 'fileText', text: 'Access, review, and manage trade documents (e.g., invoices, B/L, packing lists).', items: ['View', 'Upload', 'Edit Metadata', 'Delete'] },
  { id: 'search', title: 'Search', icon: 'search', text: 'Use intelligent search to find trade cases, documents, and related information.', items: ['Basic Search', 'Advanced Search', 'Saved Searches'] },
  { id: 'notifications', title: 'Notifications', icon: 'bell', text: 'Manage notification preferences and receive system, case, and document alerts.', items: ['View Notifications', 'Manage Preferences', 'Configure Alerts'] },
  { id: 'sentinelx', title: 'SentinelX', icon: 'shieldPlus', text: 'Access compliance, risk, and document integrity analysis powered by SentinelX.', items: ['Run Analysis', 'View Results', 'Export Reports'] },
  { id: 'team', title: 'Team Access', icon: 'users', text: 'Manage team members, access requests, and role assignments within the selected scope.', items: ['View Members', 'Manage Access Requests', 'Assign Roles'] },
  { id: 'settings', title: 'Settings', icon: 'settings', text: 'Access and configure organization or team-level settings (e.g., workflows, document types, integrations).', items: ['View Settings', 'Edit Settings', 'Manage Integrations'] },
]

// tier -> which items are ticked (index lists per module)
const TIERS = {
  Basic: { cases: [0], documents: [0], search: [0], notifications: [0], sentinelx: [], team: [], settings: [] },
  Standard: { cases: [0, 1, 2, 3], documents: [0, 1, 2], search: [0, 1], notifications: [0, 1], sentinelx: [0, 1], team: [], settings: [] },
  Advanced: { cases: [0, 1, 2, 3, 4], documents: [0, 1, 2, 3], search: [0, 1, 2], notifications: [0, 1, 2], sentinelx: [0, 1, 2], team: [0, 1, 2], settings: [0, 1, 2] },
}

export function tierToPermissions(tier) {
  const t = TIERS[tier]
  return Object.fromEntries(MODULES.map((m) => [m.id, { on: t[m.id].length > 0 || (tier === 'Standard' && false), items: m.items.map((_, i) => t[m.id].includes(i)) }]))
}

// ---------- seed: teams ----------
const TEAM_SEED = [
  { id: 't1', name: 'Trade Operations', area: 'Operations', icon: 'ship', tone: 'rose', lead: 'Amina Hassan', leadRole: 'Trade Operations Lead', members: 12, text: 'Manage trade cases, shipments, and operational execution.', group: 'Operations Teams', status: 'Active' },
  { id: 't2', name: 'Compliance', area: 'Governance', icon: 'scale', tone: 'green', lead: 'Mostafa Khaled', leadRole: 'Compliance Analyst', members: 8, text: 'Ensure regulatory compliance and trade policy adherence.', group: 'Control & Compliance', status: 'Active' },
  { id: 't3', name: 'Document Review', area: 'Document Control', icon: 'fileText', tone: 'violet', lead: 'Nour Hegazy', leadRole: 'Document Reviewer', members: 6, text: 'Review, validate, and approve trade documents.', group: 'Operations Teams', status: 'Active' },
  { id: 't4', name: 'Trade Analytics', area: 'Analytics', icon: 'barChart', tone: 'gold', lead: 'Omar Abdelrahman', leadRole: 'Data Analyst', members: 7, text: 'Generate trade insights, reports, and performance analytics.', group: 'Analytics & Data', status: 'Active' },
  { id: 't5', name: 'IT & Security', area: 'Technology', icon: 'shieldCheck', tone: 'violet', lead: 'Hassan Ali', leadRole: 'System Administrator', members: 5, text: 'Maintain platform security, access, and system reliability.', group: 'Technology & Security', status: 'Active' },
  { id: 't6', name: 'Operations Support', area: 'Support', icon: 'headset', tone: 'green', lead: 'Sara Fathy', leadRole: 'Trade Specialist', members: 4, text: 'Provide operational support and case coordination.', group: 'Support & Services', status: 'Active' },
]

// ---------- seed: access requests ----------
const R = (name, role, dept, access, accessIcon, status, date, extra = {}) => ({
  name,
  initials: initials(name),
  email: `${name.split(' ')[0][0].toLowerCase()}.${name.split(' ')[1].toLowerCase()}@globiq.com`,
  role,
  department: dept,
  access,
  accessIcon,
  status,
  date,
  ...extra,
})

const REQUEST_SEED = [
  R('Youssef Salem', 'Trade Case Manager', 'Trade Operations', 'Trade Cases (Create, Edit, Assign)', 'layers', 'Pending', 'Today, 11:18 AM'),
  R('Rania Khaled', 'Compliance Analyst', 'Compliance', 'Compliance (View, Review)', 'shieldCheck', 'Pending', 'Today, 09:56 AM'),
  R('Mazen Adel', 'Document Reviewer', 'Operations Support', 'Documents (View, Annotate)', 'fileText', 'Urgent', 'Today, 08:50 AM'),
  R('Nour Hegazy', 'Data Analyst', 'Trade Analytics', 'Analytics & Reports (View, Export)', 'barChart', 'Pending', 'Yesterday, 04:37 PM'),
  R('Youssef Salem', 'Trade Specialist', 'Trade Operations', 'Trade Cases (View, Comment)', 'layers', 'Pending', 'Yesterday, 01:20 PM'),
  R('Rania Khaled', 'Trade Case Manager', 'Trade Operations', 'Trade Cases (Create, Edit, Assign)', 'layers', 'Pending', 'Jan 23, 10:14 AM'),
  R('Mazen Adel', 'System Administrator', 'IT & Security', 'System & Access (Full Admin)', 'settings', 'Pending', 'Jan 22, 05:41 PM'),
  R('Nour Hegazy', 'Trade Analyst', 'Trade Analytics', 'Analytics & Reports (View)', 'barChart', 'Declined', 'Jan 21, 03:07 PM'),
  R('Sara Fathy', 'Document Reviewer', 'Operations Support', 'Documents (View)', 'fileText', 'Approved', 'Jan 20, 11:30 AM'),
  R('Omar Abdelrahman', 'Data Analyst', 'Trade Analytics', 'Analytics & Reports (Export)', 'barChart', 'Approved', 'Jan 19, 02:05 PM'),
  R('Hassan Ali', 'System Administrator', 'IT & Security', 'System & Access (View)', 'settings', 'Approved', 'Jan 18, 09:48 AM'),
  R('Mostafa Khaled', 'Compliance Analyst', 'Compliance', 'Compliance (Approve)', 'shieldCheck', 'Declined', 'Jan 17, 04:12 PM'),
].map((r, i) => ({ ...r, id: `r${i + 1}`, type: 'Role Access', notes: [], reviewer: 'Mostafa Khaled', reviewerRole: 'Compliance Analyst' }))

// ---------- seed: invites ----------
const INVITE_SEED = [
  { id: 'i1', name: 'Shereen Ahmad', email: 's.ahmad@globiq.com', role: 'Trade Specialist' },
  { id: 'i2', name: 'Mazen Adel', email: 'm.adel@globiq.com', role: 'Document Reviewer' },
  { id: 'i3', name: 'Rania Khaled', email: 'r.khaled@globiq.com', role: 'Trade Case Manager' },
].map((i) => ({ ...i, initials: initials(i.name) }))

// ---------- seed: activity and audit ----------
const ACTIVITY_SEED = [
  { title: 'Access role updated', text: "Amina Hassan's role changed to Trade Operations Lead.", time: 'Today, 11:02 AM' },
  { title: 'New member invited', text: 'Rania Khaled was invited to join the workspace.', time: 'Today, 10:47 AM' },
  { title: 'Role created', text: 'Custom role "Trade Specialist" was created.', time: 'Today, 09:28 AM' },
  { title: 'Access request approved', text: "Youssef Salem's access request was approved.", time: 'Yesterday, 05:41 PM' },
]

const DECISION_SEED = [
  { title: 'Approved', text: 'Youssef Salem – Trade Specialist access', time: 'Today, 11:02 AM' },
  { title: 'Declined', text: 'Mazen Adel – System Administrator access', time: 'Yesterday, 04:28 PM' },
  { title: 'Approved', text: 'Rania Khaled – Compliance Analyst access', time: 'Yesterday, 02:11 PM' },
  { title: 'Approved', text: 'Nour Hegazy – Data Analyst access', time: 'Jan 23, 04:03 PM' },
  { title: 'Declined', text: 'Youssef Salem – Trade Cases (Full Access)', time: 'Jan 22, 11:37 AM' },
]

export const EVENT_TYPES = ['Role Updated', 'Invite Sent', 'Request Approved', 'Member Removed', 'Permissions Edited', 'Reviewer Assigned']
const EVENT_ICON = { 'Role Updated': ['pen', 'green'], 'Invite Sent': ['mail', 'gold'], 'Request Approved': ['checkCircle', 'green'], 'Member Removed': ['user', 'rose'], 'Permissions Edited': ['layers', 'violet'], 'Reviewer Assigned': ['userCheck', 'green'] }
export const eventIcon = (type) => EVENT_ICON[type] || ['activity', 'green']

const E = (type, actor, actorRole, member, memberRole, when, severity, text) => ({ type, actor, actorRole, member, memberRole, when, severity, text })
const AUDIT_SEED = [
  E('Role Updated', 'Mohamed Ragab', 'Trade Manager', 'Amina Hassan', 'Trade Operations Lead', 'Today, 11:18 AM', 'Medium', 'Role changed from Trade Specialist to Trade Operations Lead.'),
  E('Invite Sent', 'Amina Hassan', 'Trade Operations Lead', 'Omar Abdelrahman', 'Data Analyst', 'Today, 10:47 AM', 'Low', 'Invitation sent to omar.abdelrahman@globiq.com for Data Analyst role.'),
  E('Request Approved', 'Mostafa Khaled', 'Compliance Analyst', 'Rania Khaled', 'Trade Case Manager', 'Today, 09:56 AM', 'High', 'Access request approved for Trade Case Manager role.'),
  E('Member Removed', 'Youssef Salem', 'Trade Case Manager', 'Nour Hegazy', 'Document Reviewer', 'Yesterday, 04:37 PM', 'High', 'Member removed from the team. Access to all workspaces revoked.'),
  E('Permissions Edited', 'Sara Fathy', 'Trade Specialist', 'Omar Abdelrahman', 'Data Analyst', 'Yesterday, 10:05 AM', 'Medium', 'Permissions updated: Document Agent (View → Edit), Trade Cases (No Access → View).'),
  E('Reviewer Assigned', 'Amina Hassan', 'Trade Operations Lead', 'Mostafa Khaled', 'Compliance Analyst', 'Yesterday, 06:12 PM', 'Low', 'Assigned as reviewer for TC-1024 (Import of Industrial Equipment).'),
  E('Role Updated', 'Mohamed Ragab', 'Trade Manager', 'Youssef Salem', 'Trade Case Manager', 'Jan 28, 03:21 PM', 'Medium', 'Role changed from Trade Specialist to Trade Case Manager.'),
  E('Request Approved', 'Mohamed Ragab', 'Trade Manager', 'Sara Fathy', 'Trade Specialist', 'Jan 27, 11:40 AM', 'Low', 'Access request approved for Document Agent (Edit) permission.'),
]

const SEVERITY_BY_TYPE = { 'Role Updated': 'Medium', 'Invite Sent': 'Low', 'Request Approved': 'Low', 'Member Removed': 'High', 'Permissions Edited': 'Medium', 'Reviewer Assigned': 'Low' }
const ACTORS = ['Mohamed Ragab', 'Amina Hassan', 'Mostafa Khaled', 'Youssef Salem', 'Sara Fathy']
export const ACTOR_NAMES = ACTORS

function makeOlderAudit() {
  const list = []
  for (let i = 0; i < 186 - AUDIT_SEED.length; i += 1) {
    const type = EVENT_TYPES[i % EVENT_TYPES.length]
    const actor = MEMBER_SEED.find((m) => m.name === ACTORS[i % ACTORS.length])
    const member = MEMBER_SEED[(i * 5 + 3) % MEMBER_SEED.length]
    const day = 26 - Math.floor(i / 6)
    const month = day > 0 ? `Jan ${day}` : `Dec ${31 + day}`
    list.push(
      E(type, actor.name, actor.role, member.name, member.role, `${month}, ${String(9 + (i % 9)).padStart(2, '0')}:${String((i * 13) % 60).padStart(2, '0')} ${i % 2 ? 'PM' : 'AM'}`, SEVERITY_BY_TYPE[type], `${type} for ${member.name} (${member.role}).`),
    )
  }
  return list
}

const AUDIT_ALL = [...AUDIT_SEED, ...makeOlderAudit()].map((e, i) => ({ ...e, id: `a${i + 1}`, actorInitials: initials(e.actor), memberInitials: initials(e.member) }))

// ---------- the store ----------
let state = {
  members: MEMBER_SEED,
  invites: INVITE_SEED,
  requests: REQUEST_SEED,
  roles: ROLE_SEED,
  teams: TEAM_SEED,
  audit: AUDIT_ALL,
  activity: ACTIVITY_SEED,
  decisions: DECISION_SEED,
  pendingBase: 12,
  approvedWeek: 8,
  declinedBase: 3,
  urgentBase: 2,
  permissions: {},
}
const listeners = new Set()
const emit = () => listeners.forEach((l) => l())
const set = (patch) => {
  state = { ...state, ...patch }
  emit()
}

export function useTeam() {
  return useSyncExternalStore(
    (listener) => {
      listeners.add(listener)
      return () => listeners.delete(listener)
    },
    () => state,
  )
}

const stamp = () => 'Just now'

function log(type, actor, member, memberRole, severity, text) {
  const e = { id: `a${state.audit.length + 1}-${Date.now()}`, type, actor: actor.name, actorRole: actor.role, actorInitials: initials(actor.name), member, memberRole, memberInitials: initials(member), when: stamp(), severity, text }
  return [e, ...state.audit]
}
const ME = { name: 'Mohamed Ragab', role: 'Trade Manager' }

export const actions = {
  invite({ name, email, department, role, note }) {
    const invite = { id: `i${Date.now()}`, name, email, role, initials: initials(name) }
    set({
      invites: [invite, ...state.invites],
      audit: log('Invite Sent', ME, name, role, 'Low', `Invitation sent to ${email} for ${role} role.${note ? ` Note: ${note}` : ''}`),
      activity: [{ title: 'New member invited', text: `${name} was invited to join the workspace.`, time: stamp() }, ...state.activity],
    })
    return invite
  },
  cancelInvite(id) {
    set({ invites: state.invites.filter((i) => i.id !== id) })
  },
  acceptInvite(id) {
    const inv = state.invites.find((i) => i.id === id)
    if (!inv) return
    const member = { id: `m${Date.now()}`, name: inv.name, initials: inv.initials, email: inv.email, role: inv.role, department: 'Trade Operations', status: 'Active', last: stamp(), phone: '+20 100 000 0000', location: 'Cairo, EG' }
    set({ invites: state.invites.filter((i) => i.id !== id), members: [...state.members, member] })
  },
  updateMember(id, patch, note) {
    const before = state.members.find((m) => m.id === id)
    if (!before) return
    const next = { ...before, ...patch }
    const changed = patch.role && patch.role !== before.role
    const statusChanged = patch.status && patch.status !== before.status
    let audit = state.audit
    let activity = state.activity
    if (changed) {
      audit = log('Role Updated', ME, before.name, patch.role, 'Medium', `Role changed from ${before.role} to ${patch.role}.`)
      activity = [{ title: 'Access role updated', text: `${before.name}'s role changed to ${patch.role}.`, time: stamp() }, ...activity]
    } else if (statusChanged) {
      audit = log(patch.status === 'Inactive' ? 'Member Removed' : 'Permissions Edited', ME, before.name, before.role, patch.status === 'Inactive' ? 'High' : 'Medium', note || `Access ${patch.status === 'Inactive' ? 'deactivated' : 'restored'} for ${before.name}.`)
    }
    set({ members: state.members.map((m) => (m.id === id ? next : m)), audit, activity })
  },
  setMemberPermission(id, moduleId, granted) {
    const current = state.permissions[id] || {}
    set({ permissions: { ...state.permissions, [id]: { ...current, [moduleId]: granted } } })
  },
  decide(id, status) {
    const r = state.requests.find((x) => x.id === id)
    if (!r || r.status === status) return
    const wasPending = r.status === 'Pending' || r.status === 'Urgent'
    const decision = { title: status, text: `${r.name} – ${r.access.split(' (')[0]} access`, time: stamp() }
    set({
      requests: state.requests.map((x) => (x.id === id ? { ...x, status } : x)),
      decisions: [decision, ...state.decisions],
      pendingBase: wasPending ? Math.max(0, state.pendingBase - 1) : state.pendingBase,
      approvedWeek: status === 'Approved' ? state.approvedWeek + 1 : state.approvedWeek,
      declinedBase: status === 'Declined' ? state.declinedBase + 1 : state.declinedBase,
      urgentBase: r.status === 'Urgent' ? Math.max(0, state.urgentBase - 1) : state.urgentBase,
      audit: status === 'Approved' ? log('Request Approved', ME, r.name, r.role, 'Low', `Access request approved for ${r.role} role.`) : log('Permissions Edited', ME, r.name, r.role, 'Medium', `Access request declined for ${r.role} role.`),
      activity: status === 'Approved' ? [{ title: 'Access request approved', text: `${r.name}'s access request was approved.`, time: stamp() }, ...state.activity] : state.activity,
    })
  },
  assignReviewer(id, reviewer, reviewerRole) {
    const r = state.requests.find((x) => x.id === id)
    set({
      requests: state.requests.map((x) => (x.id === id ? { ...x, reviewer, reviewerRole } : x)),
      audit: log('Reviewer Assigned', ME, reviewer, reviewerRole, 'Low', `Assigned as reviewer for access request of ${r?.name || 'a member'}.`),
    })
  },
  addNote(id, text) {
    set({ requests: state.requests.map((x) => (x.id === id ? { ...x, notes: [...x.notes, { name: 'Mohamed Ragab', initials: 'MR', text, time: stamp() }] } : x)) })
  },
  saveRole(id, patch) {
    const role = state.roles.find((r) => r.id === id)
    set({
      roles: state.roles.map((r) => (r.id === id ? { ...r, ...patch } : r)),
      audit: log('Permissions Edited', ME, role?.name || 'Role', role?.name || 'Role', 'Medium', `Permissions updated for role "${patch.name || role?.name}".`),
      activity: [{ title: 'Role updated', text: `Role "${patch.name || role?.name}" was updated.`, time: stamp() }, ...state.activity],
    })
  },
  createRole({ name, desc, scope }) {
    const id = name.toLowerCase().replace(/[^a-z0-9]+/g, '-')
    const role = { id, name, desc: desc || 'Custom role', short: initials(name), scope, scopeIcon: 'layers', scopeTone: 'green', kind: 'Custom', perms: perms(2), team: scope }
    set({
      roles: [...state.roles, role],
      audit: log('Permissions Edited', ME, name, name, 'Medium', `Custom role "${name}" was created.`),
      activity: [{ title: 'Role created', text: `Custom role "${name}" was created.`, time: stamp() }, ...state.activity],
    })
    return role
  },
  createTeam({ name, lead, text }) {
    const leadMember = state.members.find((m) => m.name === lead)
    const team = { id: `t${Date.now()}`, name, area: 'Operations', icon: 'users', tone: 'green', lead, leadRole: leadMember?.role || 'Team Lead', members: 1, text: text || 'New team', group: 'Operations Teams', status: 'Active', created: true }
    set({
      teams: [team, ...state.teams],
      audit: log('Permissions Edited', ME, name, 'Team', 'Low', `Team "${name}" was created with ${lead} as lead.`),
    })
  },
  updateTeam(id, patch) {
    set({ teams: state.teams.map((t) => (t.id === id ? { ...t, ...patch } : t)) })
  },
}

export const initialsOf = initials
export const AVATAR_TONES = ['#fbd9dc', '#f9e8c1', '#dfeccb', '#e6def6']
export const avatarTone = (name) => AVATAR_TONES[[...name].reduce((n, c) => n + c.charCodeAt(0), 0) % AVATAR_TONES.length]
