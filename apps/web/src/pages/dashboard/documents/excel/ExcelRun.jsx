import { useCallback, useEffect, useMemo, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'

import { LOCAL_AGENT_URL } from '../../../../config/localAgent.js'
import { deleteXlRun, getXlCatalog, getXlComparisons, getXlEvidence, getXlRun, reconcileXlRun } from '../../../../services/excelAgentApi.js'
import { PageHead } from '../../parts.jsx'
import { LocalStateNotice } from '../local/LocalParts.jsx'

import {
  DocumentStrip, Exports, FindingDetail, Limitations, MatchedList, Navigator, Notice, ReturnsTimeline, SourcePanes, SummaryStrip, WorkflowSwitch, XlBadge, XlBanner,
} from './ExcelParts.jsx'
import { DocMapping } from './MappingReview.jsx'
import { applyGolden, buildRequest, formErrors, initialForm } from './mappingModel.js'
import { categoryCounts, filterFindings } from './xlModel.js'

import '../review/review.css'
import '../local/local.css'
import './excel.css'

const ACK_KEY = (runId) => `globiq-xl-ack-${runId}`
function readAcks(runId) {
  try { return new Set(JSON.parse(window.sessionStorage.getItem(ACK_KEY(runId)) || '[]')) } catch (e) { return new Set() }
}
function writeAcks(runId, set) {
  try { window.sessionStorage.setItem(ACK_KEY(runId), JSON.stringify([...set])) } catch (e) { /* local convenience only */ }
}

export const DEFAULT_API = { getXlRun, reconcileXlRun, getXlEvidence, getXlComparisons, deleteXlRun }

// Step 2 (confirm the mapping) and Step 3 (inspect the evidence) of one local Excel run.
export function MappingStep({ view, runId, api, baseUrl, onDone }) {
  const [form, setForm] = useState(() => initialForm(view.inspection))
  const [busy, setBusy] = useState(false)
  const [problem, setProblem] = useState(view.run.mapping && view.run.mapping.error ? { title: 'The previous mapping was refused', message: view.run.mapping.error.message } : null)
  const errors = useMemo(() => (form.a && form.b ? formErrors(form) : ['A workbook could not be inspected.']), [form])
  const samples = view.run.documents.a.source_kind === 'sample' && view.run.documents.b.source_kind === 'sample'
  const golden = view.golden

  const submit = async (event) => {
    event.preventDefault()
    setProblem(null)
    if (errors.length) { setProblem({ title: 'Check the mapping', message: errors.join(' ') }); return }
    setBusy(true)
    const r = await api.reconcileXlRun(runId, buildRequest(form), { baseUrl })
    setBusy(false)
    if (r.state !== 'ok') { setProblem({ title: 'The reconciliation was refused', message: (r.error && r.error.message) || 'The local agent did not accept the mapping.' }); return }
    onDone()
  }
  return (
    <form className="rv-form xl-mapform" onSubmit={submit} aria-label="Confirm identity and column mapping">
      <section className="rv-card rv-card--local">
        <header className="rv-card__head"><h3>2 · Confirm identity and column mapping</h3><XlBadge /></header>
        <p>The engine proposed a worksheet, a company identity and a meaning for each column, with the evidence for each proposal. Review them, correct what is wrong, and confirm each workbook. Dated columns stay <em>unresolved</em> until you say whether they are receipts, schedules or returns.</p>
        {samples && golden ? <button type="button" className="rv-link" onClick={() => setForm((f) => ({ a: applyGolden(f.a, golden.a), b: applyGolden(f.b, golden.b) }))}>Fill in the bundled tester confirmations for the synthetic samples (you still tick each confirmation)</button> : null}
      </section>
      <div className="xl-maps">
        {['a', 'b'].map((k) => (
          form[k] || !view.inspection || !view.inspection[k]
            ? <DocMapping key={k} docKey={k} run={view.run} inspection={view.inspection ? view.inspection[k] : null} form={form[k]} vocabulary={view.inspection.vocabulary} onChange={(next) => setForm((f) => ({ ...f, [k]: next }))} />
            : null
        ))}
      </div>
      {problem && <div className="rv-state rv-state--maroon" role="alert"><strong>{problem.title}.</strong> {problem.message}</div>}
      <div className="xl-actions">
        <button type="submit" className="db-btn rv-submit" disabled={busy || errors.length > 0}>{busy ? 'Reconciling…' : 'Reconcile the two workbooks'}</button>
        {errors.length > 0 && <p className="rv-note" aria-live="polite">{errors[0]}</p>}
      </div>
    </form>
  )
}

export function EvidenceViewer({ view, runId, api, baseUrl, initialSelected = null }) {
  const result = view.result
  const all = result.findings
  const [filter, setFilter] = useState({ category: 'ALL', query: '', status: 'ALL' })
  const [tab, setTab] = useState('findings')
  const [selectedId, setSelectedId] = useState(initialSelected || (all[0] ? all[0].finding_id : null))
  const [evidence, setEvidence] = useState({})
  const [evState, setEvState] = useState('idle')
  const [showSupporting, setShowSupporting] = useState(false)
  const [matched, setMatched] = useState(null)
  const [acks, setAcks] = useState(() => (typeof window === 'undefined' ? new Set() : readAcks(runId)))
  const shown = useMemo(() => filterFindings(all, filter), [all, filter])
  const counts = useMemo(() => categoryCounts(all), [all])
  const selected = all.find((f) => f.finding_id === selectedId) || null

  useEffect(() => {
    if (!selectedId || evidence[selectedId]) return undefined
    let cancelled = false
    setEvState('loading')
    api.getXlEvidence(runId, selectedId, { baseUrl }).then((r) => {
      if (cancelled) return
      if (r.state === 'ok') { setEvidence((e) => ({ ...e, [selectedId]: r.data })); setEvState('ok') } else setEvState('error')
    })
    return () => { cancelled = true }
  }, [api, baseUrl, runId, selectedId, evidence])

  useEffect(() => {
    if (tab !== 'matched' || matched) return
    setMatched({ state: 'loading' })
    api.getXlComparisons(runId, { status: 'MATCH', limit: 300 }, { baseUrl }).then(setMatched)
  }, [api, baseUrl, runId, tab, matched])

  const toggleAck = () => {
    const next = new Set(acks)
    if (next.has(selectedId)) next.delete(selectedId); else next.add(selectedId)
    setAcks(next)
    writeAcks(runId, next)
  }
  const open = (id) => { setSelectedId(id); setTab('findings'); setFilter((f) => ({ ...f, category: 'ALL', query: '', status: 'ALL' })) }

  return (
    <div className="xl-viewer">
      <DocumentStrip result={result} run={view.run} />
      <SummaryStrip result={result} />
      <div className="xl-toolbar">
        <div className="xl-tabs" role="tablist" aria-label="Views">
          {[['findings', `Discrepancies (${all.length})`], ['returns', 'Returns timeline'], ['matched', 'Matching values']].map(([id, label]) => (
            <button key={id} type="button" role="tab" aria-selected={tab === id} className={`lr-tab${tab === id ? ' is-active' : ''}`} onClick={() => setTab(id)}>{label}</button>
          ))}
        </div>
        <Exports runId={runId} baseUrl={baseUrl} />
      </div>
      {tab === 'findings' && (
        <div className="xl-main">
          <Navigator findings={shown} all={all} filter={filter} onFilter={setFilter} selectedId={selectedId} onSelect={setSelectedId} counts={counts} />
          <div className="xl-right">
            <FindingDetail finding={selected} result={result} acknowledged={acks.has(selectedId)} onAcknowledge={toggleAck} />
            {selected ? <SourcePanes evidence={evidence[selectedId] || null} result={result} showSupporting={showSupporting} onToggleSupporting={setShowSupporting} state={evState} /> : null}
          </div>
        </div>
      )}
      {tab === 'returns' && <ReturnsTimeline result={result} onSelect={open} />}
      {tab === 'matched' && <MatchedList read={matched} />}
      <p className="rv-note">Evidence check: {result.evidence_self_check.verified} of {result.evidence_self_check.checked} cell references confirmed by an independent re-read of both workbooks. Result digest <code>{result.content_digest.slice(0, 16)}…</code></p>
      <Limitations items={view.run.limitations} />
    </div>
  )
}

export default function ExcelRun({ api = DEFAULT_API, baseUrl = LOCAL_AGENT_URL }) {
  const { runId } = useParams()
  const navigate = useNavigate()
  const [read, setRead] = useState({ state: 'loading' })
  const [nonce, setNonce] = useState(0)

  useEffect(() => {
    let cancelled = false
    setRead({ state: 'loading' })
    api.getXlRun(runId, { baseUrl }).then((r) => { if (!cancelled) setRead(r) })
    return () => { cancelled = true }
  }, [api, baseUrl, runId, nonce])

  const remove = useCallback(async () => {
    await api.deleteXlRun(runId, { baseUrl })
    navigate('/dashboard/documents/local-agent/excel')
  }, [api, baseUrl, navigate, runId])

  const view = read.state === 'ok' ? { ...read.data, golden: null } : null
  const state = view ? view.run.state : null
  return (
    <div className="xl-page">
      <PageHead titleA="Excel" titleB="Trade Reconciliation" text="Local, deterministic reconciliation of two workbooks, with every figure traced to its cell." />
      <WorkflowSwitch active="excel" />
      <XlBanner />
      {read.state !== 'ok' && <LocalStateNotice read={read} />}
      {view && (
        <>
          <div className="xl-runbar">
            <span>Run <code>{view.run.run_id}</code> · {state.replace(/_/g, ' ')}</span>
            <span className="xl-runbar__actions"><Link to="/dashboard/documents/local-agent/excel">New reconciliation</Link><button type="button" className="rv-link" onClick={remove}>Delete this run and its files</button></span>
          </div>
          {state === 'inspection_failed' && (
            <Notice tone="maroon" title="A workbook was refused at intake." role="alert">
              {['a', 'b'].map((k) => { const d = view.run.documents[k]; return d.inspection.error ? ` ${d.label} (${d.display_name}): ${d.inspection.error.code} — ${d.inspection.error.message}.` : '' })}
            </Notice>
          )}
          {(state === 'awaiting_mapping' || state === 'mapping_refused') && view.inspection && (
            <GoldenLoader baseUrl={baseUrl} enabled={view.golden_mapping_available}>
              {(golden) => <MappingStep view={{ ...view, golden }} runId={runId} api={api} baseUrl={baseUrl} onDone={() => setNonce((n) => n + 1)} />}
            </GoldenLoader>
          )}
          {state === 'reconciling' && <Notice title="Reconciling…" />}
          {state === 'failed' && <Notice tone="maroon" title="The reconciliation failed." role="alert">{view.run.result.error ? view.run.result.error.message : ''}</Notice>}
          {state === 'completed' && view.result && <EvidenceViewer view={view} runId={runId} api={api} baseUrl={baseUrl} />}
          {state === 'completed' && !view.result && <Notice tone="maroon" title="The stored result failed its integrity check and is not shown." role="alert" />}
        </>
      )}
    </div>
  )
}

// The bundled tester confirmations come from the catalogue (only offered for the bundled synthetic samples).
function GoldenLoader({ baseUrl, enabled, children }) {
  const [golden, setGolden] = useState(null)
  useEffect(() => {
    if (!enabled || !baseUrl) return
    let cancelled = false
    getXlCatalog({ baseUrl }).then((r) => { if (!cancelled && r.state === 'ok') setGolden(r.data.golden_mapping) })
    return () => { cancelled = true }
  }, [baseUrl, enabled])
  return children(golden)
}
