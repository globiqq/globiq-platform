# Stage 09 implementation plan

**Status: PLANNING ONLY. Implementation is NOT started and NOT authorized.** Nothing below may begin before an explicit Founder GO for the specific package (repo rules; handoff in the [M3 exit record](../../10-backend-implementation/source-of-truth/M3_EXIT_RECORD.md)). The identifiers `S09-WP-n` are **proposed labels only**; official Work Package ids and ledger entries belong to the Founder and the plan register — none is created here (`CLAUDE.md`: no WP ids or ledger entries for non-authorized work).

## 1. Principles
Reuse before adding · smallest protected write · read paths before write paths · policy gates are respected, not designed around · every protected write meets **FLV-7** (P0 negative-path tests, real disposable PostgreSQL evidence, fail-closed authorization, audit verification, per-package risk acceptance before merge, worker-path coverage) · synthetic scope only · a blocked check is never a pass.

## 2. Proposed work packages
| Label | Title | Owner area | Depends on | Gate / status | Backend change? |
|---|---|---|---|---|---|
| **S09-WP-0** | Founder decisions and baseline docs (this package; resolve D-01…D-15 that block later packages) | Founder | — | docs only | planning docs; treat as Backend until the maintainer records otherwise |
| **S09-WP-1** | Advisory + ingress **contract** (JSON Schema, vocabulary tables, binding and rejection rules, DTO per recipient) | Backend + NLP | WP-0 (D-01, D-03, D-04, D-05) | docs/schema only | yes (`packages/contracts`) |
| **S09-WP-2** | Stage 08 **hardening** (NLP, separate task): report "needs review" = non-`MATCH` set; additive structured `review_items[]`; make the stage-hash test portable | NLP | WP-0 (D-14) | `READY_AFTER_GO`; additive only | no (NLP only) |
| **S09-WP-3** | **Reviewer read API** over *existing* operations: typed DTO routes for O25/O26/O28 | Backend | M3-10, M4-01 (merged) | FLV-7 (Review/Link/Compare reads, audit) | yes |
| **S09-WP-4** | **Advisory artifact** record + operation + disclosure (new append-only model, migration, audit) | Backend | WP-1; D-01; M4 closure for the guards it reuses | FLV-7 incl. migration | yes |
| **S09-WP-5** | **NLP ingress** — an NLP producer under the O18 worker-authority pattern | Backend + NLP | WP-M5-02, M5-03, M5-04; WP-1 | `BLOCKED_CONTRACT`; egress disabled by default | yes |
| **S09-WP-6** | **Evidence dereference** for the viewer (Stage 06 ids/locators bound to stored bytes) | Backend | WP-M5-01, M5-03; WP-5 | `BLOCKED_CONTRACT` | yes |
| **S09-WP-7** | **Reviewer UI** (replace mock dashboard data; safe states pending/unknown/stale/held; advisory label) | Frontend | WP-3, WP-4 (+ WP-M5-08) | no frontend authorization | no (frontend) |
| **S09-WP-8** | Review **extensions**: reject, free-text comment, more fields, clarification/escalation | Backend | WP-3…WP-6; **each needs its own policy decision** | `BLOCKED_POLICY` | yes |
| **S09-WP-9** | **Finding disposition** (O29/O30) | Backend | `WP-G-01` approved first | `BLOCKED_POLICY` | yes |
| **S09-WP-10** | **Recheck integration** (Stage 08 re-run tied to accepted O24) | Backend + NLP | PR #76 accepted and merged | `BLOCKED` until then | yes |

