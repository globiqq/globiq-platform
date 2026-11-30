# Backend Implementation Plan v1.2 — A2 Simplified Agent Delivery Workflow

> **PROPOSED — NOT EFFECTIVE.** This is a prospective engineering-process amendment. It must complete the **currently effective v1.1** change-control/adoption requirements before use. No existing approval, blocked gate, or historical event is retroactively changed. A merged amendment is not permission to handle real customer data or deploy.

## 1. Identity, source, precedence

- New version: **v1.2 = approved v1.0 + approved v1.1 (A1) + this A2**. This is a **governance/workflow change**, not a rewrite of the original signed implementation plan.
- Source of record: `Backend-Implementation-Plan/04_Final_Handoff/11_PLAN_CHANGE_CONTROL.md`, item 6: new version, file-hash manifest, affected review/test/WP crosswalk, supersession note, preserve signed originals.
- A2 supersedes **only** engineering execution and administrative review steps listed as `SUPERSEDED` or `AMENDED` in `CROSSWALK.csv`. Source-of-truth decisions, approved D1 and architecture, 62 work packages, their hard dependencies, risk boundaries and product security rules remain in force.
- The original v1.0 and v1.1 files are immutable historical snapshots. Keep the append-only ledger intact. Statuses `ACCEPTED` / `PROPOSED` / `DEFERRED` remain exactly as recorded unless their own qualified decision process changes them.
- One-time adoption: on this governance PR the Founder explicitly approves the **final** A2 content/manifest under the **currently effective** review rules; the required **one-time** plan-activation event is appended to the approval ledger with a link to that actual Founder approval; final-head CI passes; then the **Founder personally merges**. Only after this activation may future ordinary eligible work use this workflow. Do not treat the Founder's request to draft v1.2 as its final formal adoption.

## 2. The five-step workflow — for all eligible synthetic/nonproduction Backend development

**Step A — Agent plans, once.** User gives Codex one `WP ID / bounded vertical slice` and the canonical sources. Codex verifies source/decision statuses, accepted dependencies, environment and data rights; returns a *short executable plan* specifying: goal, exact WPs, allowed files, approach, security invariants, relevant positive/P0 negative tests, real PostgreSQL when needed, rollback/stop conditions and what is excluded. No recurring preflight packets, approval issues or per-WP ledger proposal. For large work, split into coherent PR-sized slices; do not bypass dependencies.

**Step B — Founder gives one GO.** Founder reviews the plan and replies `GO` / `موافق` or requests adjustments in the Codex conversation. This is the human implementation instruction for the **specific proposed scope**. No separate QA oracle comment, infrastructure comment, per-WP ledger event or authorization issue is required for an eligible synthetic/nonproduction engineering slice. In its PR, Codex names the approved plan/scope and truthfully states that the approval occurred in conversation (do not fabricate a GitHub permalink). Substantive scope expansion or a genuinely new source/authority gate requires a new decision; ordinary fixes do not.

**Step C — Codex implements and proves.** Create a feature branch from rechecked `main`; make cohesive commits; write code **and tests together**; run appropriate local and CI commands. Open **one Draft PR** with actual evidence. Report executed/failed/skipped commands, exact commit, test type (`TEST_FOUNDATION`, `EXECUTED_REFERENCE_ONLY`, `EXECUTED_PRODUCT`), synthetic fixture provenance, DB/migration proof and residual risks; never imply all 103 Stage11 tests ran if they did not. Codex must not merge, approve its own PR, deploy, claim legal rights or mark a test PASS without execution.

**Step D — ChatGPT performs advisory code review.** The Founder asks ChatGPT to open the actual PR via GitHub and examine the **current final diff, relevant sources, CI checks, security-sensitive paths and evidence**. Output exactly one of `READY_FOR_FOUNDER_MERGE`, `CHANGES_REQUIRED` or `BLOCKED`, with concise findings. This is **AI-assisted, not independent human review**. If a material problem exists, Codex fixes the **same PR** and reruns affected and required final-head CI; return to Step D, **not** to the administrative planning loop.

**Step E — Founder merges.** Only the Founder/human maintainer decides and performs a **merge commit** after checking the advisory review, intended scope and **all mandatory applicable CI/P0 gates** on the current head. The merge is the ordinary engineering-task acceptance record (PR body + commits + CI). No repeated FLV-3 comment or FLV-4 per-WP ledger event; no agent self-approval. A merge is **not** independent QA, policy acceptance, real-data authorization, architecture ADR signoff or deployment approval.

## 3. A single evidence-bearing PR instead of approval paperwork

Every eligible delivery PR needs: linked WP IDs and source versions; the short approved plan; diff summary and bounded scope; machine-verifiable commands/CI URLs and exact final head; relevant tests including denied paths; synthetic/test data rights; migration/rollback notes if applicable; failures/NOT_RUN; and residual risks. A small structured section in the PR replaces repetitive execution records and issue/comment chains. Historical records are never deleted or rewritten.

