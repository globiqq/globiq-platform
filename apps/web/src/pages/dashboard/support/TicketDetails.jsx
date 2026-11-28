import { useRef, useState } from 'react'
import { Link, useParams } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { Toast, WsHead, WsPanel } from '../workspace/wsParts.jsx'

import { PRIORITIES, SAMPLE_TICKET, STATUSES, findTicket } from './supportData.js'
import { PillSelect } from './supportParts.jsx'

import './support.css'

const TEAMS = [
  ['Globiq Support Team', 'Technical Support'],
  ['Compliance Desk', 'Document Validation'],
  ['Account Success', 'Workspace & Access'],
]

function fromTicket(ticket) {
  if (!ticket) return SAMPLE_TICKET
  return {
    ...ticket,
    sub: ticket.category === 'Document Agent' ? 'Data Extraction (OCR)' : 'General Request',
    messages: [
      { from: 'user', name: 'Mohamed Ragab', time: ticket.created, text: ticket.text },
      { from: 'support', name: 'Globiq Support', time: ticket.updated, text: 'Hi Mohamed,\nThank you for contacting Globiq Support. We are looking into your request and will update you here shortly.' },
    ],
  }
}

const TOOLS = [
  ['bold', 'B', 'Bold'],
  ['italic', 'I', 'Italic'],
  ['underline', 'U', 'Underline'],
  ['insertUnorderedList', '•', 'Bulleted list'],
  ['insertOrderedList', '1.', 'Numbered list'],
]

