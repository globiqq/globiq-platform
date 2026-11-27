# Milestone Entry / Exit / NO-GO

All entry/exit checks are **planned oracles**, not executed evidence. Exact P0 list and mandatory checks remain subject to review by founder and QA (not weakening accepted D1).

| Milestone | Entry | Exit proof (target) | NO-GO |
| --- | --- | --- | --- |
| M0 | `Source pinned / Stage12 plan signed` | Verified source SHA/approval ledger, protected branch/manual controls, reproducible test harness and permitted synthetic fixtures | No agent execution until all Stage12 planning accepted; no source-status promotion |
| M1 | `WP-M0-01, WP-M0-03, WP-M0-04, WP-M0-05` | Identical Django/DRF vs FastAPI oracles and evidence-linked founder framework selection | No declaring a winner from old reference prototype alone |
| M2 | `WP-M0-03, WP-M0-05, WP-M1-04` | Actual PostgreSQL migration/tenant/auth/audit/concurrency tests pass on real candidate backend | No protected write if tenant/resource/right/hold guards unqualified |
| M3 | `WP-M0-04, WP-M2-04, WP-M2-05, WP-M2-06` | Real product synthetic Invoice/PL path passes positive and negative: auth/version/review/link/compare/Viewer/audit; default-deny hold check | No unguarded Review/Link/Compare or production/demo release assertion |
| M4 | `WP-M2-05, WP-M3-02, WP-M3-04, WP-M3-06, WP-M3-07 …` | v2 freshness, late provenance, targeted holds, retry, unknown reconciliation evidenced; D1.31 mechanics only if explicitly approved | No automatic release of unreviewed holds or rewriting historical outcomes |
| M5 | `WP-M0-04, WP-M2-04, WP-M2-05, WP-M3-03, WP-M3-05 …` | Private source/digest/revocation and durable worker recovery, fictional catalog rights-qualified browse; external egress disabled without rights | No unapproved provider calls or false trade-flow/source claims |
| M6 | `WP-M2-01, WP-M3-12, WP-M4-05, WP-M4-06, WP-M4-07 …` | Stage11 103 tests triaged with actual product evidence for every mandatory P0; real isolated restore and metrics recorded | No green if unrun P0 security tests or irrecoverable source integrity issue |
| M7 | `WP-M6-07` | Stage9 9-spike reconciliation, named ADR acceptance/rework, operational handoff, separately signed synthetic demo decision | No real pilot/production launch inferred from synthetic/demo acceptance |

## Meaning of a milestone exit
`DESIGNED` is not `IMPLEMENTED`; `IMPLEMENTED` is not `TESTED`; `TESTED_REFERENCE` is not `TESTED_PRODUCT`; `TESTED_PRODUCT` is not `REVIEWED`; `REVIEWED` is not `ACCEPTED`.

P0 denied-path cases are prerequisites of any sensitive production-like effect, not postponed until M6. M6 repeats the complete cross-component regression and failure suite.

## Synthetic release is not real pilot
M7 decisions can permit a founder-approved **synthetic-only** demo only. Real-customer/processor/cloud/retention/recovery/business authority must be approved as distinct gates under the G backlog.
