# Test and acceptance plan

**Status: PLANNING ONLY.** Nothing below has been run. A skipped, blocked or unrun check is never a pass (FLV-2). A local-database run that is `BLOCKED_ENV` is not a pass. Human QA stays `NOT_PERFORMED — WAIVED_FOR_SCOPE` (W-002) and is never recorded as passed. Follow the repository pattern: `tests/integration/postgres/<wp>/run.py --run-id <id>` on disposable PostgreSQL (pinned 17.11), a CI job in `backend-harness.yml`, reference oracles, and **mutation proofs** for every guard.

## 1. Test layers
| Layer | What | Where |
|---|---|---|
| NLP contract tests | `cmp-0.1` golden files incl. IP03; RES-1…RES-4; forbidden keys; determinism; `comparison_id` independent of file location | `services/document-processor/ragab_nlp/tests/comparison/` (exists, 145 tests locally) |
| Contract (schema) tests | the advisory DTO and ingress schema (S09-WP-1) validated both ways; unknown property ignored; unknown enum ⇒ "needs attention" | `tests/` + `packages/contracts/stage09/` |
| Backend product tests (disposable PostgreSQL) | P0 negative paths, concurrency, replay, audit rollback, tenant isolation | `tests/integration/postgres/wp_s09_*/` |
| Mutation proofs | each guard removed in a mutant ⇒ at least one oracle fails (as in WP-M4-02: 20/20 mutants) | same runners |
| Frontend tests | DTO-only rendering, safe states, no client-side authorization | `apps/web` (WP-7) |
| Manual Founder verification | scripted IP03 walkthrough (§5) | recorded only in the Founder's dated PR comment |

## 2. P0 negative-path tests (per protected write; mandatory under FLV-7)
Cross-tenant and cross-case read/write denied · wrong role (Contributor/Viewer/Admin) denied · reviewer **not independent** of a maker denied · Viewer receives only lifecycle fields (no values, counts, ids, partner names) · disclosure grant ≠ creation grant · revoked/expired grant denied, including **revocation during a lock wait** · active/unknown hold on either endpoint denies (O35 fail closed) · exact-version mismatch (stale version, wrong digest, wrong attempt) denied · digest in the payload ≠ stored digest rejected, nothing stored · payload with a forbidden key (`approved`, `verified`, `decision`, …) rejected · `independently_verified == true` rejected · unknown schema version rejected · same key + same intent replays without a second effect · same key + changed intent conflicts · audit insert failure rolls the effect back (**actual** failure injection) · unknown audit applicability denies a read · no raw document bytes or text in any audit row.

## 3. Package-specific acceptance
| Package | Positive acceptance | Negative acceptance (must fail closed) |
|---|---|---|
| **S09-WP-1** contract | schema + tables reviewed; golden IP03 validates; vocabulary mapping approved (D-03/D-04/D-05) | any approval/verification field accepted |
| **S09-WP-2** Stage 08 | report "needs review" section equals the non-`MATCH` set on **IP03** (the `MISMATCH` now appears there); `review_items[]` additive, schema minor; hash test portable on the repo copy | any change to outcomes, categories or `comparison_id` semantics |
| **S09-WP-3** read API | Reviewer/Contributor get the approved DTO for an existing run; Viewer lifecycle only | any route that returns more than the DTO; any unauthenticated or cross-tenant read |
| **S09-WP-4** advisory | IP03 advisory stored once, immutable, bound to both versions; replay idempotent; disclosure by separate grant; staleness derived after a newer version | stored with a mismatching digest; relationship shown as verified; a `ComparisonRun`/`Finding`/link created as a side effect; edit/delete of the record |
| **S09-WP-5** ingress | exact-version request ⇒ `out-0.1` candidates stored untrusted; states mapped per D-04 | `processed` read as correct; ambiguous stored as `PRESENT`; unbound evidence id displayed |
| **S09-WP-6** evidence | block-level evidence displayed bound to stored bytes with precision label | invented locator; evidence of another digest |
| **S09-WP-7** UI | each state (pending, unknown, stale, held, advisory-unavailable) renders; advisory labelled "AI-suggested / unverified" | result hidden only in the UI; direct OCR/DB/blob call; mock numbers shown as real |
| **S09-WP-8/9/10** | only after their policy/PR gates | any mutation endpoint before its gate |

## 4. Required scenarios (end to end, synthetic)
1. **IP03**: advisory stored → reviewer reads it (10 vs 9, `BK-R201`, evidence blocks 15/16, `UNITS_NOT_STATED`, `independently_verified false`) → O21/O22 → O23 returns the **Backend** outcome (`NOT_RUN`/`INCONCLUSIVE` while lot/unit are missing; `POTENTIAL_DISCREPANCY` only after a reviewed unit/lot) → Finding `OPEN` only if applicable → disposition disabled.
2. **Revision**: a newer version ⇒ run `STALE` (O36), advisory `ADVISORY_STALE`, no inherited review/link, explicit recheck creates a new run once (after PR #76 acceptance).
3. **Refusal chain**: a classifier-refused document ⇒ Stage 08 `not_run` ⇒ no advisory record; the Backend shows "not processed", never "no issues".
4. **Unresolved relationship** ⇒ nothing stored.
5. **Concurrency**: version commit vs advisory ingestion; two identical ingestions; revocation mid-request.
6. **Report consistency** (after WP-2): every non-`MATCH` finding appears in the human-review section.

## 5. Manual verification script for the Founder (not a pre-filled verification)
Run the synthetic IP03 slice on disposable PostgreSQL; open each reviewer view; confirm the three axes (relationship, field outcome, processing quality) appear separately; confirm the advisory label and `independently_verified: false`; confirm a refused comparison shows no outcome; confirm disposition cannot be set. Record what was examined in the dated PR comment (FLV-3). **This plan does not write, imply or pre-fill that verification.**

## 6. Evidence to produce for every write package (FLV-7)
P0 negative-path results · real PostgreSQL run id and job link · fail-closed authorization proofs · audit/receipt pair verification · mutation-proof table · worker-path coverage · a per-package risk acceptance recorded by the Founder **before** merge. Missing any item ⇒ `BLOCKED`, never waived.

## 7. Known test limitations to carry
Stage 08's stage-hash snapshot test fails on the repository copy (deferred; recorded). The O36 exact oracle and the full concurrent version race are `NOT_RUN` in the M3 record (WP-M4-07). Local database execution may be `BLOCKED_ENV` (Windows path/Arabic folder; C: space) — not a pass.
