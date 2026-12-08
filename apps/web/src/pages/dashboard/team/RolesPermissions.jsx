import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { Donut } from '../Charts.jsx'
import { Toast } from '../workspace/wsParts.jsx'
import { DotsMenu } from '../support/supportParts.jsx'

import { DEPARTMENTS, actions, useTeam } from './teamData.js'
import { Card, Check, DONUT_COLORS, DonutLegend, Dialog, DialogField, FilterSelect, Pager, SearchField, SortTh, StatTiles, StatusPill, TeamHead, useSort } from './teamParts.jsx'

import './team.css'

const PER_PAGE = 6
const COUNTS = { 'trade-manager': 4, 'trade-specialist': 6, 'compliance-analyst': 3, 'document-reviewer': 2, 'data-analyst': 2, 'system-administrator': 6, 'trade-case-manager': 5 }
const SCOPES = ['Organization-wide', 'Trade Operations', 'Compliance', 'Document Management', 'Analytics & Reporting', 'System & Security']
const ACCESSORS = { name: (r) => r.name, members: (r) => String(COUNTS[r.id] ?? 1).padStart(3, '0'), scope: (r) => r.scope, status: () => 'Active' }

// ------------------------------------------------------------
// Team Access -> Roles & Permissions
// ------------------------------------------------------------
export default function RolesPermissions() {
  const navigate = useNavigate()
  const { roles } = useTeam()
  const [query, setQuery] = useState('')
  const [kind, setKind] = useState('All Roles')
  const [scope, setScope] = useState('All Scopes')
  const [status, setStatus] = useState('All Statuses')
  const [page, setPage] = useState(1)
  const [picked, setPicked] = useState(() => new Set())
  const [selected, setSelected] = useState('trade-manager')
  const [dialog, setDialog] = useState(false)
  const [draft, setDraft] = useState({ name: '', desc: '', scope: 'Trade Operations' })
  const [error, setError] = useState('')
  const [toast, setToast] = useState('')

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase()
    return roles.filter((r) => (kind === 'All Roles' || r.kind === kind) && (scope === 'All Scopes' || r.scope === scope) && (status === 'All Statuses' || status === 'Active') && (!q || `${r.name} ${r.desc}`.toLowerCase().includes(q)))
  }, [roles, query, kind, scope, status])
  const { sorted, sort, toggle } = useSort(filtered, ACCESSORS)
  const current = Math.min(page, Math.max(1, Math.ceil(sorted.length / PER_PAGE)))
  const visible = sorted.slice((current - 1) * PER_PAGE, current * PER_PAGE)
  const allPicked = visible.length > 0 && visible.every((r) => picked.has(r.id))
  const reset = (setter) => (value) => (setter(value), setPage(1))
  const role = roles.find((r) => r.id === selected) || roles[0]
  const enabled = role.perms.filter(([, on]) => on).length

  const slices = roles.slice(0, 6).map((r) => [r.name, 1])
  if (roles.length > 6) slices.push(['Other Custom Roles', roles.length - 6])

  const create = (event) => {
    event.preventDefault()
    if (!draft.name.trim()) return setError('Enter a role name')
    if (roles.some((r) => r.name.toLowerCase() === draft.name.trim().toLowerCase())) return setError('A role with this name already exists')
    const created = actions.createRole({ name: draft.name.trim(), desc: draft.desc.trim(), scope: draft.scope })
    setDialog(false)
    setDraft({ name: '', desc: '', scope: 'Trade Operations' })
    setError('')
    setSelected(created.id)
    setToast(`Role "${created.name}" created.`)
  }

  return (
    <>
      <TeamHead height={139} titleSize={42} subSize={18.5} titleA="Roles &" titleB="Permissions" text="Manage your organization's default and custom roles, and configure their permissions." />

      <div className="ws-body tm-body">
        <div className="tm-grid tm-grid--roles">
          <div className="tm-main">
            <StatTiles
              items={[
                ['Total Roles', roles.length, 'layers', 'rose'],
                ['Default Roles', roles.filter((r) => r.kind === 'Default').length, 'checkCircle', 'green'],
                ['Custom Roles', roles.filter((r) => r.kind === 'Custom').length, 'layers', 'violet'],
                ['Members with Elevated Access', 6, 'users', 'gold'],
              ]}
            />

            <div className="tm-actions tm-actions--roles">
              <button type="button" className="tm-btn tm-btn--solid" onClick={() => setDialog(true)}>
                <Icon name="plus" size={22} strokeWidth={2.2} /> Create Role
              </button>
              <button type="button" className="tm-btn tm-btn--outline tm-btn--neutral" onClick={() => navigate(`/dashboard/team/roles/${role.id}/edit`)}>
                <Icon name="pen" size={22} strokeWidth={1.7} /> Edit Permissions
              </button>
              <DotsMenu label="More options" items={[{ label: 'Clear selection', onClick: () => setPicked(new Set()) }, { label: 'View audit log', onClick: () => navigate('/dashboard/team/audit') }]} />
            </div>

            <div className="tm-filters tm-filters--roles">
              <SearchField value={query} onChange={reset(setQuery)} placeholder="Search roles by name or description..." />
              <FilterSelect label="Role Type" value={kind} options={['All Roles', 'Default', 'Custom']} onChange={reset(setKind)} />
              <FilterSelect label="Access Scope" value={scope} options={['All Scopes', ...SCOPES]} onChange={reset(setScope)} />
              <FilterSelect label="Status" value={status} options={['All Statuses', 'Active']} onChange={reset(setStatus)} />
            </div>

            <section className="db-card tm-table-card" style={{ '--d': '0.16s' }}>
              <div className="tm-table-scroll" role="region" aria-label="Roles and permissions, scroll horizontally to view all columns" tabIndex={0}>
              <table className="tm-table tm-table--roles">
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
                    <SortTh label="Role" sortKey="name" sort={sort} onSort={toggle} />
                    <SortTh label="Members" sortKey="members" sort={sort} onSort={toggle} />
                    <SortTh label="Access Scope" sortKey="scope" sort={sort} onSort={toggle} />
                    <SortTh label="Status" sortKey="status" sort={sort} onSort={toggle} />
                    <th className="tm-col-actions">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {visible.map((r) => (
                    <tr key={r.id} className={`${selected === r.id ? 'is-selected' : ''}${picked.has(r.id) ? ' is-picked' : ''}`} onClick={() => setSelected(r.id)}>
                      <td className="tm-col-check" onClick={(event) => event.stopPropagation()}>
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
                        <button type="button" className="tm-role" onClick={() => setSelected(r.id)} aria-pressed={selected === r.id}>
                          <span className="tm-role__ava">{r.short}</span>
                          <span>
                            <b>{r.name}</b>
                            <small>{r.desc.length > 60 ? `${r.desc.slice(0, 57)}...` : r.desc}</small>
                          </span>
                        </button>
                      </td>
                      <td>
                        <span className="tm-members">
                          <Icon name="users" size={20} strokeWidth={1.5} /> {COUNTS[r.id] ?? 1}
                        </span>
                      </td>
                      <td>
                        <span className={`tm-scope tm-scope--${r.scopeTone}`}>
                          <Icon name={r.scopeIcon} size={20} strokeWidth={1.5} /> {r.scope}
                        </span>
                      </td>
                      <td>
                        <StatusPill status="Active" />
                      </td>
                      <td className="tm-col-actions" onClick={(event) => event.stopPropagation()}>
                        <span className="tm-row-actions">
                          <button type="button" className="tm-pencil" aria-label={`Edit ${r.name}`} onClick={() => navigate(`/dashboard/team/roles/${r.id}/edit`)}>
                            <Icon name="pen" size={18} strokeWidth={1.8} />
                          </button>
                          <DotsMenu label={`More for ${r.name}`} items={[{ label: 'Edit permissions', onClick: () => navigate(`/dashboard/team/roles/${r.id}/edit`) }, { label: 'Show details', onClick: () => setSelected(r.id) }]} />
                        </span>
                      </td>
                    </tr>
                  ))}
                  {visible.length === 0 && (
                    <tr>
                      <td colSpan={6} className="ws-empty">
                        No roles match these filters.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
              </div>
              <Pager total={sorted.length} page={current} per={PER_PAGE} onPage={setPage} noun="roles" />
            </section>
          </div>

          <aside className="tm-side">
            <Card icon="layers" title="Role Details" link={{ label: 'View All Roles', onClick: () => (setKind('All Roles'), setScope('All Scopes'), setQuery(''), setPage(1)) }} delay={0.1} className="tm-roledetails">
              <div className="tm-roledetails__head">
                <span className="tm-role__ava tm-role__ava--big">{role.short}</span>
                <span>
                  <b>
                    {role.name} <span className={`tm-pill tm-pill--${role.kind === 'Default' ? 'green' : 'violet'}`}>{role.kind} Role</span>
                  </b>
                  <small>{role.desc}</small>
                </span>
              </div>
              <h4>
                <Icon name="link" size={22} strokeWidth={1.7} /> Permissions ({enabled} of {role.perms.length} enabled)
              </h4>
              <ul>
                {role.perms.map(([label, on]) => (
                  <li key={label} className={on ? '' : 'is-off'}>
                    <span className="tm-tick" aria-hidden="true">
                      {on && <Icon name="check" size={13} strokeWidth={3.4} />}
                    </span>
                    {label}
                  </li>
                ))}
              </ul>
            </Card>

            <Card icon="target" title="Role Distribution" link={{ label: 'View Breakdown', to: '/dashboard/team' }} delay={0.16} className="tm-roledist">
              <div className="tm-roledist__body tm-roledist__body--roles">
                <Donut size={150} thickness={30} data={{ total: String(roles.length), label: 'Roles', parts: slices.map(([label, value], i) => ({ label, value, color: DONUT_COLORS[i] })) }} />
                <DonutLegend items={slices.map(([label, value], i) => [label, value, DONUT_COLORS[i]])} total={roles.length} />
              </div>
            </Card>
          </aside>
        </div>
      </div>

      {dialog && (
        <Dialog title="Create Role" onClose={() => (setDialog(false), setError(''))}>
          <form className="tm-dform" onSubmit={create} noValidate>
            <DialogField label="Role name" error={error}>
              <input value={draft.name} onChange={(event) => (setDraft({ ...draft, name: event.target.value }), setError(''))} placeholder="e.g. Shipment Coordinator" autoFocus />
            </DialogField>
            <DialogField label="Description">
              <input value={draft.desc} onChange={(event) => setDraft({ ...draft, desc: event.target.value })} placeholder="What this role is for" />
            </DialogField>
            <DialogField label="Access scope">
              <StyledSelect value={draft.scope} onChange={(event) => setDraft({ ...draft, scope: event.target.value })}>
                {[...SCOPES, ...DEPARTMENTS.filter((d) => !SCOPES.includes(d))].map((s) => (
                  <option key={s}>{s}</option>
                ))}
              </StyledSelect>
            </DialogField>
            <div className="tm-dform__actions">
              <button type="button" className="tm-btn tm-btn--outline tm-btn--neutral" onClick={() => (setDialog(false), setError(''))}>
                Cancel
              </button>
              <button type="submit" className="tm-btn tm-btn--solid">
                Create Role
              </button>
            </div>
          </form>
        </Dialog>
      )}

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
