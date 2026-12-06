import { useState } from 'react'

import './local.css'

import { fileUrl } from '../../../../services/localAgentApi.js'
import {
  CATEGORY_LABEL, describeLocalState, displayValue, evidenceAvailability, FINDING_LABEL, OUTCOME_LABEL, reportLinks, STAGE_LABEL, STAGES,
} from './localModel.js'

// ------------------------------------------------------------
// Presentational parts of the LOCAL test run view. Each takes already resolved data so every state
// can be rendered and tested without a network. Local results are drawn with their own dotted edge
// and badge so they cannot be mistaken for Backend records or for a review result.
// ------------------------------------------------------------

export const LocalBadge = () => <span className="rv-badge rv-badge--local">Local test run · not a Backend record</span>
const none = (label = 'no value') => <span className="rv-missing">{label}</span>
const val = (v, label) => (displayValue(v) === null ? none(label) : displayValue(v))

export function LocalStateNotice({ read, children }) {
  const info = describeLocalState(read.state)
  return (
    <div className={`rv-state rv-state--${info.tone}`} role="status" aria-live="polite">
      <strong>{info.title}</strong>
      {read.state !== 'ok' && <span> {read.error && read.error.message ? read.error.message : info.message}</span>}
      {children}
    </div>
  )
}

export function LocalBanner() {
  return (
    <div className="rv-banner rv-banner--local" role="note">
      <strong>Local synthetic test.</strong> Run on this computer with the existing NLP and comparison code. Use only synthetic or test documents.
      Nothing here is sent to the Backend, nothing is an approval, and the relationship between the two documents is a declaration you made, not a verified fact.
    </div>
  )
}

export function StageTable({ documents }) {
  return (
    <table className="rv-table rv-stagetable">
      <caption className="rv-sr">Processing status of the seven stages for each document</caption>
      <thead><tr><th scope="col">Stage</th>{documents.map((d) => <th scope="col" key={d.role}>{d.role === 'first' ? 'First document' : 'Second document'}</th>)}</tr></thead>
      <tbody>
        {STAGES.map((stage) => (
          <tr key={stage}>
            <th scope="row">{STAGE_LABEL[stage]}</th>
            {documents.map((d) => {
              const s = d.stages.find((x) => x.stage === stage)
              return <td key={d.role}><span className={`rv-pill rv-pill--${s.tone}`}>{s.status}</span>{s.error ? <span className="rv-note"> {s.error.type}</span> : null}</td>
            })}
          </tr>
        ))}
      </tbody>
    </table>
  )
}

export function DocumentCard({ doc }) {
  const o = doc.output
  return (
    <section className="rv-card rv-card--local" aria-label={`${doc.role} document`}>
      <header className="rv-card__head"><h3>{doc.role === 'first' ? 'First document' : 'Second document'}</h3><LocalBadge /></header>
      <dl className="rv-facts rv-facts--tight">
        <div><dt>Label</dt><dd>{doc.label} <span className="rv-note">{doc.sourceKind === 'sample' ? 'bundled synthetic sample' : 'uploaded by you; declared synthetic by you'}</span></dd></div>
        <div><dt>SHA-256</dt><dd><code>{doc.sha256}</code></dd></div>
        <div><dt>Document id</dt><dd>{doc.documentId ? <code>{doc.documentId}</code> : none('not produced')}</dd></div>
        <div><dt>Processing</dt><dd>{doc.processingState}{doc.failedStage ? <> · failed at <strong>{doc.failedStage}</strong></> : null}{doc.error ? <span className="rv-note"> ({doc.error.type}: {doc.error.message})</span> : null}</dd></div>
        {o && (
          <>
            <div><dt>Output</dt><dd><strong>{o.outcome}</strong> <span className="rv-note">processing only: not approved, not commercially correct, not human-reviewed</span></dd></div>
            <div><dt>Document type</dt><dd>{o.documentType ? o.documentType : none('unresolved')} <span className="rv-note">({o.typeStatus}; {o.method})</span></dd></div>
            <div><dt>Classifier score</dt><dd>{val(o.score)} against the threshold {val(o.threshold)} <span className="rv-note">uncalibrated: not a probability of correctness; below the threshold the type stays unresolved</span></dd></div>
            <div><dt>Output id</dt><dd><code>{o.outputId}</code></dd></div>
            <div><dt>Values found</dt><dd>{o.candidates} candidates · extraction {Object.entries(o.byExtractionState).map(([k, n]) => `${k} ${n}`).join(', ') || 'none'} · evidence {Object.entries(o.byEvidenceStatus).map(([k, n]) => `${k} ${n}`).join(', ') || 'none'}</dd></div>
            {o.needsAttention.length > 0 && <div><dt>Needs attention</dt><dd>{o.needsAttention.length} value(s) flagged by the pipeline (for example an ambiguous currency)</dd></div>}
          </>
        )}
      </dl>
      {o && o.issues.length > 0 && (
        <ul className="rv-list rv-list--inline">
          {o.issues.map((i, n) => <li key={`${i.code}-${n}`}><span className={`rv-flag rv-flag--${i.severity === 'info' ? 'neutral' : 'gold'}`}>{i.severity}</span> <code>{i.code}</code> <span className="rv-note">{i.stage}: {i.detail}</span></li>)}
        </ul>
      )}
      {!o && <p className="rv-caution">No Output result exists for this document. Nothing was manufactured in its place.</p>}
    </section>
  )
}

