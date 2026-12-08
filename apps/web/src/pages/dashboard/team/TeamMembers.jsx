import { useMemo, useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { Donut } from '../Charts.jsx'
import { Toast } from '../workspace/wsParts.jsx'
import { DotsMenu } from '../support/supportParts.jsx'

import { DEPARTMENTS, actions, useTeam } from './teamData.js'
import { Avatar, Card, Check, DONUT_COLORS, DonutLegend, FilterSelect, Pager, RolePill, SearchField, SortTh, StatTiles, StatusPill, TeamHead, Timeline, useSort } from './teamParts.jsx'

import './team.css'

const GROUPS = ['Trade Manager', 'Trade Specialist', 'Compliance Analyst', 'Document Reviewer', 'Data Analyst']
const TEAMS = ['All Teams', ...DEPARTMENTS]
const PER_PAGE = 8

const ACCESS = {
  name: (m) => m.name,
  role: (m) => m.role,
  department: (m) => m.department,
  status: (m) => m.status,
  last: (m) => m.last,
}

// ------------------------------------------------------------
// Team Access -> Team Members
// ------------------------------------------------------------
export default function TeamMembers() {
  const navigate = useNavigate()
  const location = useLocation()
  const { members, invites, requests, roles, activity } = useTeam()
  const [query, setQuery] = useState('')
  const [role, setRole] = useState('All Roles')
  const [status, setStatus] = useState('All Statuses')
  const [team, setTeam] = useState('All Teams')
  const [page, setPage] = useState(1)
  const [picked, setPicked] = useState(() => new Set())
  const [toast, setToast] = useState(location.state?.invited ? `Invitation sent to ${location.state.invited}.` : '')

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase()
    return members.filter(
      (m) =>
        (role === 'All Roles' || m.role === role) &&
        (status === 'All Statuses' || m.status === status) &&
        (team === 'All Teams' || m.department === team) &&
        (!q || `${m.name} ${m.email} ${m.department} ${m.role}`.toLowerCase().includes(q)),
    )
  }, [members, query, role, status, team])

  const { sorted, sort, toggle } = useSort(filtered, ACCESS)
  const current = Math.min(page, Math.max(1, Math.ceil(sorted.length / PER_PAGE)))
  const visible = sorted.slice((current - 1) * PER_PAGE, current * PER_PAGE)
  const allPicked = visible.length > 0 && visible.every((m) => picked.has(m.id))

  const reset = (setter) => (value) => {
    setter(value)
    setPage(1)
  }

  const counts = GROUPS.map((name) => [name, members.filter((m) => m.role === name).length])
  const other = members.length - counts.reduce((n, [, c]) => n + c, 0)
  const slices = [...counts, ['Other Roles', other]]
  const pendingRequests = requests.filter((r) => r.status === 'Pending' || r.status === 'Urgent').length
  const customRoles = roles.filter((r) => r.kind === 'Custom').length + 3

  return (
    <>
      <TeamHead height={137} titleSize={42} subSize={19} titleA="Team" titleB="Members" text="Manage your organization's team members, roles, and access across Globiq." />

      <div className="ws-body tm-body">
        <div className="tm-grid tm-grid--members">
          <div className="tm-main">
            <StatTiles
              items={[
                ['Total Members', members.length, 'users', 'rose'],
                ['Active Members', members.filter((m) => m.status === 'Active').length, 'checkCircle', 'green'],
                ['Pending Invites', invites.length, 'mail', 'gold'],
                ['Custom Roles', customRoles, 'layers', 'violet'],
              ]}
            />

            <div className="tm-actions">
              <Link to="/dashboard/team/invite" className="tm-btn tm-btn--solid">
                <Icon name="userPlus" size={22} strokeWidth={1.6} /> Invite Member
              </Link>
              <Link to="/dashboard/team/requests" className="tm-btn tm-btn--outline">
                <Icon name="shieldPlus" size={22} strokeWidth={1.6} /> Review Access Requests <b className="tm-badge">{pendingRequests > 9 ? '9+' : pendingRequests}</b>
              </Link>
              <Link to="/dashboard/team/roles" className="tm-btn tm-btn--outline">
                <Icon name="layers" size={22} strokeWidth={1.6} /> View Roles &amp; Permissions
              </Link>
            </div>

            <div className="tm-filters">
              <SearchField value={query} onChange={reset(setQuery)} placeholder="Search team members by name, email, or department..." />
              <FilterSelect label="Role" value={role} options={['All Roles', ...new Set(members.map((m) => m.role))]} onChange={reset(setRole)} />
              <FilterSelect label="Status" value={status} options={['All Statuses', 'Active', 'Inactive']} onChange={reset(setStatus)} />
              <FilterSelect label="Team" value={team} options={TEAMS} onChange={reset(setTeam)} />
            </div>

            <section className="db-card tm-table-card" style={{ '--d': '0.2s' }}>
              <div className="tm-table-scroll" role="region" aria-label="Team members, scroll horizontally to view all columns" tabIndex={0}>
              <table className="tm-table tm-table--members">
                <thead>
                  <tr>
                    <th className="tm-col-check">
                      <Check
                        label="Select all"
                        checked={allPicked}
                        onChange={() =>
                          setPicked((set) => {
                            const next = new Set(set)
                            visible.forEach((m) => (allPicked ? next.delete(m.id) : next.add(m.id)))
                            return next
                          })
                        }
                      />
                    </th>
                    <SortTh label="Member" sortKey="name" sort={sort} onSort={toggle} />
                    <SortTh label="Role" sortKey="role" sort={sort} onSort={toggle} />
                    <SortTh label="Department" sortKey="department" sort={sort} onSort={toggle} />
                    <SortTh label="Status" sortKey="status" sort={sort} onSort={toggle} />
                    <SortTh label="Last Active" sortKey="last" sort={sort} onSort={toggle} />
                    <th className="tm-col-actions">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {visible.map((m) => (
                    <tr key={m.id} className={picked.has(m.id) ? 'is-picked' : ''}>
                      <td className="tm-col-check">
                        <Check
                          label={`Select ${m.name}`}
                          checked={picked.has(m.id)}
                          onChange={() =>
                            setPicked((set) => {
                              const next = new Set(set)
                              if (next.has(m.id)) next.delete(m.id)
                              else next.add(m.id)
                              return next
                            })
                          }
                        />
                      </td>
                      <td>
                        <Link to={`/dashboard/team/member/${m.id}`} className="tm-person">
                          <Avatar name={m.name} initials={m.initials} size={36} />
                          <span>
                            <b>{m.name}</b>
                            <small>{m.email}</small>
                          </span>
                        </Link>
                      </td>
                      <td>
                        <RolePill role={m.role} />
                      </td>
                      <td>{m.department}</td>
                      <td>
                        <StatusPill status={m.status} />
                      </td>
                      <td>{m.last}</td>
                      <td className="tm-col-actions">
                        <span className="tm-row-actions">
                          <Link to={`/dashboard/team/member/${m.id}`} className="tm-pencil" aria-label={`Edit ${m.name}`}>
                            <Icon name="pen" size={18} strokeWidth={1.8} />
                          </Link>
                          <DotsMenu
                            label={`More for ${m.name}`}
                            items={[
                              { label: 'View details', onClick: () => navigate(`/dashboard/team/member/${m.id}`) },
                              { label: m.status === 'Active' ? 'Deactivate access' : 'Restore access', danger: m.status === 'Active', onClick: () => (actions.updateMember(m.id, { status: m.status === 'Active' ? 'Inactive' : 'Active' }), setToast(`${m.name} ${m.status === 'Active' ? 'deactivated' : 'restored'}.`)) },
                            ]}
                          />
                        </span>
                      </td>
                    </tr>
                  ))}
                  {visible.length === 0 && (
                    <tr>
                      <td colSpan={7} className="ws-empty">
                        No members match these filters.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
              </div>
              <Pager total={sorted.length} page={current} per={PER_PAGE} onPage={setPage} noun="members" />
            </section>
          </div>

          <aside className="tm-side">
            <Card icon="layers" title="Role Distribution" link={{ label: 'View Roles', to: '/dashboard/team/roles' }} delay={0.1} className="tm-roledist">
              <div className="tm-roledist__body">
                <Donut size={146} thickness={30} data={{ total: String(members.length), label: 'Members', parts: slices.map(([label, value], i) => ({ label, value: Math.max(value, 0.001), color: DONUT_COLORS[i] })) }} />
                <DonutLegend items={slices.map(([label, value], i) => [label, value, DONUT_COLORS[i]])} total={members.length} />
              </div>
            </Card>

            <Card icon="mail" title={`Pending Invites (${invites.length})`} link={{ label: 'View All', onClick: () => setToast(`${invites.length} invitations are waiting for a reply.`) }} delay={0.16} className="tm-invites">
              <ul>
                {invites.slice(0, 3).map((invite) => (
                  <li key={invite.id}>
                    <Avatar name={invite.name} initials={invite.initials} size={36} />
                    <span className="tm-invites__text">
                      <b>{invite.name}</b>
                      <small>{invite.email}</small>
                    </span>
                    <RolePill role={invite.role} />
                    <button type="button" className="tm-mail" aria-label={`Resend invite to ${invite.name}`} onClick={() => setToast(`Invitation resent to ${invite.email}.`)}>
                      <Icon name="mail" size={18} strokeWidth={1.8} />
                    </button>
                    <DotsMenu
                      label={`More for ${invite.name}`}
                      items={[
                        { label: 'Resend invitation', onClick: () => setToast(`Invitation resent to ${invite.email}.`) },
                        { label: 'Mark as joined', onClick: () => (actions.acceptInvite(invite.id), setToast(`${invite.name} joined the team.`)) },
                        { label: 'Cancel invitation', danger: true, onClick: () => (actions.cancelInvite(invite.id), setToast('Invitation cancelled.')) },
                      ]}
                    />
                  </li>
                ))}
                {invites.length === 0 && <li className="ws-empty">No pending invitations.</li>}
              </ul>
            </Card>

            <Card icon="activity" title="Recent Team Activity" link={{ label: 'View Full Activity', to: '/dashboard/team/audit' }} delay={0.22} className="tm-activity">
              <Timeline items={activity.slice(0, 4)} />
            </Card>
          </aside>
        </div>
      </div>

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
