# 01 — Evidence, source precedence, stage boundary

## Baseline authority
- **Accepted founder rules:** 30 D1 policy decisions preserved in original form. Maker–Checker independence, exact version/scope link, explicit compare, no self-grants, viewer safety, accepted report vs qualified evidence, narrow protective hold.
- **D1.31:** system-proved deterministic guard plus independent human triage is a **recommended**, not founder-accepted, execution model. Stage11 guards may model this behavior but deployment needs explicit policy ownership and verification.
- **Candidate architecture:** Stage10 S10-ADR-01..11 proposed/conditional. No final framework, broker, object store, cloud, tenant database mode, SLO, RPO, RTO.
- **Reference test evidence:** Stage9 72 pass / 1 expected XFAIL, none on actual Globiq product. No product runtime security pass.
- **Source fidelity:** Stage4 contains 36 logical entities and 32 invariants, Stage5 12 logical modules and 16 seams, Stage6 41 operations and 13 original schemas. Keep meanings, do not assume one-to-one physical artifacts.

## MVP in scope
Protected synthetic private TradeCase: Invoice + Packing List upload as immutable document versions; source-linked AI field candidates with explicit UNKNOWN/UNAVAILABLE; human independent field reviews; exact shipment/lot/line linkage; explicit deterministic comparison and findings; scoped qualification holds and provenance amendments. Fictional browse-only catalog, distinct from trade-case creation.

## Explicitly excluded
Real import/export execution, customs/bank filing, compliance certification, real supplier offers and transactions, AI autonomous approvals, intelligent Search, chat/RAG, external document data egress without rights, unqualified document family claims. Targeted 15 document families do not mean 15 validated types in the first slice.

## Conditional choices recorded rather than silently frozen
- Candidate SQL reflects a possible PostgreSQL mapping. It is not a migration, and RLS is not proven.
- Route map reflects likely HTTPS/JSON semantics. It is not a completed OpenAPI surface or running server.
- DB job/outbox and private object adapter are proposed; provider choice is open.
- Reject protected actions on unknown rights/membership/hold state; do not turn all uncertainty into a whole-company block.
- No numeric SLAs, file-size policy, retry budgets, expiry/retention windows without owner approval.

## Sources (read from supplied ZIPs)
`Globiq_Backend_D1_Conditional_Baseline_v0.1.zip` · `S04` Entity/Invariant registers · `S05` Module/Seam registers · `S06` operation/contract/negative tests · `S07` technology options · `S08` failure/security/runbooks · `S09` reference tests · `S10` 11 Canonical ADR and 12 gates; `Backend-Architecture-Skill(1).zip` Stage11 workflow. Full ZIP hash ledger `registers/UPSTREAM_SOURCE_SHA256.csv`.

## Evidence classes
`ACCEPTED_FOUNDER_POLICY`, `CONDITIONAL_DESIGN`, `RECOMMENDED_ADR`, `DEFERRED_SELECTION`, `BLOCKED_POLICY`, `REFERENCE_TEST_PASS`, `PRODUCT_TEST_NOT_RUN`. No document or registry field may convert a prior class to a higher one without dated evidence and decision authority.
