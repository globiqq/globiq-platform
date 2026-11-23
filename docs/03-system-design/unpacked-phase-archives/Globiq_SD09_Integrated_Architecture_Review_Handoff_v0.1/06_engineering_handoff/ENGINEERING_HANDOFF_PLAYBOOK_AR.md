# Globiq — Engineering Handoff Playbook

## One shared architecture snapshot
- Product still BA09 Conditional, no production build approval.
- Two independent reference journeys: RJ-01 supplier sourcing, RJ-02 existing trade execution, optional human-authorized handoff.
- Twelve *candidate* logical modules LM-01..LM-12; no chosen count of services.
- O2 Modular Monolith is accepted for **exploratory comparison only**. O3 optional worker isolation; O4 incremental microservices after need proved.
- Evidence and provenance, data rights, time-scoped authority, case states, external effect truth, AI proposals must remain separate.
- AI is Research/Evaluation candidate, not an empowered autonomous trade agent; models/embeddings/API data access require distinct rights.

## Role-by-role do/do-not instructions
**Founder/Product:** Select and sign capability scope, customer segment, jurisdiction, value, reviewer/oracle; do not authorize wholesale coding based on SD09.

**System Architect (responsibility nominated, not necessarily a team hire):** Own invariants, architecture decision queue, source-to-diagram impact and review meetings; don't freeze candidate modules as production services.

**Full-stack / Backend:** Research bounded contexts, authorization enforcement, external effect correlation/idempotency/reconciliation. Propose API contracts only after source rules clarified. Do not let queue worker infer current permission from stale enqueue snapshot.

**Frontend/UI-UX:** Prototype visually distinct `Unknown`, `Held`, `Inconclusive`, `Sent`, `Delivered`, `Responded`, `Approved`, `Admin Closed`, `Disputed`. Never merge statuses or imply official approval by UI copy.

**AI Engineers:** Prepare evaluation design, restricted tool-policy, deterministic alternative, independent oracle dataset, accuracy/false alerts and injection defense. Do not select live provider or train on real client documents without rights.

**Data Analyst:** Curate permissioned/versioned candidate datasets, lineage, schema-quality and storage/retention/derived-data classifications; separate measured trade observations from narrative examples.

**QA/Testing:** Own executable acceptance/negative cases, render/visual controls, traceability audit, independent signoff records; no test count replaces actual test results.

**DevOps:** Design D1–D4 deployment study, region/security requirements, backup/replay/restore procedures, measured SLO/RTO/RPO and cost only after decisions; no claim of availability or recovery until real drills.

**Legal/Domain/Security Competent Reviewer:** Not assumed present in current team; engage where necessary to qualify legal/data rights, trade decision authority, risk acceptance and domain oracles. Never replace with AI judgment or developer opinion.

## Minimum template for team's next deliverable
Title, selected scope and source version; supported requirements; source validity and rights; proposed design+alternatives; decision status; positive/negative/unknown behavior; measurable tests + independent oracle; unresolved risks; impact on other modules and diagrams; named review signoff; version/changelog.

## Coordination ritual
Weekly cross-role integration review recommended once work is underway; no asynchronous commitment implied. Create review issue per Finding_ID and Action_ID in team tracking, attaching evidence before upgrading status.
