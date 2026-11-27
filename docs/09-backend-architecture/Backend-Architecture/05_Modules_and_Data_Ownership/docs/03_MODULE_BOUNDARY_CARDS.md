# 03 — Logical Module Boundary Cards

**Status:** 12 logical responsibility building blocks, not a declaration of 12 services, packages, databases or deployables.



## BE-M01 — Identity & Membership

**Scope:** Account/tenant membership, role changes, invitations, admin recovery; NOT document approval.

**Record/state owner:** Active membership and security posture.

**Engineering owner:** Founder/Backend.

**Current logical concepts:** `User`, `Organization`, `Membership`, `AdminGrant`, `Invitation`, `RecoveryCase`.

**Important invariant:** No inherited operating authority from AdminGrant.

**Placement suggestion:** `apps/api/src/globiq/platform/identity` (not a committed path).

**Trust/failure contract:** Must reject unauthorized or stale work at the final protected effect; if a dependency or rights decision cannot be qualified, hold/deny the affected operation, preserve historic facts and a minimal audit.

**Split criterion:** Only consider distinct deployment once independent workload, security isolation, SLA, team ownership and operational costs justify a split; shared critical consistency favors a single transactional core.



## BE-M02 — Authorization & Rights Qualification

**Scope:** Effective RBAC+ABAC/resource/purpose/rights evaluation and field projections; NOT grantor of real-world rights.

**Record/state owner:** Policy inputs and qualified source/derivative rights decision.

**Engineering owner:** Founder/Backend + qualified rights authority.

**Current logical concepts:** `SourceRightsDecision`, `evaluated decision reference`.

**Important invariant:** UNKNOWN/expired/revoked: deny affected operation.

**Placement suggestion:** `apps/api/src/globiq/platform/authorization` (not a committed path).

**Trust/failure contract:** Must reject unauthorized or stale work at the final protected effect; if a dependency or rights decision cannot be qualified, hold/deny the affected operation, preserve historic facts and a minimal audit.

**Split criterion:** Only consider distinct deployment once independent workload, security isolation, SLA, team ownership and operational costs justify a split; shared critical consistency favors a single transactional core.



## BE-M03 — Trade Case Context

**Scope:** Private cases, scoped context references and externally claimed party labels; NOT verified commercial contracts.

**Record/state owner:** Case state, scope/party claims and case ownership.

**Engineering owner:** Founder/Backend.

**Current logical concepts:** `TradeCase`, `ContextScopeRef`, `BusinessPartyRef`.

**Important invariant:** Sourcing never required to create case.

**Placement suggestion:** `apps/api/src/globiq/capabilities/trade_execution/cases` (not a committed path).

**Trust/failure contract:** Must reject unauthorized or stale work at the final protected effect; if a dependency or rights decision cannot be qualified, hold/deny the affected operation, preserve historic facts and a minimal audit.

**Split criterion:** Only consider distinct deployment once independent workload, security isolation, SLA, team ownership and operational costs justify a split; shared critical consistency favors a single transactional core.



## BE-M04 — Document Versions & Evidence Registry

**Scope:** Versioned intake, immutable original, evidence references, maker claims and amendment capture; NOT document authenticity or rights authorization.

**Record/state owner:** Exact version and its observed/claimed source history.

**Engineering owner:** Founder/Backend.

**Current logical concepts:** `Document`, `DocumentVersion`, `EvidenceArtifact`, `EvidenceLocator`, `MakerContribution`, `ProvenanceAmendment`.

**Important invariant:** No overwrite of existing version or approved provenance.

**Placement suggestion:** `apps/api/src/globiq/capabilities/trade_execution/documents` (not a committed path).

**Trust/failure contract:** Must reject unauthorized or stale work at the final protected effect; if a dependency or rights decision cannot be qualified, hold/deny the affected operation, preserve historic facts and a minimal audit.

**Split criterion:** Only consider distinct deployment once independent workload, security isolation, SLA, team ownership and operational costs justify a split; shared critical consistency favors a single transactional core.



