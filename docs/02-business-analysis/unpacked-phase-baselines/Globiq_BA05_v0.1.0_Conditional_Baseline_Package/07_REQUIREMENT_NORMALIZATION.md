# BA-05.7 — Requirement Normalization and Duplicate-Control Map

> **Control statement:** Founder-approved conditional ANALYTICAL baseline. All STQ/FR/QR, AC/UP and owner fields are candidates. No customer source/policy grant or field AS-IS validated, and no TO-BE, MVP, architecture, product backlog, technology, numerical targets or consequential automation approved. G-03 remains OPEN.

## Approach
Ten meaning groups cluster candidate needs, behaviors and guardrails without replacing IDs or generating ten new epics/modules. The original 80 candidate statement IDs survive. A shared concern does not mean two policy scopes can be merged; competent owner must validate consolidation.

| Group | Concern | Canonical semantic boundary | STQ | FR |
| --- | --- | --- | --- | --- |
| N-01 | Trade context, versions and applicability | Single purpose-specific context reference; never infer an approved amendment or lot from filename alone | STQ-001;STQ-003 | FR-001;FR-003 |
| N-02 | Comparability and evidence interpretation | Direct eligibility, qualified reconciliation, provenance, authenticity, applicability, sufficiency are separate | STQ-002;STQ-004 | FR-002;FR-004 |
| N-03 | Bounded review / qualified case | Review communicates gap; qualified case based on appropriate process policy not raw signal | STQ-005;STQ-006;STQ-009;STQ-010 | FR-005;FR-006;FR-009;FR-010 |
| N-04 | Responsibility / competent action / disclosure | Task owner distinct from decision owner; independent action grant and disclosure rights | STQ-011;STQ-012;STQ-013;STQ-014 | FR-011;FR-012;FR-013 |
| N-05 | Exchange event and claim attribution | Prepared ≠ Sent ≠ Delivered ≠ Responded; supplier claim ≠ importer decision | STQ-015;STQ-017;STQ-019 | FR-014;FR-015;FR-017;FR-019 |
| N-06 | Waiting/follow-up/escalation | No automatic contractual effect from silence or clock alone | STQ-016 | FR-016 |
| N-07 | Commercial effect, disposition and closure | Response, competent decision, real correction, resolution, admin close, and party positions are distinct | STQ-020;STQ-021;STQ-022;STQ-023;STQ-024;STQ-025 | FR-020;FR-021;FR-022;FR-023;FR-024;FR-025 |
| N-08 | Temporal reassessment | Review evidence history and business outcome history linked, not overwritten | STQ-007;STQ-026 | FR-007;FR-026 |
| N-09 | Net effort and value measurement | Minimum sufficient review, standalone use, honest cohorts, cost of capturing data | STQ-008;STQ-018;STQ-027;STQ-028 | FR-008;FR-018;FR-027;FR-028 |
| N-10 | Cross-cutting rights/AI/measurement guardrails | Policy ownership, rights to derivatives, prompt-injection resistance, output truth | STQ-014;STQ-017;STQ-024 | FR-013;FR-017;FR-024 |

## Cross-slice overlap controls
| Overlap | Normalization ruling |
| --- | --- |
| STQ-006 / STQ-009; FR-006 / FR-009 | Review may indicate follow-up; only authorized SL-02 case policy qualifies Case. |
| STQ-017 / STQ-019 | SL-02 captures source-bound response; SL-03 evaluates what it establishes. |
| FR-007 / FR-026 | Common temporal evidence but review reassessment ≠ business outcome reassessment. |
| FR-014 / FR-019 / FR-020 | Exchange event ≠ external claim ≠ competent business decision effect. |
| FR-018 / FR-028 | Do not double-collect operator time; process effort vs total net value different analytical uses. |
| FR-023 / FR-027 | Independent closure semantics reused for accurate management reporting, not duplicate state machines. |
| AC-008 | Two oracles: SL-01 handoff evidence, SL-02 Case qualification. |
| AC-010 | Track B value validation; not a standalone feature acceptance pass. |

## Atomicity and promotion guard
Any proposed split/merge must maintain original IDs as aliases/lineage, explain non-merge cases, preserve owner and conditionality, update AC links and obtain competent source approval before implementation. 80 candidate statements are **not 80 features**.
