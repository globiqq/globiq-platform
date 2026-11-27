# D1 Quality Gate, Open Decisions and Role-Specific Handoff

## 1. Scope and exit verdict
**D1 design analysis:** substantive and documented, with 30 accepted policy decisions and a small set of testable recommendations.  
**D1 conditional logical design baseline:** PREPARED for synthetic MVP design review.  
**D1 formal architectural freeze:** **NOT APPROVED** until reviewed source gaps, inherited SD09/BA09 gates, critical role/data rights questions and concrete contracts are resolved.  
**Real customer pilot / build authorization:** **NOT AUTHORIZED** by these documents.  
**Actual tests/deployment:** NOT RUN / NOT CLAIMED.

This distinction is essential: founder requested the **current workstream to be fully analyzed and documented without micro-questioning**, not false certification that missing code, licenses, signatories or QA evidence exist.

## 2. D1 quality-gate checklist (backend-specific)
| Gate | Status | Evidence / remaining requirement |
|---|---|---|
| Scope, source precedence and owner | PASS for D1 working scope | Actual roadmap and source inventory, founder accepted decisions 01…30; no repo provided |
| Identity/membership business invariants | PASS as conceptual | 01…20 accepted, state/guard proposal; not code tested |
| Version/Review/Link/Comparison rules | PASS as conceptual | 21…27 accepted, lineage and test matrix; v2 and dual independence covered |
| Evidence, holds, requalification model | PASS as conceptual | 26…30 accepted; 31 proposed triage authority, impact graph and control seams |
| Complete read/write role matrix | **CONDITIONAL** | Conservative P/H defaults remain for file download, finding closure, audit and external sharing; real pilot may need case assignments |
| Admin promotion/recovery secure flow | **BLOCKED** for operational use | Two independent competent humans and org authority evidence undefined; secure admin-holder flow not frozen |
| Rights/processor/vendor/retention | **BLOCKED** for real data | SD09 G09-03 open; competent privacy/domain authority required |
| Enforcement ADR and implementation topology | **RECOMMENDED** | In-process PEP candidate only; actual repo and threat tests needed |
| API/physical schema | **CANDIDATE** | logical commands/DTOs defined, not OpenAPI or tables; align FE and Ragab |
| Concurrency/idempotency/failure story | **CANDIDATE** | documented conceptual guards, needs real DB/storage/job semantics |
| Negative/security tests executed | **NOT RUN** | Aya independent executed test evidence pending; cannot claim security readiness |
| Source SD09 inherited gates and diagram sign-off | **OPEN** | SD09 prepared/not build-authorized; 80 BA req / 83 carried decisions not automatically signed |
| D1 documentation package | **PREPARED** | 11 prose files + machine-readable registers, subject to owner review |

## 3. Material founder/competent authority escalations (only when needed)
### BLOCKER-F1 — Real-pilot case confidentiality / org-wide Reviewer scope
DEC-10 explicitly allows organization-wide Reviewer reach *for current MVP*, with source/data-rights gates. This baseline keeps that for **synthetic** data. Before processing actual external customer invoices, confirm whether all company Reviewers may see all permitted cases **or** confidentiality requires case assignment/delegation and separate restrictions. This is a **scope and privacy** decision, not something backend architect should silently change.

### BLOCKER-F2 — Emergency recovery staffing and authority
DEC-14/15 require two independent humans, actual verifier A and approver B/executor, who can verify both human identity **and current organization authority**. A solo-founder org cannot fulfill them with same person's two accounts. Provide named competent institutional paths/proofs, or leave recovery unavailable and don't claim real-pilot readiness. Never auto-admin or support superuser.

### BLOCKER-F3 — Real data and external provider rights
Competent rights owner must qualify processing/storage, OCR provider, geographic/contract/retention implications, source licenses and disclosure. Synthetic-first remains baseline, no real-doc external transfer until approvals.

### BLOCKER-F4 — Outcome-sensitive business operations
Finding close authority beyond the conservative Reviewer proposal, external exports/shares and whether any role can download originals need explicit business/right-holders' decisions when exposed. Current safe synthetic design denies undeclared external operations.

## 4. Nonblocking engineering questions that do NOT require founder interruptions
Choose after code and source inventory: auth framework, DB, permission middleware, policy library, session strategy, object storage, worker transport, timeouts, rate limiting, encryption/secrets implementation, exact DTO types/URLs, indexing and caching. Engineering may present 1 recommended option per ADR, but cannot alter product or rights promises.

## 5. Role handoff (according to current roadmap)
| Role | D1 handoff | Evidence expected |
|---|---|---|
| **Founder / Backend** | Own policy/identity/membership/permissions, version/decision state, effect-time guards, audit and secure logical contracts; inspect repo first | `CURRENT_VS_TARGET.md`; ADR review; PR/API/schema migration and negative-test outputs once implemented |
| **Ragab / AI/Data team** | Return source-aware candidates/evidence/uncertainty; no maker identity/approval as AI authority; scoped external provider rights; catalog separate synthetic-only | Extraction contract examples, evaluation/rights status and synthetic catalog source lineage |
| **Mostafa / Frontend** | Respect server decisions/DTO allowlists and 403/404-safe errors; display Held/Unknown/Stale/Completed separately; no role grants in client state | Screens/flows for reviewer, submit, hold, summary, and errors; FE contract tests |
| **Aya / QA** | Own test matrix execution, oracle evidence, cross-tenant attempts, same-person checks, duplicate/race/hold, summary leakage | Actual repeatable runs, issue IDs, status PASS/FAIL/NOT_RUN, regression reports |
| **Samar / DevOps** | Staging secrets/isolation/backup and policy visibility; never use infrastructure admin as org admin; logging/privacy and failure drills | Reproducible environment, safe logs, restart/reconcile, deploy and rollback evidence |
| **Rights/Domain competent owner** | Qualify legal/customer document rights, recovery organization authority proof, disclosure and specialist trade claims | Signed or otherwise independently verifiable scope-specific decisions; no assumption that role is already staffed |

## 6. Minimum review sequence to promote design
1. Founder accepts/records *scope-specific* unresolved major business gates when relevant; keep synthetic scope otherwise.
2. Backend inspects actual repository and updates CURRENT_VS_TARGET (no framework assumptions).
3. FE/AI/QA/DevOps review logical contracts; pick one minimal coherent vertical slice.
4. Review permission matrix P/H entries against approved use case; unsafe ambiguity defaults DENY/HOLD.
5. Choose enforcement/data/transaction ADRs after comparing real topology/failure models; diagram and test traceability.
6. Aya executes security/integration/concurrency tests; Samar validates staging and recovery; record actual results.
7. Only then can competent owners approve a bounded **build/pilot/release** gate; do not merge these into the D1 documentation gate.

## 7. Decision by exception working policy
No more small A/B/C prompts for default engineering choices. Backend architect proposes a safe route, records alternatives and triggers. Founder is involved only for a decision that changes product scope, commercial promises, handling or disclosure of real data, customer/case access, governance of emergency authority or material cost/risk. Do not attribute acceptance to founder for an unrequested option. A dedicated question is asked at the next unavoidable consequential gate, not for each model field or HTTP choice.