export function RelationshipCard({ view }) {
  const r = view.relationship
  return (
    <section className="rv-card rv-card--local" aria-labelledby="lr-rel-title">
      <header className="rv-card__head"><h3 id="lr-rel-title">Relationship between the documents</h3><LocalBadge /></header>
      {!r ? <p>No relationship was evaluated because the comparison did not run.</p> : (
        <>
          <dl className="rv-facts rv-facts--tight">
            <div><dt>Status</dt><dd><strong>{r.label}</strong></dd></div>
            <div><dt>Independently verified</dt><dd>{r.verified ? 'yes' : 'No'} <span className="rv-note">a declared relationship is a test assumption, never verification</span></dd></div>
            <div><dt>Basis</dt><dd>{r.basis}</dd></div>
          </dl>
          <ul className="rv-list rv-list--inline">{r.caveats.map((c) => <li key={c} className="rv-note">{c}</li>)}</ul>
        </>
      )}
      {view.request && view.request.relationship === 'unresolved' && <p className="rv-caution">You did not declare a relationship, so the engine will not compare the documents: it never links documents by looking at their contents.</p>}
    </section>
  )
}

export function ComparisonCard({ view }) {
  const c = view.comparison
  const label = c.category ? (CATEGORY_LABEL[c.category] || c.category) : null
  return (
    <section className="rv-card rv-card--local" aria-labelledby="lr-cmp-title">
      <header className="rv-card__head"><h3 id="lr-cmp-title">Stage 08 comparison</h3><LocalBadge /></header>
      <dl className="rv-facts rv-facts--tight">
        <div><dt>Run outcome</dt><dd><strong>{view.outcome ? (OUTCOME_LABEL[view.outcome.code] || view.outcome.code) : 'In progress'}</strong>{view.outcome ? <span className="rv-note"> {view.outcome.message}</span> : null}</dd></div>
        <div><dt>Comparison</dt><dd>{c.state}{c.comparisonId ? <> · <code>{c.comparisonId}</code></> : null}</dd></div>
        {c.pair && <div><dt>Pair</dt><dd>{c.pair.label} <span className="rv-note">({c.pair.types.join(' ↔ ')})</span></dd></div>}
        {label && <div><dt>Result</dt><dd><strong>{label}</strong> <span className="rv-note">machine advice about extracted values, not an approval</span></dd></div>}
        {c.statement && <div><dt>Statement</dt><dd>{c.statement}</dd></div>}
        {c.humanReviewNeeded !== null && <div><dt>Human review</dt><dd>{c.humanReviewNeeded ? 'The engine asks for a human look.' : 'Not requested by the engine (this is not a review).'}</dd></div>}
        {c.counts && <div><dt>Findings</dt><dd>{Object.entries(c.counts).filter(([, n]) => n > 0).map(([k, n]) => `${k} ${n}`).join(' · ') || 'none'}</dd></div>}
      </dl>
      {c.state === 'refused' && c.refusalCodes.length > 0 && (
        <div className="rv-state rv-state--gold" role="status"><strong>Refused:</strong> {c.refusalCodes.join(', ')}. No field was compared and no result category exists.</div>
      )}
      {c.state === 'error' && <div className="rv-state rv-state--maroon" role="alert"><strong>Comparison error.</strong> {c.detail}</div>}
      {c.state === 'not_run' && <div className="rv-state rv-state--gold" role="status"><strong>Not run.</strong> {c.detail || 'The comparison has not run yet.'}</div>}
      {c.unresolved.length > 0 && (
        <>
          <h4 className="rv-sub">Unresolved issues and reasons for manual review</h4>
          <ul className="rv-list rv-list--inline">{c.unresolved.map((u, n) => <li key={`${u.code}-${u.rule_id}-${n}`}><code>{u.code}</code> <span className="rv-flag">{u.severity}</span> <span className="rv-note">{u.rule_id ? `${u.rule_id}${u.item_key ? ` · ${u.item_key}` : ''}: ` : ''}{u.detail}</span></li>)}</ul>
        </>
      )}
    </section>
  )
}

