import { useEffect, useRef } from 'react'

import { xlFileUrl } from '../../../../services/excelAgentApi.js'
import {
  CATEGORIES, cellOf, cellsText, CATEGORY_LABEL, dateText, explanationGroups, financialConclusionText, financialView, findingRow, gridRows, hasKnownReason,
  highlightMap, IDENTITY_STATUS, identityText, measureText, REASON_LABEL, returnsTimeline, short, STATUS_LABEL, summaryTiles, unverifiedRefs,
} from './xlModel.js'

// ------------------------------------------------------------
// Presentational parts of the Excel evidence viewer. Every part takes resolved data, so each state can be
// rendered and tested without a network. Local results carry the local badge; nothing here approves anything.
// ------------------------------------------------------------

export const XlBadge = () => <span className="rv-badge rv-badge--local">Local test run · not a Backend record</span>

export { default as WorkflowSwitch } from './WorkflowSwitch.jsx'

export function XlBanner() {
  return (
    <div className="rv-banner rv-banner--local" role="note">
      <strong>Local synthetic test.</strong> Two workbooks are reconciled on this computer by a deterministic, rule-based engine (no AI model). Use only synthetic or test workbooks.
      Nothing is sent to the Backend, nothing is approved or settled, and every figure links to the exact cell it came from.
    </div>
  )
}

export function Notice({ tone = 'neutral', title, children, role = 'status' }) {
  return <div className={`rv-state rv-state--${tone}`} role={role}><strong>{title}</strong>{children ? <span> {children}</span> : null}</div>
}

// ---------------------------------------------------------------- documents
export function DocumentStrip({ result, run }) {
  return (
    <section className="xl-docs" aria-label="The two workbooks">
      {['a', 'b'].map((k) => {
        const d = result.documents[k]
        const id = identityText(d)
        return (
          <article key={k} className={`xl-doc xl-doc--${k}`} aria-label={d.label}>
            <header className="xl-doc__head"><span className="xl-doc__tag">{k.toUpperCase()}</span><div><h3>{d.display_name}</h3><p className="rv-note">{d.label} · file name is a label only</p></div></header>
            <dl className="xl-kv">
              <div><dt>Company</dt><dd>{id.text} <span className={`xl-chip xl-chip--${id.status === 'UNRESOLVED' ? 'neutral' : id.status === 'USER_CONFIRMED_FROM_SOURCE' ? 'green' : 'gold'}`}>{IDENTITY_STATUS[id.status] || id.status}</span></dd></div>
              <div><dt>Role</dt><dd>{d.identity.company_role === 'UNRESOLVED' ? <span className="rv-missing">unresolved</span> : d.identity.company_role.toLowerCase()}</dd></div>
              <div><dt>Worksheet</dt><dd>{d.sheet} · header row {d.header_row} · {d.rows.data_rows} data rows</dd></div>
              <div><dt>Layout</dt><dd>{d.document_type.type ? `${d.document_type.label}` : <span className="rv-missing">unresolved</span>}</dd></div>
              <div><dt>Currency / unit</dt><dd>{d.currency.code || <span className="rv-missing">currency unresolved</span>} · {d.unit_of_measure.code || <span className="rv-missing">unit unresolved</span>}</dd></div>
              <div><dt>SHA-256</dt><dd><code title={d.sha256}>{short(d.sha256)}</code></dd></div>
            </dl>
            {run && run.documents[k].sha256 !== d.sha256 && <Notice tone="maroon" title="Digest mismatch.">The stored workbook does not match the result.</Notice>}
          </article>
        )
      })}
    </section>
  )
}

