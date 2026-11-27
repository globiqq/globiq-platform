# Globiq — Progress Map through Backend Architecture

Updated **2026-11-25**. This is a **readiness map**, not percentage-complete or time estimate.

## Current D1 workstream
```text
D1 — Identity / Membership / Authorization / Document Trust
  [DONE — founder policy] DEC-01..DEC-30 explicitly accepted
  [PREPARED — design]     Decision register + permission matrix + state model
  [PREPARED — design]     Evidence intake / triage / protective hold / requalification
  [RECOMMENDED]          DEC-31 Deterministic Guard + Independent Human Triage
  [PREPARED — design]     Candidate authorization ADRs and logical API contract
  [PREPARED — design]     Negative / race / audit / recovery test plan
  [OPEN]                 Founder/competent real-pilot access and recovery authority
  [OPEN]                 Repository inventory and executable contract alignment
  [NOT RUN]              Security, integration, race and role tests
  [NOT APPROVED]         Formal backend build, real docs, pilot or production
  └── D1 result: CONDITIONAL DESIGN BASELINE FOR SYNTHETIC MVP
```

## Entire Backend Architecture workflow (Backend Skill stages 0–12)
| Stage | Area | Status / next acceptance evidence |
|---|---|---|
| 0 | Intake and source review | Working source inventory exists; real repository and code inventory missing |
| 1 | Context and scope | Working synthetic-first MVP scope; browse-only synthetic Marketplace; 15 document-family target |
| 2 | Requirements and architectural drivers | Existing BA/SD references; Backend-specific drivers, owner/validation to verify |
| 3 | Quality scenarios and workload | Pending measurable QAS and real workload/latency/size assumptions; no invented numbers |
| 4 | Domain and data understanding | **D1 current workstream prepared as conditional baseline**; follow-up data/rights/physical model pending |
| 5 | Responsibilities and ownership | Candidate from SD04; validate bounded contexts and internal state owners against actual code |
| 6 | Interactions and contracts | Candidate semantic commands/DTOs in D1 package; freeze with AI/FE/QA after repo inventory |
| 7 | Candidate architecture and technology | O2 modular monolith only exploratory; compare topology/storage/auth candidates against drivers |
| 8 | Reliability, security and operations | D1 high-risk scenarios prepared; implement fail-safe guards, backup, ops, async and monitoring design |
| 9 | Architecture validation | Run synthetic happy/negative/concurrency/failure walkthroughs; fix counterexamples |
| 10 | ADRs and architecture baseline | Review decisions, gate status, sign only bounded verified design; no false SD09 closure |
| 11 | Detailed backend design | Physical schemas/constraints/API paths/error contracts/queues/security integration from selected stack |
| 12 | Implementation plan and role handoff | Dependency-aware BE-00…BE-06 tasks, migrations, tests, deployment gates, owners and rollback |

**Finish line:** signed/scoped backend architecture baseline, detailed design, implementation plan and team handoff. Implementation, live test evidence and deployment follow separately (Skill Stage 13 includes architecture evolution during implementation).

## Practical next moves once D1 review package is consumed
`Backend repo inventory` → `Current vs Target` → `minimal auth/version/field/link/compare contract agreed` → `synthetic Invoice + Packing List vertical slice` → `Aya executed verification + Samar reproducible staging` → `additional document-family qualification and separate synthetic catalog` → `release scope and real data rights decision`.

## Explicit stop points for founder
**First truly material gate:** confirm case-level confidentiality for any real-document pilot before relaxing or extending DEC-10.  
**Second material gate:** provide independent recovery humans/proof process if operational last-admin recovery will be promised.  
**Third material gate:** data/provider/disclosure rights must be qualified for real customer information.  
Otherwise continue backend engineering in synthetic-only scope and surface issues as documentation/risk notes rather than repeated questions.