## BE-M05 — Extraction Candidate Intake

**Scope:** Permitted extraction request coordination and validation/storage of AI proposals; NOT AI model internals or human approval.

**Record/state owner:** Version-bound attempts/candidates and qualified profile revision refs.

**Engineering owner:** Founder/Backend; Ragab owns AI/Data producer.

**Current logical concepts:** `DocumentFamilyProfile`, `ExtractionAttempt`, `FieldCandidate`.

**Important invariant:** AI output cannot set approved/matched.

**Placement suggestion:** `apps/api/src/globiq/capabilities/trade_execution/extraction` (not a committed path).

**Trust/failure contract:** Must reject unauthorized or stale work at the final protected effect; if a dependency or rights decision cannot be qualified, hold/deny the affected operation, preserve historic facts and a minimal audit.

**Split criterion:** Only consider distinct deployment once independent workload, security isolation, SLA, team ownership and operational costs justify a split; shared critical consistency favors a single transactional core.



## BE-M06 — Human Review & Provenance Qualification

**Scope:** Maker-checker-qualified field reviews, evidence assessment and reviewer attribution; NOT editing original document or final link.

**Record/state owner:** Version/field/scope ReviewEvents and qualified maker assessments.

**Engineering owner:** Founder/Backend; qualified Reviewer executes review.

**Current logical concepts:** `FieldCorrectionProposal`, `ReviewEvent`, `provenance assessment revisions`.

**Important invariant:** Reviewer cannot approve version they made.

**Placement suggestion:** `apps/api/src/globiq/capabilities/trade_execution/review` (not a committed path).

**Trust/failure contract:** Must reject unauthorized or stale work at the final protected effect; if a dependency or rights decision cannot be qualified, hold/deny the affected operation, preserve historic facts and a minimal audit.

**Split criterion:** Only consider distinct deployment once independent workload, security isolation, SLA, team ownership and operational costs justify a split; shared critical consistency favors a single transactional core.



## BE-M07 — Version/Scope Linking

**Scope:** Independent reviewer confirms exact Invoice/PL versions and lot/line/shipment scope; NOT comparison outcome.

**Record/state owner:** Confirmed link decisions with dependent review refs.

**Engineering owner:** Founder/Backend; independent Reviewer confirms link.

**Current logical concepts:** `LinkSuggestion`, `VersionScopeLink`.

**Important invariant:** Same PO/Case not enough; no automatic v2 inheritance.

**Placement suggestion:** `apps/api/src/globiq/capabilities/trade_execution/linking` (not a committed path).

**Trust/failure contract:** Must reject unauthorized or stale work at the final protected effect; if a dependency or rights decision cannot be qualified, hold/deny the affected operation, preserve historic facts and a minimal audit.

**Split criterion:** Only consider distinct deployment once independent workload, security isolation, SLA, team ownership and operational costs justify a split; shared critical consistency favors a single transactional core.



## BE-M08 — Qualified Comparison

**Scope:** Qualified rules, explicit compare/re-check, immutable scoped results, current freshness assessment; NOT finding closure or trade compliance.

**Record/state owner:** Rule snapshots, request intents, run history and freshness basis.

**Engineering owner:** Founder/Backend; trade rule qualification authority TBD.

**Current logical concepts:** `ComparisonRuleVersion`, `ComparisonRequest`, `ComparisonRun`.

**Important invariant:** No auto recheck; no false MATCHED.

**Placement suggestion:** `apps/api/src/globiq/capabilities/trade_execution/comparison` (not a committed path).

**Trust/failure contract:** Must reject unauthorized or stale work at the final protected effect; if a dependency or rights decision cannot be qualified, hold/deny the affected operation, preserve historic facts and a minimal audit.

**Split criterion:** Only consider distinct deployment once independent workload, security isolation, SLA, team ownership and operational costs justify a split; shared critical consistency favors a single transactional core.



## BE-M09 — Findings & Disposition

**Scope:** Represent potential differences and append-only closure reasons; NOT change comparison outcome.

