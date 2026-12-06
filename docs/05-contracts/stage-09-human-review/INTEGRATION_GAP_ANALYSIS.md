# Integration gap analysis

**Status: PLANNING ONLY.** Every requirement of Stage 09 is classified. Classes: **REUSABLE** (implemented, usable as is) · **ADAPT** (implemented, needs adaptation) · **MISSING** (no implementation) · **BLOCKED_POLICY** (needs a Founder/policy decision) · **BLOCKED_CONTRACT** (needs an unresolved technical contract). Evidence for each row is in [`CURRENT_BACKEND_CAPABILITIES.md`](CURRENT_BACKEND_CAPABILITIES.md) and [`STAGE08_TO_BACKEND_CONTRACT_MAPPING.md`](STAGE08_TO_BACKEND_CONTRACT_MAPPING.md).

## 1. Requirement-by-requirement
| ID | Requirement | Class | Basis |
|---|---|---|---|
| R1 | Review case + exact document versions | **REUSABLE** | `TradeCase` + `DocumentVersion` immutable, digest-bound |
| R2 | Reviewer access and authorization | **REUSABLE** (synthetic) / **BLOCKED_POLICY** (real data, WP-G-07) | role, independence, grants, O35; live authority uncommissioned |
| R3 | Original document and evidence visualization | **BLOCKED_CONTRACT** | Backend locator `UNAVAILABLE`; no Stage 06 id/locator storage; WP-M5-01/M5-03 |
| R4 | Inspect matching/mismatching fields | **ADAPT** + **MISSING** | O25/O28 exist for `quantity` only; no HTTP route; no advisory storage; no UI |
| R5 | Review ambiguous/insufficient data | **ADAPT** | value states exist; mapping of NLP states to be approved (D-04); only `quantity` reviewable |
| R6 | Reviewer comments/explanations | **MISSING** + **BLOCKED_POLICY** | no free-text field/operation; free-text policy open |
| R7 | Confirm / reject extracted information | **ADAPT** (confirm, correct) / **MISSING** (reject) | O20/O21 `quantity`, fixture `IV-01`; no reject |
| R8 | Clarification / escalation | **MISSING** + **BLOCKED_POLICY** | not in the operation catalog; no policy permits it |
| R9 | Record review decisions | **REUSABLE** (field, link) / **BLOCKED_POLICY** (finding disposition, WP-G-01) | `ReviewEvent`, `VersionScopeLink`; `Finding` is `OPEN`-only |
| R10 | Immutable comparison history; auditable review events | **REUSABLE** | append-only models, transactional audit (O41) |
| R11 | Stale results on document revision | **ADAPT** | O36 derived; qualified for one lineage; advisory staleness to derive |
| R12 | Explicit recheck/reassessment | **BLOCKED_POLICY** | O24 only in Draft PR #76, not accepted |

## 2. Integration-specific gaps
| ID | Gap | Class | Notes / dependency |
|---|---|---|---|
| G-01 | **No NLP ingress.** The Backend accepts candidates only from the local mock producer; `out-0.1` has no adapter; flat 12-field vs rich Output unresolved | **BLOCKED_CONTRACT** | WP-M5-03 (contract), M5-04 (boundary, egress disabled), M5-02 (dispatcher); NLP-side `OUTPUT_BACKEND_INTEGRATION_GAPS.md` lists the field-level questions |
| G-02 | No storage for an **advisory comparison artifact** | **MISSING** | new append-only model + migration + operation (FLV-7); smallest viable record in the plan, S09-WP-4 |
| G-03 | **Family vocabulary**: `invoice`/`packing_slip` vs `COMMERCIAL_INVOICE`/`PACKING_LIST`; the Backend pair ≠ NLP's five | **BLOCKED_POLICY** | owner Q8 (no automatic `packing_slip → PACKING_LIST`); WP-G-09 for new families |
| G-04 | **Scope model**: Backend compares per requested **lot** under an attested mapping; Stage 08 per **item code** | **BLOCKED_CONTRACT** | needs an explicit mapping decision before any shared display |
| G-05 | **Unit policy** difference (Backend: unit required, else `INCONCLUSIVE`; Stage 08 default: compare numbers + flag) | **BLOCKED_POLICY** | D-05; the Backend rule governs any Backend outcome |
| G-06 | **Rule authority**: Backend rule is demo-only; no publisher | **BLOCKED_POLICY** | WP-G-04 / G10-03 |
| G-07 | **Evidence granularity**: Stage 06 is block-level; Backend locator `UNAVAILABLE` | **BLOCKED_CONTRACT** | decide that block-level is acceptable for a first reviewer demo (D-10) |
| G-08 | **No HTTP surface** for any review/link/comparison/finding read or command | **MISSING** | typed DTO contract first (WP-M5-08 depends on WP-M3-10, M5-07, M4-01) |
| G-09 | **Reviewer UI** is mock data | **MISSING** | after G-08; safe states for pending/unknown/stale/held |
| G-10 | **Real bytes / evidence dereference**: uploads are fixture-bound; storage lifecycle deferred | **BLOCKED_CONTRACT** | WP-M5-01 |
| G-11 | **Late maker / triage / scoped hold propagation / recovery / race** | **MISSING** | WP-M4-03…M4-07; Stage 09 writes should follow them |
| G-12 | **Relationship ownership** (who declares a Stage 08 pair at runtime) | **BLOCKED_POLICY** | NLP audit decisions 1/3; `VersionScopeLink` is the Backend's mechanism |
| G-13 | Stage 08 **report inconsistency** (human-review section vs flag) | **ADAPT (deferred, Stage 08)** | Backend must read structured fields; fix deferred by the Founder |
| G-14 | Stage 08 **snapshot-test regression** on the repo copy | **Known limitation (deferred)** | 3 files absent by design, 23 differ; not investigated; does not block |
| G-15 | **Stale documentation** (`apps/api/README.md`, `docs/README.md`) | ADAPT | cosmetic; separate small PR |
| G-16 | Dashboard mock claims ("Compliance 92 % … UCP 600", "Discrepancy detected") | **ADAPT** (UI) | must be replaced by real DTOs or clearly labelled sample data in WP-M5-08 |

## 3. Policy blockers (summary)
`WP-G-01` finding disposition · `WP-G-04` rule publisher · `WP-G-03` real data/egress/retention · `WP-G-07` reviewer confidentiality · owner Q8 family mapping · D-05 unit policy · free-text/clarification policy (new). **None may be waived, inferred or implemented around.**

## 4. Counts
| Class | Requirements (R1–R12) |
|---|---|
| REUSABLE (in scope) | R1, R2*, R9*, R10 |
| ADAPT | R4*, R5, R7*, R11 |
| MISSING | R4*, R6, R7*, R8 |
| BLOCKED_POLICY | R2*, R6, R8, R9*, R12 |
| BLOCKED_CONTRACT | R3 |
\* split classification (see table). The honest summary: **the review spine exists; connecting NLP to it, showing it to a reviewer, and closing a finding are the open work.**
