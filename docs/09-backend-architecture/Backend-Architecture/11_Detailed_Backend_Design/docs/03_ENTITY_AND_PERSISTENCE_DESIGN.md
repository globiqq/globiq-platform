# 03 — Candidate persistence design and constraints

## Model levels
The 36 concepts from Stage4 have been preserved, but are **not necessarily 36 tables**. `registers/ENTITY_TO_PERSISTENCE.csv` records one mapping per concept. For example EvidenceLocator may be nested/value, ComparisonReliance a derived authority evaluation; `TradeFlowDatasetVersion` and `TradeFlowObservation` belong to external AI/Data and are not copied into Globiq's authoritative DB merely for browsing.

## Proposed relational families
1. **Identity:** `users`, `organizations`, `memberships`, `admin_grants`, `invitations`, restricted `recovery_cases` (real execution blocked).
2. **Case and immutable source:** `trade_cases`, `documents`, `document_versions`, `evidence_artifacts`, `maker_contributions`, `provenance_amendments`, `source_rights_decisions`.
3. **Candidate and human decision:** `extraction_attempts`, `field_candidates`, `field_review_events`, `version_scope_links`.
4. **Comparison:** `comparison_rule_versions`, `comparison_intents`, `comparison_runs`, `findings`, `finding_disposition_events` (closure mutation disabled).
5. **Reliance:** `qualification_holds` and `hold_targets`/append-only resolution history; freshness derived from exact version graph.
6. **Operational:** `idempotency_records`, `outbox_messages`, `decision_audit_records`.
7. **Catalog:** `catalog_releases`, `fictional_supplier_cards`, `fictional_product_cards` (publication gated).

## Candidate database invariants
- Partial UNIQUE for `users` with `ACTIVE` membership enforces **at most one active organization/user** in MVP. Multiple historical INVITED/REMOVED rows allowed. A separate guard forbids reopening REMOVED identity.
- `UNIQUE (organization_id, id)` parent keys and composite FKs for protected descendants to reject cross-organization reference mistakes. Reference joins must still check qualified rights and exact document-case scope.
- New source bytes = new DocumentVersion ID and digest. Add DB write policy/trigger or strictly controlled repository privilege preventing mutation of immutable payload columns. A FK alone doesn't enforce immutability.
- ReviewEvent references exactly one version and fixed maker/provenance snapshot, reviewer identity; qualification **cannot** be implemented as `is_verified=true`.
- VersionScopeLink includes exact invoice and packing versions and scope mapping/reference, and only stores qualified human confirmation; FK alone cannot establish business match.
- `comparison_runs` fixes source versions, link, rule/revision, snapshot/digest, historical outcome; never mutate outcome when later stale/held.
- `qualification_holds` separate from `freshness` and outcome, and their effective targets/dependencies need authoritative checks.
- `decision_audit_records` intentionally minimal; enforce append-only authorization and retention policy after rights review.

## Indexing candidates (not performance claims)
By tenant and resource: `(organization_id, trade_case_id, created_at, id)` for paginated case/doc lists; `(organization_id, document_id, created_at DESC)` for version history; `(organization_id, document_version_id)` for review/candidates; `(organization_id, affected_decision_id, active)` for holds; `(organization_id, comparison_run_id)` for findings. Index list is provisional until EXPLAIN/representative workload; don't index every column.

## Transactions and isolation
Database selection of isolation level/lock scheme is **OPEN**. Candidate: immutable append-only decisions + expected_revision checks and DB uniqueness under single UoW. Explicit serializing row locks or dedicated guard revisions for conflicts (same user active org, last admin, review-maker, hold activation). Run actual PostgreSQL double-submit tests before claiming invariants enforced.

## RLS caveats
PostgreSQL RLS is optional defense-in-depth, not the only tenant safeguard. Session-tenant settings must be trusted and cleared across pooled connections; privileged table owners/service roles can bypass policies. Never assume RLS secure because a `CREATE POLICY` snippet exists. No RLS migration is approved in this package.

## Long-term rights
Retention/deletion/legal hold, actual source owner/issuer, customer data geography, export, provider egress, and backup lifecycle are all open. A source-rights row cannot manufacture legal consent; it records a qualified decision by competent authority.

## Where to inspect example SQL
`sql/postgresql_candidate_core.sql` is intentionally a **candidate review artifact only**. It is not executed, has no migration version/rollback, and several policy invariants remain application-level. The schema exercises use only synthetic values.
