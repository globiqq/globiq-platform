# Phase 01 — review of decisions D-01 to D-17

**Status: PLANNING / REVIEW ONLY. Every decision below is still `OPEN`. Nothing in this file is an approval, a verification or a risk acceptance, and no recommendation is recorded as a decision.** The "proposed disposition" is this phase's suggestion for what the Founder may do next, not an outcome. The decisions come from [`OPEN_DECISIONS.md`](OPEN_DECISIONS.md) (preserved unchanged). Evidence IDs (`CMP-01`, `GATE-01`, ...) refer to [`PHASE01_READINESS_REPORT.md`](PHASE01_READINESS_REPORT.md). Baseline: `main` at `2ea8f5e5ca13aeb23c514afd9ddb02ef4b77e113` ([`PHASE01_BASELINE_RECORD.md`](PHASE01_BASELINE_RECORD.md)).

## How the decisions are classified

| Class | Meaning |
|---|---|
| **1 · Baseline-safe technical** | The conservative answer adds no authority and changes no protected behavior; a maintainer records it. |
| **2 · Founder approval required** | Changes the architecture, sequencing or scope; needs a Founder decision (and a ledger event where protected behavior is affected). |
| **3 · Backend policy-gated** | Needs an approved Backend/business policy first (`WP-G-*` or an owner decision). Cannot be implemented around. |
| **4 · External contract dependency** | Needs a contract between Backend and AI/NLP (or storage) that does not exist yet. |
| **5 · Deferred** | Out of scope for Stage 09 planning now. |

Summary: **1:** D-02, D-17 · **2:** D-01, D-12, D-14 · **3:** D-03, D-05, D-06, D-07, D-08, D-09, D-13, D-15, D-16 · **4:** D-04, D-10, D-11 · **5:** D-16 (secondary).
Facts that changed since the package was written (baseline `a0d33c0` → `2ea8f5e`) are called out where they matter, mainly in D-12.

## Existing authoritative sources found (and their exact scope)

