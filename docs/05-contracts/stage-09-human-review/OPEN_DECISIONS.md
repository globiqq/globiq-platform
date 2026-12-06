# Open decisions for the Founder

**Status: PLANNING ONLY. Every row is OPEN. The recommended answer is a recommendation, not a decision**; nothing is recorded as approved, and no recommendation may be treated as authority. Decisions that change protected behavior need a ledger event by the Founder; this file creates none. Labels: `POLICY_GATED` = needs an approved policy before implementation; `CONTRACT` = needs a technical contract decision.

| ID | Decision | Recommended | Blocks | Type |
|---|---|---|---|---|
| **D-01** | How does Stage 08 enter the Backend? **A** advisory input · **B** promote its rules into the Backend rule path · **C** store `cmp-0.1` as a `ComparisonRun` | **A** now; B only after a rule publisher exists; **C rejected** (AI would assert an outcome; DB constraints; no blind trust) | WP-1, WP-4 | architecture |
| **D-02** | Where do Stage 09 docs live, and is this package a Backend change for FLV purposes? (proposed here: `docs/05-contracts/stage-09-human-review/`) | keep; treat as Backend until the maintainer records otherwise; no WP ids/ledger entries created | docs PR | governance |
| **D-03** | Family/pair mapping: `invoice → COMMERCIAL_INVOICE` is allowed; `packing_slip → PACKING_LIST` was **declined** (Q8). Is any Stage 08 pair ever shown against the Backend's Invoice ↔ Packing List pair? | keep Q8; display the advisory only for pairs the Founder approves, none by default | WP-1, WP-4, WP-7 | `POLICY_GATED` |
| **D-04** | Value-state mapping NLP → Backend (`extracted→PRESENT`, `not_present→MISSING`, `ambiguous→AMBIGUOUS`, `unreadable→UNREADABLE`, `not_applicable→NOT_APPLICABLE`, `not_processed_failed→UNAVAILABLE`) | approve as written; ambiguous never `PRESENT` | WP-1, WP-5 | `CONTRACT` |
| **D-05** | Unit policy: Backend requires a present equal unit (else `INCONCLUSIVE`); Stage 08 default compares unit-less numbers with `UNITS_NOT_STATED` (strict mode refuses) | the **Backend rule governs any Backend outcome**; Stage 08 advisory keeps its flag; consider enabling strict mode for advisories (audit decision 6) | WP-1, WP-4 | `POLICY_GATED` |
| **D-06** | Finding disposition (O29/O30, `WP-G-01`): who proposes, who closes, reason taxonomy, evidence sufficiency, conflict and audit rights | keep **blocked**; do not ship a UI that implies closure | WP-9 | `POLICY_GATED` |
| **D-07** | Free-text reviewer comments: allowed? bounded how? what data classification? | not before D-06; if approved, a **new operation** with structured/bounded text and its own audit rights | WP-8 | `POLICY_GATED` |
| **D-08** | Clarification request / escalation: is it a product operation at all? | not in scope; no existing policy permits it | WP-8 | `POLICY_GATED` |
| **D-09** | Non-demo comparison rules (`WP-G-04`): who publishes; may a Stage 08 rule become a Backend rule version? | defer; revisit with D-01 option B | WP-8, later | `POLICY_GATED` |
| **D-10** | Evidence granularity for the first reviewer view: Stage 06 is **block-level** | accept, labelled; never claim word-level or "confirmed by location" | WP-6, WP-7 | `CONTRACT` |
| **D-11** | NLP → Backend transport and identity: Backend-initiated request (O16) vs push; how an NLP producer is commissioned under the worker-authority pattern | Backend-initiated, exact-version, egress disabled for real data (M5-04) | WP-5 | `CONTRACT` |
| **D-12** | Sequencing against M4/M5: may Stage 09 write packages start before M4 closes and PR #76 is accepted? | read-only packages (WP-1/2/3) may start; protected writes (WP-4) wait for M4 closure | WP-4, WP-10 | governance |
| **D-13** | Reviewer confidentiality boundary for real customers (`WP-G-07`) | synthetic only until approved | real pilot | `POLICY_GATED` |
| **D-14** | Stage 08 hardening (report review section; additive `review_items[]`; portable snapshot test): approve as a separate NLP task? | yes, after D-01; additive and minor | WP-2 | NLP scope |
| **D-15** | Is a fixture-declared relationship ever shown in the Backend as anything stronger than "synthetic test assignment, unverified"? | never; mirror the Mapping B wording of L-051 | WP-1, WP-7 | `POLICY_GATED` |
| **D-16** | Real documents/customers, provider egress, retention (`WP-G-03`) | out of scope for Stage 09 planning | real data | `POLICY_GATED` |
| **D-17** | Stale documentation (`apps/api/README.md`, `docs/README.md`): correct in a separate small PR? | yes, separate | — | docs |

## Items recorded as known limitations (not decisions)
* Stage 08 report inconsistency (see the mapping document §8) — fix deferred (D-14).
* Stage 08 snapshot-test regression on the repository copy — **deferred by the Founder; not investigated; not blocking**.
* Backend demo rule ≠ Stage 08 rules (IP03 would be `NOT_RUN`/`INCONCLUSIVE` in the Backend today).
* PV-05 gross weight `UNRESOLVED_REFERENCE_DISCREPANCY` (M3 record).
* Freshness qualified for one synthetic lineage only; O24 not accepted.
