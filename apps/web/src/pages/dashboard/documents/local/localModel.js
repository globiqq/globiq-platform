import { locationText } from '../review/reviewModel.js'

// ------------------------------------------------------------
// Pure logic for the LOCAL test run view (no React, no network). Everything here is tested.
//
// A local run is produced on the tester's own computer by the existing NLP Stages 01-07 and the
// Stage 08 comparison. It is NOT a Backend record: it has no ComparisonRun, no Finding, no
// document version and no review. This module only re-arranges what the agent returned.
// ------------------------------------------------------------

export const STAGES = ['intake', 'reading', 'understanding', 'extraction', 'interpretation', 'evidence', 'output']
export const STAGE_LABEL = {
  intake: '1 Intake', reading: '2 Reading', understanding: '3 Understanding', extraction: '4 Extraction', interpretation: '5 Interpretation', evidence: '6 Evidence', output: '7 Output',
}

// Native status words of the seven stages, grouped by how they should look. Words are shown as the stage reported them.
const GOOD = new Set(['accepted', 'completed', 'understood', 'extracted', 'interpreted', 'evidenced', 'processed'])
const NEUTRAL = new Set(['not_run'])
export function stageTone(status) {
  if (GOOD.has(status)) return 'green'
  if (NEUTRAL.has(status)) return 'neutral'
  if (status === 'error' || status === 'failed' || status === 'rejected' || status === 'not_understood' || status === 'not_processed' || status === 'rejected_inputs') return 'maroon'
  return 'gold'
}

export const LOCAL_STATE_TEXT = {
  idle: { tone: 'neutral', title: 'No local run selected', message: 'Start a local test run to see its result here.' },
  loading: { tone: 'neutral', title: 'Loading', message: 'Asking the local agent…' },
  'not-configured': { tone: 'gold', title: 'No local agent configured', message: 'This build has no address for the Local Document Agent, so nothing can be read. No sample values are shown in its place.' },
  invalid: { tone: 'gold', title: 'Check the input', message: 'That is not a valid local run identifier, so nothing was requested.' },
  refused: { tone: 'gold', title: 'The local agent refused', message: 'The local agent did not accept this request.' },
  busy: { tone: 'gold', title: 'The local agent is busy', message: 'Too many runs are waiting. Try again when the current run has finished.' },
  unavailable: { tone: 'maroon', title: 'The local agent is not reachable', message: 'Start it with “python -m local_agent serve” from services/document-processor, then try again. Nothing was changed.' },
  'bad-response': { tone: 'maroon', title: 'Unexpected response', message: 'The local agent answered in a way this page does not recognise, so nothing is displayed.' },
  'not-found': { tone: 'gold', title: 'Run not found', message: 'The local agent has no such run. Local runs are temporary and are deleted automatically.' },
  ok: { tone: 'green', title: 'Read from the local agent', message: '' },
}
export const describeLocalState = (state) => LOCAL_STATE_TEXT[state] || LOCAL_STATE_TEXT['bad-response']

export const isTerminal = (run) => Boolean(run) && (run.state === 'completed' || run.state === 'failed')

export const OUTCOME_LABEL = {
  COMPARED: 'Compared',
  COMPARISON_REFUSED: 'Comparison refused',
  COMPARISON_ERROR: 'Comparison error',
  DOCUMENT_PROCESSING_FAILED: 'A document could not be processed',
  INTERNAL_ERROR: 'The local workflow stopped unexpectedly',
}

export const CATEGORY_LABEL = {
  matched_within_checked_scope: 'Matched within the checked scope',
  potential_mismatch: 'Potential mismatch',
  insufficient_data: 'Insufficient data',
  not_comparable: 'Not comparable',
}

