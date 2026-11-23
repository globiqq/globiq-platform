# ADR-SD03-001 — Evaluate modular core before committing distributed services
**Status:** `DRAFT / LANE A / RESEARCH ONLY / NO APPROVED ARCHITECTURE OR BUILD`  
**Version/date:** v0.1 / 2026-10-25  
**Baseline:** BA00–BA09 Conditional; SD00–SD02 derived studies; no new rights or business permissions.  
**Selected MVP, technology, service topology:** `NONE`.
**ADR Status:** `PROPOSED FOR EXPLORATORY REVIEW — NOT ACCEPTED`  
**Deciders:** Founder/Product + System Architect + Backend/AI/Data/Security/DevOps reviewers; competent rights owners for production.  
**Supersedes:** None.

## Context
Founder hypothesis: Globiq's future scale justifies Microservices. BA09/SD01–02 show multiple sensitive domain invariants, uncertain MVP/rights and **no observed workload or autonomous-team release pressure**. Options O1 unstructured monolith, O2 modular monolith, O3 modular + worker isolation, O4 full microservices.

## Proposed research direction (not technology/build commitment)
- Choose O2 as the **comparison baseline for SD04 logical boundaries**, maintaining architecture fitness and extractability.
- Study O3 specifically for isolated document/AI workloads and revoke-at-effect checks; no presumption of mandatory worker.
- Keep O4 explicitly viable pending ET-01…07 evidence, with an incremental extraction and rollback study.
- Avoid O1 because it provides no reliable module isolation in a domain with high consequences.

## Consequences
**Pros:** fewer internal network hops, simplified early consistency and ops, clear ownership, easier side-by-side O2/O4 experiments.  
**Cons:** shared deployment and failure domain remain; modular discipline must be enforced; extraction can carry cost, requiring early anti-coupling tests.  
**Open:** possible data/contract rights require physical separation; load/operations economics missing.

## Evidence and validation
See `03_evaluation/TRADEOFF_MATRIX.csv`, `QUALITY_SCENARIO_CHALLENGES.md`, `07_quality/VALIDATION_BACKLOG.csv`. SD01 rights/authority/unknown status gates are mandatory; **no test has passed yet**.

## Decision changes if
Selected business intervention materially changes capabilities; actual independent scaling/release/security necessity; domain boundaries stabilize; a qualified expert rejects rights assumptions; cost data favors O4; O2 cannot pass a non-compensatory negative test.

## Formal approval status
Not yet accepted by founder for implementation; **selected architecture = NONE**, selected MVP = NONE. Do not place this ADR in an `Accepted` folder or treat it as an order to code.
