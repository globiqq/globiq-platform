import { useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'

import { BUYERS, CASE_DOCUMENTS, CURRENCIES, INCOTERMS, PRODUCT_OPTIONS, UOM_OPTIONS, caseView, findCase } from './wsData.js'
import { CaseBar, Field, Pill, SelectField, TextArea, Toast, WsHead, WsPanel } from './wsParts.jsx'

import './workspace.css'

const STATUSES = ['Needs Attention', 'Active', 'In Review', 'Closed']
const PORTS = ['Alexandria, Egypt', 'Damietta, Egypt', 'Port Said, Egypt']
const DEST_PORTS = ['Rotterdam, Netherlands', 'Amsterdam, Netherlands', 'Hamburg, Germany']

// ------------------------------------------------------------
// Company Workspace -> Case Details -> Manage Case (Edit Trade Case)
// ------------------------------------------------------------
export default function EditCase() {
  const { id = 'TC-024' } = useParams()
  const navigate = useNavigate()
  const item = caseView(findCase(id))
  const [toast, setToast] = useState('')
  const [docs, setDocs] = useState(CASE_DOCUMENTS.slice(0, 3))
  const [form, setForm] = useState({
    id: item.id,
    title: item.title,
    flow: item.flow,
    direction: item.route,
    status: item.status,
    owner: 'Mohamed Ragab',
    product: 'Fresh Oranges',
    quantity: '110',
    uom: 'Cartons',
    value: '$125,000',
    currency: 'USD',
    incoterms: 'CIF',
    origin: 'Alexandria, Egypt',
    destination: 'Rotterdam, Netherlands',
    exporter: 'Nile Fresh Fruits Co.',
    importer: 'European Produce Buyer',
    market: 'Netherlands',
    sector: 'Agriculture & Fresh Produce',
    notes: 'Seasonal shipment of fresh oranges to the Netherlands market.',
  })
  const [errors, setErrors] = useState({})
  const set = (key) => (value) => {
    setForm((f) => ({ ...f, [key]: value }))
    setErrors((e) => ({ ...e, [key]: undefined }))
  }
  const onInput = (key) => (event) => set(key)(event.target.value)

  const save = (event) => {
    event.preventDefault()
    const next = {}
    if (!form.title.trim()) next.title = 'Required'
    if (!(Number(String(form.quantity).replace(/,/g, '')) > 0)) next.quantity = 'Enter a number'
    if (!form.value.trim()) next.value = 'Required'
    setErrors(next)
    if (Object.keys(next).length) return
    setToast('Changes saved.')
    setTimeout(() => navigate(`/dashboard/workspace/case/${item.id}`), 900)
  }

  return (
    <>
      <WsHead
        crumbs={[
          ['Trade Cases', '/dashboard/workspace'],
          ['Case Details', `/dashboard/workspace/case/${item.id}`],
          ['Edit Trade Case', ''],
        ]}
        badge="pen"
        titleA="Edit Trade"
        titleB="Case"
        text="Update the trade case information, details, and related documents."
      />

      <div className="ws-body">

      <CaseBar item={item} flowPill updated="Today, 01:15 PM" />

      <form className="ws-edit" onSubmit={save} noValidate>
        <WsPanel icon="info" title="Trade Case Information" delay={0.12} className="ws-e-info">
          <div className="ws-form ws-form--edit">
            <Field label="Case ID" required value={form.id} onChange={onInput('id')} readOnly />
            <Field label="Case Title" required value={form.title} onChange={onInput('title')} error={errors.title} />
            <SelectField label="Trade Flow" required options={['Export', 'Import']} value={form.flow} onChange={set('flow')} />
            <Field label="Trade Direction" value={form.direction} onChange={onInput('direction')} />
            <SelectField label="Case Status" required options={STATUSES} value={form.status} onChange={set('status')} tone={form.status === 'Needs Attention' ? 'rose' : form.status === 'In Review' ? 'gold' : form.status === 'Closed' ? 'grey' : 'green'} />
            <SelectField label="Assigned Owner" required options={['Mohamed Ragab', 'Asmaa Metwally']} value={form.owner} onChange={set('owner')} />
          </div>
        </WsPanel>

        <WsPanel icon="cube" title="Trade Details" delay={0.16} className="ws-e-details">
          <div className="ws-form ws-form--edit-details">
            <SelectField label="Product / Commodity" required className="ws-d-product" options={PRODUCT_OPTIONS} value={form.product} onChange={set('product')} />
            <Field label="Quantity" required className="ws-d-qty" value={form.quantity} onChange={onInput('quantity')} error={errors.quantity} />
            <SelectField className="ws-d-uom" label=" " options={UOM_OPTIONS} value={form.uom} onChange={set('uom')} />
            <Field label="Total Value" required className="ws-d-value" value={form.value} onChange={onInput('value')} error={errors.value} />
            <SelectField label="Currency" required className="ws-d-cur" options={CURRENCIES} value={form.currency} onChange={set('currency')} />
            <SelectField label="Incoterms" required className="ws-d-inc" options={INCOTERMS} value={form.incoterms} onChange={set('incoterms')} />
            <SelectField label="Origin (Port)" required className="ws-d-origin" options={PORTS} value={form.origin} onChange={set('origin')} />
            <SelectField label="Destination (Port)" required className="ws-d-dest" options={DEST_PORTS} value={form.destination} onChange={set('destination')} />
          </div>
        </WsPanel>

        <WsPanel icon="building" title="Company & Market Data" delay={0.2} className="ws-e-company">
          <div className="ws-form ws-form--two">
            <SelectField label="Exporter (Our Company)" required options={['Nile Fresh Fruits Co.']} value={form.exporter} onChange={set('exporter')} />
            <SelectField label="Buyer / Importer" required options={[...BUYERS]} value={BUYERS.includes(form.importer) ? form.importer : BUYERS[0]} onChange={set('importer')} />
            <SelectField label="Market / Country" required flag="NL" options={['Netherlands', 'Germany', 'Italy']} value={form.market} onChange={set('market')} />
            <SelectField label="Industry Sector" required options={['Agriculture & Fresh Produce', 'Textiles', 'Packaging', 'Machinery']} value={form.sector} onChange={set('sector')} />
            <TextArea label="Notes" className="ws-span-2" max={300} value={form.notes} onChange={set('notes')} />
          </div>
        </WsPanel>

        <WsPanel
          icon="fileText"
          title="Documents"
          delay={0.24}
          className="ws-e-docs"
          action={
            <button type="button" className="sr-btn sr-btn--outline-green ws-btn-xs" onClick={() => setDocs((d) => [...d, { name: 'Certificate of Origin', file: 'COO-2026-014.pdf', processing: 'Processing', review: 'Not Available' }])}>
              <Icon name="plus" size={16} strokeWidth={2.2} /> Upload Document
            </button>
          }
        >
          <div className="ws-table-wrap" role="region" aria-label="Edit case documents, scroll horizontally to view all columns" tabIndex={0}>
          <table className="ws-table ws-table--mini">
            <thead>
              <tr>
                <th>Document Name</th>
                <th>File Name</th>
                <th>Processing Status</th>
                <th>Review Status</th>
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
                    <Pill>{doc.processing}</Pill>
                  </td>
                  <td>
                    <Pill>{doc.review}</Pill>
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

        <div className="ws-form-actions ws-form-actions--edit">
          <button type="button" className="sr-btn ws-cancel" onClick={() => navigate(`/dashboard/workspace/case/${item.id}`)}>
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