// ---------------------------------------------------------------- summary
export function SummaryStrip({ result }) {
  const tiles = summaryTiles(result)
  const fin = financialView(result)
  return (
    <section className="xl-summary" aria-labelledby="xl-summary-title">
      <h3 id="xl-summary-title" className="rv-sr">Discrepancy summary</h3>
      <div className="xl-tiles">
        {tiles.map((t) => (
          <div key={t.key} className={`xl-tile xl-tile--${t.tone}`} data-key={t.key}>
            <span className="xl-tile__value">{t.value ?? '–'}</span><span className="xl-tile__label">{t.label}</span>
          </div>
        ))}
      </div>
      <div className={`xl-fin${fin.shown ? '' : ' xl-fin--withheld'}`} aria-label="Financial totals">
        {fin.shown ? (
          <>
            <p className="xl-fin__title">Observed differences in recorded amounts · {fin.currency} <span className="xl-chip xl-chip--gold">declared by the tester</span></p>
            <table className="xl-fin__table"><thead><tr><th scope="col">Amount</th><th scope="col">B higher than A</th><th scope="col">B lower than A</th></tr></thead>
              <tbody>{fin.fields.map((f) => (
                <tr key={f.rule_id}><th scope="row">{f.label}</th>
                  {f.compared ? <><td className="xl-pos">{f.positive} <small>({f.positive_count})</small></td><td className="xl-neg">{f.negative} <small>({f.negative_count})</small></td></> : <td colSpan={2} className="rv-missing">{f.note}</td>}
                </tr>))}</tbody></table>
            <p className="rv-note">Shown separately, never netted. Not a settlement or approved amount.</p>
          </>
        ) : <p><strong>Financial totals withheld.</strong> {fin.message}</p>}
      </div>
    </section>
  )
}

// ---------------------------------------------------------------- navigator
export function Navigator({ findings, all, filter, onFilter, selectedId, onSelect, counts }) {
  return (
    <section className="xl-nav" aria-labelledby="xl-nav-title">
      <h3 id="xl-nav-title" className="xl-h">Findings <span className="rv-note">({findings.length} of {all.length})</span></h3>
      <div className="xl-cats" role="group" aria-label="Filter by category">
        <button type="button" className={`xl-cat${filter.category === 'ALL' ? ' is-active' : ''}`} aria-pressed={filter.category === 'ALL'} onClick={() => onFilter({ ...filter, category: 'ALL' })}>All <b>{all.length}</b></button>
        {CATEGORIES.filter((c) => counts[c.id]).map((c) => (
          <button key={c.id} type="button" className={`xl-cat xl-cat--${c.tone}${filter.category === c.id ? ' is-active' : ''}`} aria-pressed={filter.category === c.id} onClick={() => onFilter({ ...filter, category: c.id })}>{c.label} <b>{counts[c.id]}</b></button>
        ))}
      </div>
      <div className="xl-navtools">
        <label className="rv-sr" htmlFor="xl-search">Search findings</label>
        <input id="xl-search" type="search" placeholder="Search item code, description, cell…" value={filter.query} onChange={(e) => onFilter({ ...filter, query: e.target.value })} />
        <label className="rv-sr" htmlFor="xl-status">Status</label>
        <select id="xl-status" value={filter.status} onChange={(e) => onFilter({ ...filter, status: e.target.value })}>
          <option value="ALL">All statuses</option>
          {['MISMATCH', 'MISSING', 'AMBIGUOUS', 'NOT_COMPARABLE', 'REQUIRES_REVIEW'].map((s) => <option key={s} value={s}>{STATUS_LABEL[s]}</option>)}
        </select>
      </div>
      {findings.length === 0 ? <p className="rv-note">No finding matches this filter.</p> : (
        <ul className="xl-list" aria-label="Findings">
          {findings.map((f) => {
            const r = findingRow(f)
            return (
              <li key={r.id}>
                <button type="button" className={`xl-item${selectedId === r.id ? ' is-selected' : ''}`} aria-current={selectedId === r.id ? 'true' : undefined} onClick={() => onSelect(r.id)} data-finding={r.id}>
                  <span className={`xl-dot xl-dot--${r.tone}`} aria-hidden="true" />
                  <span className="xl-item__main"><span className="xl-item__key">{r.itemKey || r.field || r.id}</span><span className="xl-item__desc">{r.description || r.categoryLabel}</span></span>
                  <span className="xl-item__vals">{r.difference ? <span className={`xl-diff ${String(r.difference).startsWith('-') ? 'xl-neg' : 'xl-pos'}`}>{r.difference}</span> : <span className={`xl-status xl-status--${r.status}`}>{r.statusLabel}</span>}<small>{r.field}</small></span>
                </button>
              </li>
            )
          })}
        </ul>
      )}
    </section>
  )
}

