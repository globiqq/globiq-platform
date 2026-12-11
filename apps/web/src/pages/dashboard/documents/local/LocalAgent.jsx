import { useCallback, useEffect, useMemo, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import { LOCAL_AGENT_URL } from '../../../../config/localAgent.js'
import { createRun, getCatalog, uploadPdf } from '../../../../services/localAgentApi.js'
import { PageHead } from '../../parts.jsx'

import WorkflowSwitch from '../excel/WorkflowSwitch.jsx'
import { LocalBadge, LocalBanner, LocalLimitations, LocalStateNotice } from './LocalParts.jsx'
import { applyScenario, buildRequest, emptySlot, formErrors } from './startModel.js'

import '../review/review.css'
import './local.css'

const IDLE = { state: 'loading', httpStatus: null, data: null, error: null }

export function SlotPicker({ legend, slot, onChange, samples, idPrefix }) {
  return (
    <fieldset className="lr-slot">
      <legend>{legend}</legend>
      <div className="lr-toolbar" role="radiogroup" aria-label={`${legend} source`}>
        {[['sample', 'Bundled synthetic sample'], ['upload', 'Upload a test PDF']].map(([kind, label]) => (
          <label key={kind} className="lr-radio"><input type="radio" name={`${idPrefix}-kind`} checked={slot.kind === kind} onChange={() => onChange({ ...slot, kind })} /> {label}</label>
        ))}
      </div>
      {slot.kind === 'sample' ? (
        <div className="rv-field">
          <label htmlFor={`${idPrefix}-sample`}>Sample document</label>
          <select id={`${idPrefix}-sample`} value={slot.sampleId} onChange={(e) => onChange({ ...slot, sampleId: e.target.value })}>
            <option value="">Choose…</option>
            {samples.map((s) => <option key={s.id} value={s.id}>{s.id} — {s.intended_document_type}</option>)}
          </select>
          <small>Chosen by id from the bundled synthetic fixtures. No file path is ever sent.</small>
        </div>
      ) : (
        <div className="rv-field">
          <label htmlFor={`${idPrefix}-file`}>PDF file (synthetic or test document, 10 MB at most)</label>
          <input id={`${idPrefix}-file`} type="file" accept="application/pdf,.pdf" onChange={(e) => onChange({ ...slot, file: (e.target.files && e.target.files[0]) || null })} />
          <small>The file is sent only to the local agent on this computer. The existing Intake rules decide whether it is a valid PDF.</small>
        </div>
      )}
    </fieldset>
  )
}

// Start a LOCAL test run: pick or upload two synthetic PDFs, declare (or not) that they form one test transaction, run.
export default function LocalAgent({ api = { getCatalog, uploadPdf, createRun }, baseUrl = LOCAL_AGENT_URL }) {
  const navigate = useNavigate()
  const [catalog, setCatalog] = useState(IDLE)
  const [form, setForm] = useState({ first: emptySlot(), second: emptySlot(), pairId: '', declare: false, strictUnits: false })
  const [busy, setBusy] = useState(false)
  const [problem, setProblem] = useState(null)

  useEffect(() => {
    let cancelled = false
    api.getCatalog({ baseUrl }).then((r) => { if (!cancelled) setCatalog(r) })
    return () => { cancelled = true }
  }, [api, baseUrl])

  const samples = catalog.state === 'ok' ? catalog.data.samples.documents : []
  const scenarios = catalog.state === 'ok' ? catalog.data.samples.scenarios : []
  const pairs = catalog.state === 'ok' ? catalog.data.pairs : []
  const errors = useMemo(() => formErrors(form), [form])

  const pickScenario = useCallback((caseId) => {
    const next = applyScenario(scenarios.find((s) => s.case_id === caseId))
    if (next) setForm((old) => ({ ...old, ...next }))
  }, [scenarios])

  const submit = useCallback(async (event) => {
    event.preventDefault()
    setProblem(null)
    if (errors.length) { setProblem({ title: 'Check the form', message: errors.join(' ') }); return }
    setBusy(true)
    const uploaded = {}
    for (const role of ['first', 'second']) {
      if (form[role].kind === 'upload') {
        const up = await api.uploadPdf(form[role].file, { baseUrl })
        if (up.state !== 'ok') {
          setBusy(false)
          setProblem({ title: `The ${role} file was not accepted`, message: (up.error && up.error.message) || 'The local agent did not accept the file.' })
          return
        }
        uploaded[role] = up.data.upload_id
      }
    }
    const created = await api.createRun(buildRequest(form, uploaded), { baseUrl })
    setBusy(false)
    if (created.state !== 'ok') {
      setProblem({ title: 'The run could not be started', message: (created.error && created.error.message) || 'The local agent did not accept the request.' })
      return
    }
    navigate(`/dashboard/documents/review?local=${created.data.run_id}`)
  }, [api, baseUrl, errors, form, navigate])

  return (
    <>
      <PageHead titleA="Local" titleB="Document Agent" text="Run two synthetic PDFs through the real NLP stages and the Stage 08 comparison on this computer." />
      <WorkflowSwitch active="pdf" />
      <LocalBanner />
      <div className="rv-grid">
        <div className="rv-col">
          <section className="rv-card rv-card--local" aria-labelledby="lr-start-title">
            <header className="rv-card__head"><h3 id="lr-start-title">Start a local test run</h3><LocalBadge /></header>
            {!baseUrl && <LocalStateNotice read={{ state: 'not-configured' }} />}
            {baseUrl && catalog.state !== 'ok' && <LocalStateNotice read={catalog} />}
            {catalog.state === 'ok' && (
              <form className="rv-form" onSubmit={submit} aria-label="Start a local test run">
                <div className="rv-field">
                  <label htmlFor="lr-scenario">Prepared synthetic scenario (optional)</label>
                  <select id="lr-scenario" defaultValue="" onChange={(e) => pickScenario(e.target.value)}>
                    <option value="">Choose a scenario to fill both documents…</option>
                    {scenarios.map((s) => <option key={s.case_id} value={s.case_id}>{s.case_id}</option>)}
                  </select>
                  <small>Fills the two samples and the pair only. It does not declare the relationship and it does not say what the result should be.</small>
                </div>
                <SlotPicker legend="First document" slot={form.first} onChange={(s) => setForm((o) => ({ ...o, first: s }))} samples={samples} idPrefix="lr-first" />
                <SlotPicker legend="Second document" slot={form.second} onChange={(s) => setForm((o) => ({ ...o, second: s }))} samples={samples} idPrefix="lr-second" />
                <div className="rv-field">
                  <label htmlFor="lr-pair">Comparison pair</label>
                  <select id="lr-pair" value={form.pairId} onChange={(e) => setForm((o) => ({ ...o, pairId: e.target.value }))}>
                    <option value="">Derive from the two document types</option>
                    {pairs.map((p) => <option key={p.id} value={p.id}>{p.label}</option>)}
                  </select>
                  <small>Only these configured pairs exist. Any other combination is refused by the engine.</small>
                </div>
                <fieldset className="lr-slot">
                  <legend>Relationship declaration</legend>
                  <label className="lr-check"><input type="checkbox" checked={form.declare} onChange={(e) => setForm((o) => ({ ...o, declare: e.target.checked }))} />
                    <span>I confirm that both files are <strong>synthetic or test documents</strong> and I declare that they form one test transaction. This is a test assumption. It is not verified and it does not say the contents agree.</span></label>
                  {!form.declare && <small className="rv-note">Without this declaration the engine refuses to compare: it never links documents by looking at their contents. The documents are still processed.</small>}
                  <label className="lr-check"><input type="checkbox" checked={form.strictUnits} onChange={(e) => setForm((o) => ({ ...o, strictUnits: e.target.checked }))} /><span>Strict units: a quantity with no unit on either side is not comparable.</span></label>
                </fieldset>
                {problem && <div className="rv-state rv-state--maroon" role="alert"><strong>{problem.title}.</strong> {problem.message}</div>}
                <button type="submit" className="db-btn rv-submit" disabled={busy || errors.length > 0}>{busy ? 'Starting…' : 'Run the workflow'}</button>
                {errors.length > 0 && <p className="rv-note" aria-live="polite">{errors[0]}</p>}
              </form>
            )}
          </section>
          <p className="rv-note">Results open in the <Link to="/dashboard/documents/review">Review Workspace</Link> under “Local test run”, separate from Backend records.</p>
        </div>
        <div className="rv-col">
          {catalog.state === 'ok' && <LocalLimitations limitations={catalog.data.limitations} />}
        </div>
      </div>
    </>
  )
}
