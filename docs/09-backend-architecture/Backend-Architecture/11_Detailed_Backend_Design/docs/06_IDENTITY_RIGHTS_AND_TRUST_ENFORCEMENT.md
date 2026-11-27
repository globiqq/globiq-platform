# 06 — Identity, membership, resource rights and trust evaluation

## Trusted context
Session adapter maps authenticated principal to stable user, current ACTIVE Membership, server-resolved Organization and optional security lock. OperationalRole and AdminGrant are **independent**; no Admin-only automatic document access. Known same-human identities (not just user IDs) matter for maker-checker and two-human recovery.

## Evaluation order candidate
`authenticate → active org membership → resource tenant/case/lineage lookup → action role+grant → purpose/source/derivative rights → current qualified provenance/holds → revision at effect → audit-ready transition → recipient-safe response`. Short-circuit without resource existence leakage. Unknown rights or source-of-truth unavailability means affected action not allowed.

## Authorization decisions
`ALLOW | DENY | UNKNOWN` with structured internal reason, `policy_version`, rights assessment ID, decision time, data-operation scope. **DENY** for known disallowed; **UNKNOWN** is not `ALLOW`. A UI button state is advisory only. Neither queue consumer nor background scheduler receives implicit Reviewer permission; worker service identity may store FieldCandidates only.

## Permission separations
- **AdminGrant:** organization administration; separately assigned operational role or NONE. Cannot review just because Admin.
- **Contributor:** authorized upload, evidence amendment, explicit compare; never ReviewEvent approval or Link confirmation.
- **Reviewer:** qualified independent human reviews/link, possibly normal contributor operations if operational policy supports; cannot approve own version as uploader or known preparer.
- **Viewer:** limited case/disclosed lifecycle projections only; no comparison result/outcome/values/counts or raw evidence.
- **External service:** bounded extraction proposal return, no final user/business approval.
- **Evidence reporter ≠ qualifier ≠ hold resolver**. D1.31 system guard + independent triage remains recommendation requiring implementation-level gate.

## Rights operations must differ
`read_metadata`, `open_original_bytes`, `store`, `derive`, `ocr_process_local`, `send_to_provider`, `publish_derived`, `export` are not synonyms. A rights decision has source/ref, rights holder evidence, action, purpose, processor/recipient, validity and limitations. External processor or real-customer data is blocked until G10-01/12.

## Recovery boundary
CreateOrg founder bootstrap grants AdminGrant+Contributor. Only Admin issues invitations; invite cannot grant Admin. One ACTIVE Membership/user; removing normal user distinct from admin-holder; last Admin cannot be removed through routine flow. REMOVED memberships terminal; re-entry generates new ID; suspended reactivation requalifies roles. Emergency recovery requires two separate qualified humans (Verifier + Approver), immutable approved plan and proof of representation; **no actual recovery endpoint or operator selection** while G10-05 open.

## Defence in depth: database and async
DB composite tenant FK and optional RLS candidates prevent simple reference crossover; **not substitutes** for app-level action/evidence/lineage rights. Background job must recheck rights at access to bytes and at persisting candidate; hold checks needed at every new consequential decision; a lagging dashboard or cached role cannot make restricted write permissible.

## Threat/test matrix
- Cross-org ID swap in all `GET/POST` references → obscured/denied without existence disclosure.
- Payload `tenant_id`, `role`, `approved` or `is_admin` spoofing → ignored/rejected.
- Reporter tries self-qualify provenance → denied.
- Reviewer secondary account matching known maker identity → denied.
- Old session/Idempotency retry after membership/rights revocation → cannot retrieve protected detail.
- Viewer list/count/filter/status inference → no values/outcomes/hidden counts.
- Admin-only read private invoice → denied.
- Stale hold projection after authoritative hold commit → no new qualified comparison.

## D1 mapping
Policies D1.01–D1.30 preserved; Stage10 `S10-ADR-04/08/09`; Stage4 `S4-I01..05`, `I09`, `I16..20`, `I28..31`. This is Detailed Candidate enforcement, not verified security implementation.