// ---------------------------------------------------------------- finding detail
function SideValue({ label, side, docName, doc }) {
  const present = side && side.state !== 'NOT_AVAILABLE'
  return (
    <div className={`xl-val xl-val--${label.toLowerCase()}`}>
      <span className="xl-val__label">Document {label}{docName ? <small> · {docName}</small> : null}</span>
      {present ? (
        <>
          <span className="xl-val__num">{side.normalized ?? <span className="rv-missing">{String(side.state).toLowerCase().replace(/_/g, ' ')}</span>}</span>
          <span className="xl-val__meta">{cellsText(side) || <span className="rv-missing">no source cell</span>}{side.raw !== null && side.raw !== undefined && side.raw !== side.normalized ? <> · raw <code>{String(side.raw)}</code></> : null}</span>
          {side.candidates ? <span className="xl-val__meta">possible values: {side.candidates.join(' or ')}</span> : null}
          {(side.notes || []).length ? <span className="xl-val__meta">{side.notes.join('; ').toLowerCase().replace(/_/g, ' ')}</span> : null}
        </>
      ) : <span className="xl-val__num rv-missing">{side ? 'not available in this workbook' : `not present in ${doc}`}</span>}
    </div>
  )
}

export function ComparePanel({ finding, result }) {
  const v = finding.values || {}
  const diff = finding.difference
  return (
    <div className="xl-compare" aria-label="Values from both workbooks">
      <SideValue label="A" side={v.a} docName={result.documents.a.display_name} doc="Document A" />
      <div className="xl-delta" aria-label="Difference">
        <span className="xl-val__label">Difference (B − A)</span>
        {diff ? <span className={`xl-delta__num ${String(diff.signed).startsWith('-') ? 'xl-neg' : 'xl-pos'}`}>{diff.signed}</span> : <span className="xl-delta__num rv-missing">not computed</span>}
        <span className="xl-val__meta">{diff ? diff.expression : STATUS_LABEL[finding.status]}</span>
      </div>
      <SideValue label="B" side={v.b} docName={result.documents.b.display_name} doc="Document B" />
    </div>
  )
}

export function Explanations({ finding }) {
  const groups = explanationGroups(finding)
  return (
    <section className="xl-expl" aria-label="Explanation">
      <h4 className="xl-h4">Explanation</h4>
      <ul className="xl-expl__list">
        {groups.map((e) => (
          <li key={e.key} className={`xl-ex xl-ex--${e.meta.css}`} data-type={e.type}>
            <span className={`xl-extag xl-extag--${e.meta.css}`}>{e.type}</span>
            <span className="xl-ex__label">{e.meta.label}<small> · {e.meta.hint}</small></span>
            <p>{e.text}</p>
            {e.related_finding ? <small className="rv-note">Related finding {e.related_finding}</small> : null}
          </li>
        ))}
      </ul>
      {finding.status === 'MISMATCH' && !hasKnownReason(finding) && !groups.some((g) => g.type === 'UNKNOWN_REASON') ? <p className="rv-note">No reason is recorded and no deterministic explanation was found.</p> : null}
    </section>
  )
}

export function CalculationBreakdown({ finding }) {
  const c = finding.calculation
  if (!c) return null
  return (
    <details className="xl-calc">
      <summary>Calculation breakdown · rule <code>{c.rule}</code></summary>
      <dl className="xl-kv">
        <div><dt>Rule / formula</dt><dd>{c.formula}</dd></div>
        <div><dt>Direction</dt><dd>{c.direction === 'B_MINUS_A' ? 'B − A (positive: B records more)' : c.direction || '–'}</dd></div>
        <div><dt>Source cells</dt><dd><ul className="xl-inputs">{(c.inputs || []).map((i, n) => <li key={n}><code>{i.doc ? i.doc.toUpperCase() + ' ' : ''}{i.sheet ? `${i.sheet}!` : ''}{i.cell}</code> = <code>{i.raw === '' ? '(empty)' : i.raw}</code>{i.formula ? <> · stored formula <code>{i.formula}</code></> : null}</li>)}</ul></dd></div>
        {c.steps && c.steps.length ? <div><dt>Steps</dt><dd><ol className="xl-steps">{c.steps.map((s, n) => <li key={n}><code>{s}</code></li>)}</ol></dd></div> : null}
        <div><dt>Result</dt><dd>{c.result ?? <span className="rv-missing">no numeric result</span>}</dd></div>
        <div><dt>Assumptions</dt><dd>{c.assumptions && c.assumptions.length ? <ul>{c.assumptions.map((a, n) => <li key={n} className="xl-assume">{a}</li>)}</ul> : <span className="rv-note">none</span>}</dd></div>
        <div><dt>Not supported</dt><dd>{c.unsupported && c.unsupported.length ? <ul>{c.unsupported.map((a, n) => <li key={n} className="xl-unsupported">{a}</li>)}</ul> : <span className="rv-note">none</span>}</dd></div>
      </dl>
    </details>
  )
}

