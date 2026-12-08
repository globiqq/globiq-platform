import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useMemo, useState } from 'react'
import { Link, useParams } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'

import { CASE_DOCUMENTS, PARTICIPANTS, TIMELINE, caseView, findCase } from './wsData.js'
import { CaseBar, CaseTabs, Pill, WsHead, WsPanel, caseTabs } from './wsParts.jsx'

import './workspace.css'

const KIND_ICON = { done: 'check', upload: 'upload', system: 'settings', issue: 'info', comment: 'comment', status: 'refresh' }
const TYPES = ['All Activities', 'Case', 'Documents', 'Analysis', 'Issues', 'Comments', 'Status']
const RANGES = ['All Time', 'Morning', 'Afternoon']

function Who({ row }) {
  const system = row.who === 'System'
  return (
    <span className="ws-who">
      <span className={`ws-who__ava${system ? ' is-system' : row.initials === 'AA' ? ' is-soft' : ''}`}>{system ? <Icon name="robot" size={22} strokeWidth={1.7} /> : row.initials}</span>
      <span>
        <b>
          {row.who} {row.whoNote && <small>{row.whoNote}</small>}
        </b>
        <small>{row.time}</small>
      </span>
    </span>
  )
}

// ------------------------------------------------------------
// Company Workspace -> Case Details -> Activity & Timeline
// ------------------------------------------------------------
export default function CaseActivity() {
  const { id = 'TC-024' } = useParams()
  const item = caseView(findCase(id))
  const [type, setType] = useState(TYPES[0])
  const [range, setRange] = useState(RANGES[0])
  const [comments, setComments] = useState([])
  const [draft, setDraft] = useState('')

  const rows = useMemo(() => {
    const extra = comments.map((text, index) => ({
      kind: 'comment',
      type: 'Comments',
      title: 'Comment Added',
      quote: `“${text}”`,
      who: 'Mohamed Ragab',
      initials: 'MR',
      time: 'Just now',
      hour: 15 + index / 100,
    }))
    return [...TIMELINE, ...extra].filter((row) => (type === TYPES[0] || row.type === type) && (range === RANGES[0] || (range === 'Morning' ? row.hour < 12 : row.hour >= 12)))
  }, [type, range, comments])

  return (
    <>
      <WsHead
        crumbs={[
          ['Trade Cases', '/dashboard/workspace'],
          ['Case Details', `/dashboard/workspace/case/${item.id}`],
          ['Activity & Timeline', ''],
        ]}
        kicker="Case Activity & Timeline"
        titleA="Activity &"
        titleB="Timeline"
        text="Track all updates, actions, and events for this trade case in chronological order."
      />

      <div className="ws-body">

      <CaseBar item={item} updated="Today, 02:15 PM">
        <Link to={`/dashboard/workspace/case/${item.id}`} className="sr-btn sr-btn--outline ws-btn-sm">
          <Icon name="arrowLeft" size={16} strokeWidth={2.4} /> Back to Case Details
        </Link>
      </CaseBar>

      <CaseTabs tabs={caseTabs(item.id, 3, 'activity')} end={[0]} />

      <div className="ws-grid ws-grid--activity">
        <WsPanel
          icon="list"
          title="Case Timeline"
          delay={0.2}
          action={
            <span className="ws-selects">
              <label className="ws-mini">
                {type}
                <Icon name="chevronDown" size={16} strokeWidth={2.2} />
                <StyledSelect value={type} onChange={(event) => setType(event.target.value)} aria-label="Activity type">
                  {TYPES.map((t) => (
                    <option key={t}>{t}</option>
                  ))}
                </StyledSelect>
              </label>
              <label className="ws-mini">
                <Icon name="calendar" size={18} strokeWidth={1.7} /> {range}
                <Icon name="chevronDown" size={16} strokeWidth={2.2} />
                <StyledSelect value={range} onChange={(event) => setRange(event.target.value)} aria-label="Time range">
                  {RANGES.map((t) => (
                    <option key={t}>{t}</option>
                  ))}
                </StyledSelect>
              </label>
            </span>
          }
        >
          <ol className="ws-timeline">
            {rows.map((row, index) => (
              <li key={`${row.title}-${index}`} className={`ws-tl ws-tl--${row.kind}`} style={{ '--d': `${0.25 + index * 0.06}s` }}>
                <span className="ws-tl__dot">
                  <Icon name={KIND_ICON[row.kind]} size={20} strokeWidth={2} />
                </span>
                <div className="ws-tl__card">
                  <div className="ws-tl__body">
                    <strong>{row.title}</strong>
                    {row.text && row.kind !== 'status' && (
                      <p>
                        {row.text}
                        {row.to && <b className="db-text--maroon"> {row.to}.</b>}
                      </p>
                    )}
                    {row.kind === 'status' && (
                      <p>
                        Case status changed from In Review to <b className="db-text--maroon">Needs Attention.</b>
                      </p>
                    )}
                    {row.split && (
                      <p className="ws-tl__split">
                        {row.split[0]} <i>|</i> {row.split[1]}
                      </p>
                    )}
                    {row.quote && <p className="ws-tl__quote">{row.quote}</p>}
                    {row.files && (
                      <span className="ws-tl__files">
                        {row.files.map((file) => (
                          <span key={file}>
                            <Icon name="fileText" size={16} /> {file}
                          </span>
                        ))}
                      </span>
                    )}
                  </div>
                  {row.badge && (
                    <span className="ws-tl__ok">
                      <Icon name="check" size={14} strokeWidth={3} /> {row.badge}
                    </span>
                  )}
                  {row.kind === 'status' && (
                    <span className="ws-tl__flow">
                      <Pill tone="green">{row.from}</Pill>
                      <Icon name="arrowRight" size={18} strokeWidth={2} />
                      <Pill tone="rose">{row.to}</Pill>
                    </span>
                  )}
                  <Who row={row} />
                </div>
              </li>
            ))}
            {rows.length === 0 && <li className="ws-empty">No activity for these filters.</li>}
          </ol>

          <form
            className="ws-comment"
            onSubmit={(event) => {
              event.preventDefault()
              if (!draft.trim()) return
              setComments((list) => [...list, draft.trim()])
              setDraft('')
            }}
          >
            <input value={draft} onChange={(event) => setDraft(event.target.value)} placeholder="Add a comment to this case..." aria-label="Add a comment" />
            <button type="submit" className="sr-btn sr-btn--primary ws-btn-sm">
              <Icon name="comment" size={16} strokeWidth={2} /> Comment
            </button>
          </form>
        </WsPanel>

        <div className="ws-col">
          <WsPanel
            icon="briefcase"
            title="Case Summary"
            delay={0.24}
            action={
              <Link to={`/dashboard/workspace/case/${item.id}`} className="ws-ghost-icon" aria-label="Open case">
                <Icon name="external" size={22} strokeWidth={1.8} />
              </Link>
            }
          >
            <dl className="ws-facts ws-facts--sum">
              <dt>Case ID:</dt>
              <dd>{item.id}</dd>
              <dt>Trade Flow:</dt>
              <dd>{item.flow}</dd>
              <dt>Product:</dt>
              <dd>Fresh Oranges</dd>
              <dt>Status:</dt>
              <dd>
                <Pill tone="rose">{item.status}</Pill>
              </dd>
              <dt>Assigned To:</dt>
              <dd>Mohamed Ragab</dd>
            </dl>
          </WsPanel>

          <WsPanel icon="users" title={`Case Participants (${PARTICIPANTS.length})`} delay={0.3} action={<Icon name="userPlus" size={24} strokeWidth={1.7} className="db-text--green" />}>
            <ul className="ws-people">
              {PARTICIPANTS.map((p) => (
                <li key={p.name}>
                  <span className={`ws-who__ava${p.initials === 'AA' ? ' is-soft' : ''}`}>{p.initials}</span>
                  <span>
                    <b>{p.name}</b>
                    <small>{p.role}</small>
                  </span>
                  <Pill>{p.tag}</Pill>
                </li>
              ))}
            </ul>
          </WsPanel>

          <WsPanel icon="fileText" title="Linked Documents (3)" delay={0.36} action={<Icon name="upload" size={24} strokeWidth={1.7} />}>
            <ul className="ws-linked">
              {CASE_DOCUMENTS.slice(0, 3).map((doc, index) => (
                <li key={doc.file}>
                  <Icon name="fileText" size={24} strokeWidth={1.5} className="db-text--maroon" />
                  <span>
                    <b>{doc.name}</b> ({doc.file})
                  </span>
                  {index < 2 ? (
                    <Pill tone="green" icon="check">
                      Analyzed
                    </Pill>
                  ) : (
                    <Pill tone="grey">Pending</Pill>
                  )}
                  <Link to={`/dashboard/workspace/case/${item.id}/documents`} aria-label={`View ${doc.name}`}>
                    <Icon name="eye" size={22} strokeWidth={1.7} />
                  </Link>
                </li>
              ))}
            </ul>
          </WsPanel>
        </div>
      </div>
      </div>
    </>
  )
}
