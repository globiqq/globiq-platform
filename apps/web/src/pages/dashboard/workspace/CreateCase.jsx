import { useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'

import { BUYERS, CURRENCIES, INCOTERMS, PRODUCT_OPTIONS, RECOMMENDED_DOCS, UOM_OPTIONS, addTradeCase, nextCaseId } from './wsData.js'
import { Field, SelectField, TextArea, Tick, WsHead, WsPanel } from './wsParts.jsx'

import './workspace.css'

const MAX_SIZE = 25 * 1024 * 1024
const ACCEPT = ['application/pdf', 'image/jpeg', 'image/png']
const COUNTRY_FLAGS = { Egypt: 'EG', Netherlands: 'NL', 'Saudi Arabia': 'KSA', 'United Arab Emirates': 'UAE', China: 'CN', 'United Kingdom': 'UK' }

// Picture on the right card: documents with a green tick
function CaseArt() {
  return (
    <svg className="ws-art" viewBox="0 0 220 170" aria-hidden="true">
      <ellipse cx="112" cy="92" rx="92" ry="72" fill="#eef2e1" />
      <path d="M38 112c20-30 40-10 56-26" stroke="#c9d8a8" strokeWidth="2" fill="none" />
      <g className="ws-art__sheet ws-art__sheet--back">
        <rect x="58" y="34" width="78" height="100" rx="8" fill="#e3ecd0" stroke="#3d6119" strokeWidth="3" />
      </g>
      <g className="ws-art__sheet">
        <path d="M74 22h56l22 22v92a8 8 0 0 1-8 8H74a8 8 0 0 1-8-8V30a8 8 0 0 1 8-8Z" fill="#fffdfb" stroke="#3d6119" strokeWidth="3.5" />
        <path d="M130 22v18a4 4 0 0 0 4 4h18" fill="#eef2e1" stroke="#3d6119" strokeWidth="3.5" strokeLinejoin="round" />
        <path d="M84 62h46M84 76h50M84 90h40M84 104h30" stroke="#3d6119" strokeWidth="3.5" strokeLinecap="round" />
      </g>
      <g className="ws-art__tick">
        <circle cx="156" cy="124" r="24" fill="#3d6119" stroke="#fffdfb" strokeWidth="4" />
        <path d="M145 124l8 8 15-16" stroke="#fff" strokeWidth="5" fill="none" strokeLinecap="round" strokeLinejoin="round" />
      </g>
    </svg>
  )
}

const EMPTY = {
  title: '',
  type: 'Export',
  reference: '',
  description: '',
  product: '',
  hs: '',
  quantity: '',
  uom: '',
  value: '',
  currency: 'USD',
  incoterms: '',
  company: 'Nile Fresh Export Co.',
  buyer: '',
  origin: 'Egypt',
  destination: 'Netherlands',
}

// ------------------------------------------------------------
// Company Workspace -> Create Trade Case (form)
// ------------------------------------------------------------
export default function CreateCase() {
  const navigate = useNavigate()
  const inputRef = useRef(null)
  const [form, setForm] = useState(EMPTY)
  const [errors, setErrors] = useState({})
  const [files, setFiles] = useState([])
  const [fileError, setFileError] = useState('')
  const [drag, setDrag] = useState(false)
  const [recommended, setRecommended] = useState(() => new Set())

  const set = (key) => (value) => {
    setForm((f) => ({ ...f, [key]: value }))
    setErrors((e) => ({ ...e, [key]: undefined }))
  }
  const onInput = (key) => (event) => set(key)(event.target.value)

  const addFiles = (list) => {
    const good = []
    let bad = ''
    Array.from(list).forEach((file) => {
      if (!ACCEPT.includes(file.type)) bad = `${file.name}: only PDF, JPG or PNG files.`
      else if (file.size > MAX_SIZE) bad = `${file.name} is larger than 25 MB.`
      else good.push({ name: file.name, size: file.size })
    })
    setFileError(bad)
    if (good.length) setFiles((current) => [...current, ...good])
  }

  const submit = (event) => {
    event.preventDefault()
    const required = ['title', 'product', 'quantity', 'uom', 'value', 'currency', 'incoterms', 'company', 'buyer', 'origin', 'destination']
    const next = {}
    required.forEach((key) => {
      if (!String(form[key]).trim()) next[key] = 'Required'
    })
    if (form.quantity && !(Number(form.quantity) > 0)) next.quantity = 'Enter a number'
    setErrors(next)
    if (Object.keys(next).length) {
      document.querySelector('.ws-input.has-error input, .ws-input.has-error select')?.focus()
      return
    }

    const id = form.reference.trim() || nextCaseId()
    addTradeCase({
      id,
      title: form.title.trim(),
      detail: `(${form.origin} → ${form.destination})`,
      flow: form.type,
      partner: form.buyer,
      country: form.type === 'Export' ? form.destination : form.origin,
      docs: files.length,
      status: 'Active',
      updated: 'Just now',
      sort: 99,
    })
    navigate('/dashboard/workspace', { state: { created: id } })
  }

  return (
    <>
      <WsHead back={['Trade Cases', '/dashboard/workspace']} line titleA="Create Trade Case" text="Create a new import or export trade case and link all related information and documents." />

      <div className="ws-body">

      <form className="ws-create" onSubmit={submit} noValidate>
        <div className="ws-create__main">
          <div className="ws-row ws-row--a">
            <WsPanel icon="fileText" title="Trade Case Information" delay={0.1}>
              <div className="ws-form">
                <Field label="Case Title" required className="ws-span-2" placeholder="e.g. Fresh Fruit Export – Netherlands" value={form.title} onChange={onInput('title')} error={errors.title} />
                <div className="ws-field">
                  <span className="ws-label">
                    Trade Type <b>*</b>
                  </span>
                  <div className="ws-toggle" role="radiogroup" aria-label="Trade type">
                    {[
                      ['Export', 'upload'],
                      ['Import', 'download'],
                    ].map(([label, icon]) => (
                      <button key={label} type="button" role="radio" aria-checked={form.type === label} className={form.type === label ? 'is-on' : ''} onClick={() => set('type')(label)}>
                        <Icon name={icon} size={17} strokeWidth={2} /> {label}
                      </button>
                    ))}
                  </div>
                </div>
                <Field label="Case Reference" optional placeholder={`e.g. ${nextCaseId()}`} value={form.reference} onChange={onInput('reference')} />
                <TextArea label="Description" optional className="ws-span-2" rows={1} max={500} placeholder="Add a brief description of this trade case..." value={form.description} onChange={set('description')} />
              </div>
            </WsPanel>

            <WsPanel icon="cube" title="Trade Details" delay={0.14}>
              <div className="ws-form ws-form--details">
                <SelectField label="Product / Commodity" required className="ws-span-2" placeholder="Select product or commodity" options={PRODUCT_OPTIONS} value={form.product} onChange={set('product')} error={errors.product} />
                <Field label="HS Code" optional placeholder="e.g. 0805.10" value={form.hs} onChange={onInput('hs')} />
                <Field label="Quantity" required inputMode="numeric" placeholder="e.g. 100" value={form.quantity} onChange={onInput('quantity')} error={errors.quantity} />
                <SelectField label="UOM" required className="ws-span-2" placeholder="Select UOM" options={UOM_OPTIONS} value={form.uom} onChange={set('uom')} error={errors.uom} />
                <Field label="Total Value" required inputMode="decimal" placeholder="e.g. 125,000" value={form.value} onChange={onInput('value')} error={errors.value} />
                <SelectField label="Currency" required options={CURRENCIES} value={form.currency} onChange={set('currency')} error={errors.currency} />
                <SelectField label="Incoterms" required placeholder="Select Incoterms" options={INCOTERMS} value={form.incoterms} onChange={set('incoterms')} error={errors.incoterms} />
              </div>
            </WsPanel>
          </div>

          <div className="ws-row ws-row--b">
            <WsPanel icon="users" title="Trade Parties" delay={0.18}>
              <div className="ws-form ws-form--two">
                <SelectField label="Your Company (Exporter)" required icon="building" options={['Nile Fresh Export Co.']} value={form.company} onChange={set('company')} error={errors.company} />
                <SelectField label="Buyer / Customer" required icon="building" placeholder="Select buyer" options={BUYERS} value={form.buyer} onChange={set('buyer')} error={errors.buyer} />
              </div>
            </WsPanel>

            <WsPanel icon="pin" title="Trade Route & Market" delay={0.22}>
              <div className="ws-form ws-form--route">
                <SelectField label="Origin Country" required flag={COUNTRY_FLAGS[form.origin]} options={Object.keys(COUNTRY_FLAGS)} value={form.origin} onChange={set('origin')} error={errors.origin} />
                <Icon name="arrowRight" size={22} strokeWidth={2} className="ws-route-arrow" />
                <SelectField label="Destination Country" required flag={COUNTRY_FLAGS[form.destination]} options={Object.keys(COUNTRY_FLAGS)} value={form.destination} onChange={set('destination')} error={errors.destination} />
              </div>
            </WsPanel>
          </div>

          <WsPanel icon="paperclip" title="Documents" sub="Upload the trade documents for this case (PDF, JPG, PNG)" className="ws-docs-panel" delay={0.26}>
            <div className="ws-docs-body">
              <div>
                <div
                  className={`ws-drop${drag ? ' is-drag' : ''}`}
                  onDragOver={(event) => {
                    event.preventDefault()
                    setDrag(true)
                  }}
                  onDragLeave={() => setDrag(false)}
                  onDrop={(event) => {
                    event.preventDefault()
                    setDrag(false)
                    addFiles(event.dataTransfer.files)
                  }}
                >
                  <Icon name="cloudUpload" size={40} strokeWidth={1.6} className="ws-drop__icon" />
                  <p>
                    Drag &amp; drop files here, or{' '}
                    <button type="button" onClick={() => inputRef.current?.click()}>
                      Browse
                    </button>
                  </p>
                  <small>
                    Supported formats: PDF, JPG, PNG <i>|</i> Max size: 25 MB per file
                  </small>
                  <input ref={inputRef} type="file" multiple accept=".pdf,.jpg,.jpeg,.png" hidden onChange={(event) => addFiles(event.target.files)} />
                </div>
                {fileError && <p className="ws-error">{fileError}</p>}
                {files.length > 0 && (
                  <ul className="ws-files">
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
              </div>

              <div className="ws-recommended">
                <p>
                  <Icon name="list" size={22} strokeWidth={1.8} /> Recommended Documents
                </p>
                {RECOMMENDED_DOCS.map((doc) => (
                  <Tick
                    key={doc}
                    label={doc}
                    checked={recommended.has(doc)}
                    onChange={() =>
                      setRecommended((current) => {
                        const next = new Set(current)
                        if (next.has(doc)) next.delete(doc)
                        else next.add(doc)
                        return next
                      })
                    }
                  />
                ))}
              </div>
            </div>
          </WsPanel>
        </div>

        <aside className="db-card ws-create__side" style={{ '--d': '0.2s' }}>
          <CaseArt />
          <h3>Create Trade Case</h3>
          <p>Organize your trade transaction, link documents, and run validations.</p>
          <span className="ws-side-bar" aria-hidden="true" />
          <h4>
            <Icon name="layers" size={24} strokeWidth={1.7} /> Case Created Will Include
          </h4>
          <ul className="ws-include">
            {['Trade case record & details', 'Linked trade parties', 'Uploaded documents', 'Ready for document validation'].map((item) => (
              <li key={item}>
                <Icon name="check" size={20} strokeWidth={3} /> {item}
              </li>
            ))}
          </ul>
          <p className="ws-note">
            <Icon name="info" size={20} strokeWidth={1.8} />
            After creation, you can analyze the documents, track actions, and review compliance results.
          </p>
        </aside>

        <div className="ws-form-actions">
          <button type="button" className="sr-btn ws-cancel" onClick={() => navigate('/dashboard/workspace')}>
            Cancel
          </button>
          <button type="submit" className="sr-btn sr-btn--primary ws-btn-lg">
            <Icon name="plus" size={22} strokeWidth={2.2} /> Create Trade Case
          </button>
        </div>
      </form>
      </div>
    </>
  )
}