export function ReviewActions({ acknowledged, onAcknowledge }) {
  return (
    <div className="xl-review" aria-label="Review">
      <button type="button" className={`xl-ack${acknowledged ? ' is-on' : ''}`} aria-pressed={acknowledged} onClick={onAcknowledge}>
        {acknowledged ? '✓ Review need acknowledged (local, visual only)' : 'Acknowledge that this needs review'}
      </button>
      <div className="xl-unavail" role="group" aria-label="Unavailable actions">
        {['Approve', 'Reject', 'Close finding', 'Settle'].map((a) => <button key={a} type="button" disabled aria-disabled="true" title="Unavailable: no approved Backend service">{a}</button>)}
        <span className="rv-note">Unavailable: no approved Backend service exists for these actions. Nothing is recorded.</span>
      </div>
    </div>
  )
}

export function FindingDetail({ finding, result, acknowledged, onAcknowledge }) {
  if (!finding) return <Notice title="No finding selected.">Choose a finding on the left.</Notice>
  const item = finding.item || {}
  const desc = item.description || {}
  const measure = measureText(finding.measure)
  const fc = financialConclusionText(finding.financial_conclusion)
  return (
    <article className="xl-detail" aria-labelledby="xl-detail-title">
      <header className="xl-detail__head">
        <div>
          <p className="xl-eyebrow">{finding.finding_id} · {CATEGORY_LABEL[finding.category]}</p>
          <h3 id="xl-detail-title">{item.key ? <code className="xl-code">{item.key}</code> : 'Workbook-level finding'} {finding.label ? <span className="xl-detail__field">{finding.label}</span> : null}</h3>
          {(desc.a || desc.b) ? <p className="xl-detail__desc">{desc.a ? <>A: {desc.a}</> : null}{desc.a && desc.b ? ' · ' : ''}{desc.b ? <>B: {desc.b}</> : null}</p> : null}
        </div>
        <div className="xl-detail__badges">
          <span className={`xl-status xl-status--${finding.status}`}>{STATUS_LABEL[finding.status]}</span>
          {finding.review_required ? <span className="xl-chip xl-chip--maroon">Review required</span> : null}
          <span className="xl-chip xl-chip--neutral" title="Deterministic rule">{finding.rule_id}</span>
        </div>
      </header>
      <ComparePanel finding={finding} result={result} />
      {measure ? <p className="xl-measure">{measure}</p> : null}
      {fc ? <p className={`xl-fc${finding.financial_conclusion === 'WITHHELD_CURRENCY_UNRESOLVED' ? ' xl-fc--withheld' : ''}`}>{fc}</p> : null}
      <Explanations finding={finding} />
      <CalculationBreakdown finding={finding} />
      <ReviewActions acknowledged={acknowledged} onAcknowledge={onAcknowledge} />
    </article>
  )
}

