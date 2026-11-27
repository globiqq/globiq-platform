# 10 — Authority / ownership and access patterns

## Ownership map

| Data | Backend authoritative for | Source/qualifier | Consumers | Tolerance |
|---|---|---|---|---|
| Organization, Membership, AdminGrant, Recovery | Current internal membership and grants, effect-time authorization | Verified identity and founder policy | UI, QA, Ops controlled | Cannot use stale grants for critical effects |
| TradeCase, DocumentVersion, Reviews/Links/Findings/Holds | Internal state, exact refs and qualified decisions | Human reviewer + source-right owners | FE, AI input via permitted adapter, QA | Eventual read projections only if guard authoritative |
| Source document contents and provenance claims | Safe reference/lineage, not authenticity by default | External issuer/right holder/actual uploader | FE and AI with rights | Historical truth; no silent source rewrite |
| AI ExtractionAttempt and FieldCandidate | Acceptance of candidate payload, version match, and store | Ragab/AI Data produces, Backend validates | Reviewer UI, tests | Async candidates may lag; no automatic approval |
| ComparisonRuleVersion and outcome | Rule execution, version-scoped result and eligibility | Competent rule owner (TBD) + Backend | FE/QA | No stale result represented as current |
| TradeFlow Dataset and Synthetic Cards | Source qualification, release permission, read-only catalog serving | Ragab/AI Data transforms permitted trade data | FE browse/QA | Catalog release snapshot can be explicit fixed version |
| Per-operation rights | Enforcement and audit of qualified decisions | Actual qualified grantor/legal/policy authority | Every process | UNKNOWN => no affected consequential access |
| Metrics/observability | Minimal operational stats | DevOps instruments; Backend enforces redaction | DevOps/QA | No confidential document leak in logs |

## Important read/write patterns and candidate implications

| Query | Required logical filter | Engineering consequence |
|---|---|---|
| List own TradeCases | org_id and active membership; scope/rights | Tenant filter/pagination; safe default |
| Open a TradeCase | case_id + org/action/purpose | No existence leak on cross org |
| List versions for Document | document_id + case and rights | Immutable version ordering; exclude unauthorized records |
| Get FieldCandidates for version | version_id + effective permissions | Evidence projection and UNAVAILABLE mapping |
| Get review history | version_id + review scope + rights | Append-only history; page safely |
| Confirm link | 2 version IDs + qualified field reviews + scope | Guard exact pair, separate source rights and maker sets |
| Request comparison/re-check | link/version/rule + intent id | Idempotent intent, new intentional recheck |
| Read comparison detail | comparison_id / org/resource/purpose | Field-aware restricted projection |
| Viewer lifecycle summary | comparison_id + disclosure rights | Explicit allowlist execution/freshness only |
| Trace impact graph | decision refs / version / holds | Bounded graph walk and effect-time hold check |
| Submit provenance amendment | version ID + source refs + effective rights | Write append claim, no overwrite |
| Browse synthetic catalog | qualified catalog release ID | List/detail pagination, synthetic labels; no search |
| Upload permitted docs | case/document/version and content limits | Source identity + hash, secure storage boundary |
| AI extraction attempt status | version/attempt ref | No implied human decision, opaque provider failure | 

## Physical decision deferral
- No index list or partitioning before measured cardinalities, data sizes, query plans, SLOs and selected storage engine.
- No unrestricted org-wide data right from having an internal `Reviewer` role; currently D1 grants org-wide reviewer case reach but **client confidentiality is a pre-real-data gate**.
- Pagination, projection size, blob references and expensive lineage read limits are needed before API freeze; exact numeric limits are TBD.
- Source file retention, deletion, key/data residency and processor restrictions need qualified policy per data class. Don't infer from local synthetic fixture path.
