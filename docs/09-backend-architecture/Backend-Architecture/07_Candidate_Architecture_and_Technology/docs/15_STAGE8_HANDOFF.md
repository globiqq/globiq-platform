# 15 — Stage8 Handoff: Reliability, Security & Operations

## Critical operations to operationalize
- `ConfirmFieldReview`, `ConfirmVersionScopeLink`, `RequestComparison`, `ApplyProtectiveHold`, `ResolveQualificationHold`, `CommitDocumentVersion`, `SubmitProvenanceAmendment`, `RecoveryCase` (blocked execution), `ImportSyntheticCatalogRelease`, `GetComparisonLifecycleSummary`.
- Enforce effect-time auth and required audited state transition. Protect data rights and derived disclosure as separate gates.
- Model job/AI dependency timeouts, in-flight cancellation, malformed results, duplicate/out-of-order delivery, provider 429 and unknown remote completion.

## Stage8 must produce
1. Failure-mode matrix per boundary and command; retry/no-retry/dead-letter/reconciliation.
2. Secrets, keys, scoped service identities, least privilege, audit protection and deployment hardening.
3. Backup/restore drills across PostgreSQL and private object data; achievable RPO/RTO with owner-approved targets or TBD.
4. Capacity benchmark and budget validation driven by 18 workload variables, not fictitious customer volumes.
5. Telemetry definitions (redacted) and runbooks including revocation/hold/outbox/job stuck/catalog rollback.
6. Secure deployment and provider-processing rights review; sandbox vs real data cutover policy.
7. Executed P0 architectural fitness + authz/tenant/field-level/hold gates before Stage10 acceptance.

## Dependencies
- Stage6 16 seams / 41 operations / 13 example schema pairs / 76 designed tests.
- Stage4 32 invariants; Stage5 12 blocks and 36 entity owners.
- Stage7 proposed ADRs; accepted/conditional D1 product policies.
- Real source data, Recovery actors, rule publication and Finding closure remain blocked without accountable authority.

## Team handoff
Founder/Backend: architecture spike and commit/permissions; Ragab AI/Data: job/provider/evaluation; Mostafa FE: response/async UI; Aya QA: adversarial and state tests; Samar DevOps: infrastructure/security/recovery/cost; rights holder and domain specialist: actual external rights and rules.
