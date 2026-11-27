# 09 — Provenance, evidence intake, triage, holds and audit

## Facts vs claims
`Uploader` (internal authenticated account), `preparers/contributors known for exact version`, `issuer`, `custodian`, `rights holder` are distinct roles. The version maker set includes uploader and known material internal preparers. A claim from Contributor/Reviewer is appended as `ProvenanceAmendment`, not directly inserted into qualified maker set without independent evidence assessment.

## Evidence triage sequence
```mermaid
sequenceDiagram
 participant Reporter as Authorized Contributor/Reviewer
 participant BE as Backend
 participant Rights as Rights + Auth
 participant Reviewer as Independent Reviewer
 participant Hold as Authoritative Hold
 Reporter->>BE: Submit version-scoped amendment+evidence refs
 BE->>Rights: check tenant, record, source/derivative processing
 BE->>BE: append claim, audit
 Reviewer->>BE: Record qualified triage assessment
 BE->>Hold: activate narrow Hold if credible material concern
 Note over Hold: effect-time gate no waiting for background projection
 Reviewer->>BE: final requalification with new evidence
 BE->>Hold: resolve only qualified affected Hold + recheck other holds
```

## Policy status
- `D1.27/28`: late material provenance risk blocks current reliance on affected past Review/Link/Compare; history unchanged; requalification by genuinely independent Reviewer.
- `D1.29`: Contributor/Reviewer may submit evidence for permitted resources, not qualify it.
- `D1.30`: risk-qualified triage with narrow protective hold, no blanket hold on weak allegation.
- `D1.31`: deterministic system guard for objectively proven conflicts + independent human triage for judgments remains **recommended** only; execution mechanism not formally founder-accepted.

## Possible decisions and effects
`CONFIRMED`: original review/link ineligible for current reliance, fresh independent review/link when required, recheck explicit only. `DISPROVED`: independent documented resolution may restore reliance if **no other holds** and current rights/version status eligible. `UNRESOLVED`: affected hold remains. Source actor can submit corrective evidence but cannot self-qualify conflicting decision.

## Hold transaction invariants
- Hold binds `organization_id`, version/scope, affected decision refs and evidence/revision snapshot.
- Activate with consistent mandatory audit, derived dependency links, authority provenance. No asynchronous projection may override authoritative effect-time block.
- Resolve with expected evidence/hold revision; cannot silently resolve a different hold or drop other active holds. For unknown dependency coverage, do not declare affected chain qualified.
- No direct admin override; no AI-triggered final accusation approval.

## Audit design
`DecisionAuditRecord` stores actor stable IDs+membership, organization/resource refs, operation, decision, policy_revision, reason/reference, source/evidence amendment refs, before/after *safe status metadata*, recorded_at and correlation/intent. It must avoid source raw bytes, extracted field values, model prompts, secrets and personal content not needed for purpose. Audit ≠ event sourcing. Audit retention and access policy need competent owners before customer use.

## Time and concurrency
`assessed_at`, `effective_at` and `recorded_at` are distinct when material. A user with stale rights cannot reuse old Idempotency response to see private outcomes. No hold release if a maker amendment/target scope changes after assessor opens the case. Multi-account same person independent guard relies on verified identity linkage, not assumed guessed equivalence.

## Operational recovery
If hold notification/projection fails, effect-time guard still blocks. If hold state source unavailable, no new positive reliance for affected operations. DB/objects restored without all evidence references => HOLD affected actions; never fabricate evidence or rewrite old decision to fit new data.
