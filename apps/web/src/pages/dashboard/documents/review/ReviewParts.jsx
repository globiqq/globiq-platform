import Icon from '../../../../components/common/Icon.jsx'
import { UNAVAILABLE_CAPABILITIES } from '../../../../config/review.js'
import { describeState, locationText, MACHINE_OUTCOME_LABEL, MAPPING_LABEL } from './reviewModel.js'

// ------------------------------------------------------------
// Presentational parts of the Review Workspace. Each takes an already resolved read
// ({ state, data }) so every state can be rendered and tested without a network.
// ------------------------------------------------------------

export function StateNotice({ read, children }) {
  const info = describeState(read.state)
  return (
    <div className={`rv-state rv-state--${info.tone}`} role="status" aria-live="polite">
      <strong>{info.title}</strong>
      {read.state !== 'ok' && <span> {info.message}</span>}
      {children}
    </div>
  )
}

const Badge = ({ tone, children }) => <span className={`rv-badge rv-badge--${tone}`}>{children}</span>

export const OwnerBadge = () => <Badge tone="owner">Backend record</Badge>
export const AdviceBadge = () => <Badge tone="advice">Machine advice, not a review result</Badge>

const value = (v) => (v === null || v === undefined || v === '' ? <span className="rv-missing">no value</span> : String(v))

export function ComparisonCard({ read, summary }) {
  const d = read.data
  return (
    <section className="rv-card rv-card--owner" aria-labelledby="rv-cmp-title">
      <header className="rv-card__head">
        <h3 id="rv-cmp-title">Backend comparison</h3>
        <OwnerBadge />
      </header>
      {read.state !== 'ok' ? (
        <StateNotice read={read} />
      ) : (
        <>
          <dl className="rv-facts">
            <div><dt>Outcome</dt><dd><strong>{d.comparison_outcome === 'MATCHED' ? 'Matched' : 'Potential discrepancy'}</strong> <span className="rv-note">computed by the Backend rule on human-reviewed values</span></dd></div>
            <div><dt>Freshness</dt><dd>{d.freshness} <span className="rv-note">checked when this was read; the Backend refuses to show a comparison that is out of date</span></dd></div>
            <div><dt>Reliance</dt><dd>{d.current_reliance} <span className="rv-note">not established: this outcome is not an approval and is not shown as safe to rely on</span></dd></div>
            <div><dt>Lot</dt><dd>{d.scope.lot_ref}</dd></div>
            <div><dt>Comparison</dt><dd><code>{d.comparison_id}</code></dd></div>
            <div><dt>Compared versions</dt><dd><code>{d.source_versions[0]}</code><br /><code>{d.source_versions[1]}</code></dd></div>
          </dl>
          <p className="rv-caution">A historical outcome describes the values that were compared. It does not mean the documents are approved, and it does not stay true if a document changes.</p>
          <table className="rv-table">
            <caption className="rv-sr">Differences recorded by the Backend comparison</caption>
            <thead><tr><th scope="col">Field</th><th scope="col">Invoice</th><th scope="col">Packing list</th><th scope="col">Unit</th></tr></thead>
            <tbody>
              {d.differences.length === 0 ? (
                <tr><td colSpan="4">No difference recorded for this lot.</td></tr>
              ) : d.differences.map((x) => (
                <tr key={x.field}><td>{x.field}</td><td>{value(x.invoice_value)}</td><td>{value(x.packing_list_value)}</td><td>{value(x.uom)}</td></tr>
              ))}
            </tbody>
          </table>
        </>
      )}
      {summary && summary.state === 'ok' && (
        <p className="rv-note">Lifecycle: {summary.data.comparison.execution_state}, freshness {summary.data.comparison.freshness}.</p>
      )}
      {summary && summary.state !== 'ok' && summary.state !== 'idle' && read.state === 'ok' && <StateNotice read={summary} />}
    </section>
  )
}

export function FindingCard({ read }) {
  const d = read.data
  return (
    <section className="rv-card rv-card--owner" aria-labelledby="rv-finding-title">
      <header className="rv-card__head"><h3 id="rv-finding-title">Backend finding</h3><OwnerBadge /></header>
      {read.state !== 'ok' ? <StateNotice read={read} /> : (
        <>
          <dl className="rv-facts">
            <div><dt>Finding</dt><dd><code>{d.finding_id}</code> (revision {d.revision})</dd></div>
            <div><dt>Field</dt><dd>{d.field}</dd></div>
            <div><dt>Status</dt><dd>{d.disposition === 'OPEN' ? 'Open' : String(d.disposition)}</dd></div>
          </dl>
          <p className="rv-caution">This finding is recorded as open. Closing or resolving findings is not available: it is blocked by policy and no control for it exists here.</p>
        </>
      )}
    </section>
  )
}

