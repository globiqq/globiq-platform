# SD-01 — Charter / Architecture Drivers & Quality Attribute Scenarios

**Globiq | v0.1 | 2026-10-25 | Research lane: A only | Status: desk-prepared, not reviewed/approved.**

## Authority and receipt
- SD-00 method / adaptive 15+15 diagrams: **founder agreed in conversation to proceed**. This does not approve a preferred SP solution, committed SLO, chosen data processing purpose or release.
- Primary business baseline: user supplied `Globiq_Final_Business_Analysis_BA00-BA09_Complete_Package.zip` BA09 indexes original BA01…08 and conditions. Original BA archives remain authoritative for their content; BA09 supplement relations are not original approval.
- `Globiq_Discovery_v0.1.pdf`: two independent reference journeys, validation pending. Discovery v0.1.1 RC exists separately, not automatically upgraded to selected source.
- `system-design-skill.zip` methodology only, plus previous SD-00 plan/crosswalk.
- Facts: **80 candidate BA05 requirements (28 STQ + 28 FR + 24 QR), 33 candidate AC, 24 BA06 NT, 12 BA07 FT, 83 inherited open decision records, 11 QF findings, 23 inherited BA readiness gate records, 10 pending Discovery obligations**. None of these counts is implementation evidence.

## This phase's specific answer
Which circumstances will materially shape architecture, what must a proposed system do in those circumstances, and how can a qualified reviewer test this without inventing implementation details?

## Deliberate outputs
1. `02_drivers/` 12 architecture drivers and priority/ownership rationale.
2. `03_quality_scenarios/` 24 proposed BA05 QR-linked six-part scenarios **plus six explicitly non-BA technical investigation scenarios**.
3. `04_risks_decisions/` risk/dependency/option questions with no topology/tech selection.
4. `05_traceability/` all 80 BA05 requirements mapped to ADs (**SD01-proposed links**) plus negative-case links.
5. `06_diagrams/` analytical diagram sketches only; **not part of SD00 45 diagram commitment**.
6. `07_review_handoff/` review, QA and SD02 controlled handoff.

## What this phase DOES NOT do
- No selected MVP, customer segment, country, trade lane, price, model, cloud, database, services, agent topology, schema, API or deployment.
- No approved production performance/availability SLA or numeric scale promises.
- No real confidential data use, external requests, customer signoff, business-policy oracle, actual security evaluation or claim of passing tests.
- No rewrite of BA05 FR/QR text; QF-02/03/07 and QF-06 remain open source debt, not silently patched.

## Working tags
`SOURCE-CONDITIONAL` describes inherited business status; `SD01-PROPOSED` describes new analytical mappings; `REVIEW-PENDING` means internal competent review missing; `NOT-EXECUTED` means no scenario test has run; `LANE-B-BLOCKED` means no implementation selection.
