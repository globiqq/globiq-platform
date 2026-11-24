# Candidate logical boundaries — not services, not database schema
**Status:** `DRAFT / LANE A / RESEARCH ONLY / NO APPROVED ARCHITECTURE OR BUILD`  
**Version/date:** v0.1 / 2026-10-25  
**Baseline:** BA00–BA09 Conditional; SD00–SD02 derived studies; no new rights or business permissions.  
**Selected MVP, technology, service topology:** `NONE`.

## Principle
Use **business capability / invariants / source of truth** to discuss logical responsibilities. No one-to-one conversion from `HC-01…12`, `DOM-01…26`, AI agent, page, role, FR, or use case to service. Actual bounded contexts await validated AS-IS and selected SP option.

| Logical responsibility candidate | Anchors | Data/state it may be accountable for | Forbidden inference | Relationship |
|---|---|---|---|---|
| Tenant/representation context | DOM-03/04;HC-04/05 | Identity assertion and scoped representation evidence | Login = commercial competence | Used by all relevant operations |
| Trade context + obligations | DOM-01/02;HC-01 | Context and versioned applicability references | Globiq owns buyer/seller contracts | RJ-02-only if chosen |
| Evidence & lineage | DOM-07…11;HC-02/05 | Document/source/version rights metadata, referenced content | Upload = authenticity/redistribution right | Used for review with explicit grants |
| Review, findings & qualified cases | DOM-13…15;HC-03 | observations, qualifications, uncertainty | finding = violation | RJ-02 candidate |
| Delegation & decisions | DOM-05/16/17;HC-04 | action grant interpretation and decision attribution | Assignee or AI = approver | Independently evaluated at effect |
| Exchange claim tracking | DOM-18/19;HC-06 | send/delivery/response evidence, separate observations | sent = delivered/officially accepted | Channel-neutral until provider known |
| Correction / disposition | DOM-20…22;HC-07 | correction check and distinct admin/business states | closed = resolved | RJ-02 candidate |
| Sourcing need / offers | DOM-23/24;HC-11 | sourcing requests and time-qualified offers | fresh inventory implied | RJ-01 independent |
| AI investigation support | DOM-25/26;HC-10 | scoped proposals and evaluation outputs | production agents or oracle approved | replaceable and subordinate |
| Cross-cutting rights/policy/audit concern | HC-05;HC-12 | enforceable decisions and minimal trace evidence | special service automatically chosen | Every data/action boundary |

## Guidance for the implementation team later
- Define a module contract by **input, output, invariants, idempotency, failure states, owner, authorized purpose, and version**.
- Choose data ownership before database-per-service question; one physical DB can still support module-private access; avoid unrestricted global ORM coupling.
- Logs, embeddings and caches may constitute derived protected data. Apply rights per operation and recipient.
- If splitting: do not run distributed transaction for every domain method. Consider asynchronous boundaries only with a clear resilience/latency rationale.
- Public APIs, messages, and internal function calls are alternative mechanisms; this doc does not select them.
- Strong security must be enforced by authenticated/authorized checks independent of process topology; an in-process module boundary is **not** a security boundary against arbitrary code execution.