// ---------------------------------------------------------------- source grids
export function SourceGrid({ label, docMeta, evidenceDoc, showSupporting }) {
  const scroller = useRef(null)
  const hl = highlightMap(evidenceDoc, { showSupporting })
  useEffect(() => {
    const el = scroller.current && scroller.current.querySelector('.xl-cell--mismatch')
    if (el && el.scrollIntoView) el.scrollIntoView({ block: 'nearest', inline: 'center' })
  }, [evidenceDoc])
  const head = (
    <header className="xl-pane__head">
      <span className={`xl-doc__tag xl-doc__tag--${label.toLowerCase()}`}>{label}</span>
      <div><strong>{docMeta.display_name}</strong><small>{identityText(docMeta).text} · sheet <code>{docMeta.sheet}</code></small></div>
    </header>
  )
  if (!evidenceDoc) return <section className="xl-pane" aria-label={`Source ${label}`}>{head}<Notice title="Loading source cells…" /></section>
  if (evidenceDoc.status === 'NO_LOCATION') return <section className="xl-pane" aria-label={`Source ${label}`}>{head}<Notice title="No source location in this workbook.">{evidenceDoc.reason}</Notice></section>
  if (evidenceDoc.status === 'UNAVAILABLE' && !evidenceDoc.window) {
    return <section className="xl-pane" aria-label={`Source ${label}`}>{head}<Notice tone="maroon" title="Source unavailable." role="alert">{evidenceDoc.reason || 'The source location could not be verified.'} Nothing is highlighted.</Notice></section>
  }
  const win = evidenceDoc.window
  const bad = unverifiedRefs(evidenceDoc)
  const primary = evidenceDoc.refs.filter((r) => r.group === 'primary' && r.verified)
  return (
    <section className="xl-pane" aria-label={`Source ${label}`}>
      {head}
      <p className="xl-pane__cells">{primary.length ? <>Mismatch cell{primary.length > 1 ? 's' : ''}: {primary.map((r) => <code key={r.cell} className="xl-coord">{r.sheet}!{r.cell}</code>)}</> : <span className="rv-note">No mismatch cell in this workbook for this finding.</span>}</p>
      {bad.length ? <Notice tone="maroon" title="Some locations could not be verified.">{bad.map((r) => `${r.cell} (${String(r.reason).toLowerCase().replace(/_/g, ' ')})`).join(', ')} — not highlighted.</Notice> : null}
      <div className="xl-grid" ref={scroller} tabIndex={0} role="region" aria-label={`Worksheet ${win.sheet}, rows ${win.rows[0]} to ${win.rows[win.rows.length - 1]}`}>
        <table>
          <thead><tr><th scope="col" className="xl-corner" aria-label="Row" />{win.cols.map((c) => <th scope="col" key={c.letter}>{c.letter}</th>)}</tr></thead>
          <tbody>
            {gridRows(win).map((r) => (r.gap ? (
              <tr key={r.key} className="xl-gap"><td colSpan={win.cols.length + 1}>⋯</td></tr>
            ) : (
              <tr key={r.key} className={`${r.header ? 'xl-hrow' : ''}${(evidenceDoc.focus_rows || []).includes(r.row) ? ' xl-focusrow' : ''}`}>
                <th scope="row">{r.row}</th>
                {win.cols.map((c) => {
                  const coord = `${c.letter}${r.row}`
                  const cell = cellOf(win, c.letter, r.row)
                  const mark = hl[coord]
                  return (
                    <td key={coord} className={`${mark ? `xl-cell--${mark}` : ''}${cell && cell.t === 'number' ? ' xl-num' : ''}`} data-cell={coord}
                      title={cell && cell.f ? `${coord}: ${cell.f}` : coord} aria-label={mark ? `${mark === 'mismatch' ? 'Mismatch' : 'Supporting'} cell ${coord}: ${cell ? cell.v : 'empty'}` : undefined}>
                      {cell ? cell.v : ''}{cell && cell.f ? <sup className="xl-f" aria-hidden="true">ƒ</sup> : null}
                    </td>
                  )
                })}
              </tr>
            )))}
          </tbody>
        </table>
      </div>
      <p className="rv-note">Stored values exactly as saved in the workbook (formulas are shown, never run). Window of {win.rows.length} of {win.max_row} rows.</p>
    </section>
  )
}

export function SourcePanes({ evidence, result, showSupporting, onToggleSupporting, state }) {
  return (
    <section className="xl-sources" aria-labelledby="xl-src-title">
      <header className="xl-sources__head">
        <h3 id="xl-src-title" className="xl-h">Source evidence</h3>
        <label className="lr-check"><input type="checkbox" checked={showSupporting} onChange={(e) => onToggleSupporting(e.target.checked)} /><span>Show supporting cells (item code, description, related returns) — outlined, not highlighted as discrepancies</span></label>
      </header>
      <div className="xl-legend" aria-hidden="true"><span className="xl-cell--mismatch">mismatch</span>{showSupporting ? <span className="xl-cell--supporting">supporting</span> : null}<span>ƒ stored formula</span></div>
      {state === 'error' ? <Notice tone="maroon" title="The source evidence could not be loaded." role="alert">Nothing is highlighted.</Notice> : null}
      {evidence && evidence.integrity && !evidence.integrity.ok ? (
        <Notice tone="maroon" title="Source integrity check failed." role="alert">The stored workbook or its snapshot no longer matches the digest recorded for this run ({evidence.integrity.problems.map((p) => p.code).join(', ')}). The evidence is unavailable and nothing is highlighted.</Notice>
      ) : null}
      <div className="xl-panes">
        {['a', 'b'].map((k) => <SourceGrid key={k} label={k.toUpperCase()} docMeta={result.documents[k]} evidenceDoc={evidence ? evidence.documents[k] : null} showSupporting={showSupporting} />)}
      </div>
    </section>
  )
}

