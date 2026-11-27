# 05 — Frontend ↔ Backend Interface Contracts

**Owner of state:** Backend. **Client:** FE (Mostafa). No direct client reads of private DB, provider APIs or unrestricted document objects.

## Group A — Identity and Organization
- CreateOrganization (restricted founder bootstrap), IssueInvitation/Admin Grant, AcceptInvitation, change/suspend/remove other non-admin members: active membership, last-admin prevention, no self role assignment and no implicit Admin document rights.
- Session validation belongs to trusted Backend authentication boundary; protocol/cookie/token provider Stage7/11. FE must not infer active membership from a stale screen.
- Admin recovery is separate restricted channel requiring two independent human approvals and actual organization authority proof. Not an ordinary `POST /admin/override`.

## Group B — Trade Case, File Version
- `CreateTradeCase` → org-scoped `trade_case_id`, version/revision, caller-safe status. Who may create in every role: **OPEN**; candidate Contributor/Reviewer. `List/GetTradeCase` filtered by tenant, role, resource, purpose and rights.
- `InitiateDocumentUpload` → scoped permitted upload intent, validated file class/size/rights; only synthetic/permitted fixtures in current design.
- `CommitDocumentVersion` → exact immutable DocumentVersion, uploader maker attribution, digest/ref, audit. Any changed original yields a new DocumentVersion and potential stale impact; cannot overwrite v1.
- `GetDocumentVersion` → metadata projection, not unrestricted file content; evidence raw open/download separately gated.

## Group C — Extraction and Field Review
- `RequestExtraction` produces an attempt reference/status. FE reads progress; `COMPLETED` means extraction attempt complete, **NOT** document approved.
- `ListFieldCandidates`: field_key/value_state/value where authorized, evidence AVAILABLE or explicitly UNAVAILABLE, no fabricated pages/coordinates.
- `ProposeFieldCorrection` records a proposed correction, no overwrite original.
- `ConfirmFieldReview`: Reviewer only; exact version, required fields/scope, qualified evidence/maker set, expected revisions, audit.

## Group D — Linking and Comparison
- `ConfirmVersionScopeLink`: independent Reviewer confirms exact Invoice/PL versions and shipment/lot/line mapping; no shared PO shortcut.
- `RequestComparison`: Contributor/Reviewer may explicitly request only if rule, link, inputs, purpose and rights qualify. Return `NOT_RUN`/`INCONCLUSIVE` where business outcome applies; do not fake `MATCHED`.
- `RequestExplicitRecheck`: new intent, new run after renewed review/link when v2 changes; never auto-run.
- `GetComparisonDetail`: qualified Contributor/Reviewer full details with field-level rights.
- `GetComparisonLifecycleSummary`: Viewer only lifecycle/freshness when permitted. Separate **allowlist DTO**, not detail minus secrets. When hold would make status misleading, return neutral restricted/unavailable status rather than safe-looking CURRENT.

## Group E — Findings, Holds & Amendments
- `GetFinding` follows qualified detailed-read rights. `RecordFindingDisposition` remains blocked until business role/closure semantics approved. UI may display proposal as a proposal, not an actual closure.
- `SubmitProvenanceAmendment`: authorized Contributor/Reviewer; append claim and evidence; never silently updates qualified MakerSet.
- `RecordTriageAssessment`, `ActivateProtectiveHold`, `ResolveQualificationHold` have independent Reviewer/system-guard authority (DEC-31 recommended), and no self adjudication.

## Group F — Marketplace
- `BrowseSyntheticCatalog`, `GetSyntheticCatalogItem` ONLY. Explicit `Demo / Synthetic` label, `verified_supplier=false`, unknown product origin `null` + explicit reason, stable qualified release identifier. **No Search, Chatbot, quotes, real supplier contact or ordering APIs.**

## UI state taxonomy
| UI section | Distinct states (candidates) | Forbidden conflation |
|---|---|---|
| File intake | `UPLOADING`, `COMMITTED`, `REJECTED`, `UNKNOWN` | uploaded ≠ authentic |
| Extraction | `PENDING`, `RUNNING`, `COMPLETED`, `FAILED`, `UNKNOWN` | complete ≠ approved |
| Candidate field | `PRESENT`, `AMBIGUOUS`, `MISSING`, `UNAVAILABLE` | confidence ≠ evidence truth |
| Review | `UNREVIEWED`, `REVIEWED`, `HELD` | accepted reviewer ≠ issuer certification |
| Comparison | `NOT_RUN`, `INCONCLUSIVE`, `MATCHED`, `POTENTIAL_DISCREPANCY` | no unqualified match |
| Freshness | `CURRENT`, `STALE`, `UNKNOWN` | stale != adverse comparison result |
| Reliance | `QUALIFIED`, `HELD`, `UNKNOWN` | hold != change historical outcome |
| Finding | `OPEN`, `CLOSED_WITH_REASON` | closed != matched |

**Taxonomy values above are illustrative candidate public enums except accepted semantic outcome terms; exact names not frozen.** FE must render unknown/hold without positive green/compliant copy.
