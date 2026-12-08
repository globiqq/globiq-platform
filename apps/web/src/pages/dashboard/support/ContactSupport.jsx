import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useRef, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { Toast, WsHead, WsPanel } from '../workspace/wsParts.jsx'

import { PRIORITIES, SUPPORT_HOURS, TICKET_CATEGORIES, addTicket, nextTicketId } from './supportData.js'

import './support.css'

const MAX_SIZE = 10 * 1024 * 1024
const EXT = /\.(pdf|docx?|xlsx?|jpe?g|png)$/i

// ------------------------------------------------------------
// Help & Support -> Contact Support (submit a request)
// ------------------------------------------------------------
export default function ContactSupport() {
  const navigate = useNavigate()
  const inputRef = useRef(null)
  const [form, setForm] = useState({ subject: '', category: '', priority: 'Medium', message: '' })
  const [errors, setErrors] = useState({})
  const [files, setFiles] = useState([])
  const [fileError, setFileError] = useState('')
  const [drag, setDrag] = useState(false)
  const [toast, setToast] = useState('')

  const set = (key) => (value) => {
    setForm((f) => ({ ...f, [key]: value }))
    setErrors((e) => ({ ...e, [key]: undefined }))
  }

  const addFiles = (list) => {
    const good = []
    let bad = ''
    Array.from(list).forEach((file) => {
      if (!EXT.test(file.name)) bad = `${file.name}: this file type is not supported.`
      else if (file.size > MAX_SIZE) bad = `${file.name} is larger than 10 MB.`
      else good.push(file)
    })
    setFileError(bad)
    if (good.length) setFiles((current) => [...current, ...good])
  }

  const submit = (event) => {
    event.preventDefault()
    const next = {}
    if (!form.subject.trim()) next.subject = 'Please add a subject'
    if (!form.category) next.category = 'Please choose a category'
    if (form.message.trim().length < 10) next.message = 'Please describe your request (at least 10 characters)'
    setErrors(next)
    if (Object.keys(next).length) {
      document.querySelector('.hl-field.has-error input, .hl-field.has-error select, .hl-field.has-error textarea')?.focus()
      return
    }
    const id = nextTicketId()
    addTicket({
      id,
      subject: form.subject.trim(),
      text: form.message.trim().slice(0, 90),
      category: form.category,
      status: 'Open',
      priority: form.priority,
      created: 'Nov 21, 2026 09:00 AM',
      updated: 'Nov 21, 2026 09:00 AM',
    })
    navigate('/dashboard/help/tickets', { state: { created: id } })
  }

  return (
    <>
      <WsHead className="ws-head--help" headHeight={167} headset icon="headset" titleA="Contact" titleB="Support" text="Get help from the Globiq support team. We're here to assist you with any questions, issues, or requests related to your trade operations." />

      <div className="ws-body hl-body">
        <div className="hl-contact-grid">
          <form className="db-card hl-form" onSubmit={submit} noValidate style={{ '--d': '0.08s' }}>
            <h3 className="hl-form__title">
              <Icon name="send" size={34} strokeWidth={1.4} /> Submit a Support Request
            </h3>

            <div className="hl-form__grid">
              <div className={`hl-field${errors.subject ? ' has-error' : ''}`}>
                <label htmlFor="hl-subject">
                  Subject <b>*</b>
                </label>
                <input id="hl-subject" value={form.subject} onChange={(event) => set('subject')(event.target.value)} placeholder="e.g., Issue with document processing" />
                {errors.subject && <span className="ws-error">{errors.subject}</span>}
              </div>

              <div className={`hl-field${errors.category ? ' has-error' : ''}`}>
                <label htmlFor="hl-category">
                  Category <b>*</b>
                </label>
                <span className="hl-select">
                  <Icon name="layers" size={22} strokeWidth={1.6} />
                  <span className={form.category ? '' : 'is-empty'}>{form.category || 'Select a category'}</span>
                  <Icon name="chevronDown" size={20} strokeWidth={2} />
                  <StyledSelect id="hl-category" value={form.category} onChange={(event) => set('category')(event.target.value)}>
                    <option value="" disabled>
                      Select a category
                    </option>
                    {TICKET_CATEGORIES.map(([name]) => (
                      <option key={name}>{name}</option>
                    ))}
                  </StyledSelect>
                </span>
                {errors.category && <span className="ws-error">{errors.category}</span>}
              </div>

              <div className="hl-field">
                <label htmlFor="hl-priority">
                  Priority <b>*</b>
                </label>
                <span className="hl-select hl-select--priority">
                  <i className={`hl-dot hl-dot--${form.priority.toLowerCase()}`} />
                  <span>{form.priority}</span>
                  <Icon name="chevronDown" size={20} strokeWidth={2} />
                  <StyledSelect id="hl-priority" value={form.priority} onChange={(event) => set('priority')(event.target.value)}>
                    {PRIORITIES.map((p) => (
                      <option key={p}>{p}</option>
                    ))}
                  </StyledSelect>
                </span>
              </div>
            </div>

            <div className={`hl-field hl-field--message${errors.message ? ' has-error' : ''}`}>
              <label htmlFor="hl-message">
                Message <b>*</b>
              </label>
              <textarea
                id="hl-message"
                value={form.message}
                maxLength={1000}
                onChange={(event) => set('message')(event.target.value)}
                placeholder={'Describe your issue or request in detail...\n\n(Include relevant case number, document type, or any error message if available)'}
              />
              <small className="hl-count-text">{form.message.length} / 1,000</small>
              {errors.message && <span className="ws-error">{errors.message}</span>}
            </div>

            <div
              className={`hl-drop${drag ? ' is-drag' : ''}`}
              onDragOver={(event) => (event.preventDefault(), setDrag(true))}
              onDragLeave={() => setDrag(false)}
              onDrop={(event) => {
                event.preventDefault()
                setDrag(false)
                addFiles(event.dataTransfer.files)
              }}
            >
              <button type="button" onClick={() => inputRef.current?.click()}>
                <Icon name="cloudUpload" size={34} strokeWidth={1.5} /> Drag &amp; drop files here, or click to browse
              </button>
              <small>
                Supported formats: PDF, DOC, DOCX, XLS, XLSX, JPG, PNG <i>|</i> Max size: 10 MB
              </small>
              <input ref={inputRef} type="file" multiple hidden accept=".pdf,.doc,.docx,.xls,.xlsx,.jpg,.jpeg,.png" onChange={(event) => (addFiles(event.target.files), (event.target.value = ''))} />
            </div>
            {fileError && <p className="ws-error">{fileError}</p>}
            {files.length > 0 && (
              <ul className="hl-files">
                {files.map((file, index) => (
                  <li key={`${file.name}-${index}`}>
                    <Icon name="fileText" size={18} />
                    <span>{file.name}</span>
                    <small>{(file.size / 1024 / 1024).toFixed(2)} MB</small>
                    <button type="button" aria-label={`Remove ${file.name}`} onClick={() => setFiles((list) => list.filter((_, i) => i !== index))}>
                      <Icon name="x" size={16} />
                    </button>
                  </li>
                ))}
              </ul>
            )}

            <div className="hl-form__actions">
              <button type="button" className="hl-btn hl-btn--outline" onClick={() => navigate('/dashboard/help/tickets')}>
                Cancel
              </button>
              <button type="submit" className="hl-btn hl-btn--solid">
                <Icon name="send" size={24} strokeWidth={1.7} /> Submit Request
              </button>
            </div>
          </form>

          <div className="hl-contact-side">
            <section className="db-card hl-urgent" style={{ '--d': '0.14s' }}>
              <span className="hl-urgent__icon">
                <Icon name="headset" size={46} strokeWidth={1.4} />
              </span>
              <h3>Need Immediate Help?</h3>
              <p>For urgent issues, you can reach us directly through our live support channels.</p>
              <button type="button" className="hl-wide hl-wide--solid" onClick={() => setToast('Live chat is available during support hours.')}>
                <Icon name="chat" size={24} strokeWidth={1.7} /> Live Chat
              </button>
              <a href="tel:+20240097561" className="hl-wide hl-wide--outline">
                <Icon name="phone" size={24} strokeWidth={1.7} /> Request a Call
              </a>
            </section>

            <WsPanel icon="info" title="Our Support Details" delay={0.2}>
              <ul className="hl-details">
                <li>
                  <span>
                    <Icon name="mail" size={26} strokeWidth={1.5} />
                  </span>
                  <a href="mailto:support@globiq.com">support@globiq.com</a>
                </li>
                <li>
                  <span>
                    <Icon name="phone" size={26} strokeWidth={1.5} />
                  </span>
                  +20 2 4009 7561
                </li>
                <li>
                  <span>
                    <Icon name="clock" size={26} strokeWidth={1.5} />
                  </span>
                  {SUPPORT_HOURS.replace(' | ', '  |  ')}
                </li>
              </ul>
            </WsPanel>
          </div>
        </div>
      </div>

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
