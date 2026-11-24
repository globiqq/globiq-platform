# ADR-0001 — Monorepo with a domain-modular core and optional workers

- **Status:** Proposed — review direction documented; not final build/deployment authorization
- **Date drafted:** 2026-11-02
- **Decision owner:** Globiq founder / engineering team
- **Approver / approval date:** Not recorded in this ADR
- **Scope:** Repository organization and preliminary implementation topology
- **Source alignment:** Discovery RJ-01/RJ-02 separation; System Design SD-03, SD-04, SD-05, SD-07, SD-08, SD-09; AI Architecture Foundation (2026-11-01 closure and 2026-11-02 scope update)
- **Related ADRs:** None

## Context
Globiq has a small engineering team, conditional analysis/design baselines, a broad first-delivery document-processing objective, and a limited sourcing/search slice. Distinct business capabilities and AI processing have different resource and safety characteristics. The detailed contract/permission/implementation design remains open.

## Options considered
| Option | Advantages | Risks / conditions |
| --- | --- | --- |
| Domain-modular core in a monorepo | Simple cross-role collaboration and integration, low initial operational complexity, clear logical boundaries | Requires discipline to prevent tight coupling and unclear module ownership |
| Hybrid core + separate background/AI workers | Resource isolation and asynchronous processing if measurement justifies it | More observability, deployment and integration complexity |
| Full microservices from day one | Independent runtime scaling and service ownership where justified | Premature distributed-state, contract, monitoring and operations overhead for the current team |
| Multiple repositories immediately | Independent access and release control when teams are mature | Higher coordination cost and risk of contract drift |

## Proposed decision
Use one private monorepo with separate application/worker/contract/testing/documentation areas, a domain-modular core, and an optional document-processing worker boundary. Maintain RJ-01 sourcing independent of RJ-02 trade execution; any transfer is explicitly authorized. Treat logical SD modules as responsibilities, **not** a mandate for deployed microservices.

No permanent programming language, service count, database ownership, model provider, orchestrator, distributed broker, cloud vendor or production topology is selected by this ADR.

## Consequences and guardrails
- Domain policy/authorized human decisions remain independent of AI candidate extraction.
- Human approval, source/evidence lineage, uncertainty and organization/tenant checks must be specified in later contracts.
- Use architecture fitness checks against cycles, bypassed authorization and mandatory RJ-01→RJ-02 coupling.
- Prefer operationally simple deployment first; split compute only following measured bottlenecks and reviewed costs/rights.

## Validation and reopen criteria
Review existing frontend/backend implementation, actual data workflow, contracts, document ingestion workload, pilot privacy rights, CI plan and test oracles. Revisit if capacity, independent release teams, compute isolation, regulatory boundaries or failure evidence justify additional services.

## Approval record
**Pending.** This commit captures an architectural proposal and prior design direction, not a finalized engineering decision.
