import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'

import Flag from '../../../components/common/Flag.jsx'
import Icon from '../../../components/common/Icon.jsx'

import { COMPANY, COMPANY_DOCS } from './wsData.js'
import { Field, Pill, SelectField, TextArea, Toast, WsHead, WsPanel } from './wsParts.jsx'

import './workspace.css'

const MARKET_FLAGS = { Netherlands: 'NL', 'Saudi Arabia': 'KSA', 'United Arab Emirates': 'UAE', China: 'CN', Egypt: 'EG' }

// ------------------------------------------------------------
// Company Workspace -> Company Profile -> Edit Company Profile
// ------------------------------------------------------------
export default function EditCompany() {
  const navigate = useNavigate()
  const [toast, setToast] = useState('')
  const [errors, setErrors] = useState({})
  const [products, setProducts] = useState(['Fresh Oranges', 'Grapes', 'Mangoes'])
  const [markets, setMarkets] = useState(['Netherlands', 'Saudi Arabia', 'United Arab Emirates'])
  const [adding, setAdding] = useState(false)
  const [newProduct, setNewProduct] = useState('')
  const [docs, setDocs] = useState([
    { name: 'Company Registration', file: 'REG-2018-001.pdf', status: 'Verified' },
    { name: 'Business License', file: 'LIC-2018-004.pdf', status: 'Verified' },
    { name: 'Company Profile Document', file: 'PROFILE-2026.pdf', status: 'Under Review' },
  ])
  const [form, setForm] = useState({
    legal: COMPANY.name,
    display: COMPANY.display,
    country: 'Egypt',
    city: 'Cairo',
    type: 'Private Company',
    year: COMPANY.year,
    email: 'contact@example.com',
    phone: '+20 106 569 2895',
    website: 'www.example.com',
    sector: 'Agriculture',
    focus: 'International Export',
    street: '15 Industrial Zone, New Cairo',
    addrCity: 'Cairo',
    gov: 'Cairo',
    zip: '11835',
    about: 'Leading Egyptian exporter of high-quality fresh fruits, specializing in oranges, grapes, and mangoes for international markets.',
  })
  const set = (key) => (value) => {
    setForm((f) => ({ ...f, [key]: value }))
    setErrors((e) => ({ ...e, [key]: undefined }))
  }
  const onInput = (key) => (event) => set(key)(event.target.value)

  const save = (event) => {
    event.preventDefault()
    const next = {}
    if (!form.legal.trim()) next.legal = 'Required'
    if (!form.display.trim()) next.display = 'Required'
    if (!/^\S+@\S+\.\S+$/.test(form.email)) next.email = 'Enter a valid email'
    if (!/^[+\d][\d\s-]{6,}$/.test(form.phone)) next.phone = 'Enter a valid phone'
    if (!/^\d{4}$/.test(String(form.year))) next.year = 'Use 4 digits'
    if (!form.street.trim()) next.street = 'Required'
    setErrors(next)
    if (Object.keys(next).length) {
      document.querySelector('.ws-input.has-error input')?.focus()
      return
    }
    setToast('Company profile saved.')
    setTimeout(() => navigate('/dashboard/workspace/company'), 900)
  }

  const addProduct = () => {
    const value = newProduct.trim()
    if (value && !products.includes(value)) setProducts((list) => [...list, value])
    setNewProduct('')
    setAdding(false)
  }

  return (
    <>
      <WsHead
        crumbs={[
          ['Company Profile', '/dashboard/workspace/company'],
          ['Edit Profile', ''],
        ]}
        badge="pen"
        titleA="Edit Company"
        titleB="Profile"
        text="Update your company information, trade activities, and contact details."
      />

      <div className="ws-body">

      <section className="db-card ws-company ws-company--edit" style={{ '--d': '0.08s' }}>
        <span className="ws-company__logo">
          <img src="/img/profile-logo.png" alt="" draggable="false" />
        </span>
        <div className="ws-company__text">
          <h3>{form.legal || COMPANY.name}</h3>
          <p className="ws-meta">
            <span>
              <Icon name="pin" size={20} strokeWidth={1.8} className="db-text--maroon" /> {form.city}, {form.country}
            </span>
            <span>
              <Icon name="briefcase" size={20} strokeWidth={1.8} className="db-text--maroon" /> Exporter
            </span>
            <span>
              <Icon name="leaf" size={20} strokeWidth={1.8} className="db-text--green" /> Agriculture &amp; Fresh Produce
            </span>
          </p>
        </div>
        <p className="ws-completion ws-completion--block">
          Profile Completion: <b>{COMPANY.completion}%</b>
          <span className="ws-bar">
            <i style={{ width: `${COMPANY.completion}%` }} />
          </span>
        </p>
      </section>

      <form className="ws-edit ws-edit--company" onSubmit={save} noValidate>
        <WsPanel icon="building" title="Company Information" delay={0.12} className="ws-c-info">
          <div className="ws-form ws-form--two ws-form--tight">
            <Field label="Legal Business Name" required value={form.legal} onChange={onInput('legal')} error={errors.legal} />
            <SelectField label="City" required options={['Cairo', 'Alexandria', 'Giza']} value={form.city} onChange={set('city')} />
            <Field label="Display Name" required value={form.display} onChange={onInput('display')} error={errors.display} />
            <SelectField label="Business Type" required options={['Private Company', 'Public Company', 'Partnership']} value={form.type} onChange={set('type')} />
            <SelectField label="Country" required options={['Egypt', 'Netherlands', 'Saudi Arabia']} value={form.country} onChange={set('country')} />
            <Field label="Year Established" required icon="calendar" value={form.year} onChange={onInput('year')} error={errors.year} inputMode="numeric" maxLength={4} />
          </div>
        </WsPanel>

        <WsPanel icon="briefcase" title="Business & Trade Information" delay={0.16} className="ws-c-trade">
          <div className="ws-form ws-form--trade">
            <SelectField label="Primary Sector" required options={['Agriculture', 'Textiles', 'Packaging', 'Machinery']} value={form.sector} onChange={set('sector')} />
            <div className="ws-field ws-tags-field">
              <span className="ws-label">
                Main Products <b>*</b>
              </span>
              <div className="ws-tags">
                {products.map((p) => (
                  <span key={p} className="ws-tag">
                    {p}
                    <button type="button" aria-label={`Remove ${p}`} onClick={() => setProducts((list) => list.filter((x) => x !== p))}>
                      <Icon name="x" size={12} strokeWidth={2.6} />
                    </button>
                  </span>
                ))}
                {adding ? (
                  <input
                    className="ws-tag-input"
                    autoFocus
                    value={newProduct}
                    placeholder="New product"
                    onChange={(event) => setNewProduct(event.target.value)}
                    onBlur={addProduct}
                    onKeyDown={(event) => {
                      if (event.key === 'Enter') {
                        event.preventDefault()
                        addProduct()
                      }
                      if (event.key === 'Escape') setAdding(false)
                    }}
                  />
                ) : (
                  <button type="button" className="ws-add" onClick={() => setAdding(true)}>
                    <Icon name="plus" size={14} strokeWidth={2.6} /> Add Product
                  </button>
                )}
              </div>
            </div>
            <SelectField label="Trade Focus" required options={['International Export', 'International Import', 'Both']} value={form.focus} onChange={set('focus')} />
            <div className="ws-field ws-tags-field">
              <span className="ws-label">
                Trade Markets <b>*</b>
              </span>
              <div className="ws-tags ws-tags--markets">
                {markets.map((m) => (
                  <span key={m} className="ws-tag">
                    <Flag code={MARKET_FLAGS[m]} /> {m}
                    <button type="button" aria-label={`Remove ${m}`} onClick={() => setMarkets((list) => list.filter((x) => x !== m))}>
                      <Icon name="x" size={12} strokeWidth={2.6} />
                    </button>
                  </span>
                ))}
                <label className="ws-tag-more" aria-label="Add market">
                  <Icon name="chevronDown" size={18} strokeWidth={2} />
                  <StyledSelect
                    value=""
                    onChange={(event) => event.target.value && !markets.includes(event.target.value) && setMarkets((list) => [...list, event.target.value])}
                  >
                    <option value="">Add market</option>
                    {Object.keys(MARKET_FLAGS)
                      .filter((m) => !markets.includes(m))
                      .map((m) => (
                        <option key={m}>{m}</option>
                      ))}
                  </StyledSelect>
                </label>
              </div>
            </div>
          </div>
        </WsPanel>

        <WsPanel icon="mail" title="Contact Information" delay={0.2} className="ws-c-contact">
          <div className="ws-form ws-form--contact">
            <Field label="Business Email" required icon="mail" value={form.email} onChange={onInput('email')} error={errors.email} type="email" />
            <Field label="Phone" required icon="phone" value={form.phone} onChange={onInput('phone')} error={errors.phone} type="tel" />
            <Field label="Website" icon="globe" value={form.website} onChange={onInput('website')} />
          </div>
        </WsPanel>

        <WsPanel icon="pin" title="Registered Address" delay={0.24} className="ws-c-address">
          <div className="ws-form ws-form--address">
            <Field label="Street Address" required icon="pin" className="ws-span-3" value={form.street} onChange={onInput('street')} error={errors.street} />
            <Field label="City" required icon="pin" value={form.addrCity} onChange={onInput('addrCity')} />
            <Field label="Governorate" required icon="pin" value={form.gov} onChange={onInput('gov')} />
            <Field label="ZIP / Postal Code" icon="pin" value={form.zip} onChange={onInput('zip')} />
          </div>
        </WsPanel>

        <WsPanel
          icon="fileText"
          title="Company Documents"
          delay={0.28}
          className="ws-c-docs"
          action={
            <button type="button" className="sr-btn sr-btn--outline-green ws-btn-xs" onClick={() => setDocs((d) => [...d, { name: 'Tax Certificate', file: `TAX-${2026 + d.length}.pdf`, status: 'Under Review' }])}>
              <Icon name="plus" size={16} strokeWidth={2.2} /> Upload Document
            </button>
          }
        >
          <div className="ws-table-wrap" role="region" aria-label="Company documents, scroll horizontally to view all columns" tabIndex={0}>
          <table className="ws-table ws-table--mini">
            <thead>
              <tr>
                <th>Document Name</th>
                <th>File Name</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {docs.map((doc, index) => (
                <tr key={`${doc.file}-${index}`}>
                  <td>
                    <span className="ws-id ws-id--plain">
                      <Icon name="fileText" size={20} strokeWidth={1.6} />
                      {doc.name}
                    </span>
                  </td>
                  <td>{doc.file}</td>
                  <td>
                    <Pill tone={doc.status === 'Under Review' ? 'gold' : 'green'} icon={doc.status === 'Under Review' ? 'clock' : 'check'}>
                      {doc.status}
                    </Pill>
                  </td>
                  <td>
                    <span className="ws-icons">
                      <button type="button" aria-label={`Download ${doc.name}`} onClick={() => setToast(`${doc.file} downloaded.`)}>
                        <Icon name="download" size={20} strokeWidth={1.7} />
                      </button>
                      <button type="button" aria-label={`Delete ${doc.name}`} className="is-danger" onClick={() => setDocs((d) => d.filter((_, i) => i !== index))}>
                        <Icon name="trash" size={20} strokeWidth={1.7} />
                      </button>
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          </div>
        </WsPanel>

        <WsPanel icon="editBox" title="Additional Information" delay={0.32} className="ws-c-about">
          <TextArea label="About the Company" max={300} rows={3} value={form.about} onChange={set('about')} />
        </WsPanel>

        <div className="ws-form-actions ws-form-actions--edit">
          <button type="button" className="sr-btn ws-cancel" onClick={() => navigate('/dashboard/workspace/company')}>
            Cancel
          </button>
          <button type="submit" className="sr-btn sr-btn--primary ws-btn-lg">
            <Icon name="check" size={22} strokeWidth={2.4} /> Save Changes
          </button>
        </div>
      </form>

      </div>

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