// ------------------------------------------------------------
// Help & Support -> My Tickets -> one ticket and its conversation
// ------------------------------------------------------------
export default function TicketDetails() {
  const { id = SAMPLE_TICKET.id } = useParams()
  const base = id === SAMPLE_TICKET.id ? SAMPLE_TICKET : fromTicket(findTicket(id))
  const [messages, setMessages] = useState(base.messages)
  const [status, setStatus] = useState(base.status)
  const [priority, setPriority] = useState(base.priority)
  const [team, setTeam] = useState(0)
  const [attach, setAttach] = useState(null)
  const [toast, setToast] = useState('')
  const [empty, setEmpty] = useState(true)
  const editor = useRef(null)
  const fileInput = useRef(null)

  const send = () => {
    const text = editor.current?.innerText.trim()
    if (!text) {
      setToast('Write a reply first.')
      return
    }
    setMessages((list) => [...list, { from: 'user', name: 'Mohamed Ragab', time: 'Just now', text, file: attach ? [attach.name, `${(attach.size / 1024 / 1024).toFixed(1)} MB`] : null }])
    if (status === 'Resolved') setStatus('In Progress')
    editor.current.innerHTML = ''
    setEmpty(true)
    setAttach(null)
    setTimeout(() => editor.current?.focus(), 0)
  }

  const format = (command) => {
    editor.current?.focus()
    document.execCommand(command)
  }

  return (
    <>
      <WsHead className="ws-head--help" headHeight={96} titleA="Ticket" titleB="Details" text="View ticket information, follow up on the conversation, and resolve your request." />

      <div className="ws-body hl-body">
        <nav className="hl-backbar" aria-label="Breadcrumb">
          <Link to="/dashboard/help/tickets" className="hl-backbar__btn" aria-label="Back to My Tickets">
            <Icon name="arrowLeft" size={22} strokeWidth={2} />
          </Link>
          <Link to="/dashboard/help/tickets">My Tickets</Link>
          <Icon name="arrowRight" size={16} strokeWidth={2} />
          <b>Ticket Details</b>
        </nav>

        <div className="hl-tgrid">
          <div className="hl-tmain">
            <section className="db-card hl-thead" style={{ '--d': '0.06s' }}>
              <span className="hl-thead__icon">
                <Icon name="headset" size={40} strokeWidth={1.4} />
              </span>
              <div className="hl-thead__text">
                <small>#{base.id}</small>
                <h3>{base.subject}</h3>
                <p>{base.text}</p>
              </div>
              <span className={`hl-thead__status hl-status--${status === 'Open' ? 'rose' : status === 'Resolved' ? 'green' : 'gold'}`}>
                <Icon name={status === 'Resolved' ? 'checkCircle' : status === 'Open' ? 'info' : 'loader'} size={20} strokeWidth={2} /> {status}
              </span>
            </section>

            <WsPanel
              icon="comment"
              title="Conversation"
              delay={0.12}
              className="hl-conv"
              action={
                <span className="hl-count-pill">
                  {messages.length} Message{messages.length === 1 ? '' : 's'}
                </span>
              }
            >
              <ul className="hl-msgs">
                {messages.map((m, index) => (
                  <li key={index} className={`hl-msg hl-msg--${m.from}`}>
                    <span className="hl-msg__ava">{m.from === 'user' ? 'MR' : <Icon name="headset" size={26} strokeWidth={1.5} />}</span>
                    <div className="hl-msg__body">
                      <header>
                        <b>{m.name}</b>
                        {m.from === 'support' && <Icon name="checkCircle" size={20} strokeWidth={2.2} className="hl-verified" />}
                        <time>{m.time}</time>
                      </header>
                      <div className="hl-msg__row">
                        <p>{m.text}</p>
                        {m.file && (
                          <span className="hl-file">
                            <Icon name="fileText" size={26} strokeWidth={1.5} />
                            <span>
                              <b>{m.file[0]}</b>
                              <small>{m.file[1]}</small>
                            </span>
                            <Icon name="download" size={20} strokeWidth={1.8} />
                          </span>
                        )}
                      </div>
                    </div>
                  </li>
                ))}
              </ul>

              <div className="hl-editor">
                <div className="hl-editor__bar" role="toolbar" aria-label="Formatting">
                  {TOOLS.map(([command, label, title]) => (
                    <button key={command} type="button" title={title} aria-label={title} className={`hl-tool hl-tool--${command}`} onMouseDown={(event) => event.preventDefault()} onClick={() => format(command)}>
                      {label}
                    </button>
                  ))}
                  <button
                    type="button"
                    title="Link"
                    aria-label="Insert link"
                    className="hl-tool"
                    onMouseDown={(event) => event.preventDefault()}
                    onClick={() => {
                      const url = window.prompt('Link address', 'https://')
                      if (url) {
                        editor.current?.focus()
                        document.execCommand('createLink', false, url)
                      }
                    }}
                  >
                    <Icon name="link" size={17} strokeWidth={2} />
                  </button>
                </div>
                <div className="hl-editor__field">
                  <div
                    ref={editor}
                    className={`hl-editor__input${empty ? ' is-empty' : ''}`}
                    contentEditable
                    role="textbox"
                    aria-label="Type your reply"
                    aria-multiline="true"
                    suppressContentEditableWarning
                    data-placeholder="Type your reply here..."
                    onInput={(event) => setEmpty(!event.currentTarget.innerText.trim())}
                  />
                  <div className="hl-editor__send">
                    {attach && (
                      <span className="hl-attached">
                        {attach.name}
                        <button type="button" aria-label="Remove attachment" onClick={() => setAttach(null)}>
                          <Icon name="x" size={14} strokeWidth={2.4} />
                        </button>
                      </span>
                    )}
                    <button type="button" className="hl-attach" aria-label="Attach a file" onClick={() => fileInput.current?.click()}>
                      <Icon name="paperclip" size={22} strokeWidth={1.8} />
                    </button>
                    <input ref={fileInput} type="file" hidden onChange={(event) => (setAttach(event.target.files[0] || null), (event.target.value = ''))} />
                    <button type="button" className="hl-sendbtn" onClick={send}>
                      <Icon name="send" size={20} strokeWidth={1.8} /> Send Reply
                    </button>
                  </div>
                </div>
              </div>
            </WsPanel>
          </div>

          <div className="hl-tside">
            <WsPanel icon="fileText" title="Ticket Information" delay={0.1}>
              <dl className="hl-info">
                <dt>
                  <Icon name="ticket" size={20} strokeWidth={1.5} /> Ticket ID
                </dt>
                <dd>#{base.id}</dd>
                <dt>
                  <Icon name="target" size={20} strokeWidth={1.5} /> Category
                </dt>
                <dd>
                  <Icon name="layers" size={20} strokeWidth={1.6} /> {base.category}
                </dd>
                <dt>
                  <Icon name="target" size={20} strokeWidth={1.5} /> Subcategory
                </dt>
                <dd>
                  <Icon name="fileText" size={20} strokeWidth={1.6} /> {base.sub}
                </dd>
                <dt>
                  <Icon name="calendar" size={20} strokeWidth={1.5} /> Created On
                </dt>
                <dd>{base.created}</dd>
                <dt>
                  <Icon name="refresh" size={20} strokeWidth={1.5} /> Last Update
                </dt>
                <dd>{base.updated}</dd>
              </dl>
            </WsPanel>

            <WsPanel icon="layers" title="Status & Priority" delay={0.16}>
              <div className="hl-sp">
                <span>
                  <Icon name="calendarCheck" size={20} strokeWidth={1.5} /> Status
                </span>
                <PillSelect value={status} options={STATUSES} onChange={setStatus} icon={status === 'Resolved' ? 'checkCircle' : 'loader'} label="Ticket status" />
                <span>
                  <Icon name="barChart" size={20} strokeWidth={1.5} /> Priority
                </span>
                <PillSelect value={priority} options={PRIORITIES} onChange={setPriority} icon="barChart" label="Ticket priority" />
              </div>
            </WsPanel>

            <WsPanel icon="users" title="Assigned To" delay={0.22}>
              <div className="hl-assigned">
                <span className="hl-assigned__ava">
                  <Icon name="user" size={30} strokeWidth={1.4} />
                </span>
                <span>
                  <b>{TEAMS[team][0]}</b>
                  <small>{TEAMS[team][1]}</small>
                </span>
                <button type="button" className="hl-reassign" onClick={() => (setTeam((team + 1) % TEAMS.length), setToast('Ticket reassigned.'))}>
                  <Icon name="swap" size={18} strokeWidth={1.8} /> Reassign
                </button>
              </div>
            </WsPanel>

            <WsPanel icon="lightning" title="Related Actions" delay={0.28}>
              <div className="hl-related">
                <button
                  type="button"
                  className="hl-related__ok"
                  disabled={status === 'Resolved'}
                  onClick={() => {
                    setStatus('Resolved')
                    setToast('Ticket marked as resolved.')
                  }}
                >
                  <Icon name="check" size={22} strokeWidth={2.4} /> Mark as Resolved
                </button>
                <button
                  type="button"
                  className="hl-related__esc"
                  onClick={() => {
                    setPriority('High')
                    setToast('Ticket escalated to High priority.')
                  }}
                >
                  <Icon name="upload" size={20} strokeWidth={2} /> Escalate Ticket
                </button>
              </div>
            </WsPanel>
          </div>
        </div>
      </div>

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