function VersionRow({ title, read }) {
  const d = read.data
  return (
    <li>
      <strong>{title}</strong>
      {read.state !== 'ok' ? <StateNotice read={read} /> : (
        <dl className="rv-facts rv-facts--tight">
          <div><dt>Version</dt><dd><code>{d.version_id}</code></dd></div>
          <div><dt>Provenance revision</dt><dd>{d.provenance_revision}</dd></div>
          <div><dt>Source evidence</dt><dd>{d.evidence_availability === 'AVAILABLE' ? 'Available to the Backend' : 'Unavailable'} <span className="rv-note">no preview is offered</span></dd></div>
          <div><dt>Observed</dt><dd>{d.observed_at}</dd></div>
        </dl>
      )}
    </li>
  )
}

export function VersionsCard({ invoice, packing, link }) {
  return (
    <section className="rv-card rv-card--owner" aria-labelledby="rv-versions-title">
      <header className="rv-card__head"><h3 id="rv-versions-title">Document versions and link</h3><OwnerBadge /></header>
      <ul className="rv-list">
        <VersionRow title="Invoice version" read={invoice} />
        <VersionRow title="Packing list version" read={packing} />
      </ul>
      <h4 className="rv-sub">Link between the two versions</h4>
      {link.state !== 'ok' ? <StateNotice read={link} /> : (
        <p>The Backend records a qualified link (revision {link.data.revision}) for exactly these two versions. <span className="rv-note">Synthetic test scope: this is not proof of a real shipment.</span></p>
      )}
    </section>
  )
}

export function AdvisoryNotConnected() {
  return (
    <div className="rv-state rv-state--gold" role="status">
      <strong>Stage 08 advice is not connected.</strong>{' '}
      The Backend does not yet store or serve Stage 08 advisory comparisons, so none can be shown from the Backend.
      Nothing on this page was produced by the machine comparison unless you load a file below.
    </div>
  )
}

