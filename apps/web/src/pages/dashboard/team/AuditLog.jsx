import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { Toast } from '../workspace/wsParts.jsx'
import { DotsMenu } from '../support/supportParts.jsx'

import { ACTOR_NAMES, EVENT_TYPES, eventIcon, useTeam } from './teamData.js'
import { Avatar, Card, Check, FilterSelect, Pager, SortTh, StatTiles, StatusPill, TeamHead, Timeline, useSort } from './teamParts.jsx'

import './team.css'

const PER_PAGE = 8
const RANGES = ['Jan 1, 2025 – Jan 31, 2025', 'Today', 'Today & Yesterday']
const ACCESSORS = { type: (e) => e.type, date: (e) => e.id.padStart(8, '0'), severity: (e) => ({ High: 1, Medium: 2, Low: 3 })[e.severity] }

// ------------------------------------------------------------
// Team Access -> Audit Log
// ------------------------------------------------------------
export default function AuditLog() {
  const { audit } = useTeam()
  const [type, setType] = useState('All Event Types')
  const [actor, setActor] = useState('All Actors')
  const [range, setRange] = useState(RANGES[0])
  const [severity, setSeverity] = useState('All Severities')
  const [page, setPage] = useState(1)
  const [picked, setPicked] = useState(() => new Set())
  const [toast, setToast] = useState('')

  const filtered = useMemo(
    () =>
      audit.filter(
        (e) =>
          (type === 'All Event Types' || e.type === type) &&
          (actor === 'All Actors' || e.actor === actor) &&
          (severity === 'All Severities' || e.severity === severity) &&
          (range === RANGES[0] || (range === 'Today' ? /^(Today|Just now)/.test(e.when) : /^(Today|Yesterday|Just now)/.test(e.when))),
      ),
    [audit, type, actor, severity, range],
  )
  const { sorted, sort, toggle } = useSort(filtered, ACCESSORS)
  const current = Math.min(page, Math.max(1, Math.ceil(sorted.length / PER_PAGE)))
  const visible = sorted.slice((current - 1) * PER_PAGE, current * PER_PAGE)
  const allPicked = visible.length > 0 && visible.every((e) => picked.has(e.id))
  const reset = (setter) => (value) => (setter(value), setPage(1))

  const fresh = audit.filter((e) => e.id.includes('-'))
  const countNew = (t) => fresh.filter((e) => e.type === t).length
  const clear = () => {
    setType('All Event Types')
    setActor('All Actors')
    setRange(RANGES[0])
    setSeverity('All Severities')
    setPage(1)
  }

  const timeline = audit.slice(0, 5).map((e) => ({ title: e.type.replace('Request Approved', 'Request approved').replace('Role Updated', 'Role updated').replace('Invite Sent', 'Invite sent').replace('Member Removed', 'Member removed').replace('Permissions Edited', 'Permissions edited').replace('Reviewer Assigned', 'Reviewer assigned'), text: e.text.length > 64 ? `${e.text.slice(0, 61)}...` : e.text, time: e.when }))

  return (
    <>
      <TeamHead height={139} titleSize={42} subSize={18.5} titleA="Audit" titleB="Log" text="Track all team access changes and administrative actions across Globiq." />

      <div className="ws-body tm-body">
        <StatTiles
          items={[
            ['Total Events', audit.length, 'layers', 'rose'],
            ['Role Changes', 42 + countNew('Role Updated'), 'users', 'green'],
            ['Invitations Sent', 28 + countNew('Invite Sent'), 'mail', 'gold'],
            ['Approvals Processed', 36 + countNew('Request Approved'), 'checkCircle', 'violet'],
          ]}
          className="tm-stats--audit"
        />
        <div className="tm-grid tm-grid--audit">
          <div className="tm-main">

            <div className="tm-filters tm-filters--audit">
              <FilterSelect label="Event Type" value={type} options={['All Event Types', ...EVENT_TYPES]} onChange={reset(setType)} />
              <FilterSelect label="Actor" value={actor} options={['All Actors', ...ACTOR_NAMES]} onChange={reset(setActor)} />
              <FilterSelect label="Date Range" value={range} options={RANGES} onChange={reset(setRange)} />
              <FilterSelect label="Severity" value={severity} options={['All Severities', 'High', 'Medium', 'Low']} onChange={reset(setSeverity)} />
            </div>

            <section className="db-card tm-table-card" style={{ '--d': '0.16s' }}>
              <div className="tm-table-scroll" role="region" aria-label="Audit log, scroll horizontally to view all columns" tabIndex={0}>
              <table className="tm-table tm-table--audit">
                <thead>
                  <tr>
                    <th className="tm-col-check">
                      <Check
                        label="Select all"
                        checked={allPicked}
                        onChange={() =>
                          setPicked((set) => {
                            const next = new Set(set)
                            visible.forEach((e) => (allPicked ? next.delete(e.id) : next.add(e.id)))
                            return next
                          })
                        }
                      />
                    </th>
                    <SortTh label="Event" sortKey="type" sort={sort} onSort={toggle} />
                    <SortTh label="Actor" sortKey="type" sort={sort} onSort={toggle} />
                    <SortTh label="Affected Member" sortKey="type" sort={sort} onSort={toggle} />
                    <SortTh label="Date / Time" sortKey="date" sort={sort} onSort={toggle} />
                    <SortTh label="Severity" sortKey="severity" sort={sort} onSort={toggle} />
                    <th>Action Details</th>
                    <th className="tm-col-dots" />
                  </tr>
                </thead>
                <tbody>
                  {visible.map((e) => {
                    const [icon, tone] = eventIcon(e.type)
                    return (
                      <tr key={e.id} className={picked.has(e.id) ? 'is-picked' : ''}>
                        <td className="tm-col-check">
                          <Check
                            label={`Select ${e.type}`}
                            checked={picked.has(e.id)}
                            onChange={() =>
                              setPicked((set) => {
                                const next = new Set(set)
                                if (next.has(e.id)) next.delete(e.id)
                                else next.add(e.id)
                                return next
                              })
                            }
                          />
                        </td>
                        <td>
                          <span className="tm-event">
                            <span className={`tm-event__icon tm-tone--${tone}`}>
                              <Icon name={icon} size={20} strokeWidth={1.6} />
                            </span>
                            <b>{e.type}</b>
                          </span>
                        </td>
                        <td>
                          <span className="tm-person tm-person--small">
                            <Avatar name={e.actor} initials={e.actorInitials} size={32} />
                            <span>
                              <b>{e.actor}</b>
                              <small>{e.actorRole}</small>
                            </span>
                          </span>
                        </td>
                        <td>
                          <span className="tm-person tm-person--small">
                            <Avatar name={e.member} initials={e.memberInitials} size={32} />
                            <span>
                              <b>{e.member}</b>
                              <small>{e.memberRole}</small>
                            </span>
                          </span>
                        </td>
                        <td>{e.when}</td>
                        <td>
                          <StatusPill status={e.severity} />
                        </td>
                        <td className="tm-details">{e.text}</td>
                        <td className="tm-col-dots">
                          <DotsMenu label="Event options" items={[{ label: 'Copy details', onClick: () => (navigator.clipboard?.writeText(`${e.type}: ${e.text}`).catch(() => {}), setToast('Event details copied.')) }]} />
                        </td>
                      </tr>
                    )
                  })}
                  {visible.length === 0 && (
                    <tr>
                      <td colSpan={8} className="ws-empty">
                        No events match these filters.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
              </div>
              <Pager total={sorted.length} page={current} per={PER_PAGE} onPage={setPage} noun="events" />
            </section>
          </div>

          <aside className="tm-side">
            <Card icon="workflow" title="Timeline" link={{ label: 'View Full History', onClick: () => (clear(), setToast('Showing the full history.')) }} delay={0.1} className="tm-activity tm-timeline-card">
              <Timeline items={timeline} />
            </Card>

            <Card icon="filter" title="Filters Summary" action={<button type="button" className="tm-link" onClick={clear}>Clear All</button>} delay={0.16} className="tm-fsummary">
              <ul>
                {[
                  ['layers', 'Event Type', type, ['All Event Types', ...EVENT_TYPES], reset(setType)],
                  ['user', 'Actor', actor, ['All Actors', ...ACTOR_NAMES], reset(setActor)],
                  ['calendar', 'Date Range', range, RANGES, reset(setRange)],
                  ['shieldCheck', 'Severity', severity, ['All Severities', 'High', 'Medium', 'Low'], reset(setSeverity)],
                ].map(([icon, label, value, options, onChange]) => (
                  <li key={label}>
                    <span className="tm-fsummary__icon">
                      <Icon name={icon} size={24} strokeWidth={1.5} />
                    </span>
                    <b>{label}</b>
                    <label className="tm-fsummary__value">
                      {value}
                      <Icon name="chevronDown" size={16} strokeWidth={2.2} />
                      <StyledSelect value={value} onChange={(event) => onChange(event.target.value)} aria-label={label}>
                        {options.map((o) => (
                          <option key={o}>{o}</option>
                        ))}
                      </StyledSelect>
                    </label>
                  </li>
                ))}
              </ul>
              <Link to="/dashboard/team" className="tm-back">
                <Icon name="arrowLeft" size={18} strokeWidth={2.2} /> Back to Team Members
              </Link>
            </Card>
          </aside>
        </div>
      </div>

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
