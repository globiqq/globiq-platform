# Phase 01 — Founder decision sheet (D-01 to D-17)

**Status: FOR FOUNDER DECISION. Every decision is `OPEN`. The "Recommended" column is a recommendation, not a decision. The last column is intentionally empty: nothing here is pre-filled, approved, verified or risk-accepted, and no ledger entry is created by this sheet.** Reasoning, evidence and alternatives for each row are in [`PHASE01_DECISION_REVIEW.md`](PHASE01_DECISION_REVIEW.md); the original wording is in [`OPEN_DECISIONS.md`](OPEN_DECISIONS.md) (unchanged). Baseline: `main` at `2ea8f5e`.

How to read "Needs": **F** = Founder decision; **M** = maintainer records it in the PR; **P** = an approved policy must exist first (`WP-G-*`); **C** = a contract with the AI/NLP side or storage must exist first.

## A. Decisions you can take now (nothing external blocks the decision itself)

| ID | Decision | Recommended | Alternatives | Needs | What it unblocks | Your decision |
|---|---|---|---|---|---|---|
| **D-01** | How Stage 08 enters the Backend | **A** advisory input bound to exact versions | B promote rules (blocked by `WP-G-04`) · C store as `ComparisonRun` (rejected: demo-rule DB constraints, AI-asserted outcome) | F (ledger event if protected behavior changes) | S09-WP-1 contract; later S09-WP-4 | ☐ approve A ☐ change ☐ defer |
| **D-02** | Location of Stage 09 docs; Backend treatment | keep folder; treat as Backend until the maintainer records otherwise; no WP ids or ledger entries | treat as non-Backend docs | M | PR handling of Phase 01 files | ☐ keep ☐ change |
| **D-05** | Unit policy for advisories | Backend rule governs any Backend outcome; consider strict mode for advisories | keep Stage 08 default (flag `UNITS_NOT_STATED`) | F | advisory wording; whether Stage 08 should run strict (NLP option) | ☐ strict ☐ default+flag ☐ defer |
| **D-12** | Sequencing against M4/M5 (**facts changed**: PR #76 is merged and accepted with limitations; no M4 closure record; M4-04/05/07 have no ledger rows) | read-only packages (WP-1/2/3) may start; protected writes (WP-4) wait for M4 closure | allow WP-4 once the reused guards are accepted, with limitations | F | scheduling of S09-WP-3/4/10 | ☐ keep ☐ change ☐ defer |
| **D-14** | Stage 08 hardening (report review section, additive `review_items[]`) as a **separate NLP task**; the portable snapshot test is **deferred** | yes, after D-01 | no change to Stage 08 | F (+ NLP owner) | S09-WP-2 | ☐ approve ☐ defer |
| **D-15** | Strongest wording for a fixture-declared relationship | never stronger than "synthetic test assignment, unverified" (the L-051 wording); `independently_verified` stays `false` | none recommended | F | advisory DTO and UI labels | ☐ approve ☐ change |
| **D-17** | Correct stale `apps/api/README.md` and `docs/README.md` | separate small PR (still stale on this baseline) | leave | M | accurate onboarding docs | ☐ approve ☐ defer |

## B. Contract decisions (you can decide the principle now; implementation waits for an external contract)

| ID | Decision | Recommended | Alternatives | Needs | Blocked implementation | Your decision |
|---|---|---|---|---|---|---|
| **D-04** | NLP → Backend value-state mapping | approve as written (`extracted→PRESENT`, `not_present→MISSING`, `ambiguous→AMBIGUOUS`, `unreadable→UNREADABLE`, `not_applicable→NOT_APPLICABLE`, `not_processed_failed→UNAVAILABLE`); ambiguous never `PRESENT` | adjust a target; defer | F + NLP owner; C (WP-M5-03) | S09-WP-1, S09-WP-5 | ☐ approve ☐ change ☐ defer |
| **D-10** | Evidence granularity | accept block-level (Stage 06), labelled; never claim word-level | require word-level (not available) | F + NLP owner; C (WP-M5-01/03) | S09-WP-6 (evidence viewer) | ☐ accept ☐ change |
| **D-11** | NLP → Backend transport and identity | Backend-initiated, exact-version, egress disabled for real data | push model | F; C (WP-M5-02/03/04, no records exist yet) | S09-WP-5 | ☐ approve ☐ defer |

## C. Policy-gated decisions (keep blocked unless you approve a policy; Phase 01 recommends nothing be implemented around them)

| ID | Decision | Recommended | Gate | Needs | Your decision |
|---|---|---|---|---|---|
| **D-03** | Family/pair mapping (keep Q8 `packing_slip` ↛ `PACKING_LIST`; `invoice` → `COMMERCIAL_INVOICE` accepted on the Backend side? BD-7) | keep Q8; show an advisory only for Founder-approved pairs, none by default (today 0 of 5 Stage 08 pairs are fully mapped) | owner decision Q8 / D-PL | P + NLP owner | ☐ keep Q8 ☐ change |
| **D-06** | Finding disposition (O29/O30) | keep blocked; no UI implying closure | `WP-G-01` `BLOCKED_POLICY` | P | ☐ keep blocked ☐ start policy |
| **D-07** | Free-text reviewer comments | not before D-06 | policy gate (new) | P | ☐ keep blocked |
| **D-08** | Clarification request / escalation | not in scope | policy gate (new) | P | ☐ keep blocked |
| **D-09** | Non-demo comparison rules; may a Stage 08 rule become a Backend rule version? | defer; revisit with D-01 option B | `WP-G-04` `BLOCKED_POLICY` | P | ☐ defer |
| **D-13** | Reviewer confidentiality boundary for real customers | synthetic only until approved | `WP-G-07` `BLOCKED_REAL_PILOT` | P | ☐ synthetic only |
| **D-16** | Real documents, provider egress, retention | out of scope for Stage 09 planning | `WP-G-03` `BLOCKED_REAL_DATA` | P | ☐ out of scope |

## D. What this sheet does not do
* It does not approve, verify or risk-accept anything, and it creates no ledger event, WP id or GQ-12 status.
* It does not authorize Phase 02 or any Stage 09 work package. Each package needs its own explicit Founder GO.
* Recording a decision is done by you, in the approval ledger (protected behavior) or by the maintainer in the PR (governance), not by editing this file.

## E. Suggested order if you want the shortest path to a first synthetic demo
D-01 → D-15 → D-05 → D-04 → D-12. These are the decisions that the advisory contract (S09-WP-1) and the reviewer read path (S09-WP-3) depend on. D-03 must stay at "keep Q8" for the demo, which means the demo can show no Stage 08 pair against the Backend's Invoice ↔ Packing List pair unless the NLP owner decides D-PL first.
