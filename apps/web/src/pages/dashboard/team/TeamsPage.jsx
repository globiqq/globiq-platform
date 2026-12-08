import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { Donut } from '../Charts.jsx'
import { Toast } from '../workspace/wsParts.jsx'
import { DotsMenu } from '../support/supportParts.jsx'

import { actions, useTeam } from './teamData.js'
import { Avatar, Card, Dialog, DialogField, DONUT_COLORS, DonutLegend, FilterSelect, Pager, SearchField, SortTh, StatTiles, StatusPill, TeamHead, Timeline, useSort } from './teamParts.jsx'

import './team.css'

const PER_PAGE = 6
const AREAS = ['All Types', 'Operations', 'Governance', 'Document Control', 'Analytics', 'Technology', 'Support']
const SORTS = ['Team Name', 'Members', 'Team Lead']
const NEWEST = [
  { title: 'Operations Support', text: 'Team created by Mohamed Ragab.', time: 'Today, 10:26 AM' },
  { title: 'IT & Security', text: 'Team created by Amina Hassan.', time: 'Yesterday, 04:17 PM' },
  { title: 'Trade Analytics', text: 'Team created by Omar Abdelrahman.', time: 'Jan 23, 11:40 AM' },
  { title: 'Document Review', text: 'Team created by Nour Hegazy.', time: 'Jan 20, 09:28 AM' },
]
const ACCESSORS = { name: (t) => t.name, lead: (t) => t.lead, members: (t) => String(t.members).padStart(4, '0'), text: (t) => t.text, status: (t) => t.status }