// ---------------------------------------------------------------- returns timeline
export function ReturnsTimeline({ result, onSelect }) {
  const events = returnsTimeline(result)
  if (!events.length) return <Notice title="No returns are recorded in either workbook." />
  return (
    <section className="xl-timeline" aria-labelledby="xl-tl-title">
      <h3 id="xl-tl-title" className="xl-h">Returns timeline</h3>
      <p className="rv-note">Reasons are quoted from the source and categorised only by their words. They are recorded reasons, not verified root causes. Returns are never netted.</p>
      <ol className="xl-tl">
        {events.map((e, n) => (
          <li key={n} className="xl-tl__ev">
            <span className="xl-tl__date">{dateText(e.date)}</span>
            <div className="xl-tl__body">
              <p><code className="xl-code">{e.item_key}</code> {e.description ? <span>{e.description}</span> : null}</p>
              <p><strong>{e.quantity ?? <span className="rv-missing">unreadable</span>}</strong> returned · Document {e.doc.toUpperCase()} · <code className="xl-coord">{e.cell.sheet}!{e.cell.cell}</code></p>
              {e.reason_raw ? <p><span className="xl-extag xl-extag--recorded">RECORDED_REASON</span> “{e.reason_raw}” <span className="xl-chip xl-chip--neutral">{REASON_LABEL[e.reason_category] || e.reason_category}</span></p> : <p className="rv-note">{e.state === 'VALUE' ? 'No reason recorded in this cell.' : `Cell text kept as raw: “${e.cell.raw}”`}</p>}
              {e.finding ? <button type="button" className="rv-link" onClick={() => onSelect(e.finding)}>Open {e.finding}</button> : null}
            </div>
          </li>
        ))}
      </ol>
    </section>
  )
}

// ---------------------------------------------------------------- matched values (on request only)
export function MatchedList({ read }) {
  if (!read || read.state === 'loading') return <Notice title="Loading matching values…" />
  if (read.state !== 'ok') return <Notice tone="maroon" title="Matching values could not be loaded." />
  const rows = read.data.comparisons
  return (
    <section className="xl-matched" aria-labelledby="xl-m-title">
      <h3 id="xl-m-title" className="xl-h">Matching values <span className="rv-note">({rows.length} of {read.data.total}; kept for audit, never highlighted)</span></h3>
      <table className="rv-table">
        <thead><tr><th scope="col">Item</th><th scope="col">Field</th><th scope="col">A (cell)</th><th scope="col">B (cell)</th><th scope="col">Status</th></tr></thead>
        <tbody>{rows.map((c, n) => (
          <tr key={n}><td><code>{c.item_key}</code></td><td>{c.label}</td><td>{c.a.normalized ?? c.a.state.toLowerCase()} <small><code>{c.a.cells.join(', ') || '–'}</code></small></td>
            <td>{c.b.normalized ?? c.b.state.toLowerCase()} <small><code>{c.b.cells.join(', ') || '–'}</code></small></td><td>{STATUS_LABEL[c.status]}{c.note ? <small> · {c.note.toLowerCase().replace(/_/g, ' ')}</small> : null}</td></tr>
        ))}</tbody>
      </table>
    </section>
  )
}

export function Exports({ runId, baseUrl }) {
  const links = [['reconciliation.json', 'JSON (full result)'], ['report.md', 'Report (Markdown)'], ['findings.csv', 'Findings (CSV)']]
  return (
    <div className="xl-exports" aria-label="Export">
      {links.map(([key, label]) => {
        const href = xlFileUrl(runId, key, { baseUrl })
        return href ? <a key={key} className="xl-export" href={href} download>{label}</a> : <span key={key} className="xl-export is-off">{label} (unavailable)</span>
      })}
    </div>
  )
}

export function Limitations({ items }) {
  return (
    <details className="xl-limits"><summary>Limitations of this local result</summary><ul>{(items || []).map((l, n) => <li key={n}>{l}</li>)}</ul></details>
  )
}