// Machine vocabulary shown as machine vocabulary: never "approved", never a Backend outcome.
export const FINDING_LABEL = {
  MATCH: 'Machine: values equal',
  MISMATCH: 'Machine: values differ',
  MISSING_VALUE: 'Machine: value missing',
  AMBIGUOUS: 'Machine: ambiguous',
  NOT_COMPARABLE: 'Machine: not comparable',
  REQUIRES_REVIEW: 'Machine: needs a human look',
}

const isObject = (v) => v !== null && typeof v === 'object' && !Array.isArray(v)
const text = (v) => (v === null || v === undefined || v === '' ? null : String(v))

function sideView(side, role, orientation) {
  const s = isObject(side) ? side : {}
  return {
    inputRole: orientation, // 'first' or 'second': which uploaded/selected document this side is
    documentType: role,
    field: s.field_id ?? null,
    present: s.present === true,
    raw: text(s.raw_value),
    interpreted: text(s.interpreted_value),
    normalized: text(s.normalized_value),
    extractionState: s.extraction_state ?? null,
    interpretationStatus: s.interpretation_status ?? null,
    evidenceId: /^ev_[0-9a-f]{16}$/.test(String(s.evidence_id)) ? s.evidence_id : null,
    evidenceStatus: s.evidence_status ?? null,
    location: isObject(s.location) ? s.location : null,
    locationText: locationText(isObject(s.location) ? s.location : null),
    trust: s.trust ?? null,
    trustReasons: Array.isArray(s.trust_reasons) ? s.trust_reasons : [],
    rowAlignment: s.row_alignment ?? null,
    absenceReason: s.absence_reason ?? null,
  }
}

// -> 'first' | 'second' for each comparison side (A, B), from the engine's own orientation record.
export function orientation(comparison) {
  const o = comparison && comparison.pair && comparison.pair.orientation
  const map = (label) => (label === 'second input' ? 'second' : 'first')
  return o ? { A: map(o.A), B: map(o.B) } : { A: 'first', B: 'second' }
}

export function buildFindings(comparison) {
  if (!isObject(comparison) || !Array.isArray(comparison.findings)) return []
  const o = orientation(comparison)
  const pair = isObject(comparison.pair) ? comparison.pair : {}
  return comparison.findings.map((f) => ({
    id: f.finding_id,
    rule: f.rule_id,
    check: f.check,
    scope: f.scope,
    item: f.item_key ?? null,
    materiality: f.materiality ?? null,
    outcome: Object.prototype.hasOwnProperty.call(FINDING_LABEL, f.outcome) ? f.outcome : null,
    category: f.result_category ?? null,
    reasons: Array.isArray(f.reason_codes) ? f.reason_codes : [],
    qualifiers: Array.isArray(f.qualifiers) ? f.qualifiers : [],
    explanation: text(f.explanation),
    attention: f.outcome !== 'MATCH',
    A: sideView(f.sides && f.sides.A, pair.A_role ?? null, o.A),
    B: sideView(f.sides && f.sides.B, pair.B_role ?? null, o.B),
  }))
}

function documentView(role, d) {
  const out = isObject(d.output) ? d.output : null
  const stages = Array.isArray(d.processing && d.processing.stages) ? d.processing.stages : []
  const byStage = Object.fromEntries(stages.map((s) => [s.stage, s]))
  return {
    role,
    label: d.display_name,
    sourceKind: d.source_kind,
    sampleId: d.sample_id ?? null,
    declaredBy: d.synthetic_declared_by ?? null,
    sha256: d.sha256,
    sizeBytes: d.size_bytes,
    documentId: out ? out.document_id : null,
    processingState: d.processing ? d.processing.state : 'queued',
    failedStage: d.processing ? d.processing.failed_stage : null,
    error: d.processing ? d.processing.error : null,
    stages: STAGES.map((name) => {
      const s = byStage[name]
      const status = s ? s.native_status : 'not_run'
      return { stage: name, label: STAGE_LABEL[name], ran: s ? s.ran === true : false, status, tone: stageTone(status), error: s ? s.error : null }
    }),
    output: out && {
      outputId: out.output_id,
      outcome: out.processing_outcome,
      reason: out.reason,
      documentType: out.document_type,
      typeStatus: out.type_status,
      method: out.classifier_method,
      score: out.classifier_score,
      threshold: out.classifier_threshold,
      calibrated: out.classifier_calibrated === true,
      pages: out.page_count,
      candidates: out.candidates,
      byExtractionState: out.by_extraction_state || {},
      byEvidenceStatus: out.by_evidence_status || {},
      needsAttention: Array.isArray(out.needs_attention) ? out.needs_attention : [],
      issues: Array.isArray(out.issues) ? out.issues : [],
    },
  }
}

