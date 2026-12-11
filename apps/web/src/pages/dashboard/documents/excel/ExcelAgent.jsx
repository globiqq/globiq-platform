import { useCallback, useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { LOCAL_AGENT_URL } from '../../../../config/localAgent.js'
import { createXlRun, getXlCatalog, MAX_XLSX_BYTES, uploadXlsx } from '../../../../services/excelAgentApi.js'
import { PageHead } from '../../parts.jsx'
import { LocalStateNotice } from '../local/LocalParts.jsx'

import { Limitations, Notice, WorkflowSwitch, XlBadge, XlBanner } from './ExcelParts.jsx'

import '../review/review.css'
import '../local/local.css'
import './excel.css'

const emptySlot = (sampleId = '') => ({ kind: 'sample', sampleId, file: null })

export function slotError(slot, label) {
  if (slot.kind === 'sample') return slot.sampleId ? null : `Choose a sample for ${label} or switch to an upload.`
  if (!slot.file) return `Choose an .xlsx file for ${label}.`
  if (slot.file.size === 0) return `The ${label} file is empty.`
  if (slot.file.size > MAX_XLSX_BYTES) return `The ${label} file is larger than 5 MB.`
  return null
}

export function startErrors(form) {
  return [slotError(form.a, 'Document A'), slotError(form.b, 'Document B'), form.attest ? null : 'Confirm that both workbooks are synthetic or test documents.'].filter(Boolean)
}

function XlSlot({ id, legend, slot, onChange, samples }) {
  return (
    <fieldset className="lr-slot">
      <legend>{legend}</legend>
      <div className="lr-toolbar" role="radiogroup" aria-label={`${legend} source`}>
        {[['sample', 'Bundled synthetic workbook'], ['upload', 'Upload a test .xlsx']].map(([kind, label]) => (
          <label key={kind} className="lr-radio"><input type="radio" name={`${id}-kind`} checked={slot.kind === kind} onChange={() => onChange({ ...slot, kind })} /> {label}</label>
        ))}
      </div>
      {slot.kind === 'sample' ? (
        <div className="rv-field">
          <label htmlFor={`${id}-sample`}>Synthetic workbook</label>
          <select id={`${id}-sample`} value={slot.sampleId} onChange={(e) => onChange({ ...slot, sampleId: e.target.value })}>
            <option value="">Choose…</option>
            {samples.map((s) => <option key={s.id} value={s.id}>{s.file} — {s.description}</option>)}
          </select>
          <small>Chosen by id; no file path is ever sent. Digest-checked before use.</small>
        </div>
      ) : (
        <div className="rv-field">
          <label htmlFor={`${id}-file`}>.xlsx workbook (synthetic or test data, 5 MB at most)</label>
          <input id={`${id}-file`} type="file" accept=".xlsx,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" onChange={(e) => onChange({ ...slot, file: (e.target.files && e.target.files[0]) || null })} />
          <small>Sent only to the local agent on this computer. Macros, legacy .xls and password-protected files are refused; formulas are never run.</small>
        </div>
      )}
    </fieldset>
  )
}

// Step 1: choose two workbooks. The agent validates and inspects them and proposes identities and column meanings for the tester to confirm.
export default function ExcelAgent({ api = { getXlCatalog, uploadXlsx, createXlRun }, baseUrl = LOCAL_AGENT_URL }) {
  const navigate = useNavigate()
  const [catalog, setCatalog] = useState({ state: 'loading' })
  const [form, setForm] = useState({ a: emptySlot(), b: emptySlot(), attest: false })
  const [busy, setBusy] = useState(false)
  const [problem, setProblem] = useState(null)

  useEffect(() => {
    let cancelled = false
    api.getXlCatalog({ baseUrl }).then((r) => {
      if (cancelled) return
      setCatalog(r)
      if (r.state === 'ok') {
        const hint = (role) => (r.data.samples.find((s) => s.role_hint === role) || {}).id || ''
        // Pre-fill only untouched slots: a late catalogue response must never overwrite a choice the tester already made.
        const fill = (slot, role) => (slot.kind === 'sample' && !slot.sampleId ? emptySlot(hint(role)) : slot)
        setForm((f) => ({ ...f, a: fill(f.a, 'a'), b: fill(f.b, 'b') }))
      }
    })
    return () => { cancelled = true }
  }, [api, baseUrl])

  const errors = startErrors(form)
  const samples = catalog.state === 'ok' ? catalog.data.samples : []

  const submit = useCallback(async (event) => {
    event.preventDefault()
    setProblem(null)
    if (errors.length) { setProblem({ title: 'Check the form', message: errors.join(' ') }); return }
    setBusy(true)
    const sources = {}
    for (const k of ['a', 'b']) {
      if (form[k].kind === 'upload') {
        const up = await api.uploadXlsx(form[k].file, { baseUrl })
        if (up.state !== 'ok') {
          setBusy(false)
          setProblem({ title: `Document ${k.toUpperCase()} was not accepted`, message: (up.error && up.error.message) || 'The local agent did not accept the file.' })
          return
        }
        sources[k] = { kind: 'upload', id: up.data.upload_id }
      } else {
        sources[k] = { kind: 'sample', id: form[k].sampleId }
      }
    }
    const created = await api.createXlRun({ sources, synthetic_attestation: true }, { baseUrl })
    setBusy(false)
    if (created.state !== 'ok') {
      setProblem({ title: 'The workbooks could not be inspected', message: (created.error && created.error.message) || 'The local agent did not accept the request.' })
      return
    }
    navigate(`/dashboard/documents/local-agent/excel/${created.data.run_id}`)
  }, [api, baseUrl, errors, form, navigate])

  return (
    <div className="xl-page">
      <PageHead titleA="Local" titleB="Document Agent" text="Reconcile two trade workbooks on this computer with deterministic rules and exact cell evidence." />
      <WorkflowSwitch active="excel" />
      <XlBanner />
      <div className="xl-start">
        <section className="rv-card rv-card--local" aria-labelledby="xl-start-title">
          <header className="rv-card__head"><h3 id="xl-start-title">1 · Choose two workbooks</h3><XlBadge /></header>
          {!baseUrl && <LocalStateNotice read={{ state: 'not-configured' }} />}
          {baseUrl && catalog.state !== 'ok' && <LocalStateNotice read={catalog} />}
          {catalog.state === 'ok' && (
            <form className="rv-form" onSubmit={submit} aria-label="Choose two workbooks">
              <XlSlot id="xl-a" legend="Document A" slot={form.a} onChange={(s) => setForm((o) => ({ ...o, a: s }))} samples={samples} />
              <XlSlot id="xl-b" legend="Document B" slot={form.b} onChange={(s) => setForm((o) => ({ ...o, b: s }))} samples={samples} />
              <label className="lr-check"><input type="checkbox" checked={form.attest} onChange={(e) => setForm((o) => ({ ...o, attest: e.target.checked }))} />
                <span>I confirm that both workbooks are <strong>synthetic or test documents</strong>. Real customer workbooks are not allowed in this local tool.</span></label>
              {problem && <div className="rv-state rv-state--maroon" role="alert"><strong>{problem.title}.</strong> {problem.message}</div>}
              <button type="submit" className="db-btn rv-submit" disabled={busy || errors.length > 0}>{busy ? 'Inspecting…' : 'Inspect workbooks'}</button>
              {errors.length > 0 && <p className="rv-note" aria-live="polite">{errors[0]}</p>}
            </form>
          )}
        </section>
        <aside className="xl-steps-card">
          <h3 className="xl-h">How it works</h3>
          <ol>
            <li><strong>Inspect.</strong> The agent validates both .xlsx files (no macros, no formulas run) and proposes the worksheet, company identity and column meanings, each with its evidence.</li>
            <li><strong>Confirm.</strong> You review the proposals, decide which dated columns are receipts, schedules or returns, and declare currency and unit if you know them.</li>
            <li><strong>Reconcile.</strong> Items are matched by item code, regardless of row order. Every difference is B − A in exact decimals.</li>
            <li><strong>Inspect the evidence.</strong> Each discrepancy opens both workbooks at the exact cells, with recorded reasons and possible explanations kept apart.</li>
          </ol>
          {catalog.state === 'ok' && <Limitations items={catalog.data.limitations} />}
          {catalog.state !== 'ok' && <Notice title="Start the local agent to begin.">python -m local_agent serve (see the local workflow guide)</Notice>}
        </aside>
      </div>
    </div>
  )
}