function Side({ s }) {
  return (
    <td>
      <div className="rv-note">{s.documentType ? `${s.documentType} (${s.inputRole})` : s.inputRole} · {s.field || 'no field'}</div>
      {s.present ? (
        <dl className="lr-values">
          <div><dt>raw</dt><dd>{val(s.raw, 'none')}</dd></div>
          <div><dt>interpreted</dt><dd>{val(s.interpreted, 'none')}</dd></div>
          <div><dt>normalized</dt><dd>{val(s.normalized, 'none')}</dd></div>
        </dl>
      ) : <div><span className="rv-missing">absent</span>{s.absenceReason ? <span className="rv-note"> ({s.absenceReason})</span> : null}</div>}
      {s.extractionState && s.extractionState !== 'extracted' && <span className="rv-flag">{s.extractionState}</span>}
      {s.interpretationStatus === 'ambiguous' && <span className="rv-flag">interpretation ambiguous</span>}
    </td>
  )
}

function EvidenceCell({ findingSide }) {
  const s = findingSide
  return (
    <div className="lr-evidence">
      {s.evidenceId ? <code>{s.evidenceId}</code> : <span className="rv-missing">no evidence id</span>}
      <div className="rv-note">{s.evidenceStatus || 'no status'}{s.evidenceId ? ` · ${s.locationText}` : ''}{s.trust ? ` · trust: ${s.trust}` : ''}</div>
      {s.trustReasons.length > 0 && <div className="rv-note">{s.trustReasons.join(', ')}</div>}
    </div>
  )
}