export function AdvisoryView({ view, source }) {
  return (
    <div className="rv-advice-body">
      <p className="rv-caution">
        {source}. This is machine advice about extracted values. It is not a Backend comparison, not a finding, not a completed review and not an approval.
        The relationship between the two documents is <strong>not verified</strong> ({view.relationshipMode || 'unknown'}).
      </p>
      <dl className="rv-facts">
        <div><dt>Advisory</dt><dd><code>{view.advisoryId}</code></dd></div>
        <div><dt>Source comparison</dt><dd><code>{view.comparisonId}</code></dd></div>
        <div><dt>Machine run status</dt><dd>{view.overallStatus} <span className="rv-note">&ldquo;processed&rdquo; or &ldquo;compared&rdquo; describes the machine run, not approval</span></dd></div>
        <div><dt>Review needed by the machine</dt><dd>{view.reviewRequiredCount} of {view.findings.length} findings</dd></div>
        <div><dt>Backend binding</dt><dd>Not linked to any Backend document version</dd></div>
        <div><dt>Open decisions</dt><dd>{view.openDecisions.length ? view.openDecisions.join(', ') : 'none listed'}</dd></div>
      </dl>
      <ul className="rv-list rv-list--inline">
        {view.documents.map((d) => (
          <li key={d.role}><strong>{d.role}</strong>: {d.type || 'unknown type'} &middot; family mapping: {MAPPING_LABEL[d.familyStatus]} &middot; machine processing: {d.processing || 'unknown'}</li>
        ))}
      </ul>
      {view.findings.length === 0 ? (
        <p>Nothing was compared (the machine run did not produce findings).</p>
      ) : (
        <table className="rv-table">
          <caption className="rv-sr">Field-level machine findings</caption>
          <thead><tr><th scope="col">Field</th><th scope="col">First document</th><th scope="col">Second document</th><th scope="col">Machine result</th><th scope="col">Unit</th><th scope="col">Evidence</th></tr></thead>
          <tbody>
            {view.findings.map((f) => (
              <tr key={f.id} className={f.reviewRequired ? 'rv-row--attention' : undefined}>
                <th scope="row">{f.first.field}{f.second.field && f.second.field !== f.first.field ? <> / {f.second.field}</> : null}{f.item ? <span className="rv-note"> item {f.item}</span> : null}</th>
                <td>{f.first.present ? value(f.first.raw) : <span className="rv-missing">absent</span>}{f.first.state === 'ambiguous' && <span className="rv-flag">ambiguous</span>}</td>
                <td>{f.second.present ? value(f.second.raw) : <span className="rv-missing">absent</span>}{f.second.state === 'ambiguous' && <span className="rv-flag">ambiguous</span>}</td>
                <td>{f.outcome ? MACHINE_OUTCOME_LABEL[f.outcome] : 'Unrecognised'}{f.reasons.length ? <span className="rv-note"> {f.reasons.join(', ')}</span> : null}</td>
                <td>{f.units ? MAPPING_LABEL[f.units] : 'Not applicable'}{f.qualifiers.includes('UNITS_NOT_STATED') && <span className="rv-flag">no unit stated</span>}</td>
                <td>
                  {[f.first, f.second].map((x, i) => (
                    <div key={i}>{x.evidenceId ? <><code>{x.evidenceId}</code><br /><span className="rv-note">{locationText(x.location)}; identifier only, no preview</span></> : <span className="rv-missing">no evidence id</span>}</div>
                  ))}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  )
}

export function AdvisoryPanel({ preview, onFile, onClear }) {
  return (
    <section className="rv-card rv-card--advice" aria-labelledby="rv-advice-title">
      <header className="rv-card__head"><h3 id="rv-advice-title">Stage 08 machine advice</h3><AdviceBadge /></header>
      <AdvisoryNotConnected />
      <div className="rv-preview">
        <label htmlFor="rv-advisory-file" className="rv-label">Preview a Stage 09 advisory file (stays in your browser; nothing is uploaded, saved or sent to the Backend)</label>
        <input id="rv-advisory-file" type="file" accept="application/json,.json" onChange={onFile} />
        {preview.status === 'rejected' && (
          <div className="rv-state rv-state--maroon" role="alert">
            <strong>This file cannot be previewed.</strong>
            <ul>{preview.errors.map((e) => <li key={e}>{e}</li>)}</ul>
          </div>
        )}
        {preview.status === 'ready' && (
          <>
            <AdvisoryView view={preview.view} source={`Local preview of ${preview.name}, not read from the Backend`} />
            <button type="button" className="rv-link" onClick={onClear}>Remove this preview</button>
          </>
        )}
      </div>
    </section>
  )
}

export function LimitationsPanel() {
  return (
    <section className="rv-card" aria-labelledby="rv-limits-title">
      <header className="rv-card__head"><h3 id="rv-limits-title">Not available yet</h3></header>
      <p className="rv-note">These are shown so that nothing looks possible that is not. None of them is a button.</p>
      <ul className="rv-unavailable">
        {UNAVAILABLE_CAPABILITIES.map((c) => (
          <li key={c.id} aria-disabled="true"><Icon name="lock" size={18} /> <strong>{c.label}</strong><br /><span>{c.reason}</span></li>
        ))}
      </ul>
    </section>
  )
}

export function SelectorForm({ values, onChange, onSubmit, busy }) {
  const field = (key, label, hint) => (
    <div className="rv-field" key={key}>
      <label htmlFor={`rv-${key}`}>{label}</label>
      <input id={`rv-${key}`} name={key} value={values[key]} onChange={(e) => onChange(key, e.target.value)} autoComplete="off" spellCheck="false" aria-describedby={`rv-${key}-hint`} />
      <small id={`rv-${key}-hint`}>{hint}</small>
    </div>
  )
  return (
    <form className="rv-form" onSubmit={onSubmit} aria-label="Open a review by identifiers">
      <fieldset>
        <legend>Backend comparison</legend>
        {field('runId', 'Comparison run id', 'UUID')}
        {field('runRevision', 'Run revision', 'whole number, 1 or more')}
      </fieldset>
      <fieldset>
        <legend>Finding</legend>
        {field('findingId', 'Finding id', 'UUID')}
        {field('findingRevision', 'Finding revision', 'whole number, 1 or more')}
      </fieldset>
      <fieldset>
        <legend>Document versions and link</legend>
        {field('caseId', 'Trade case id', 'UUID')}
        {field('invoiceDocument', 'Invoice document id', 'UUID')}
        {field('invoiceVersion', 'Invoice version id', 'UUID')}
        {field('packingDocument', 'Packing list document id', 'UUID')}
        {field('packingVersion', 'Packing list version id', 'UUID')}
      </fieldset>
      <button type="submit" className="db-btn rv-submit" disabled={busy}>{busy ? 'Reading…' : 'Read from the Backend'}</button>
      <p className="rv-note">Only the parts you fill in are requested. Every request is read-only.</p>
    </form>
  )
}
