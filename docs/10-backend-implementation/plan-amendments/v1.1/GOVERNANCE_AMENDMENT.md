# Backend Implementation Plan v1.1 — Governance Amendment A1: Founder-Led Verification

> **PROPOSED — NOT APPROVED.** This amendment has no effect until the Founder / Backend Lead approves it in a dated, verifiable GitHub comment on its PR, and that approval is appended to the [approval ledger](../../source-of-truth/APPROVAL_LEDGER.md). Until then, **Plan v1.0 governs unchanged**. M0 exit stays **PENDING**, and WP-M1-01 stays **NOT AUTHORIZED**.

## 1. Version identity and supersession record

| Field | Value |
| --- | --- |
| Version | **Plan v1.1** = Plan v1.0 plus this amendment (A1). No other change. |
| Base | Plan v1.0, accepted under **L-023** (2026-11-29 02:59:09 UTC): manifest SHA-256 `d7e0491b0731bdef437c2ab034fd535415334705dad2d835b8365d61baece6f4`, package SHA-256 `1f866ef177a4c6c7402709198cb9b845e77adea41ca0f05a7bf9a9260c9f6496` (pin `plan_v1`) |
| v1.1 identity | The SHA-256 of [`FILE_MANIFEST_SHA256.csv`](FILE_MANIFEST_SHA256.csv) in this folder. It lists this file and [`CROSSWALK.csv`](CROSSWALK.csv) by SHA-256 and size, and CI verifies it on every run. The value is recorded in the approval comment and the ledger event, because a file cannot contain its own hash. |
| Kind | A formal governance change under [`11_PLAN_CHANGE_CONTROL.md`](../../Backend-Implementation-Plan/04_Final_Handoff/11_PLAN_CHANGE_CONTROL.md), items 1 and 6. **It is not a waiver or exception**, and it does not use the Exceptions clause of `09_CHANGE_CONTROL_AND_POLICY_EXCEPTIONS.md`. |
| Historical snapshot | Plan v1.0 stays byte-identical in its protected tree (item 6, "retain historical signed snapshot"). No protected original is edited. |
| Precedence | For the requirements marked `SUPERSEDED` or `AMENDED` in the crosswalk, this amendment governs from its effective time. Everything else in v1.0 is unchanged. |
| Effective | From the timestamp of the Founder's approval comment. **Not retroactive.** |
| Approver | Founder / Backend Lead |
| Supersedes | Only the engineering **independent human code review** requirement: GQ-12, AG-16 as a required gate, the DOR/DOD review items, the review-independence rules for PRs, the milestone-exit review requirement, and the reviewer fields in WP packets and templates. The crosswalk lists every one. |

### Item 6 checklist (plan versioning)

| Item 6 requirement | Where |
| --- | --- |
| Bump plan version | v1.0 → **v1.1** (this record) |
| New SHA manifest | [`FILE_MANIFEST_SHA256.csv`](FILE_MANIFEST_SHA256.csv) |
| Affected WP / review / test crosswalk | [`CROSSWALK.csv`](CROSSWALK.csv); impact summary in section 6 |
| Supersession note | This section |
| Retain historical signed snapshot | v1.0 is unchanged in `Backend-Implementation-Plan/`; L-001 to L-023 are unchanged |

## 2. Founder-Led Verification (FLV): the replacement rules

These rules apply to **every** Backend PR, task acceptance and milestone exit from the effective time onward.

