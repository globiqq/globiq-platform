# 09 — Review, Link, Compare, Re-check & Findings Contracts

## Golden-path preconditions
`TradeCase` authorized; exact immutable Invoice/Packing List DocumentVersions; uploader/maker qualified and evidence permitted; extraction only AI candidates; Reviewer independently confirms/corrects field values per **exact version and scope**; independent Reviewer confirms exact pair+lot/line/shipment relationship; rule/version and units qualified; Contributor or Reviewer explicitly requests Compare. No step implies supplier authenticity, physical goods validation, letter-of-credit acceptance or customs clearance.

## Review command
`ConfirmFieldReview` requires server-derived Reviewer; `document_version_id`, reviewed field set + resolution/evidence refs, expected review revision, maker/provenance revision, optional scope refs and intent id. Corrections to AI candidates within independent review are allowed, but cannot overwrite source document. Maker of original version cannot approve regardless of changed role, membership or account. Return new immutable ReviewEvent, not `verified_document=true`.

## Link confirmation
`ConfirmVersionScopeLink` requires InvoiceVersion, PackingListVersion, explicit shipment/lot/line mapping and qualified review refs. Confirming actor independent of both makers; same Reviewer may independently review both and confirm link (not an artificial third person), but distinct makers could require different person. Shared PO/Case/party name is insufficient. v2 inherits neither v1 ReviewEvent nor link.

## Compare / Re-check semantics
`RequestComparison` and `RequestExplicitRecheck`: Contributor or Reviewer may initiate, neither authorizes own review. Evaluate rights, ACTIVE role, current reliable source versions, current qualified reviews, exact link, qualified rule version, mapping compatibility, current holds **at final effect**. `NOT_RUN` for absence of eligibility, `INCONCLUSIVE` when qualified computation cannot decide, `MATCHED` and `POTENTIAL_DISCREPANCY` only when qualified rule produced that result. `UNKNOWN` execution timeout is **not** `NOT_RUN`.

- Compare intent key retry ⇒ do not create duplicate logical run.
- Explicit Re-check ⇒ fresh user intent/key and new run result; historical comparison remains.
- Upload v2 ⇒ preserve v1 review and outcome history; dependent prior result freshness STALE; no automatic re-run.
- Independent `current_reliance` may be HELD while `freshness` CURRENT and historical `comparison_outcome` MATCHED. Do not merge axes.

## Finding disposition
`Finding` references specific immutable ComparisonRun and scope. `FindingDispositionEvent` append-only reason; closing never changes original comparison result. **Who may perform closure is GATED** (Stage5/D1 open); recommendation reviewer-only for synthetic internal demo is NOT accepted policy, so no active closure command until founder/competent policy approval. A UI may display a draft closure proposal with explicit not-approved state.

## Response projections
Detailed result includes allowed exact source versions, rule reference, scope, individual differences, outcome, freshness, reliance where permitted. Viewer gets only `execution_state` and `freshness` under D1 DEC-25 and only after separate derived-data disclosure check. Raw evidence and export are separately authorized; no find-count leakage in Viewer list/pagination, notification or error.

## Example scenario
Invoice v1: 100 cartons; Packing v1: 110 cartons. Qualified scoped rule ⇒ POTENTIAL_DISCREPANCY, not automatically customs/legal noncompliance. Finding can be CLOSED_WITH_REASON without changing that outcome. Invoice v2: 110 cartons ⇒ prior result STALE; new review and link and explicit re-check before any new result.