| Source | What it says | Scope / what it does **not** do |
|---|---|---|
| NLP owner decision Q8, recorded in `services/document-processor/ragab_nlp/BACKEND_AI_INTEGRATION_PROPOSAL.md` (status update 2026-12-04) | `packing_slip` → `PACKING_LIST`: **not mapped** (equivalence is the NLP owner's undecided D-PL) | NLP-owner decision about NLP vocabulary; not a Backend approval |
| NLP owner decision of 2026-11-20 in `ragab_nlp/config/comparison_pairs.json` (`type_label_notes`) | the pair label "Invoice" means the canonical type `invoice` (aliases Invoice, Commercial Invoice); `packing_slip` is not equated with an international Packing List | NLP-side labelling; Backend acceptance of `invoice` → `COMMERCIAL_INVOICE` is still an open question (BD-7 in the proposal) |
| Policy-gated backlog `docs/10-backend-implementation/Backend-Implementation-Plan/02_Work_Breakdown/06_POLICY_GATED_BACKLOG.md` | `WP-G-01` `BLOCKED_POLICY`; `WP-G-03` `BLOCKED_REAL_DATA`; `WP-G-04` `BLOCKED_POLICY`; `WP-G-07` `BLOCKED_REAL_PILOT` ("default-deny/disabled; no inferred approval") | gates, not approvals; a protected original, not edited |
| Approval ledger L-077 to L-082 | WP-M4-02 (O24 explicit recheck) qualified, GO granted, **FOUNDER_VERIFIED**, **ACCEPTED_WITH_LIMITATIONS**, **TASK_ACCEPTED_WITH_LIMITATIONS**, 2026-12-05 | synthetic, one approved lineage only; not an authority for Stage 09 |
| Approval ledger L-073 to L-076, L-083 to L-090 | WP-M4-01 (O36 freshness), WP-M4-03 (O31 late provenance) and WP-M4-06 (idempotency recovery) accepted with limitations | synthetic engineering scope only |
| Approval ledger L-051 | Founder-attested Mapping B for synthetic test only: "an authored test assignment, not proof of a real shipment" | the wording D-15 proposes to mirror; grants no real relationship |
| `M3_EXIT_RECORD.md` (L-072) | M3 closed with limitations, synthetic engineering only; no customer-data, provider, production authority | milestone record |
| CONTRIBUTING.md "Which changes are Backend changes" | unclear cases are treated as Backend until the maintainer records otherwise in the PR | the default behind D-02 |
| Phase 01 task instruction §7 | the Stage 08 snapshot regression is explicitly deferred | an instruction in the task, not a ledger event |

No ledger row approves any of D-01 to D-17. The tool looks for ledger rows that name a policy gate (`GATE-*`) and found none with approval-like wording for WP-G-01/03/04/07.

---

## D-01 — How does Stage 08 enter the Backend?
* **Class:** 2 · Founder approval required (architecture; protected behavior).
* **Question:** advisory input (**A**), promote Stage 08 rules into the Backend rule path (**B**), or store `cmp-0.1` as a `ComparisonRun` (**C**).
* **Existing recommendation:** **A** now; B only after a rule publisher exists; **C rejected**.
* **Alternatives and consequences:** **A** keeps the Backend's own human-reviewed comparison authoritative and needs one new append-only advisory record (a protected write, so FLV-7: migration, PostgreSQL evidence, audit). **B** needs the comparison-rule publisher authority (`WP-G-04`, blocked). **C** is incompatible today: the `ComparisonRun` DB constraints (`comparison_demo_rule_fixed`, `comparison_demo_reliance_unknown`) pin the demo rule, and a run computed outside the Backend would be an AI-asserted outcome (CMP-02: the two outcome vocabularies share no value; the Backend has zero references to `cmp-0.1`).
* **Dependencies:** D-03, D-04, D-05 (for the contract), `WP-G-04` (for B), M4 closure for the guards a stored advisory reuses.
* **Approval authority:** Founder / Backend Lead, recorded as a ledger event if protected behavior changes. No approval exists.
* **Proposed disposition:** `READY_FOR_FOUNDER_DECISION` (recommend A).
* **Implementation implications:** A unlocks S09-WP-1 (contract) and, later, S09-WP-4. Phase 01 implements none of it.

## D-02 — Where do Stage 09 documents live, and is the package a Backend change?
* **Class:** 1 · Baseline-safe technical (governance default).
* **Question:** keep `docs/05-contracts/stage-09-human-review/` and treat it as Backend for FLV purposes?
* **Existing recommendation:** keep; treat as Backend until the maintainer records otherwise; no WP ids or ledger entries.
* **Alternatives and consequences:** treat as a non-Backend docs change (fewer rules, but unclear cases must default to Backend per CONTRIBUTING); move the folder (churn, no benefit).
* **Existing authority:** CONTRIBUTING.md ("If it is unclear whether a change is Backend, treat it as Backend until the maintainer records otherwise in the PR") and CLAUDE.md. Phase 01 followed that default: no WP id, GQ-12 status or ledger entry was created.
* **Approval authority:** the maintainer, in the PR. **Proposed disposition:** `APPLIED_AS_DEFAULT`; the maintainer may record otherwise.
* **Implications:** the Phase 01 tool and documents are reviewed under the Backend rules (a reviewable PR, Founder verification by a dated PR comment). `scripts/stage09_readiness/` is not one of the paths CONTRIBUTING lists, but it inspects Backend contracts, so it is handled the same way.

## D-03 — Family and pair mapping
* **Class:** 3 · Backend policy-gated.
* **Question:** `invoice` → `COMMERCIAL_INVOICE` is allowed; `packing_slip` → `PACKING_LIST` was declined (Q8). Is any Stage 08 pair ever shown against the Backend's Invoice ↔ Packing List pair?
* **Existing recommendation:** keep Q8; show the advisory only for pairs the Founder approves, none by default.
* **Alternatives and consequences:** approve `packing_slip` ≡ `PACKING_LIST` (the NLP owner has not decided it; field coverage differs); approve a different pair; show none (current default).
* **Evidence:** CMP-01. Of the five closed Stage 08 pairs, **0 of 5** have both types with a recorded mapping; `invoice` is mapped by an NLP-owner decision, `packing_slip` is declined, and `credit_note`, `goods_received_note`, `purchase_order`, `shipping_order` have no recorded decision. NLP also has a separate `packing_list` type that appears in no Stage 08 pair and has no recorded decision.
* **Dependencies:** the NLP owner's D-PL; Backend acceptance of `invoice` → `COMMERCIAL_INVOICE` (BD-7); `WP-G-09` for new families.
* **Approval authority:** Founder with the NLP owner. **Proposed disposition:** `BLOCKED_POLICY` (keep Q8 until decided).
* **Implications:** with Q8 in force, no Stage 08 result can be shown against the Backend's pair; an advisory display cannot start for the current five pairs.

## D-04 — NLP → Backend value-state mapping
* **Class:** 4 · External contract dependency (contract decision).
* **Question:** approve `extracted→PRESENT`, `not_present→MISSING`, `ambiguous→AMBIGUOUS`, `unreadable→UNREADABLE`, `not_applicable→NOT_APPLICABLE`, `not_processed_failed→UNAVAILABLE`.
* **Existing recommendation:** approve as written; an ambiguous value never becomes `PRESENT`.
* **Alternatives and consequences:** adjust a target (for example a distinct error state, which the Backend does not have); defer (no ingress possible).
* **Evidence:** CMP-03. All six Stage 07 states have an entry; every target is an existing Backend value state; `ambiguous` maps to `AMBIGUOUS`. The mapping is a **proposal**; the tool quotes it and applies none.
* **Dependencies:** WP-M5-03 (Backend ↔ AI extraction contract; no record of it exists in `source-of-truth/`); D-01.
* **Approval authority:** Founder / Backend Lead with NLP owner confirmation. **Proposed disposition:** `READY_FOR_FOUNDER_DECISION`; implementation `BLOCKED_CONTRACT`.
* **Implications:** needed before any ingress or advisory DTO (S09-WP-1, S09-WP-5).

## D-05 — Unit policy
* **Class:** 3 · Backend policy-gated.
* **Question:** the Backend rule needs a present, equal unit on both sides (else `INCONCLUSIVE`); Stage 08 compares unit-less numbers by default and flags `UNITS_NOT_STATED` (strict mode refuses).
* **Existing recommendation:** the Backend rule governs any Backend outcome; consider strict mode for advisories.
* **Alternatives and consequences:** keep Stage 08's default (more advisories, each carrying the flag); require strict mode (fewer, safer advisories); neither changes the Backend rule.
* **Evidence:** CMP-05. Of the six bundled results, four carry `UNITS_NOT_STATED` (the two refusals compare nothing).
* **Approval authority:** Founder (policy owner for rule semantics). **Proposed disposition:** `READY_FOR_FOUNDER_DECISION` for the advisory display; Backend semantics unchanged.
* **Implications:** shapes the advisory DTO wording and whether Stage 08 should run in strict mode (an NLP-side option, D-14).

## D-06 — Finding disposition (O29/O30)
* **Class:** 3 · Backend policy-gated.
* **Question:** who proposes, who closes, reason taxonomy, evidence sufficiency, conflict and audit rights.
* **Existing recommendation:** keep blocked; ship no UI that implies closure.
* **Evidence:** GATE-01. `WP-G-01` is `BLOCKED_POLICY`; the Backend `Finding` constraint allows only `disposition = OPEN` and `field = quantity`; there is no disposition operation in code.
* **Alternatives and consequences:** approve a policy (then S09-WP-9 can be planned); keep blocked (reviewers can read findings, never close them).
* **Approval authority:** Founder / authorized policy owner. **Proposed disposition:** `BLOCKED_POLICY`.
* **Implications:** the reviewer UI must show findings as open and must not contain a closure control.

## D-07 — Free-text reviewer comments
* **Class:** 3. **Recommendation:** not before D-06; if approved, a new bounded operation with its own audit rights.
* **Evidence:** GATE-03: no model has a comment, escalation or clarification field and no Stage 6 operation exists for one.
* **Consequences:** free text raises data-classification and injection questions that the current audit model does not cover.
* **Authority:** Founder / policy owner. **Proposed disposition:** `BLOCKED_POLICY`. **Implications:** no comment box in any Stage 09 UI.

## D-08 — Clarification request and escalation
* **Class:** 3. **Recommendation:** not in scope; no existing policy permits it.
* **Evidence:** GATE-03 (same).
* **Authority:** Founder / policy owner. **Proposed disposition:** `BLOCKED_POLICY`. **Implications:** none for Phase 01 or S09-WP-1/3/4.

## D-09 — Non-demo comparison rules (`WP-G-04`)
* **Class:** 3. **Question:** who publishes comparison rules; may a Stage 08 rule become a Backend rule version?
* **Recommendation:** defer; revisit with D-01 option B.
* **Evidence:** GATE-02. `WP-G-04` is `BLOCKED_POLICY`; the Backend's only rule is `demo_quantity_lot`, status `DEMO_TEST_ONLY_NOT_QUALIFIED_FOR_TRADE`.
* **Consequences:** until a publisher authority exists, no Backend outcome can rest on a Stage 08 rule.
* **Authority:** Founder / authorized policy owner. **Proposed disposition:** `BLOCKED_POLICY` (deferrable).
* **Implications:** the Backend compares `quantity` only; the other 23 of 24 Stage 08 compared fields have no Backend home (CMP-04).

## D-10 — Evidence granularity for the first reviewer view
* **Class:** 4 · External contract dependency (also a labelling decision).
* **Question:** accept block-level evidence (Stage 06) and label it as such.
* **Recommendation:** accept, labelled; never claim word-level or "confirmed by location".
* **Evidence:** CMP-06. Stage 07/08 carry block-level evidence ids (`ev_` + 16 hex) bound to the PDF digest; the Backend has no field that stores or resolves a Stage 06 id (0 files), its locator status is the constant `UNAVAILABLE`, and its extraction evidence is the constant `FICTIONAL_FIXTURE_NO_SOURCE_PDF`.
* **Dependencies:** WP-M5-01 (storage lifecycle), WP-M5-03 (contract); S09-WP-6.
* **Authority:** Founder with NLP owner. **Proposed disposition:** the labelling decision is `READY_FOR_FOUNDER_DECISION`; showing evidence at all is `BLOCKED_CONTRACT`.
* **Implications:** until dereference exists, a reviewer view can show "evidence unavailable", never a fabricated location.

## D-11 — NLP → Backend transport and identity
* **Class:** 4 · External contract dependency.
* **Question:** Backend-initiated request (O16) versus push; how an NLP producer is commissioned under the worker-authority pattern.
* **Recommendation:** Backend-initiated, exact-version, egress disabled for real data (M5-04).
* **Evidence:** CMP-07. Stage 08 inputs carry NLP ids (`doc_<hex>`, `out_<hex>`) and SHA-256 source digests; the Backend identifies versions by UUID and `dv-syn-*` fixture ids; all 12 inspected inputs resolve to `UNKNOWN` against the Backend's known fixture digests; no mapping exists. The Backend has no ingress for `out-0.1` or `cmp-0.1`.
* **Dependencies:** WP-M5-02 (dispatcher), WP-M5-03 (contract), WP-M5-04 (provider boundary, `EGRESS_DISABLED_UNTIL_RIGHTS`): none has a record in `source-of-truth/`; M5-01/02/04 have only deferred-QA stubs.
* **Authority:** Founder / Backend Lead. **Proposed disposition:** `BLOCKED_CONTRACT`.
* **Implications:** S09-WP-5 stays blocked; a fixture-based first slice does not need it.

## D-12 — Sequencing against M4/M5
* **Class:** 2 · Founder approval required (governance). **Facts have changed.**
* **Question:** may Stage 09 write packages start before M4 closes and PR #76 is accepted?
* **Recommendation (original):** read-only packages (S09-WP-1/2/3) may start; protected writes (S09-WP-4) wait for M4 closure.
* **What changed:** PR #76 (WP-M4-02) is **merged and accepted with limitations** (L-077 to L-082). WP-M4-01, M4-03 and M4-06 are also accepted with limitations (L-073 to L-076, L-083 to L-090). **No M4 exit or closure record exists**, and WP-M4-04, M4-05 and M4-07 have no ledger rows, so M4 closure is not recorded. The question is now about M4 closure, not PR #76.
* **Alternatives:** wait for M4 closure before any Stage 09 write; allow S09-WP-4 after the guards it reuses (O24, O31, O36, idempotency recovery) are accepted, with explicit limitations; keep the original sequencing.
* **Authority:** Founder. **Proposed disposition:** `READY_FOR_FOUNDER_DECISION` (re-state the question against the real M4 position).
* **Implications:** S09-WP-10 ("recheck integration") loses its "PR #76 accepted" gate, but nothing authorizes it, and O24 is qualified only for the approved fixture lineage.

## D-13 — Reviewer confidentiality boundary for real customers (`WP-G-07`)
* **Class:** 3. **Recommendation:** synthetic only until approved.
* **Evidence:** GATE-04. `WP-G-07` is `BLOCKED_REAL_PILOT`; the M3 exit record denies customer-data, provider, operational and production authority.
* **Authority:** Founder / policy owner. **Proposed disposition:** `BLOCKED_POLICY`. **Implications:** every Stage 09 deliverable stays synthetic-only.

## D-14 — Stage 08 hardening as a separate NLP task
* **Class:** 2 · Founder approval required (NLP scope).
* **Question:** approve report review section = non-`MATCH` set, additive structured `review_items[]`, portable snapshot test?
* **Recommendation:** yes, after D-01; additive and minor.
* **Consequences:** changes Stage 08 files, so it must be a separate, explicitly authorized NLP task. The **snapshot-test part is explicitly deferred** by the Founder's instruction in this task (§7). On this checkout it still fails: 1 failed in the NLP suite, with 56 pinned files of which 3 are absent (BASE-02); the cause was not investigated, as instructed.
* **Authority:** Founder (and the NLP owner for NLP code). **Proposed disposition:** `READY_FOR_FOUNDER_DECISION` for the report/`review_items` part after D-01; snapshot part `DEFERRED`.
* **Implications:** Phase 01 changed no Stage 08 file; the Backend must read structured fields, never the Markdown report.

## D-15 — How strongly may a fixture-declared relationship be shown?
* **Class:** 3 · Backend policy-gated (wording authority).
* **Recommendation:** never stronger than "synthetic test assignment, unverified"; mirror the Mapping B wording of L-051.
* **Evidence:** CMP-08 `PASS`: all six inspected results are `synthetic_fixture_assumed` or `unresolved` with `independently_verified: false`; the schema fixes it to the constant `false`; the tool treats a `true` value as a failure.
* **Alternatives and consequences:** any stronger wording would risk presenting a manifest assumption as a verified link (only O22, an independent human act, creates a `VersionScopeLink`).
* **Authority:** Founder. **Proposed disposition:** `READY_FOR_FOUNDER_DECISION` (the conservative answer costs nothing and is already enforced by the schema).
* **Implications:** the advisory DTO must keep the `independently_verified` field and may never set it `true`.

## D-16 — Real documents, provider egress, retention (`WP-G-03`)
* **Class:** 3 and 5 · policy-gated and out of scope. **Recommendation:** out of scope for Stage 09 planning.
* **Evidence:** GATE-04: `WP-G-03` is `BLOCKED_REAL_DATA`; the Backend extraction producer is the local mock (no model, no file I/O).
* **Authority:** Founder / policy owner. **Proposed disposition:** `DEFERRED` (blocked). **Implications:** nothing in Phase 01 may touch a real document or send content anywhere.

## D-17 — Stale documentation
* **Class:** 1 · Baseline-safe technical (documentation).
* **Question:** correct `apps/api/README.md` and `docs/README.md` in a separate small PR?
* **Evidence:** still stale on this baseline: `apps/api/README.md` line 9 says "directory architecture only; no API server or production DB exists here yet", and `docs/README.md` still describes `10-backend-implementation` as "not implemented". The package itself also drifted (BASE-01, see the baseline manifest).
* **Consequences:** `apps/api/` is a Backend path under CONTRIBUTING, so that PR follows the Backend rules; a docs-only correction needs no behavior change.
* **Authority:** the maintainer. **Proposed disposition:** `READY_FOR_FOUNDER_DECISION` as a separate PR (not done in Phase 01, which was scoped to the readiness tool and Phase 01 documents).