export function FindingsTable({ findings, comparisonState }) {
  if (findings.length === 0) {
    return (
      <section className="rv-card rv-card--local" aria-labelledby="lr-find-title">
        <header className="rv-card__head"><h3 id="lr-find-title">Field-level findings</h3><LocalBadge /></header>
        <p>{comparisonState === 'compared' ? 'The engine reported no findings.' : 'Nothing was compared, so there are no findings.'}</p>
      </section>
    )
  }
  return (
    <section className="rv-card rv-card--local" aria-labelledby="lr-find-title">
      <header className="rv-card__head"><h3 id="lr-find-title">Field-level findings</h3><LocalBadge /></header>
      <p className="rv-note">Machine findings about extracted values. They are not Backend findings and cannot be closed or approved here.</p>
      <table className="rv-table lr-findings">
        <caption className="rv-sr">Field-level machine findings with raw, interpreted and normalized values and evidence</caption>
        <thead><tr><th scope="col">Check</th><th scope="col">Machine result</th><th scope="col">Document A</th><th scope="col">Document B</th><th scope="col">Evidence A</th><th scope="col">Evidence B</th></tr></thead>
        <tbody>
          {findings.map((f) => (
            <tr key={f.id} className={f.attention ? 'rv-row--attention' : undefined}>
              <th scope="row"><code>{f.rule}</code>{f.item ? <span className="rv-note"> item {f.item}</span> : null}<div className="rv-note">{f.check}</div></th>
              <td>
                <strong>{f.outcome ? FINDING_LABEL[f.outcome] : 'Unrecognised'}</strong>
                {f.reasons.length > 0 && <div className="rv-note">{f.reasons.join(', ')}</div>}
                {f.qualifiers.includes('UNITS_NOT_STATED') && <span className="rv-flag">no unit stated</span>}
                {f.explanation && <div className="rv-note">{f.explanation}</div>}
              </td>
              <Side s={f.A} />
              <Side s={f.B} />
              <td><EvidenceCell findingSide={f.A} /></td>
              <td><EvidenceCell findingSide={f.B} /></td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  )
}

export function EvidenceViewer({ view, baseUrl }) {
  const [role, setRole] = useState('first')
  const [mode, setMode] = useState('source')
  const avail = evidenceAvailability(view, role)
  const sourceUrl = fileUrl(view.runId, `${role}.source.pdf`, { baseUrl })
  const reportUrl = fileUrl(view.runId, `${role}.evidence_report.html`, { baseUrl })
  const annotatedUrl = fileUrl(view.runId, `${role}.evidence_annotated.pdf`, { baseUrl })
  const shown = mode === 'source' ? (avail.source && sourceUrl) : mode === 'annotated' ? (avail.annotated && annotatedUrl) : (avail.report && reportUrl)
  return (
    <section className="rv-card rv-card--local" aria-labelledby="lr-view-title">
      <header className="rv-card__head"><h3 id="lr-view-title">Source documents and evidence</h3><LocalBadge /></header>
      <div className="lr-toolbar" role="group" aria-label="Choose what to view">
        {['first', 'second'].map((r) => <button key={r} type="button" className={`lr-tab${role === r ? ' is-active' : ''}`} aria-pressed={role === r} onClick={() => setRole(r)}>{r === 'first' ? 'First document' : 'Second document'}</button>)}
        <span className="lr-sep" aria-hidden="true">|</span>
        {[['source', 'Original PDF'], ['annotated', 'PDF with evidence boxes'], ['report', 'Stage 06 evidence report']].map(([m, label]) => (
          <button key={m} type="button" className={`lr-tab${mode === m ? ' is-active' : ''}`} aria-pressed={mode === m} onClick={() => setMode(m)}>{label}</button>
        ))}
      </div>
      {!avail.annotated && <div className="rv-state rv-state--gold" role="status"><strong>Source highlighting is unavailable for this document.</strong> The evidence identifiers, pages and block locations are still listed in the findings table. No highlight is drawn where none exists.</div>}
      {shown ? (
        <>
          <iframe className="lr-frame" title={`${role} document: ${mode}`} src={shown} {...(mode === 'report' ? { sandbox: '' } : {})} loading="lazy" referrerPolicy="no-referrer" />
          <p className="rv-note"><a href={shown} target="_blank" rel="noopener noreferrer">Open in a new tab</a>. Boxes are block-level: they mark the text block that contains a value, not the value itself, and they support a location only. They do not mean the value is correct.</p>
        </>
      ) : <div className="rv-state rv-state--gold" role="status"><strong>Not available.</strong> This file does not exist for this run, so nothing is shown in its place.</div>}
    </section>
  )
}

export function ReportsCard({ view, baseUrl }) {
  const links = reportLinks(view)
  return (
    <section className="rv-card rv-card--local" aria-labelledby="lr-rep-title">
      <header className="rv-card__head"><h3 id="lr-rep-title">Reports</h3><LocalBadge /></header>
      {links.length === 0 ? <p className="rv-note">No report exists yet. It is written when the run finishes.</p> : (
        <ul className="rv-list rv-list--inline">
          {links.map((l) => <li key={l.key}><a href={fileUrl(view.runId, l.key, { baseUrl })} target="_blank" rel="noopener noreferrer">{l.label}</a></li>)}
        </ul>
      )}
      {view.report && view.report.content_digest && <p className="rv-note">Reproducibility digest <code>{view.report.content_digest}</code>. The same two PDFs and the same declaration give the same digest.</p>}
      {view.advisory.state === 'not_built' && view.advisory.errors.length > 0 && <div className="rv-state rv-state--gold" role="status"><strong>No Stage 09 advisory.</strong> {view.advisory.errors.map((e) => e.code).join(', ')}</div>}
    </section>
  )
}

export function LocalLimitations({ limitations }) {
  return (
    <section className="rv-card" aria-labelledby="lr-lim-title">
      <header className="rv-card__head"><h3 id="lr-lim-title">Limitations of this local run</h3></header>
      <ul className="rv-list">{limitations.map((t) => <li key={t} className="rv-note">{t}</li>)}</ul>
    </section>
  )
}

export function RunProgress({ view }) {
  return (
    <div className="rv-state rv-state--neutral" role="status" aria-live="polite">
      <strong>{view.state === 'queued' ? 'Waiting to start' : 'Processing'}</strong> the two documents through the seven NLP stages, then the comparison. This usually takes a few seconds per document.
    </div>
  )
}

export function LocalRunView({ view, baseUrl }) {
  const done = view.state === 'completed' || view.state === 'failed'
  return (
    <div className="lr-run" data-run-state={view.state}>
      <LocalBanner />
      <dl className="rv-facts">
        <div><dt>Local run</dt><dd><code>{view.runId}</code> <span className="rv-note">temporary; deleted automatically</span></dd></div>
        <div><dt>State</dt><dd>{view.state}</dd></div>
      </dl>
      {!done && <RunProgress view={view} />}
      <div className="lr-docs">{view.documents.map((d) => <DocumentCard key={d.role} doc={d} />)}</div>
      <section className="rv-card rv-card--local" aria-labelledby="lr-stage-title">
        <header className="rv-card__head"><h3 id="lr-stage-title">Processing status per document</h3><LocalBadge /></header>
        <StageTable documents={view.documents} />
        <p className="rv-note">Statuses are the stages’ own words, unmodified. “not_run” means a stage did not run because an earlier one stopped. “processed” never means approved.</p>
      </section>
      {done && <ComparisonCard view={view} />}
      {done && <RelationshipCard view={view} />}
      {done && <FindingsTable findings={view.findings} comparisonState={view.comparison.state} />}
      {done && <EvidenceViewer view={view} baseUrl={baseUrl} />}
      {done && <ReportsCard view={view} baseUrl={baseUrl} />}
      <LocalLimitations limitations={view.limitations} />
    </div>
  )
}
