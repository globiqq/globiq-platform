import { useEffect, useMemo, useRef, useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { Toast, downloadDemo } from '../workspace/wsParts.jsx'
import { DotsMenu } from '../support/supportParts.jsx'
import { FilterSelect, SearchField, TeamHead } from '../team/teamParts.jsx'

import { notifActions, useNotif } from './notifData.js'

import './notif.css'

const STATUS_TONE = { Open: 'green', Pending: 'gold', Resolved: 'green', Info: 'grey' }

export function FileChip({ name, size, onDownload }) {
  const ext = name.split('.').pop().toUpperCase()
  return (
    <span className="nt-filechip">
      <span className={`nt-ext nt-ext--${ext.toLowerCase()}`}>{ext.slice(0, 4)}</span>
      <span>
        <b>{name}</b>
        <small>{size}</small>
      </span>
      <button type="button" aria-label={`Download ${name}`} onClick={() => onDownload(name)}>
        <Icon name="download" size={18} strokeWidth={1.8} />
      </button>
    </span>
  )
}

// ------------------------------------------------------------
// Notifications -> Messages (partner conversations)
// ------------------------------------------------------------
export default function Messages() {
  const navigate = useNavigate()
  const location = useLocation()
  const { conversations } = useNotif()
  const [query, setQuery] = useState('')
  const [scope, setScope] = useState('All Conversations')
  const [tcFilter, setTcFilter] = useState('All Trade Cases')
  const [statusFilter, setStatusFilter] = useState('All Statuses')
  const [selectedId, setSelectedId] = useState(location.state?.sent ? conversations[0].id : 'c1')
  const [draft, setDraft] = useState('')
  const [files, setFiles] = useState([])
  const [toast, setToast] = useState(location.state?.sent ? 'Message sent.' : '')
  const input = useRef(null)
  const bottom = useRef(null)
  const threadPanel = useRef(null)

  const list = useMemo(() => {
    const q = query.trim().toLowerCase()
    return conversations.filter(
      (c) =>
        (scope === 'All Conversations' || (scope === 'Unread' ? c.unread > 0 : c.status === scope)) &&
        (tcFilter === 'All Trade Cases' || c.tc === tcFilter) &&
        (statusFilter === 'All Statuses' || c.status === statusFilter) &&
        (!q || `${c.name} ${c.subject} ${c.tc}`.toLowerCase().includes(q)),
    )
  }, [conversations, query, scope, tcFilter, statusFilter])

  const current = conversations.find((c) => c.id === selectedId) || list[0] || conversations[0]
  const allFiles = current.messages.flatMap((m) => m.files || [])

  useEffect(() => {
    const messagesPanel = bottom.current?.parentElement
    if (messagesPanel) messagesPanel.scrollTop = messagesPanel.scrollHeight
  }, [current.messages.length, current.id])

  const send = (event) => {
    event.preventDefault()
    if (!draft.trim() && files.length === 0) return
    notifActions.sendReply(current.id, draft.trim(), files)
    setDraft('')
    setFiles([])
  }

  const open = (id) => {
    setSelectedId(id)
    notifActions.readConversation(id)
    if (window.matchMedia('(max-width: 1099px)').matches) {
      requestAnimationFrame(() => threadPanel.current?.scrollIntoView({ block: 'start' }))
    }
  }

  return (
    <>
      <TeamHead height={165} overlay="chatshield" titleSize={40} subSize={19} titleA="Messages &" titleB="Conversations" text="Communicate with trade partners, internal teams, and compliance stakeholders." />

      <div className="ws-body tm-body">
        <div className="nt-msg">
          <section className="db-card nt-convs" style={{ '--d': '0.08s' }}>
            <header>
              <h3>
                <Icon name="comment" size={26} strokeWidth={1.7} /> Conversations
              </h3>
              <button type="button" className="nt-new" onClick={() => navigate('/dashboard/notifications/messages/new')}>
                <Icon name="plus" size={18} strokeWidth={2.4} /> New Message
              </button>
            </header>
            <SearchField value={query} onChange={setQuery} placeholder="Search conversations (e.g., company, trade case, topic)" />
            <div className="nt-selects nt-selects--three">
              <FilterSelect label="" value={scope} options={['All Conversations', 'Unread', 'Open', 'Pending', 'Resolved']} onChange={setScope} />
              <FilterSelect label="" value={tcFilter} options={['All Trade Cases', ...new Set(conversations.map((c) => c.tc).filter((t) => t !== '—'))]} onChange={setTcFilter} />
              <FilterSelect label="" value={statusFilter} options={['All Statuses', 'Open', 'Pending', 'Resolved', 'Info']} onChange={setStatusFilter} />
            </div>
            <ul className="nt-convlist">
              {list.map((c) => (
                <li key={c.id}>
                  <button type="button" className={`nt-conv${current.id === c.id ? ' is-selected' : ''}`} onClick={() => open(c.id)} aria-pressed={current.id === c.id}>
                    <span className="nt-conv__icon">
                      <Icon name={c.icon || 'building'} size={26} strokeWidth={1.5} />
                    </span>
                    <span className="nt-conv__text">
                      <b>{c.name}</b>
                      <small>{c.subject}</small>
                    </span>
                    <span className="nt-conv__meta">
                      <time>{c.time}</time>
                      {c.unread > 0 ? <em className="nt-unread">{c.unread}</em> : <span className={`nt-tag nt-tag--${STATUS_TONE[c.status]}`}>{c.status}</span>}
                    </span>
                  </button>
                </li>
              ))}
              {list.length === 0 && <li className="ws-empty">No conversations found.</li>}
            </ul>
          </section>

          <section ref={threadPanel} className="db-card nt-thread" style={{ '--d': '0.12s' }}>
            <header className="nt-thread__head">
              <span className="nt-conv__icon nt-conv__icon--big">
                <Icon name={current.icon || 'building'} size={30} strokeWidth={1.5} />
              </span>
              <span>
                <h3>{current.name}</h3>
                <small>
                  <Icon name="briefcase" size={16} strokeWidth={1.6} /> Trade Case: {current.tc} <i>|</i> Invoice: {current.inv} <i>|</i> Status: <b className={`nt-tag nt-tag--${STATUS_TONE[current.status]}`}>{current.status}</b>
                </small>
              </span>
              <button type="button" className="nt-roundbtn" aria-label="Call" onClick={() => setToast(`Calling ${current.name}...`)}>
                <Icon name="phone" size={20} strokeWidth={1.8} />
              </button>
              <DotsMenu
                label="Conversation options"
                items={[
                  { label: 'Open conversation details', onClick: () => navigate('/dashboard/notifications/messages/thread/t1') },
                  { label: current.status === 'Resolved' ? 'Reopen conversation' : 'Mark as resolved', onClick: () => (notifActions.setConversationStatus(current.id, current.status === 'Resolved' ? 'Open' : 'Resolved'), setToast(current.status === 'Resolved' ? 'Conversation reopened.' : 'Conversation resolved.')) },
                ]}
              />
            </header>

            <div className="nt-bubbles">
              {current.messages.map((m, i) => (
                <article key={i} className={`nt-bubble nt-bubble--${m.from}`}>
                  {m.from === 'them' && (
                    <span className="nt-conv__icon">
                      <Icon name={current.icon || 'building'} size={24} strokeWidth={1.5} />
                    </span>
                  )}
                  <div>
                    <header>
                      <b>{m.name}</b>
                      <time>{m.time}</time>
                    </header>
                    <p>{m.text}</p>
                    {(m.files || []).length > 0 && (
                      <div className="nt-bubble__files">
                        {m.files.map(([name, size]) => (
                          <FileChip key={name} name={name} size={size} onDownload={(f) => (downloadDemo(f), setToast(`${f} downloaded.`))} />
                        ))}
                      </div>
                    )}
                  </div>
                  {m.from === 'me' && <span className="nt-me">MR</span>}
                </article>
              ))}
              <div ref={bottom} />
            </div>

            <form className="nt-compose" onSubmit={send}>
              {files.length > 0 && (
                <ul className="nt-pending">
                  {files.map((f, i) => (
                    <li key={`${f.name}-${i}`}>
                      {f.name}
                      <button type="button" aria-label={`Remove ${f.name}`} onClick={() => setFiles((l) => l.filter((_, k) => k !== i))}>
                        <Icon name="x" size={14} strokeWidth={2.6} />
                      </button>
                    </li>
                  ))}
                </ul>
              )}
              <div className="nt-compose__row">
                <button type="button" className="nt-ghost" aria-label="Attach a file" onClick={() => input.current?.click()}>
                  <Icon name="paperclip" size={22} strokeWidth={1.7} />
                </button>
                <input ref={input} type="file" multiple hidden onChange={(event) => (setFiles((l) => [...l, ...Array.from(event.target.files)]), (event.target.value = ''))} />
                <input className="nt-compose__input" value={draft} onChange={(event) => setDraft(event.target.value)} placeholder={`Type a message to ${current.name}...`} aria-label="Type a message" />
                <button type="button" className="nt-ghost" aria-label="Add emoji" onClick={() => setDraft((d) => `${d}😊`)}>
                  <Icon name="sparkle" size={22} strokeWidth={1.6} />
                </button>
                <button type="submit" className="nt-send" aria-label="Send message">
                  <Icon name="send" size={22} strokeWidth={1.7} />
                </button>
              </div>
            </form>
          </section>

          <section className="db-card nt-cdetails" style={{ '--d': '0.16s' }}>
            <h3>
              <Icon name="info" size={26} strokeWidth={1.6} /> Conversation Details
            </h3>
            <div className="nt-partner">
              <span className="nt-conv__icon">
                <Icon name={current.icon || 'building'} size={26} strokeWidth={1.5} />
              </span>
              <span>
                <b>{current.name}</b>
                <small>Trade Partner</small>
              </span>
            </div>
            <dl className="nt-kv">
              <dt>
                <Icon name="briefcase" size={20} strokeWidth={1.5} /> Trade Case
              </dt>
              <dd>
                <span className="nt-chip">{current.tc}</span>
              </dd>
              <dt>
                <Icon name="fileText" size={20} strokeWidth={1.5} /> Invoice
              </dt>
              <dd>
                <span className="nt-chip">{current.inv}</span>
              </dd>
              <dt>
                <Icon name="cube" size={20} strokeWidth={1.5} /> Commodity
              </dt>
              <dd>{current.commodity}</dd>
              <dt>
                <Icon name="ship" size={20} strokeWidth={1.5} /> Shipment
              </dt>
              <dd>{current.shipment}</dd>
              <dt>
                <Icon name="checkCircle" size={20} strokeWidth={1.5} /> Status
              </dt>
              <dd>
                <span className={`nt-tag nt-tag--${STATUS_TONE[current.status]}`}>{current.status}</span>
              </dd>
            </dl>
            <h4>
              <Icon name="users" size={22} strokeWidth={1.6} /> Participants (2)
            </h4>
            <ul className="nt-people">
              <li>
                <span className="nt-me">MR</span>
                <span>
                  <b>Mohamed Ragab (You)</b>
                  <small>Trade Manager, Globiq</small>
                </span>
              </li>
              <li>
                <span className="nt-conv__icon">
                  <Icon name={current.icon || 'building'} size={22} strokeWidth={1.5} />
                </span>
                <span>
                  <b>{current.name} (External)</b>
                  <small>Trade Operations</small>
                </span>
              </li>
            </ul>
            <h4 className="nt-shared">
              <span>
                <Icon name="fileText" size={22} strokeWidth={1.6} /> Shared Documents ({allFiles.length})
              </span>
              <button type="button" className="tm-link" onClick={() => setToast(`${allFiles.length} documents shared in this conversation.`)}>
                View All <Icon name="arrowRight" size={14} strokeWidth={2.4} />
              </button>
            </h4>
            <ul className="nt-sharedlist">
              {allFiles.slice(0, 3).map(([name, size]) => (
                <li key={name}>
                  <span className={`nt-ext nt-ext--${name.split('.').pop()}`}>{name.split('.').pop().toUpperCase()}</span>
                  <span>{name}</span>
                  <small>{size}</small>
                  <button type="button" aria-label={`Download ${name}`} onClick={() => (downloadDemo(name), setToast(`${name} downloaded.`))}>
                    <Icon name="download" size={18} strokeWidth={1.8} />
                  </button>
                </li>
              ))}
              {allFiles.length === 0 && <li className="ws-empty">No shared documents yet.</li>}
            </ul>
            <div className="nt-cdetails__actions">
              <button type="button" className="tm-btn nt-outline" onClick={() => navigate(`/dashboard/workspace/case/${current.tc}`)} disabled={current.tc === '—'}>
                <Icon name="briefcase" size={20} strokeWidth={1.6} /> Open Trade Case <Icon name="arrowRight" size={18} strokeWidth={2.2} />
              </button>
              <button type="button" className="tm-btn nt-outline" disabled={current.status === 'Resolved'} onClick={() => (notifActions.setConversationStatus(current.id, 'Resolved'), setToast('Conversation resolved.'))}>
                <Icon name="checkCircle" size={20} strokeWidth={1.6} /> Mark as Resolved
              </button>
            </div>
          </section>
        </div>
      </div>

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
