import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { Donut } from '../Charts.jsx'
import { Toast } from '../workspace/wsParts.jsx'

import { DEPARTMENTS, actions, useTeam } from './teamData.js'
import { Avatar, Card, Check, DonutLegend, FilterSelect, Pager, RolePill, SearchField, SortTh, StatTiles, StatusPill, TeamHead, Timeline, useSort } from './teamParts.jsx'

import './team.css'

const PER_PAGE = 8
const ACCESS_TYPES = ['All Access Types', 'Trade Cases', 'Compliance', 'Documents', 'Analytics & Reports', 'System & Access']
const ACCESSORS = {
  name: (r) => r.name,
  role: (r) => r.role,
  department: (r) => r.department,
  access: (r) => r.access,
  status: (r) => r.status,
  date: (r) => r.id,
}

// ------------------------------------------------------------
// Team Access -> Access Requests
// ------------------------------------------------------------
export default function AccessRequests() {
  const navigate = useNavigate()
  const { requests, pendingBase, approvedWeek, declinedBase, urgentBase, decisions } = useTeam()
  const [query, setQuery] = useState('')
  const [status, setStatus] = useState('All Statuses')
  const [department, setDepartment] = useState('All Departments')
  const [type, setType] = useState('All Access Types')
  const [page, setPage] = useState(1)
  const [picked, setPicked] = useState(() => new Set())
  const [toast, setToast] = useState('')

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase()
    return requests.filter(
      (r) =>
        (status === 'All Statuses' || r.status === status) &&
        (department === 'All Departments' || r.department === department) &&
        (type === 'All Access Types' || r.access.startsWith(type)) &&
        (!q || `${r.name} ${r.email} ${r.role} ${r.access}`.toLowerCase().includes(q)),
    )
  }, [requests, query, status, department, type])

  const { sorted, sort, toggle } = useSort(filtered, ACCESSORS)
  const current = Math.min(page, Math.max(1, Math.ceil(sorted.length / PER_PAGE)))
  const visible = sorted.slice((current - 1) * PER_PAGE, current * PER_PAGE)
  const allPicked = visible.length > 0 && visible.every((r) => picked.has(r.id))
  const reset = (setter) => (value) => (setter(value), setPage(1))

  const count = (name) => requests.filter((r) => r.status === name).length
  const summary = [
    ['Pending', count('Pending'), '#3d6119'],
    ['Approved', count('Approved'), '#92c15a'],
    ['Declined', count('Declined'), '#f4a3a8'],
    ['Urgent', count('Urgent'), '#c8b6ea'],
  ]

  const decide = (r, next) => {
    actions.decide(r.id, next)
    setToast(`${r.name}'s request was ${next.toLowerCase()}.`)
  }

  return (
    <>
      <TeamHead height={146} titleSize={42} subSize={18.5} titleA="Access" titleB="Requests" text="Review and take action on pending requests to join teams or gain new permissions." />

      <div className="ws-body tm-body">
        <div className="tm-grid tm-grid--requests">
          <div className="tm-main">
            <StatTiles
              items={[
                ['Pending Requests', pendingBase, 'mail', 'rose'],
                ['Approved This Week', approvedWeek, 'checkCircle', 'green'],
                ['Declined', declinedBase, 'xCircle', 'rose'],
                ['Urgent Reviews', urgentBase, 'alert', 'gold'],
              ]}
            />

            <div className="tm-filters tm-filters--requests">
              <SearchField value={query} onChange={reset(setQuery)} placeholder="Search requests by name, email, role, or access..." />
              <FilterSelect label="Status" value={status} options={['All Statuses', 'Pending', 'Urgent', 'Approved', 'Declined']} onChange={reset(setStatus)} />
              <FilterSelect label="Department" value={department} options={['All Departments', ...DEPARTMENTS]} onChange={reset(setDepartment)} />
              <FilterSelect label="Requested Access" value={type} options={ACCESS_TYPES} onChange={reset(setType)} />
            </div>

            <section className="db-card tm-table-card" style={{ '--d': '0.16s' }}>
              <div className="tm-table-scroll" role="region" aria-label="Access requests, scroll horizontally to view all columns" tabIndex={0}>
              <table className="tm-table tm-table--requests">
                <thead>
                  <tr>
                    <th className="tm-col-check">
                      <Check
                        label="Select all"
                        checked={allPicked}
                        onChange={() =>
                          setPicked((set) => {
                            const next = new Set(set)
                            visible.forEach((r) => (allPicked ? next.delete(r.id) : next.add(r.id)))
                            return next
                          })
                        }
                      />
                    </th>
                    <SortTh label="Requester" sortKey="name" sort={sort} onSort={toggle} />
                    <SortTh label="Requested Role" sortKey="role" sort={sort} onSort={toggle} />
                    <SortTh label="Department" sortKey="department" sort={sort} onSort={toggle} />
                    <SortTh label="Requested Access" sortKey="access" sort={sort} onSort={toggle} />
                    <SortTh label="Status" sortKey="status" sort={sort} onSort={toggle} />
                    <SortTh label="Request Date" sortKey="date" sort={sort} onSort={toggle} />
                    <th className="tm-col-decide">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {visible.map((r) => {
                    const done = r.status === 'Approved' || r.status === 'Declined'
                    return (
                      <tr key={r.id} className={picked.has(r.id) ? 'is-picked' : ''}>
                        <td className="tm-col-check">
                          <Check
                            label={`Select ${r.name}`}
                            checked={picked.has(r.id)}
                            onChange={() =>
                              setPicked((set) => {
                                const next = new Set(set)
                                if (next.has(r.id)) next.delete(r.id)
                                else next.add(r.id)
                                return next
                              })
                            }
                          />
                        </td>
                        <td>
                          <span className="tm-person">
                            <Avatar name={r.name} initials={r.initials} size={34} />
                            <span>
                              <b>{r.name}</b>
                              <small>{r.email}</small>
                            </span>
                          </span>
                        </td>
                        <td>
                          <RolePill role={r.role} />
                        </td>
                        <td>{r.department}</td>
                        <td>
                          <span className="tm-access">
                            <Icon name={r.accessIcon} size={24} strokeWidth={1.5} />
                            <span>
                              {r.access.split(' (')[0]}
                              {r.access.includes('(') && <small>({r.access.split(' (')[1]}</small>}
                            </span>
                          </span>
                        </td>
                        <td>
                          <StatusPill status={r.status} />
                        </td>
                        <td>{r.date}</td>
                        <td className="tm-col-decide">
                          <span className="tm-decide">
                            <button type="button" className="tm-act tm-act--ok" disabled={r.status === 'Approved'} onClick={() => decide(r, 'Approved')}>
                              <Icon name="check" size={16} strokeWidth={2.6} /> Approve
                            </button>
                            <button type="button" className="tm-act tm-act--no" disabled={r.status === 'Declined'} onClick={() => decide(r, 'Declined')}>
                              <Icon name="x" size={16} strokeWidth={2.6} /> Decline
                            </button>
                            <button type="button" className="tm-act tm-act--review" onClick={() => navigate(`/dashboard/team/requests/${r.id}`)}>
                              <Icon name="fileText" size={16} strokeWidth={1.9} /> Review
                            </button>
                          </span>
                          {done && <span className="sr-only">Decision already made</span>}
                        </td>
                      </tr>
                    )
                  })}
                  {visible.length === 0 && (
                    <tr>
                      <td colSpan={8} className="ws-empty">
                        No requests match these filters.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
              </div>
              <Pager total={sorted.length} page={current} per={PER_PAGE} onPage={setPage} noun="requests" />
            </section>
          </div>

          <aside className="tm-side">
            <Card icon="layers" title="Request Summary" delay={0.1} className="tm-summary-card">
              <div className="tm-roledist__body">
                <Donut size={140} thickness={30} data={{ total: String(requests.length), label: 'Requests', parts: summary.map(([label, value, color]) => ({ label, value: Math.max(value, 0.001), color })) }} />
                <DonutLegend items={summary} total={requests.length} />
              </div>
            </Card>

            <Card icon="activity" title="Recent Decisions" link={{ label: 'View Full History', to: '/dashboard/team/audit' }} delay={0.16} className="tm-activity">
              <Timeline items={decisions.slice(0, 5)} />
            </Card>
          </aside>
        </div>
      </div>

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
