# Globiq — Backend D1 Conditional Architecture Baseline v0.1

**Workstream:** D1 — Identity, Membership, Authorization, Provenance, Recovery, Review & Comparison Rights  
**Prepared:** 2026-11-25  
**Document status:** **CONDITIONAL DESIGN BASELINE FOR REVIEW / SYNTHETIC MVP PLANNING — NOT BUILD OR REAL-DOCUMENT PILOT AUTHORIZATION**  
**Decisions:** BE-D1-DEC-01…30 explicitly founder-accepted in conversation. BE-D1-DEC-31 and subsequent engineering dispositions are **RECOMMENDED**, not founder-approved.  
**Owner:** Founder/Backend; review with Mostafa (FE), Ragab (AI/Data), Aya (QA), Samar (DevOps), rights/domain-competent owner where needed.

## 1. Executive conclusion
D1 has a coherent, implementable **logical baseline for the synthetic-first MVP**, subject to review of the actual repository and cross-role contract tests. Important open permissions are deliberately closed-by-default *for synthetic planning*; they are NOT founder-approved business-policy changes. No current-source evidence demonstrates production authentication, database, authorization engine, live OCR, real client processing permissions or executed negative tests.

**Design result:** explicit Admin Grant distinct from Operational Role; at most one active organization membership per User for MVP; last-admin protection, independent recovery; per-version maker/checker; qualified version/scope link; contributor/reviewer explicit comparison; controlled viewer lifecycle summary; source and derived-data rights; post-hoc evidence/qualification holds; no automatic reconciliation or comparison rerun.

**Major unresolved business gates:** (a) real-customer pilot access and legal/data rights; (b) who can serve as the two distinct emergency-recovery approvers when the founder is the only active user; (c) any outward disclosure/export/commercially significant finding disposition. These are excluded or held for synthetic design rather than assumed allowed. No founder decision is needed to continue preparing backend design/test fixtures for synthetic data.

## 2. Reading order
1. `docs/01_DECISION_REGISTER.md` — accepted vs recommended vs unresolved.
2. `docs/02_PERMISSION_MATRIX.md` — server-side action + object + disclosure rights.
3. `docs/03_DOMAIN_STATE_MACHINES.md` — independent status axes, legal transitions, audit truth.
4. `docs/04_EVIDENCE_TRIAGE_AND_HOLDS.md` — DEC-31 recommended policy, escalation, impact graph.
5. `docs/05_AUTHORIZATION_ADRS.md` — selected *candidate* enforcement strategy, alternatives.
6. `docs/06_LOGICAL_API_CONTRACTS.md` — conceptual commands, queries, payloads, errors.
7. `docs/07_IDENTITY_MEMBERSHIP_RECOVERY.md` — invitation, grant, suspension, admin recovery.
8. `docs/08_SECURITY_FAILURE_AND_TEST_DESIGN.md` — negative, concurrency, provider/rights controls.
9. `docs/09_QUALITY_GATE_HANDOFF.md` — D1 gate findings, team handoff and blockers.
10. `docs/10_PROGRESS_MAP.md` — remaining Backend stages 0–12.
11. `registers/` — machine-readable accepted/recommended decisions and executable-test candidates.

## 3. Source discipline / precedence
- Latest **explicit founder business decisions** (the 30 D1 decisions, current MVP scope and team roles) outrank older exploratory design alternatives.
- `Globiq_MVP_Implementation_Roadmap_v1.0.zip`: `00_START_HERE_AR.md`, `shared/01_SHARED_SYSTEM_CONTEXT_EN.md`, `shared/02_IMPLEMENTATION_ROADMAP.md`, `shared/03_OWNERSHIP_AND_INTERFACES.md`, `shared/05_ACCEPTANCE_AND_RELEASE_GATES.md`, `shared/06_DECISION_TRACE_AND_OPEN_ASSUMPTIONS.md`, `roles/04_BACKEND_FOUNDER.md`.
- `Globiq_System_Design.zip` nested SD02, SD04, SD05, SD07, SD09: conceptual rights, evidence, modules, threat and build-readiness gates. SD09 says documentation prepared, build authorization **blocked**; its 80 requirements and 83 historical open decisions are not silently marked closed by this pack.
- `Backend-Architecture-Skill(1).zip`: `01-core/architecture-workflow.md`, `04-checklists/architecture-quality-gates.md`, `02-concepts/{api-contracts-and-security,state-machines,business-rules-and-decisions,audit-history-and-event-sourcing,partial-failures-and-recovery,idempotency-delivery-semantics-deduplication}.md`.
- The read-first package only addresses **D1** and relevant cross-cutting concepts. It does **not** close the entire SD09/BA09 gate backlog.

## 4. In scope / out of scope
**MVP in scope:** protected Trade Case, Commercial Invoice + Packing List as first vertical slice, immutable DocumentVersion, AI field candidates plus evidence, version-specific human review, version/scope link, qualified comparison and independent findings, explicit rerun after stale, read-only **synthetic** browse catalog. 15 target document families remain targeted, not all qualified on day 1.

**Out of current MVP:** external commercial approval/certification, autonomous AI agent trade action, Search/semantic ranking, chatbot, live supplier verification, marketplace transactions, publication or external AI processing of unqualified real-customer documents. Treat AI outputs as proposals, not authority.

## 5. How to read permissions
`ACCEPTED` is explicitly chosen founder policy. `REC` is recommended design direction. `PROPOSED` is candidate operational detail; `TBD` must not be interpreted as allow. `DENY` means no authority by the named role. Rights and membership/resource checks are **additional gates** to role checks. Human-recovery proof, real-pilot access and unqualified source-rights require owner confirmation; no model/architect can mint them.

## 6. Repository truth
No actual application source repository was provided/inspected in this package. Therefore there are no approved endpoint URLs, DB tables, middleware names, authentication vendor choices, service topology, real deployment steps, execution timestamps, passing test reports or production readiness claims. Next formal backend Stage 0 action remains repo inventory.
