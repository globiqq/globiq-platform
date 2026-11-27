# 10 — Boundary Trade-offs and Alternatives

## Chosen for study: cohesion-first logical boundaries
| Approach | Strengths | Costs/Risks | Stage5 assessment |
|---|---|---|---|
| **A. Domain-modular backend core with thin AI/Data adapter and separate sourcing concern** | Domain state ownership clear; simpler protected transactions, rights and audit; works with small engineering team | Need fitness tests to prevent tangled internals | **RECOMMENDED logical baseline**, not final stack/deployment |
| B. One giant CRUD module for all documents, reviews, comparison and catalog | Easy quick mock | Ambiguous state ownership; approval and status conflation; easy cross-tenant leak and untestable history | REJECT as logical design |
| C. One microservice per logical responsibility (12+ services) | Independent scaling/release in theory | Distributed transaction, policy drift, observability, latency, ops, cost, lack of evidence to justify | DEFER; not justified by current evidence |
| D. Separate OCR/AI worker | Resource isolation, potentially different runtime, asynchronous reliability | Queue/worker ownership, rights, retries, broker complexity | **OPTION** for Stage7 after measurement; no provider chosen |
| E. Single giant AI agent manages trade state | May demo fast | AI can mutate approvals/rights and hallucinate business outcomes | REJECT: violates source and D1 |

## Specific boundary choices
- **Review vs Link:** separate decision event owners; both might live in one deployable Trade Execution capability, but link has stricter two-version Maker–Checker rules.
- **Comparison vs Findings:** compare result immutable and rule-version scoped; Finding closure is a separate decision lifecycle; keep distinct record owners even if same executable.
- **Document source vs Provenance qualification:** source/evidence immutable facts in BE-M04; human review/assessment BE-M06; active reliance/holds BE-M10. A single `verified` boolean would fail invariants.
- **Rights vs role:** effective permission in BE-M02 composes role and source/derivative rights; actual consent and legal authority belong to competent external holder; never turn AdminGrant into data-right grant.
- **Audit:** cross-cutting requirement, not a domain business-state creator. It can be a local library/append-only store rather than deployed service.
- **Marketplace vs Trade Execution:** independence prevents synthetic supplier records from becoming legally verified account data by coupling.

## Reopen criteria
Proven need for isolated compute/security boundaries; long-running OCR measurable contention; separate release cadence; inability to maintain module fitness; qualified source-rights and privacy rules forcing segregation; measured operational costs; new validated product scope; cross-case or multi-party reference rules changing ownership. Any change requires decision trace and test impact.

## Non-decisions
No choice today for Python/Django/FastAPI/Node/.NET, SQL vs NoSQL, Kafka/RabbitMQ/SQS, ORM, hosting/cloud, API gateway, event sourcing, hexagonal architecture library, DB tenancy partition strategy, or data retention period. These belong Stage7/8/11 and owner signoff.