export function buildRunView(data) {
  const run = data.run
  const comparison = data.comparison
  const cmpState = run.comparison
  const oa = isObject(comparison) && isObject(comparison.overall_assessment) ? comparison.overall_assessment : null
  const rel = isObject(comparison) && isObject(comparison.relationship) ? comparison.relationship : null
  const documents = [documentView('first', run.documents.first), documentView('second', run.documents.second)]
  const findings = buildFindings(comparison)
  const files = isObject(run.files) ? run.files : {}
  return {
    runId: run.run_id,
    state: run.state,
    createdAt: run.created_at,
    finishedAt: run.finished_at,
    outcome: run.outcome,
    authority: run.authority,
    request: run.request,
    documents,
    comparison: {
      state: cmpState.state,
      category: cmpState.result_category,
      comparisonId: cmpState.comparison_id,
      refusalCodes: Array.isArray(cmpState.refusal_codes) ? cmpState.refusal_codes : [],
      detail: cmpState.detail,
      statement: oa ? oa.statement : null,
      humanReviewNeeded: oa ? oa.human_review_needed === true : null,
      counts: oa ? oa.outcome_counts : null,
      blockingReasons: oa && Array.isArray(oa.blocking_reasons) ? oa.blocking_reasons : [],
      requiredChecks: oa && Array.isArray(oa.required_checks) ? oa.required_checks : [],
      unresolved: isObject(comparison) && Array.isArray(comparison.unresolved_issues) ? comparison.unresolved_issues : [],
      limitations: isObject(comparison) && Array.isArray(comparison.limitations) ? comparison.limitations : [],
      pair: isObject(comparison) && comparison.pair ? { id: comparison.pair.pair_id, label: comparison.pair.label, types: comparison.pair.types } : null,
    },
    relationship: rel && { mode: rel.mode, label: rel.label, basis: rel.basis, verified: rel.independently_verified === true, caveats: Array.isArray(rel.caveats) ? rel.caveats : [] },
    findings,
    attentionCount: findings.filter((f) => f.attention).length,
    advisory: { state: run.advisory.state, errors: Array.isArray(run.advisory.errors) ? run.advisory.errors : [], present: isObject(data.advisory) },
    files,
    report: run.report,
    limitations: Array.isArray(run.limitations) ? run.limitations : [],
  }
}

// What may be offered for viewing one document's source and evidence. Nothing is offered that the agent says does not exist.
export function evidenceAvailability(view, role) {
  const f = view.files
  return {
    source: f[`${role}.source.pdf`] === true,
    report: f[`${role}.evidence_report.html`] === true,
    annotated: f[`${role}.evidence_annotated.pdf`] === true,
  }
}

export const reportLinks = (view) => [
  { key: 'report.md', label: 'Human-readable report (Markdown)' },
  { key: 'report.json', label: 'Machine-readable report (JSON)' },
  { key: 'comparison.json', label: 'Stage 08 comparison result (JSON)' },
  { key: 'comparison_report.md', label: 'Stage 08 comparison report (Markdown)' },
  { key: 'advisory.json', label: 'Stage 09 advisory (JSON)' },
].filter((l) => view.files[l.key] === true)

export const displayValue = (v) => (v === null || v === undefined || v === '' ? null : String(v))
