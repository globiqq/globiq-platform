import { useEffect, useRef, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { Toast, downloadDemo } from '../workspace/wsParts.jsx'
import { DotsMenu } from '../support/supportParts.jsx'
import { FilterSelect, SearchField, TeamHead } from '../team/teamParts.jsx'

import { SHARED_FILES, THREAD_MESSAGES, useNotif } from './notifData.js'

import './notif.css'

const PEOPLE = [
  ['MR', 'Mohamed Ragab (You)', 'Trade Manager', 'on', '#7b0a1e', '#fff'],
  ['SK', 'Sara Khaled', 'Export Operations Specialist', 'on', '#3d6119', '#fff'],
  ['AH', 'Ahmed Hanafy', 'Compliance Officer', 'off', '#d9b98b', '#4a3a2a'],
]
const prioTone = (p) => (p === 'High' ? 'rose' : p === 'Medium' ? 'gold' : 'green')

// ------------------------------------------------------------
// Notifications -> Messages -> Conversation Details (internal thread)
// ------------------------------------------------------------
export default function ThreadDetails() {
  const { id = 't1' } = useParams()
  const navigate = useNavigate()
  const { threads } = useNotif()
  const thread = threads.find((t) => t.id === id) || threads[0]
  const [query, setQuery] = useState('')
  const [scope, setScope] = useState('All Conversations')
  const [order, setOrder] = useState('Latest First')
  const [messages, setMessages] = useState(THREAD_MESSAGES)
  const [draft, setDraft] = useState('')
  const [toast, setToast] = useState('')
  const bottom = useRef(null)
  const threadPanel = useRef(null)

  useEffect(() => {
    setMessages(THREAD_MESSAGES)
  }, [thread.id])
  useEffect(() => {
    const messagesPanel = bottom.current?.parentElement
    if (messagesPanel) messagesPanel.scrollTop = messagesPanel.scrollHeight
  }, [messages.length])

  const q = query.trim().toLowerCase()
  let list = threads.filter((t) => (scope === 'All Conversations' || t.priority === scope) && (!q || `${t.title} ${t.text} ${t.tc}`.toLowerCase().includes(q)))
  if (order === 'Oldest First') list = [...list].reverse()

  const send = (event) => {
    event.preventDefault()
    if (!draft.trim()) return
    setMessages((l) => [...l, { from: 'me', name: 'Mohamed Ragab', initials: 'MR', time: 'Just now', text: draft.trim() }])
    setDraft('')
  }

  return (
    <>
      <TeamHead
        height={184}
        overlay="bellshield"
        crumbs={[['Messages', '/dashboard/notifications/messages'], ['Conversation Details', '']]}
        noHome
        titleSize={36}
        subSize={0}
        titleA={thread.title.split(' – ')[0]}
        titleB={thread.title.includes(' – ') ? `– ${thread.title.split(' – ').slice(1).join(' – ')}` : ''}
        text=""
      />

      <div className="ws-body tm-body">
        <div className="nt-msg nt-msg--thread">
          <section className="db-card nt-convs" style={{ '--d': '0.08s' }}>
            <header>
              <h3>
                <Icon name="comment" size={26} strokeWidth={1.7} /> Conversations
              </h3>
              <button type="button" className="nt-new nt-new--outline" onClick={() => navigate('/dashboard/notifications/messages/new')}>
                <Icon name="plus" size={18} strokeWidth={2.4} /> New Message
              </button>
            </header>
            <SearchField value={query} onChange={setQuery} placeholder="Search conversations..." />
            <div className="nt-selects nt-selects--two">
              <FilterSelect label="" value={scope} options={['All Conversations', 'High', 'Medium', 'Low']} onChange={setScope} />
              <FilterSelect label="" value={order} options={['Latest First', 'Oldest First']} onChange={setOrder} />
            </div>
            <ul className="nt-convlist nt-convlist--threads">
              {list.map((t) => (
                <li key={t.id}>
                  <Link to={`/dashboard/notifications/messages/thread/${t.id}`} onClick={() => {
                    if (window.matchMedia('(max-width: 1099px)').matches) {
                      requestAnimationFrame(() => threadPanel.current?.scrollIntoView({ block: 'start' }))
                    }
                  }} className={`nt-conv nt-conv--thread${thread.id === t.id ? ' is-selected' : ''}`}>
                    <span className="nt-conv__icon">
                      <Icon name={t.icon} size={26} strokeWidth={1.5} />
                    </span>
                    <span className="nt-conv__text">
                      <b>{t.short}</b>
                      <small>{t.text}</small>
                      <span className="nt-chip">{t.tc === '—' ? '–' : t.tc}</span>
                    </span>
                    <span className="nt-conv__meta">
                      <time>{t.time}</time>
                      <span className={`nt-tag nt-tag--${prioTone(t.priority)}`}>{t.priority}</span>
                    </span>
                  </Link>
                </li>
              ))}
              {list.length === 0 && <li className="ws-empty">No conversations found.</li>}
            </ul>
          </section>

          <section ref={threadPanel} className="db-card nt-thread" style={{ '--d': '0.12s' }}>
            <header className="nt-thread__head">
              <span className="nt-conv__icon nt-conv__icon--big">
                <Icon name={thread.icon} size={30} strokeWidth={1.5} />
              </span>
              <span>
                <h3>{thread.title}</h3>
                <small>
                  Trade Case: <span className="nt-chip">{thread.tc}</span>
                </small>
              </span>
              <button type="button" className="nt-roundbtn" aria-label="Voice call" onClick={() => setToast('Starting a voice call...')}>
                <Icon name="phone" size={20} strokeWidth={1.8} />
              </button>
              <button type="button" className="nt-roundbtn" aria-label="Video call" onClick={() => setToast('Starting a video call...')}>
                <Icon name="video" size={20} strokeWidth={1.8} />
              </button>
              <DotsMenu vertical label="Conversation options" items={[{ label: 'Back to all messages', onClick: () => navigate('/dashboard/notifications/messages') }]} />
            </header>
            <div className="nt-bubbles nt-bubbles--thread">
              {messages.map((m, i) => (
                <article key={i} className={`nt-bubble nt-bubble--${m.from} nt-bubble--flat`}>
                  {m.from === 'me' && <span className="nt-me">{m.initials}</span>}
                  <div>
                    <header>
                      <b>{m.name}</b>
                      <time>{m.time}</time>
                    </header>
                    <p>{m.text}</p>
                  </div>
                  {m.from === 'them' && <span className="nt-me nt-me--green">{m.initials}</span>}
                </article>
              ))}
              <div ref={bottom} />
            </div>
            <form className="nt-compose" onSubmit={send}>
              <div className="nt-compose__row">
                <button type="button" className="nt-ghost" aria-label="Attach a file" onClick={() => setToast('Use the Messages page to attach files.')}>
                  <Icon name="paperclip" size={22} strokeWidth={1.7} />
                </button>
                <input className="nt-compose__input" value={draft} onChange={(event) => setDraft(event.target.value)} placeholder="Type a message..." aria-label="Type a message" />
                <button type="button" className="nt-ghost" aria-label="Add emoji" onClick={() => setDraft((d) => `${d}😊`)}>
                  <Icon name="sparkle" size={22} strokeWidth={1.6} />
                </button>
                <button type="submit" className="nt-send nt-send--maroon" aria-label="Send message">
                  <Icon name="send" size={22} strokeWidth={1.7} />
                </button>
              </div>
            </form>
          </section>

          <section className="db-card nt-cdetails nt-cdetails--thread" style={{ '--d': '0.16s' }}>
            <h3>
              <Icon name="info" size={26} strokeWidth={1.6} /> Conversation Details
            </h3>
            <div className="nt-subject">
              <Icon name="fileText" size={24} strokeWidth={1.5} />
              <span>
                <b>Subject</b>
                <small>{thread.title}</small>
              </span>
            </div>
            <dl className="nt-kv nt-kv--thread">
              <dt>
                <Icon name="briefcase" size={22} strokeWidth={1.5} /> Related Case
              </dt>
              <dd>
                <span className="nt-chip">{thread.tc}</span>
              </dd>
              <dt>
                <Icon name="alert" size={22} strokeWidth={1.5} /> Priority
              </dt>
              <dd>
                <span className={`nt-tag nt-tag--${prioTone(thread.priority)}`}>{thread.priority}</span>
              </dd>
            </dl>
            <h4>
              <Icon name="users" size={22} strokeWidth={1.6} /> Participants (3)
            </h4>
            <ul className="nt-people nt-people--thread">
              {PEOPLE.map(([ini, name, role, presence, bg, color]) => (
                <li key={ini}>
                  <span className="nt-me" style={{ background: bg, color }}>
                    {ini}
                  </span>
                  <span>
                    <b>{name}</b>
                    <small>{role}</small>
                  </span>
                  <i className={`nt-presence nt-presence--${presence}`} aria-label={presence === 'on' ? 'Online' : 'Offline'} />
                </li>
              ))}
            </ul>
            <h4>
              <Icon name="folder" size={22} strokeWidth={1.6} /> Shared Files (3)
            </h4>
            <ul className="nt-sharedlist nt-sharedlist--thread">
              {SHARED_FILES.map(([name, size, when, ext]) => (
                <li key={name}>
                  <span className={`nt-ext nt-ext--${ext.toLowerCase()}`}>{ext}</span>
                  <span>
                    <b>{name}</b>
                    <small>
                      {size} • {when}
                    </small>
                  </span>
                  <button type="button" aria-label={`Download ${name}`} onClick={() => (downloadDemo(name), setToast(`${name} downloaded.`))}>
                    <Icon name="download" size={18} strokeWidth={1.8} />
                  </button>
                </li>
              ))}
            </ul>
          </section>
        </div>
      </div>

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
