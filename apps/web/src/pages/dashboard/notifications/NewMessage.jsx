import { useRef, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { Toast } from '../workspace/wsParts.jsx'
import { SearchField, TeamHead } from '../team/teamParts.jsx'

import { notifActions } from './notifData.js'

import './notif.css'

const GROUPS = {
  Teams: [['Trade Team', '12 members', 'users'], ['Compliance', '8 members', 'users'], ['Operations', '15 members', 'users'], ['Documentation', '6 members', 'users'], ['Management', '4 members', 'users']],
  Partners: [['BlueWave Trading', 'Trade partner', 'building'], ['OceanLink Logistics', 'Logistics', 'truck'], ['HarborGate Ltd.', 'Port agent', 'building'], ['TransEast Shipping', 'Carrier', 'ship']],
  Individuals: [['Sara Khaled', 'Export Operations', 'user'], ['Ahmed Hanafy', 'Compliance Officer', 'user'], ['Amina Hassan', 'Trade Operations Lead', 'user']],
}
const TEMPLATES = [
  ['Compliance Update', 'Notify about compliance findings and required actions.', 'Trade Case TC-1032 – Compliance Update Required', 'Dear Team,\n\nThe invoice INV-88421 in trade case TC-1032 has raised new compliance issues based on the latest trade rules update. Please review the findings in the attached report and take the necessary action to resolve them by EOD today.\n\nLet me know if you need any additional information.\n\nBest regards,\nMohamed Ragab'],
  ['Document Request', 'Request missing or updated trade documents.', 'Trade Case TC-1032 – Document Request', 'Dear Team,\n\nPlease send the missing or updated documents for trade case TC-1032 as soon as possible so we can continue processing.\n\nBest regards,\nMohamed Ragab'],
  ['Case Status Update', 'Provide a status update on a trade case.', 'Trade Case TC-1032 – Status Update', 'Dear Team,\n\nHere is the latest status of trade case TC-1032. The documents are under review and the next step is customs clearance.\n\nBest regards,\nMohamed Ragab'],
  ['Action Required', 'Notify recipients about a time-sensitive action.', 'Action Required – Trade Case TC-1032', 'Dear Team,\n\nAn action is required on trade case TC-1032 today. Please check the notification center for details.\n\nBest regards,\nMohamed Ragab'],
]
const TOOLS = [['bold', 'B'], ['italic', 'I'], ['underline', 'U'], ['strikeThrough', 'S'], ['insertUnorderedList', '•'], ['insertOrderedList', '1.']]

// ------------------------------------------------------------
// Notifications -> Messages -> New Message
// ------------------------------------------------------------
export default function NewMessage() {
  const navigate = useNavigate()
  const editor = useRef(null)
  const fileInput = useRef(null)
  const [recipients, setRecipients] = useState(['Trade Team', 'BlueWave Trading', 'Compliance'])
  const [tab, setTab] = useState('Teams')
  const [search, setSearch] = useState('')
  const [tplSearch, setTplSearch] = useState('')
  const [subject, setSubject] = useState('Trade Case TC-1032 – Compliance Update Required')
  const [template, setTemplate] = useState(0)
  const [files, setFiles] = useState([
    { name: 'Compliance Findings_TC-1032.pdf', size: '2.4 MB' },
    { name: 'Invoice_INV-88421.xlsx', size: '1.1 MB' },
  ])
  const [errors, setErrors] = useState({})
  const [toast, setToast] = useState('')
  const [menu, setMenu] = useState(false)

  const toggle = (name) => {
    setRecipients((l) => (l.includes(name) ? l.filter((r) => r !== name) : [...l, name]))
    setErrors((e) => ({ ...e, recipients: undefined }))
  }

  const pickTemplate = (index) => {
    setTemplate(index)
    setSubject(TEMPLATES[index][2])
    if (editor.current) editor.current.innerText = TEMPLATES[index][3]
  }

  const format = (command) => {
    editor.current?.focus()
    document.execCommand(command)
  }

  const send = (event) => {
    event.preventDefault()
    const text = editor.current?.innerText.trim() || ''
    const next = {}
    if (recipients.length === 0) next.recipients = 'Choose at least one recipient'
    if (!subject.trim()) next.subject = 'Enter a subject'
    if (!text) next.message = 'Write a message'
    setErrors(next)
    if (Object.keys(next).length) return
    notifActions.newConversation({ recipients, subject: subject.trim(), text, files })
    navigate('/dashboard/notifications/messages', { state: { sent: recipients.length } })
  }

  const addFiles = (list) => setFiles((l) => [...l, ...Array.from(list).map((f) => ({ name: f.name, size: f.size > 1048576 ? `${(f.size / 1048576).toFixed(1)} MB` : `${Math.max(1, Math.round(f.size / 1024))} KB` }))])
  const rows = GROUPS[tab].filter(([name]) => name.toLowerCase().includes(search.trim().toLowerCase()))
  const tpls = TEMPLATES.map((t, i) => [...t, i]).filter(([name, text]) => `${name} ${text}`.toLowerCase().includes(tplSearch.trim().toLowerCase()))
  const iconFor = (name) => Object.values(GROUPS).flat().find(([n]) => n === name)?.[2] || 'users'

  return (
    <>
      <TeamHead height={164} overlay="bellshield" crumbs={[['Messages', '/dashboard/notifications/messages'], ['New Message', '']]} noHome titleSize={40} subSize={18} titleA="New" titleB="Message" text="Compose and send a message to your team, partners, or case stakeholders." />

      <div className="ws-body tm-body">
        <form className="nt-compose-grid" onSubmit={send} noValidate>
          <section className="db-card nt-write" style={{ '--d': '0.08s' }}>
            <h3>
              <Icon name="mail" size={28} strokeWidth={1.6} /> Compose Message
            </h3>

            <div className={`nt-row${errors.recipients ? ' has-error' : ''}`}>
              <label>
                Recipients <b>*</b>
              </label>
              <div className="nt-recipients">
                {recipients.map((r) => (
                  <span key={r} className="nt-rchip">
                    <Icon name={iconFor(r)} size={18} strokeWidth={1.6} /> {r}
                    <button type="button" aria-label={`Remove ${r}`} onClick={() => toggle(r)}>
                      <Icon name="x" size={14} strokeWidth={2.6} />
                    </button>
                  </span>
                ))}
                {recipients.length === 0 && <span className="nt-placeholder">Choose recipients from the list on the right</span>}
                <button type="button" className="nt-rmore" aria-label="Choose recipients" onClick={() => setMenu((v) => !v)}>
                  <Icon name="chevronDown" size={20} strokeWidth={2} />
                </button>
                {menu && (
                  <ul className="db-pop nt-rmenu">
                    {Object.values(GROUPS)
                      .flat()
                      .map(([name]) => (
                        <li key={name}>
                          <button type="button" onClick={() => toggle(name)}>
                            <span className={recipients.includes(name) ? 'is-on' : ''}>{recipients.includes(name) && <Icon name="check" size={12} strokeWidth={3.4} />}</span> {name}
                          </button>
                        </li>
                      ))}
                  </ul>
                )}
              </div>
              {errors.recipients && <em className="ws-error">{errors.recipients}</em>}
            </div>

            <div className={`nt-row${errors.subject ? ' has-error' : ''}`}>
              <label htmlFor="nt-subject">
                Subject <b>*</b>
              </label>
              <input id="nt-subject" className="nt-subject-input" value={subject} onChange={(event) => (setSubject(event.target.value), setErrors((e) => ({ ...e, subject: undefined })))} />
              {errors.subject && <em className="ws-error">{errors.subject}</em>}
            </div>

            <div className={`nt-row nt-row--editor${errors.message ? ' has-error' : ''}`}>
              <label>
                Message <b>*</b>
              </label>
              <div className="nt-editor">
                <div className="nt-toolbar" role="toolbar" aria-label="Formatting">
                  {TOOLS.map(([command, label]) => (
                    <button key={command} type="button" className={`nt-tool nt-tool--${command}`} aria-label={command} onMouseDown={(event) => event.preventDefault()} onClick={() => format(command)}>
                      {label}
                    </button>
                  ))}
                  <button
                    type="button"
                    className="nt-tool"
                    aria-label="Insert link"
                    onMouseDown={(event) => event.preventDefault()}
                    onClick={() => {
                      const url = window.prompt('Link address', 'https://')
                      if (url) {
                        editor.current?.focus()
                        document.execCommand('createLink', false, url)
                      }
                    }}
                  >
                    <Icon name="link" size={18} strokeWidth={2} />
                  </button>
                </div>
                <div
                  ref={editor}
                  className="nt-editor__body"
                  contentEditable
                  role="textbox"
                  aria-multiline="true"
                  aria-label="Message"
                  suppressContentEditableWarning
                  onInput={() => setErrors((e) => ({ ...e, message: undefined }))}
                >
                  {TEMPLATES[0][3].split('\n').map((line, i) => (
                    <div key={i}>{line || <br />}</div>
                  ))}
                </div>
              </div>
              {errors.message && <em className="ws-error">{errors.message}</em>}
            </div>

            <div className="nt-attach">
              <h4>
                <Icon name="paperclip" size={24} strokeWidth={1.6} /> Attachments ({files.length})
              </h4>
              <button type="button" className="nt-addfile" onClick={() => fileInput.current?.click()}>
                <Icon name="plus" size={18} strokeWidth={2.4} /> Add Attachment
              </button>
              <input ref={fileInput} type="file" multiple hidden onChange={(event) => (addFiles(event.target.files), (event.target.value = ''))} />
            </div>
            <ul className="nt-attachlist">
              {files.map((f, i) => (
                <li key={`${f.name}-${i}`}>
                  <span className={`nt-ext nt-ext--${f.name.split('.').pop().toLowerCase()}`}>{f.name.split('.').pop().toUpperCase()}</span>
                  <span>
                    <b>{f.name}</b>
                    <small>{f.size}</small>
                  </span>
                  <button type="button" aria-label={`Remove ${f.name}`} onClick={() => setFiles((l) => l.filter((_, k) => k !== i))}>
                    <Icon name="x" size={16} strokeWidth={2.4} />
                  </button>
                </li>
              ))}
            </ul>

            <div className="nt-sendrow">
              <Link to="/dashboard/notifications/messages" className="tm-btn nt-outline nt-cancel">
                <Icon name="x" size={20} strokeWidth={2.4} /> Cancel
              </Link>
              <button type="submit" className="tm-btn tm-btn--solid nt-solid">
                <Icon name="send" size={20} strokeWidth={1.7} /> Send Message
              </button>
            </div>
          </section>

          <aside className="nt-side">
            <section className="db-card nt-pick" style={{ '--d': '0.12s' }}>
              <h3>
                <Icon name="users" size={26} strokeWidth={1.7} /> Select Recipients
              </h3>
              <div className="nt-tabs" role="tablist">
                {[
                  ['Teams', 'users'],
                  ['Partners', 'building'],
                  ['Individuals', 'user'],
                ].map(([name, icon]) => (
                  <button key={name} type="button" role="tab" aria-selected={tab === name} className={tab === name ? 'is-on' : ''} onClick={() => setTab(name)}>
                    <Icon name={icon} size={20} strokeWidth={1.6} /> {name}
                  </button>
                ))}
              </div>
              <SearchField value={search} onChange={setSearch} placeholder={`Search ${tab.toLowerCase()}...`} />
              <ul>
                {rows.map(([name, info, icon]) => (
                  <li key={name}>
                    <label className={recipients.includes(name) ? 'is-on' : ''}>
                      <input type="checkbox" checked={recipients.includes(name)} onChange={() => toggle(name)} />
                      <span aria-hidden="true">
                        <Icon name="check" size={13} strokeWidth={3.4} />
                      </span>
                      <Icon name={icon} size={22} strokeWidth={1.5} />
                      <b>{name}</b>
                      <small>{info}</small>
                    </label>
                  </li>
                ))}
              </ul>
            </section>

            <section className="db-card nt-tpl" style={{ '--d': '0.16s' }}>
              <header>
                <h3>
                  <Icon name="fileText" size={26} strokeWidth={1.7} /> Message Templates
                </h3>
                <button type="button" className="tm-link" onClick={() => setToast('Templates are stored in your workspace settings.')}>
                  Manage Templates <Icon name="arrowRight" size={15} strokeWidth={2.4} />
                </button>
              </header>
              <SearchField value={tplSearch} onChange={setTplSearch} placeholder="Search templates..." />
              <ul>
                {tpls.map(([name, text, , , index]) => (
                  <li key={name}>
                    <button type="button" className={template === index ? 'is-on' : ''} onClick={() => pickTemplate(index)} aria-pressed={template === index}>
                      <Icon name="fileText" size={24} strokeWidth={1.5} />
                      <span>
                        <b>{name}</b>
                        <small>{text}</small>
                      </span>
                      <i>{template === index && <Icon name="check" size={13} strokeWidth={3.4} />}</i>
                    </button>
                  </li>
                ))}
              </ul>
            </section>
          </aside>
        </form>
      </div>

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