## 3. Order and dependencies
```mermaid
flowchart TD
  P0["S09-WP-0 decisions"] --> P1["S09-WP-1 contract"]
  P0 --> P2["S09-WP-2 Stage 08 hardening"]
  M41["WP-M4-01 (merged)"] --> P3["S09-WP-3 reviewer read API"]
  P1 --> P4["S09-WP-4 advisory artifact"]
  M4["M4 closure (M4-03..07)"] --> P4
  P3 --> P7["S09-WP-7 reviewer UI"]
  P4 --> P7
  M5["WP-M5-01..04 (extraction contract, storage, provider boundary)"] --> P5["S09-WP-5 NLP ingress"]
  P1 --> P5
  P5 --> P6["S09-WP-6 evidence dereference"]
  P6 --> P7
  P3 --> P8["S09-WP-8 extensions (policy-gated)"]
  G1["WP-G-01 approved"] --> P9["S09-WP-9 disposition"]
  PR76["PR #76 accepted"] --> P10["S09-WP-10 recheck integration"]
  P4 --> P10
```
**Critical path:** WP-0 → WP-1 → WP-4 → WP-7, with WP-3 in parallel; WP-5/6 follow the M5 contract work and are *not* needed for a first synthetic demo that uses the existing fixtures plus a stored advisory. WP-8/9/10 are explicitly later and externally gated.

## 4. Smallest demonstrable slice (synthetic)
`WP-0 → WP-1 → WP-3 → WP-4 → WP-7` reproduces the IP03 story end to end **without** an NLP ingress: a stored advisory `cmp-0.1` for exact synthetic versions, a Reviewer reading it beside the existing O21/O22/O23 chain, the Backend's own outcome, freshness, no disposition. It demonstrates the architecture; it grants no real-world authority.

## 5. Explicit file-change proposal (nothing is changed now)
**Documentation / contracts (WP-0, WP-1)**
* `docs/05-contracts/stage-09-human-review/*` (this package) · `docs/05-contracts/stage-09-human-review/ADVISORY_CONTRACT.md` (new) · `packages/contracts/stage09/advisory-comparison.schema.json` (new)

**Stage 08 (WP-2, NLP, additive only)**
* `services/document-processor/ragab_nlp/comparison/reporting/report.py` (section 8 = non-MATCH set) · `…/engine/compare.py` (+`review_items`, schema `cmp-0.1` additive minor) · `…/contracts/cmp-0.1.schema.json` · `…/tests/comparison/test_results_report_cli.py`, `test_boundaries_and_regression.py` (portable snapshot) · `docs/document_comparison/*` (wording)

**Backend read path (WP-3)**
* `apps/api/src/globiq/capabilities/trade_execution/comparison/{urls,views}.py` (new) · `findings/{urls,views}.py` (new) · `apps/api/src/globiq/config/urls.py` (edit) · `tests/integration/postgres/wp_s09_03/` (new, same pattern as `wp_m3_10`) · CI job in `.github/workflows/backend-harness.yml` (additive)

**Advisory artifact (WP-4)**
* `…/comparison/advisory_models.py`, `advisory.py`, `advisory_projection.py` (new) · `…/platform/authorization/advisory_authority.py` (new) · `…/platform/identity/migrations/0017_advisory_comparison.py` (new) · `…/comparison/recipient_dtos.py` (+advisory DTO) · `tests/integration/postgres/wp_s09_04/` (new) · `evidence/product-runtime/` record (after execution, not before)

**Ingress / evidence (WP-5, WP-6)** — `documents/extraction_worker_authority.py`, `extraction_jobs.py`, `evidence_read.py`, `private_source.py` (edits) after the M5 contracts exist; paths confirmed only then.

**UI (WP-7)** — `apps/web/src/pages/dashboard/documents/` (review workspace), `apps/web/src/services/reviewApi.js` (new), replace mock figures in `dashboardData.js` with DTOs or label them sample data.

## 6. Risks to the plan
| Risk | Effect | Mitigation |
|---|---|---|
| M4 not closed (PR #76 pending; M4-03…07 not started) | WP-4 reuses guards still moving | start WP-0/1/2/3 only; schedule WP-4 after M4 closure |
| M5 contract not started | WP-5/6 blocked | keep the first slice fixture-based |
| Decision latency (D-01, D-05, D-03) | WP-1 blocked | resolve D-01/D-03/D-04/D-05 first |
| FLV-7 evidence cost per write package | schedule | limit protected writes to **one** (WP-4) in the first slice |
| Two comparison engines diverge | reviewer confusion | label provenance; Backend governs; WP-2 clarifies review sets |
| Policy pressure to close findings early | unsafe shortcut | WP-9 stays behind WP-G-01 |