**Record/state owner:** Finding lifecycle and disposition events.

**Engineering owner:** Founder/Backend; closing actor authority TBD.

**Current logical concepts:** `Finding`, `FindingDispositionEvent`.

**Important invariant:** CLOSED_WITH_REASON != MATCHED.

**Placement suggestion:** `apps/api/src/globiq/capabilities/trade_execution/findings` (not a committed path).

**Trust/failure contract:** Must reject unauthorized or stale work at the final protected effect; if a dependency or rights decision cannot be qualified, hold/deny the affected operation, preserve historic facts and a minimal audit.

**Split criterion:** Only consider distinct deployment once independent workload, security isolation, SLA, team ownership and operational costs justify a split; shared critical consistency favors a single transactional core.



## BE-M10 — Qualification & Reliance Control

**Scope:** Protective holds, dependent decision impact references, current reliance checks, qualified resolution; NOT rewrite historical review/link/run.

**Record/state owner:** Authoritative hold/reliance restrictions and impact decisions.

**Engineering owner:** Founder/Backend; qualified reviewer human triage.

**Current logical concepts:** `QualificationHold`, `ComparisonReliance`.

**Important invariant:** System-verified violation guard; dependent effect-time hold.

**Placement suggestion:** `apps/api/src/globiq/platform/decision_qualification` (not a committed path).

**Trust/failure contract:** Must reject unauthorized or stale work at the final protected effect; if a dependency or rights decision cannot be qualified, hold/deny the affected operation, preserve historic facts and a minimal audit.

**Split criterion:** Only consider distinct deployment once independent workload, security isolation, SLA, team ownership and operational costs justify a split; shared critical consistency favors a single transactional core.



## BE-M11 — Synthetic Marketplace Catalog

**Scope:** Validate rights and serve read-only fictional cards/list/detail; NOT upstream trade-data analysis, search or real supplier accounts.

**Record/state owner:** Published release snapshot and permitted public/detail projections.

**Engineering owner:** Founder/Backend for publication; Ragab/AI Data upstream.

**Current logical concepts:** `SyntheticCatalogRelease`, `FictionalSupplierCard`, `FictionalProductCard`.

**Important invariant:** is_synthetic true; browse-only; no mandatory case dependency.

**Placement suggestion:** `apps/api/src/globiq/capabilities/sourcing/catalog` (not a committed path).

**Trust/failure contract:** Must reject unauthorized or stale work at the final protected effect; if a dependency or rights decision cannot be qualified, hold/deny the affected operation, preserve historic facts and a minimal audit.

**Split criterion:** Only consider distinct deployment once independent workload, security isolation, SLA, team ownership and operational costs justify a split; shared critical consistency favors a single transactional core.



## BE-M12 — Audit Decision Evidence

**Scope:** Correlate security/business decision evidence and trace authority; NOT owner of business truth or raw source files.

**Record/state owner:** Append-only decision/audit references and redaction policy.

**Engineering owner:** Founder/Backend; Samar operability.

**Current logical concepts:** `AuditDecisionRecord`.

**Important invariant:** Audit commit tied to protected state changes.

**Placement suggestion:** `apps/api/src/globiq/platform/audit` (not a committed path).

**Trust/failure contract:** Must reject unauthorized or stale work at the final protected effect; if a dependency or rights decision cannot be qualified, hold/deny the affected operation, preserve historic facts and a minimal audit.

**Split criterion:** Only consider distinct deployment once independent workload, security isolation, SLA, team ownership and operational costs justify a split; shared critical consistency favors a single transactional core.



## Not in this module set

- Real issuer, customs, bank, logistics provider or customer legal authority is **external**, not a Backend module that can confer permission.

- Ragab AI/Data remains upstream owner of trade-route source datasets, OCR, extraction and evaluation; no model provider topology selected.

- Mostafa FE, Aya QA and Samar DevOps are cross-functional owners, not automatically runtime microservices.

- Data rights, person-identity proof, rule qualification and finding disposition remain separate accountable human/business decisions when not yet approved.
