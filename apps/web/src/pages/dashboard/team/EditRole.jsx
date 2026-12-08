import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { Toggle } from '../support/supportParts.jsx'

import { DEPARTMENTS, MODULES, actions, tierToPermissions, useTeam } from './teamData.js'
import { Avatar, Card, TeamHead } from './teamParts.jsx'

import './team.css'

const TIERS = ['Basic', 'Standard', 'Advanced']
const NOTES = [
  ['Use Permission Tiers for Consistency', 'Start with Basic, Standard, or Advanced, then fine-tune specific permissions as needed.'],
  ['Follow the Principle of Least Privilege', "Grant only the permissions required for the role's responsibilities."],
  ['Keep Team Scope Focused', 'Assign the role to the appropriate team to ensure the right data access and collaboration boundaries.'],
  ['Review Regularly', 'Periodically review role permissions to align with process changes, team structure, or compliance requirements.'],
]

const tierFor = (count) => (count >= 7 ? 'Advanced' : count >= 4 ? 'Standard' : 'Basic')

// ------------------------------------------------------------
// Team Access -> Roles & Permissions -> Edit Role
// ------------------------------------------------------------
export default function EditRole() {
  const { id = 'trade-case-manager' } = useParams()
  const navigate = useNavigate()
  const { roles, members } = useTeam()
  const role = roles.find((r) => r.id === id) || roles[roles.length - 1]
  const [name, setName] = useState(role.name)
  const [desc, setDesc] = useState(role.desc)
  const [scope, setScope] = useState(role.team || 'Trade Operations')
  const [tier, setTier] = useState(tierFor(role.perms.filter(([, on]) => on).length))
  const [mods, setMods] = useState(() => tierToPermissions(tierFor(role.perms.filter(([, on]) => on).length)))
  const [error, setError] = useState('')

  const pickTier = (next) => {
    setTier(next)
    setMods(tierToPermissions(next))
  }

  const toggleModule = (moduleId, on) =>
    setMods((m) => ({ ...m, [moduleId]: { on, items: on ? (m[moduleId].items.some(Boolean) ? m[moduleId].items : m[moduleId].items.map((_, i) => i === 0)) : m[moduleId].items.map(() => false) } }))

  const toggleItem = (moduleId, index) =>
    setMods((m) => {
      const items = m[moduleId].items.map((v, i) => (i === index ? !v : v))
      return { ...m, [moduleId]: { on: items.some(Boolean), items } }
    })

  const save = () => {
    if (!name.trim()) {
      setError('Role name is required')
      document.getElementById('tm-role-name')?.focus()
      return
    }
    const enabledCount = Object.values(mods).reduce((n, m) => n + m.items.filter(Boolean).length, 0)
    const perms = role.perms.map(([label], i) => [label, i < Math.min(8, Math.ceil(enabledCount / 3))])
    actions.saveRole(role.id, { name: name.trim(), desc: desc.trim(), team: scope, perms })
    navigate('/dashboard/team/roles')
  }

  const users = members.filter((m) => m.role === role.name)
  const preview = (users.length >= 3 ? users : members.slice(1, 4)).slice(0, 3)
  const total = Math.max(users.length, 5)

  return (
    <>
      <TeamHead height={118} titleSize={40} subSize={17.5} titleA="Edit" titleB="Role" text="Update permission rules for a custom role to define what members can access and do across Globiq." />

      <div className="ws-body tm-body">
        <nav className="tm-crumbs" aria-label="Breadcrumb">
          <Link to="/dashboard" aria-label="Dashboard home">
            <Icon name="home" size={22} strokeWidth={1.7} />
          </Link>
          <span aria-hidden="true">›</span>
          <Link to="/dashboard/team/roles">Roles &amp; Permissions</Link>
          <span aria-hidden="true">/</span>
          <b>Edit Role</b>
        </nav>

        <div className="tm-egrid">
          <div className="tm-emain">
            <section className="db-card tm-ehead" style={{ '--d': '0.06s' }}>
              <div className="tm-ehead__row">
                <span className="tm-ehead__icon">
                  <Icon name="layers" size={36} strokeWidth={1.5} />
                </span>
                <label className={`tm-efield${error ? ' has-error' : ''}`}>
                  <span>
                    Role Name <b>*</b>
                  </span>
                  <input id="tm-role-name" value={name} onChange={(event) => (setName(event.target.value), setError(''))} />
                  {error && <em className="ws-error">{error}</em>}
                </label>
                <label className="tm-efield tm-efield--desc">
                  <span>Role Description</span>
                  <textarea value={desc} onChange={(event) => setDesc(event.target.value)} rows={2} />
                </label>
              </div>
              <div className="tm-ehead__row tm-ehead__row--scope">
                <span className="tm-ehead__icon tm-ehead__icon--small">
                  <Icon name="users" size={32} strokeWidth={1.5} />
                </span>
                <label className="tm-efield">
                  <span>Team Scope</span>
                  <span className="tm-eselect">
                    {scope}
                    <Icon name="chevronDown" size={18} strokeWidth={2} />
                    <StyledSelect value={scope} onChange={(event) => setScope(event.target.value)} aria-label="Team scope">
                      {['Organization', ...DEPARTMENTS].map((d) => (
                        <option key={d}>{d}</option>
                      ))}
                    </StyledSelect>
                  </span>
                </label>
                <p className="tm-ehead__info">
                  <Icon name="info" size={22} strokeWidth={1.6} />
                  Team scope limits where this role can be assigned and which data the role can access (e.g., members, trade cases, and documents within the selected team).
                </p>
              </div>
            </section>

            <section className="db-card tm-eperms" style={{ '--d': '0.12s' }}>
              <header>
                <span className="tm-eperms__icon">
                  <Icon name="lock" size={30} strokeWidth={1.5} />
                </span>
                <span>
                  <h3>Permissions</h3>
                  <p>Define what this role can access and do across Globiq. Use the permission tiers to quickly set a recommended level, then adjust as needed.</p>
                </span>
                <span className="tm-tiers" role="radiogroup" aria-label="Permission tier">
                  <b>Permission Tier:</b>
                  {TIERS.map((t) => (
                    <button key={t} type="button" role="radio" aria-checked={tier === t} className={tier === t ? 'is-on' : ''} onClick={() => pickTier(t)}>
                      <i>{tier === t && <Icon name="check" size={13} strokeWidth={3.4} />}</i> {t}
                    </button>
                  ))}
                </span>
              </header>

              <div className="tm-mods">
                {MODULES.map((m) => (
                  <article key={m.id} className={`tm-mod-card${mods[m.id].on ? '' : ' is-off'}`}>
                    <header>
                      <Icon name={m.icon} size={30} strokeWidth={1.4} />
                      <span>
                        <b>{m.title}</b>
                        <small>{m.text}</small>
                      </span>
                      <Toggle checked={mods[m.id].on} onChange={(on) => toggleModule(m.id, on)} label={`${m.title} access`} />
                    </header>
                    <ul>
                      {m.items.map((item, index) => (
                        <li key={item}>
                          <label>
                            <input type="checkbox" checked={mods[m.id].items[index]} disabled={!mods[m.id].on} onChange={() => toggleItem(m.id, index)} />
                            <span aria-hidden="true">
                              <Icon name="check" size={12} strokeWidth={3.4} />
                            </span>
                            {item}
                          </label>
                        </li>
                      ))}
                    </ul>
                  </article>
                ))}
              </div>
            </section>
          </div>

          <aside className="tm-eside">
            <Card icon="users" title="Role Preview" delay={0.1} className="tm-epreview">
              <div className="tm-epreview__head">
                <b>Members Using This Role</b>
                <Link to="/dashboard/team" className="tm-link">
                  View All <Icon name="arrowRight" size={15} strokeWidth={2.4} />
                </Link>
              </div>
              <div className="tm-epreview__body">
                <span className="tm-epreview__count">
                  <Icon name="users" size={34} strokeWidth={1.4} />
                  <strong>{total}</strong>
                  <small>Members</small>
                </span>
                <ul>
                  {preview.map((m) => (
                    <li key={m.id}>
                      <Avatar name={m.name} initials={m.initials} size={38} />
                      <span>
                        <b>{m.name}</b>
                        <small>{m.email}</small>
                      </span>
                      <Link to={`/dashboard/team/member/${m.id}`} className="tm-mail" aria-label={`Open ${m.name}`}>
                        <Icon name="mail" size={18} strokeWidth={1.8} />
                      </Link>
                    </li>
                  ))}
                </ul>
              </div>
              <Link to="/dashboard/team" className="tm-more">
                + {Math.max(total - preview.length, 0)} more members
              </Link>
            </Card>

            <Card icon="book" title="Permission Notes / Best Practices" delay={0.16} className="tm-enotes">
              <ul>
                {NOTES.map(([title, text]) => (
                  <li key={title}>
                    <Icon name="check" size={20} strokeWidth={3} />
                    <span>
                      <b>{title}</b>
                      <small>{text}</small>
                    </span>
                  </li>
                ))}
              </ul>
            </Card>
          </aside>
        </div>

        <div className="tm-eactions">
          <button type="button" className="tm-btn tm-btn--outline tm-btn--cancel" onClick={() => navigate('/dashboard/team/roles')}>
            <Icon name="x" size={20} strokeWidth={2.4} /> Cancel
          </button>
          <button type="button" className="tm-btn tm-btn--solid tm-btn--save" onClick={save}>
            <Icon name="checkCircle" size={22} strokeWidth={1.8} /> Save Changes
          </button>
        </div>
      </div>
    </>
  )
}