**No separate ordinary-work ledger event or milestone-exit administrative ceremony** is needed *prospectively*. Internal milestone completion is tracked from merged PRs, dependency checks and actual test coverage; any mandatory release, architecture, policy or real-data signoff stays separate and may still require an explicit record. Cross-milestone work may proceed when **actual prerequisite WPs**, not an administratively pending milestone-exit comment, are accepted; do not invent acceptance for earlier unmerged/untested work.

Agent plans and user approvals can be grouped into a **bounded sequence of up to three closely related WP-sized slices**, but each PR must have coherent scope, reviewable diff, independently attributable test outcomes and satisfied predecessors. A GO never grants access to production, customer data or sensitive external providers.

## 4. Non-negotiable safety and quality gates

- Relevant P0 negative and positive tests **must actually pass** for the affected behavior: cross-tenant/BOLA, active membership, role/right revocation, maker-checker, version/scope, current hold, audit, idempotency, concurrency, worker bypass where applicable. Do not weaken an oracle, relabel P0, or treat skipped tests as green.
- Any persistence/migration/isolation/concurrency claim requires **real PostgreSQL evidence** in the correct environment. Isolated fixture evidence **never** becomes product security evidence. Never connect to local/persistent/production DBs without separately authorized scope.
- Protected state writes stay **fail closed** if live rights, valid maker-checker independence, version, current hold or atomic audit cannot be verified; security-critical paths cannot use permissive stubs.
- No unapproved real/customer documents, external provider access, restricted datasets, business rule publication, Finding closure, live emergency recovery or production rollout. Qualified rightsholder/business/security permissions and **two-person emergency recovery** cannot be replaced by the Founder or AI.
- A current accepted D1/Stage 4/architecture requirement cannot be silently superseded by this engineering-plan amendment. If the exact source requires a qualified *separate human* for the intended act, stop **only that act** and seek the actual authority; work on unaffected synthetic components can continue.
- Mandatory P0/CI failure or unverified target means `BLOCKED`. AI review does not confer independent QA status. Stage11's 103 mapped tests remain `NOT_RUN` until each is really executed; the full M6 pass and any release approval remain distinct.
- Preserve the v1.1 FLV-7 technical controls applicable to sensitive code; **replace the per-WP residual-risk ledger event** with an explicit risk section in the PR. The human merge still owns the residual *engineering* risk, but it does not waive security, rights or release gates.

## 5. Task ownership and urgent delivery

For Backend coding until the handoff: Founder = human planning/merge decision owner; Codex = implementation/test/PR agent; ChatGPT = advisory PR reviewer. Aya's later independent QA and Samar's later infrastructure/operational validation remain **NOT_PERFORMED** until they actually run them. Their future availability is not an automatic blocking *engineering* review prerequisite under this workflow unless an accepted external gate specifically requires it.

Work in milestone/dependency order, prioritize testable Django/DRF + PostgreSQL slices, and maximize useful verified code under the urgent delivery target. Do not promise full M0–M7 production-ready completion within three days; label verified partial delivery precisely.

## 6. Transitional treatment of current work

- v1.2 is **not retroactive**. Existing `L-001…` events, Issue #33, and Draft M1 exit PR #32 retain their historical facts. An open M1 QA review is **not** silently declared complete.
- WP-M2-01 already has conditional Founder direction and an approved oracle matrix in Issue #33; those remain evidence. After v1.2 becomes effective the Founder may explicitly say `GO WP-M2-01 under v1.2`. Codex then uses the single-plan/PR workflow, reuses the approved test-only scope, and resolves the identified original-version DELETE escape path without inventing new approval records.
- If adoption is incomplete, Codex follows **v1.1** instead; do not claim `A2_ACTIVE` merely because this proposal exists or CI is green.
- `CONTRIBUTING.md` and `.github/PULL_REQUEST_TEMPLATE.md` still reflect v1.1 until a subsequent small alignment PR after adoption. This A2 is controlling only for the listed supersessions once approved; don't misrepresent the old guidance as updated.

## 7. Explicit supersession of administrative steps

After adoption, for eligible synthetic/nonproduction engineering work only:
- v1.1 `FLV-3` repeated founder verification comment and `FLV-4` per-WP acceptance-ledger event are replaced by evidence in the implementation PR plus actual Founder merge.
- v1.1 `FLV-8` *administrative* milestone-exit comment/ledger event is replaced by derived milestone evidence; substantive exit tests and NO-GO conditions remain.
- DOR's separate prior QA oracle approval and separate database reviewer are replaced by founder review of the agent's scoped plan and required evidence for implementation development. Independent QA is not falsely asserted; explicit architectural/business/real-data authorities are unaffected.
- Agent self-approval, automatic merge, omitted applicable P0 cases, false product-test claims, bypassed security policies and non-approved real data remain prohibited.