// ------------------------------------------------------------
// Team Access -> Teams
// ------------------------------------------------------------
export default function TeamsPage() {
  const navigate = useNavigate()
  const { teams, members } = useTeam()
  const [query, setQuery] = useState('')
  const [status, setStatus] = useState('All Statuses')
  const [area, setArea] = useState('All Types')
  const [sortBy, setSortBy] = useState('Team Name')
  const [sortTouched, setSortTouched] = useState(false)
  const [page, setPage] = useState(1)
  const [dialog, setDialog] = useState(null)
  const [draft, setDraft] = useState({ name: '', lead: members[1].name, text: '' })
  const [error, setError] = useState('')
  const [toast, setToast] = useState('')

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase()
    const list = teams.filter((t) => (status === 'All Statuses' || t.status === status) && (area === 'All Types' || t.area === area) && (!q || `${t.name} ${t.lead} ${t.text}`.toLowerCase().includes(q)))
    const key = sortBy === 'Members' ? (t) => String(1000 - t.members) : sortBy === 'Team Lead' ? (t) => t.lead : (t) => t.name
    return sortTouched ? [...list].sort((a, b) => key(a).localeCompare(key(b))) : list
  }, [teams, query, status, area, sortBy, sortTouched])
  const { sorted, sort, toggle } = useSort(filtered, ACCESSORS)
  const current = Math.min(page, Math.max(1, Math.ceil(sorted.length / PER_PAGE)))
  const visible = sorted.slice((current - 1) * PER_PAGE, current * PER_PAGE)
  const reset = (setter) => (value) => (setter(value), setPage(1))

  const groups = [...teams.reduce((map, t) => map.set(t.group, (map.get(t.group) || 0) + 1), new Map())]
  const open = (kind, team) => {
    setError('')
    setDraft(kind === 'edit' ? { id: team.id, name: team.name, lead: team.lead, text: team.text } : { name: '', lead: members[1].name, text: '' })
    setDialog(kind)
  }

  const submit = (event) => {
    event.preventDefault()
    if (!draft.name.trim()) return setError('Enter a team name')
    if (dialog === 'create' && teams.some((t) => t.name.toLowerCase() === draft.name.trim().toLowerCase())) return setError('A team with this name already exists')
    if (dialog === 'create') {
      actions.createTeam({ name: draft.name.trim(), lead: draft.lead, text: draft.text.trim() })
      setToast(`Team "${draft.name.trim()}" created.`)
    } else {
      const leadMember = members.find((m) => m.name === draft.lead)
      actions.updateTeam(draft.id, { name: draft.name.trim(), lead: draft.lead, leadRole: leadMember?.role || 'Team Lead', text: draft.text.trim() })
      setToast('Team updated.')
    }
    setDialog(null)
  }

  const created = teams.filter((t) => t.created).map((t) => ({ title: t.name, text: `Team created by Mohamed Ragab.`, time: 'Just now' }))

  return (
    <>
      <TeamHead height={139} titleSize={42} subSize={18.5} titleA={<>Team<em>s</em></>} text="Organize your organization's members into work groups and departments." />

      <div className="ws-body tm-body">
        <div className="tm-grid tm-grid--teams">
          <div className="tm-main">
            <StatTiles
              items={[
                ['Total Teams', teams.length, 'layers', 'rose'],
                ['Active Teams', teams.filter((t) => t.status === 'Active').length, 'checkCircle', 'green'],
                ['Team Leads', new Set(teams.map((t) => t.lead)).size, 'users', 'gold'],
                ['Cross-Functional Teams', 2, 'layers', 'violet'],
              ]}
            />

            <div className="tm-actions tm-actions--teams">
              <button type="button" className="tm-btn tm-btn--solid" onClick={() => open('create')}>
                <Icon name="plus" size={22} strokeWidth={2.2} /> Create Team
              </button>
              <button type="button" className="tm-btn tm-btn--outline tm-btn--neutral" onClick={() => navigate('/dashboard/team')}>
                <Icon name="users" size={22} strokeWidth={1.6} /> Manage Members
              </button>
            </div>

            <div className="tm-filters tm-filters--teams">
              <SearchField value={query} onChange={reset(setQuery)} placeholder="Search teams by name, lead, or responsibility..." />
              <FilterSelect label="Status" value={status} options={['All Statuses', 'Active', 'Inactive']} onChange={reset(setStatus)} />
              <FilterSelect label="Type" value={area} options={AREAS} onChange={reset(setArea)} />
              <FilterSelect label="Sort By" value={sortBy} options={SORTS} onChange={(value) => (setSortTouched(true), reset(setSortBy)(value))} />
            </div>

            <section className="db-card tm-table-card" style={{ '--d': '0.16s' }}>
              <div className="tm-table-scroll" role="region" aria-label="Teams, scroll horizontally to view all columns" tabIndex={0}>
              <table className="tm-table tm-table--teams">
                <thead>
                  <tr>
                    <SortTh label="Team" sortKey="name" sort={sort} onSort={toggle} />
                    <SortTh label="Team Lead" sortKey="lead" sort={sort} onSort={toggle} />
                    <SortTh label="Members" sortKey="members" sort={sort} onSort={toggle} />
                    <th>Primary Responsibility</th>
                    <th>Status</th>
                    <th className="tm-col-actions">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {visible.map((t) => (
                    <tr key={t.id}>
                      <td>
                        <span className="tm-team">
                          <span className={`tm-team__icon tm-tone--${t.tone}`}>
                            <Icon name={t.icon} size={24} strokeWidth={1.5} />
                          </span>
                          <span>
                            <b>{t.name}</b>
                            <small>{t.area}</small>
                          </span>
                        </span>
                      </td>
                      <td>
                        <span className="tm-person">
                          <Avatar name={t.lead} size={38} />
                          <span>
                            <b>{t.lead}</b>
                            <small>{t.leadRole}</small>
                          </span>
                        </span>
                      </td>
                      <td>
                        <span className="tm-members">
                          <Icon name="users" size={20} strokeWidth={1.5} /> {t.members}
                        </span>
                      </td>
                      <td className="tm-resp">{t.text}</td>
                      <td>
                        <StatusPill status={t.status} />
                      </td>
                      <td className="tm-col-actions">
                        <span className="tm-row-actions">
                          <button type="button" className="tm-pencil" aria-label={`Edit ${t.name}`} onClick={() => open('edit', t)}>
                            <Icon name="pen" size={18} strokeWidth={1.8} />
                          </button>
                          <DotsMenu
                            label={`More for ${t.name}`}
                            items={[
                              { label: 'Edit team', onClick: () => open('edit', t) },
                              { label: t.status === 'Active' ? 'Deactivate team' : 'Activate team', danger: t.status === 'Active', onClick: () => (actions.updateTeam(t.id, { status: t.status === 'Active' ? 'Inactive' : 'Active' }), setToast(`${t.name} ${t.status === 'Active' ? 'deactivated' : 'activated'}.`)) },
                            ]}
                          />
                        </span>
                      </td>
                    </tr>
                  ))}
                  {visible.length === 0 && (
                    <tr>
                      <td colSpan={6} className="ws-empty">
                        No teams match these filters.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
              </div>
              <Pager total={sorted.length} page={current} per={PER_PAGE} onPage={setPage} noun="teams" />
            </section>
          </div>

          <aside className="tm-side">
            <Card icon="workflow" title="Team Structure" link={{ label: 'View Details', onClick: () => setToast(`${teams.length} teams in ${groups.length} groups.`) }} delay={0.1} className="tm-roledist">
              <div className="tm-roledist__body tm-roledist__body--teams">
                <Donut size={146} thickness={30} data={{ total: String(teams.length), label: 'Teams', parts: groups.map(([label, value], i) => ({ label, value, color: DONUT_COLORS[i] })) }} />
                <DonutLegend items={groups.map(([label, value], i) => [label, value, DONUT_COLORS[i]])} total={teams.length} />
              </div>
            </Card>

            <Card icon="layers" title="Newest Teams" link={{ label: 'View All Teams', onClick: () => (setQuery(''), setStatus('All Statuses'), setArea('All Types'), setPage(1)) }} delay={0.16} className="tm-activity">
              <Timeline items={[...created, ...NEWEST].slice(0, 4)} />
            </Card>
          </aside>
        </div>
      </div>

      {dialog && (
        <Dialog title={dialog === 'create' ? 'Create Team' : 'Edit Team'} onClose={() => setDialog(null)}>
          <form className="tm-dform" onSubmit={submit} noValidate>
            <DialogField label="Team name" error={error}>
              <input value={draft.name} onChange={(event) => (setDraft({ ...draft, name: event.target.value }), setError(''))} placeholder="e.g. Customs Clearance" autoFocus />
            </DialogField>
            <DialogField label="Team lead">
              <StyledSelect value={draft.lead} onChange={(event) => setDraft({ ...draft, lead: event.target.value })}>
                {members
                  .filter((m) => m.status === 'Active')
                  .map((m) => (
                    <option key={m.id}>{m.name}</option>
                  ))}
              </StyledSelect>
            </DialogField>
            <DialogField label="Primary responsibility">
              <input value={draft.text} onChange={(event) => setDraft({ ...draft, text: event.target.value })} placeholder="What this team is responsible for" />
            </DialogField>
            <div className="tm-dform__actions">
              <button type="button" className="tm-btn tm-btn--outline tm-btn--neutral" onClick={() => setDialog(null)}>
                Cancel
              </button>
              <button type="submit" className="tm-btn tm-btn--solid">
                {dialog === 'create' ? 'Create Team' : 'Save'}
              </button>
            </div>
          </form>
        </Dialog>
      )}

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