| Rule | Requirement |
| --- | --- |
| **FLV-1 Reviewable PR** | Every change goes through a task branch and a reviewable PR targeting `main`. There is no direct push to `main`. |
| **FLV-2 Passing CI** | All required checks are configured and pass on the final PR head. Skipped, `BLOCKED_ENV`, `NOT_RUN` or failed checks are never a pass. |
| **FLV-3 Founder verification record** | A dated GitHub comment on the PR by the Founder / Backend Lead. It states what was examined: the diff against the allowed scope, the sources and decision statuses, the tests and their results, the CI run IDs, and the residual risks. AI review is assistive only and never counts as this record. |
| **FLV-4 Evidence-based acceptance** | Task acceptance is a ledger event that cites the FLV-3 comment, the CI runs and the execution record. The evidence-class rules are unchanged (`EXECUTED_REFERENCE_ONLY` is never a product pass). |
| **FLV-5 Human-controlled merge** | Only a human maintainer merges, by merge commit, after acceptance and green CI on the final commit. Agents never merge, deploy or approve. |
| **FLV-6 Honest labels** | The verification status is **`FOUNDER_VERIFIED`**. GQ-12 is recorded as "independent review NOT_PERFORMED (not required under v1.1)". Never write `REVIEWED`, "independent", "peer-reviewed" or "approved by reviewer" for owner or AI review. |
| **FLV-7 Security-sensitive code** | Applies to `R2-BACKEND-BEHAVIOR` touching authorization, and to all `R3-PROTECTED-STATE` work: tenant, role, membership, rights, maker-checker, Review/Link/Compare, holds, audit, migrations, worker command paths and protected state. In addition to FLV-1 to FLV-6, **all** of the following are mandatory, and each is blocking if it fails or is not executed (see the bullets after this table). |
| **FLV-8 Milestone exit** | A Founder milestone verification record (evidence, the exit criteria from the plan's milestone tables, carried items) plus a ledger exit event, labelled `EXITED_ON_FOUNDER_VERIFICATION (independent review NOT_PERFORMED)`. Every other exit criterion of `04_MILESTONE_ENTRY_EXIT_AND_NO_GO.md` still applies. |
| **FLV-9 Founder unavailable** | If the Founder / Backend Lead cannot verify, the task is `BLOCKED_REVIEWER`. There is no auto-accept and no bypass by admin grant. |

**FLV-7 mandatory evidence:**
- **(a) P0 negative-path tests** that apply to the change: tenant/BOLA, role or membership revocation, maker-checker (same person across accounts, unknown maker), rights, stale version, hold, audit, and idempotency or concurrency where relevant. They must be executed against the actual product (`EXECUTED_PRODUCT`).
- **(b) Real PostgreSQL integration evidence** wherever persistence, isolation, migration, RLS or concurrency is affected (GQ-08). SQLite or mocks are never accepted.
- **(c) Fail-closed authorization:** tests show that unknown or missing membership, role, rights or scope is denied.
- **(d) Audit verification:** a protected mutation and its audit record commit atomically, and an audit failure produces no effect.
- **(e) Documented risk acceptance:** before merge, a ledger event in which the Founder accepts, for that WP, the residual risk of no independent review, naming the compensating evidence.
- **(f) D1 worker command paths:** where the change touches internal worker command paths, the FLV-3 record explicitly covers their bypass tests and code review (see C-1).

No waiver, no reclassification of a P0 test to P1, and no "known failure" can unblock FLV-7. A failed, skipped or unexecuted mandatory test stays blocking until it really passes.

**Revisit trigger (not a requirement).** When an eligible independent reviewer joins Backend work, the Founder decides by a new amendment whether to reinstate independent review, at least for `R3-PROTECTED-STATE`. This aligns with the L-012 revisit.

## 3. Preserved: not changed by this amendment

| Area | Why it stays |
| --- | --- |
| **Product maker-checker and the product's independent Reviewer role** (D1; S4 invariants; S5/S6 operations O21, O22, O34; GQ-05; WP cards for Review/Link) | These are product authorization rules about who may approve documents in the application. They are not engineering code review. The "independent reviewer" wording in those requirements keeps its full meaning. |
| **Business authority, legal and data rights, real data, provider egress, commercial rules, Finding closure, D1.31** (GQ-15; AG-07 to AG-13; WP-G-01 to WP-G-09; `R4-POLICY-AUTHORITY`) | These belong to rightsholders and domain authorities. An engineering governance amendment cannot create them. |
| **Emergency admin recovery: two independent humans** (D1 DEC-14; AG-11; S4-R03; strategy line 116) | This is a product and operational separation rule, not code review. The Founder alone cannot satisfy it. |
| **Protected-state restrictions and P0 no-go rules** (DOD 3–5; GQ-03, GQ-04, GQ-06 to GQ-11 evidence and no-go rules) | These are unchanged, and FLV-7 reinforces them. |
| **Release separation** (GQ-14, AG-17); synthetic-only defaults | Unchanged. Task acceptance is not release. |
| **Change control: L0–L3 levels, escalation packet, non-waivable list** | Unchanged. This amendment is not a waiver. |
| **Agent limits** | Agents cannot approve, merge or deploy, or treat model output as human review. |
| **QA-owned approvals** (DOR "oracles approved by QA before code"; GQ-03 owner Aya / QA) | Not changed here; see C-3. |
| **History** | L-001 to L-023, W-001, R-001 and all execution records stay as recorded. Every historical GQ-12 stays **NOT_PERFORMED**. |

## 4. Conflicts and requirements this amendment cannot supersede

| ID | Requirement | Finding |
| --- | --- | --- |
| **C-1** | D1 `05_AUTHORIZATION_ADRS.md`: "bypass tests and code review for internal worker command paths" | This is in an **accepted D1 architecture decision**. A plan amendment cannot amend architecture; that would need L2 change control. The text does not say "independent", so FLV satisfies it **only** if the Founder's record explicitly covers those paths (FLV-7f). If D1 is read as requiring independent review, this amendment cannot relax it. |
| **C-2** | D1 DEC-14, AG-11: two-person emergency recovery | Not supersedable here (product and operational authority). Live recovery stays blocked. |
| **C-3** | QA roles: DOR oracle approval by QA, GQ-03 owner, R3 "QA+…", S5 "Aya: independent QA run evidence" | Out of scope. The amendment removes independent **code review**, not the QA role. Until decided, QA-owned approvals are handled per task in the WP authorization event, as in M0. |
| **C-4** | S5 `17_QUALITY_GATE_AND_PROGRESS.md`: "code review and signoff", "OPEN / real data gate" | This is an architecture item tied to the real-data gate, which stays blocked. It is not superseded. |
| **C-5** | Rights and legal authority | No governance amendment can create data, provider or legal rights. |
| **C-6** | Self-adoption | The amendment is approved by the person it relieves of independent review. That is inherent in solo governance. It is recorded openly and is not presented as independent approval. |

## 5. Residual risks

| Risk | Compensating controls |
| --- | --- |
| No second human examines security-sensitive code, so errors the author overlooks can ship. | FLV-7 product P0 negatives, real PostgreSQL evidence, fail-closed and audit tests, a per-WP risk acceptance, and mutation proofs where practical |
| AI-written code is verified by the person who instructed it. | FLV-3 checklist; AI review never counts; honest labels (FLV-6) |
| Outsiders (customers, auditors, a later pilot or production gate) may require independent review. | Labels never claim independence. Real-data, pilot and release gates (AG-07, AG-13, AG-17) are unchanged and may still require it. |
| Two other admins can merge or push (L-012). | FLV-5; `main-guard`; the L-012 revisit |
| Founder availability becomes a single point of failure. | FLV-9 (`BLOCKED_REVIEWER`, no auto-accept) |

## 6. Impact summary

The detailed mapping is in [`CROSSWALK.csv`](CROSSWALK.csv).

| Item | Before (v1.0) | After (v1.1) |
| --- | --- | --- |
| GQ-12 | Independent human review, every PR | FLV-1 to FLV-6, every PR. Historical entries stay NOT_PERFORMED. |
| AG-16 | Required gate, OPEN | No longer a required gate. Its factual status stays **OPEN** (no independent reviewer exists) and is **never** recorded as met or passed. |
| DOR / DOD | "Human review availability"; DOD 6 independent review | Founder availability; DOD 6 replaced by FLV-3. DOD 1–5, 7 and 8 unchanged. |
| Review rules (RACI, independence rule, R2/R3 tiers) | Second eligible human for founder-authored sensitive PRs; otherwise `BLOCKED_REVIEWER` | FLV-7 for sensitive code; `BLOCKED_REVIEWER` only if the Founder is unavailable |
| WP packets (53) and policy gates (9) | The pre-implementation pin list includes an "independent human reviewer" | Pin the "Founder verifier (not independent)" instead; every other pin is unchanged |
| Milestone exits M0–M7 | "Each exit requires evidence and independent review" | FLV-8. Every other exit and NO-GO criterion is unchanged. |
| Status vocabulary | `REVIEWED` = independent review evidence attached | Unchanged; v1.1 produces `FOUNDER_VERIFIED`, never `REVIEWED` |
| Repository docs (`CONTRIBUTING.md` review rules, PR template, `M0_EXIT_RECORD.md`) | v1.0 wording | Updated in a follow-up PR **after** approval. This PR does not change them. |

## 7. Approval

The amendment becomes effective only when the Founder posts a dated comment on its PR. That comment should approve Plan v1.1 Governance Amendment A1 as proposed, name the v1.1 manifest SHA-256, and confirm the effective time and non-retroactivity. The ledger event then appended would record:

> **L-024 — Plan v1.1 Governance Amendment A1 approval.** APPROVED; effective from the comment's timestamp; not retroactive. It names the manifest SHA-256 and the base Plan v1.0 (L-023). It supersedes only the crosswalk rows marked SUPERSEDED or AMENDED. Historical GQ-12 entries stay NOT_PERFORMED. AG-16 stays OPEN as a fact and is no longer a required gate. It does not close M0, authorize WP-M1-01 or any WP, change any D1, ADR or architecture status, or resolve C-1 to C-6.

M0 exit, WP-M1-01 and the follow-up documentation updates each remain separate decisions.
