import { PROPOSAL_RULE, changeSheet, COMPANY_ROLES, setColumn, sheetProposal } from './mappingModel.js'
import { Notice } from './ExcelParts.jsx'

// ------------------------------------------------------------
// Step 2: the tester reviews the engine's PROPOSALS (worksheet, identity, column meanings, event kinds) and
// confirms or corrects them. Nothing is decided by the tool: proposals are pre-filled, the confirmation is the tester's.
// ------------------------------------------------------------

const EVENT_HELP = { RECEIPT: 'received', SCHEDULE: 'scheduled (not yet received)', RETURN: 'returned', UNRESOLVED: 'unresolved - kept out of received totals' }

export function DocMapping({ docKey, run, inspection, form, onChange, vocabulary }) {
  const doc = run.documents[docKey]
  const label = `Document ${docKey.toUpperCase()}`
  if (!inspection) {
    const err = doc.inspection && doc.inspection.error
    return <section className="xl-map"><h3 className="xl-h">{label}: {doc.display_name}</h3><Notice tone="maroon" title="This workbook was refused." role="alert">{err ? `${err.code}: ${err.message}` : 'It could not be inspected.'}</Notice></section>
  }
  const sheet = sheetProposal(inspection, form.sheet)
  const roles = vocabulary.roles
  const ident = sheet ? sheet.identity : null
  const rep = ident && ident.represented_company
  return (
    <section className="xl-map" aria-labelledby={`xl-map-${docKey}`}>
      <header className="xl-map__head">
        <span className={`xl-doc__tag xl-doc__tag--${docKey}`}>{docKey.toUpperCase()}</span>
        <div><h3 id={`xl-map-${docKey}`} className="xl-h">{label}: {doc.display_name}</h3>
          <p className="rv-note">SHA-256 <code>{doc.sha256.slice(0, 16)}…</code> · {(doc.size_bytes / 1024).toFixed(1)} KB · the file name is a label and is never used to infer anything</p></div>
      </header>
      {(inspection.warnings || []).map((w) => <Notice key={w.code} tone="gold" title={w.code}>{w.message}</Notice>)}

      <div className="xl-map__grid">
        <div className="rv-field">
          <label htmlFor={`xl-sheet-${docKey}`}>Worksheet</label>
          <select id={`xl-sheet-${docKey}`} value={form.sheet} onChange={(e) => onChange(changeSheet(form, inspection, e.target.value))}>
            <option value="">Choose a worksheet…</option>
            {inspection.sheets.map((s) => <option key={s.name} value={s.name} disabled={!s.header_row}>{s.name}{s.name === inspection.sheet_choice.sheet ? ' (proposed)' : ''}{!s.header_row ? ' (no header row found)' : ''}</option>)}
          </select>
          <small>{inspection.sheet_choice.status === 'TIE_USER_MUST_CHOOSE' ? 'Several worksheets look equally suitable. Choose the one that holds the purchase order you want to reconcile.' : inspection.sheet_choice.reason}</small>
        </div>
        <div className="rv-field">
          <span className="rv-label">Layout (proposal)</span>
          <span>{sheet && sheet.document_type.type ? `${sheet.document_type.label}` : <span className="rv-missing">unresolved</span>}</span>
          <small>From the columns present; a discovery label, not an accounting definition.</small>
        </div>
      </div>

      <fieldset className="lr-slot">
        <legend>Company identity</legend>
        {rep ? (
          <label className="lr-check"><input type="checkbox" checked={form.confirmSource} onChange={(e) => onChange({ ...form, confirmSource: e.target.checked, confirmed: false })} />
            <span>Confirm the company named in cell <code>{rep.cell}</code>: “{rep.value}” ({rep.label_word.toLowerCase()} label in the workbook).</span></label>
        ) : <p className="rv-note">No labelled company cell was found in this worksheet; the identity is unresolved unless you type a label below.</p>}
        <div className="xl-map__grid">
          <div className="rv-field"><label htmlFor={`xl-org-${docKey}`}>Organization label (optional, for a local test)</label>
            <input id={`xl-org-${docKey}`} maxLength={80} value={form.orgLabel} onChange={(e) => onChange({ ...form, orgLabel: e.target.value, confirmed: false })} placeholder="e.g. Synthetic Buyer Co. (test)" />
            <small>Recorded as a typed, unverified label.</small></div>
          <div className="rv-field"><label htmlFor={`xl-role-${docKey}`}>Company role</label>
            <select id={`xl-role-${docKey}`} value={form.role} onChange={(e) => onChange({ ...form, role: e.target.value, confirmed: false })}>
              {COMPANY_ROLES.map((r) => <option key={r} value={r}>{r.toLowerCase()}</option>)}
            </select></div>
        </div>
      </fieldset>

      {sheet ? (
        <div className="xl-maptable" role="region" aria-label={`${label} column mapping`} tabIndex={0}>
          <table className="rv-table">
            <caption className="rv-sr">{label}: proposed and confirmed column roles (header row {sheet.header_row})</caption>
            <thead><tr><th scope="col">Col</th><th scope="col">Header (row {sheet.header_row})</th><th scope="col">Proposal</th><th scope="col">Role</th><th scope="col">Event kind / date</th></tr></thead>
            <tbody>
              {sheet.columns.filter((c) => form.columns[c.letter]).map((c) => {
                const cur = form.columns[c.letter]
                const changed = cur.role !== c.role || (cur.role === 'DATED_QUANTITY' && cur.event_kind !== c.event_kind)
                return (
                  <tr key={c.letter} className={cur.role === 'UNRESOLVED' ? 'xl-unres' : changed ? 'xl-changed' : ''}>
                    <th scope="row"><code>{c.letter}</code></th>
                    <td>{c.header_raw || <span className="rv-missing">(empty)</span>}{c.formula_shape ? <small className="rv-note"> · formula {c.formula_shape.shape}</small> : null}</td>
                    <td>{c.status === 'PROPOSED' ? <><span className="xl-chip xl-chip--blue">{PROPOSAL_RULE[c.rule] || c.rule}</span><small className="rv-note"> {c.reason}</small></> : <span className="rv-missing">unresolved</span>}
                      {c.sum_range_includes_return_columns && c.sum_range_includes_return_columns.length ? <small className="xl-warn"> Includes return columns {c.sum_range_includes_return_columns.join(', ')}.</small> : null}</td>
                    <td><label className="rv-sr" htmlFor={`xl-role-${docKey}-${c.letter}`}>Role of column {c.letter}</label>
                      <select id={`xl-role-${docKey}-${c.letter}`} value={cur.role} onChange={(e) => onChange(setColumn(form, c.letter, { role: e.target.value }))}>
                        {roles.map((r) => <option key={r.id} value={r.id}>{r.label}</option>)}
                      </select></td>
                    <td>{cur.role === 'DATED_QUANTITY' ? (
                      <><label className="rv-sr" htmlFor={`xl-ev-${docKey}-${c.letter}`}>Event kind of column {c.letter}</label>
                        <select id={`xl-ev-${docKey}-${c.letter}`} value={cur.event_kind} onChange={(e) => onChange(setColumn(form, c.letter, { event_kind: e.target.value }))}>
                          {vocabulary.event_kinds.map((k) => <option key={k} value={k}>{k.toLowerCase()} — {EVENT_HELP[k]}</option>)}
                        </select></>
                    ) : cur.role === 'RETURN_EXPRESSION' ? 'return (quantity + reason)' : <span className="rv-note">–</span>}
                      {c.event_date && c.event_date.status !== 'NONE' ? <small className={c.event_date.status === 'AMBIGUOUS' ? 'xl-warn' : 'rv-note'}> {c.event_date.status === 'AMBIGUOUS' ? `date ambiguous: ${c.event_date.candidates.join(' or ')}` : c.event_date.iso}</small> : null}</td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      ) : <Notice title="Choose a worksheet to see its columns." />}

      <div className="xl-map__grid">
        <div className="rv-field"><label htmlFor={`xl-cur-${docKey}`}>Currency (ISO code, optional)</label>
          <input id={`xl-cur-${docKey}`} maxLength={3} value={form.currency} onChange={(e) => onChange({ ...form, currency: e.target.value.toUpperCase(), confirmed: false })} placeholder="unresolved" />
          <small>Never read from number formats. Without the same currency in both workbooks, no financial total is shown.</small></div>
        <div className="rv-field"><label htmlFor={`xl-uom-${docKey}`}>Unit of measure (optional)</label>
          <input id={`xl-uom-${docKey}`} maxLength={10} value={form.unitOfMeasure} onChange={(e) => onChange({ ...form, unitOfMeasure: e.target.value.toUpperCase(), confirmed: false })} placeholder="unresolved" />
          <small>Never assumed. Unresolved units are stated next to every quantity.</small></div>
        <div className="rv-field"><label htmlFor={`xl-do-${docKey}`}>Date order of text dates</label>
          <select id={`xl-do-${docKey}`} value={form.dateOrder} onChange={(e) => onChange({ ...form, dateOrder: e.target.value, confirmed: false })}>
            <option value="">unresolved (ambiguous dates stay ambiguous)</option><option value="DMY">day / month / year</option><option value="MDY">month / day / year</option>
          </select></div>
      </div>
      <label className="lr-check xl-confirm"><input type="checkbox" checked={form.confirmed} onChange={(e) => onChange({ ...form, confirmed: e.target.checked })} />
        <span>I reviewed the worksheet, identity and column mapping of <strong>{label}</strong>. Proposals I keep are my confirmations; unresolved columns stay unresolved.</span></label>
    </section>
  )
}
