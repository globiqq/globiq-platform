# Evolutionary path to microservices — evidence-driven
**Status:** `DRAFT / LANE A / RESEARCH ONLY / NO APPROVED ARCHITECTURE OR BUILD`  
**Version/date:** v0.1 / 2026-10-25  
**Baseline:** BA00–BA09 Conditional; SD00–SD02 derived studies; no new rights or business permissions.  
**Selected MVP, technology, service topology:** `NONE`.

## Possible stages, not a mandated roadmap
- **Stage E0 (now):** compare SP-A/B/C/D business alternatives; conceptual module boundaries, synthetic safety tests, no implementation sign-off.
- **Stage E1 (if committed scope approved):** selected capabilities, explicit module owners, contract and fitness tests, observability budget.
- **Stage E2 (if justified):** extract first workload boundary (e.g., document/AI worker) only after reliable queue/contract, reauthorization-at-effect and reconciliation tests; can be separately scalable without splitting all core data.
- **Stage E3 (when earned):** split a core bounded context into independently deployed service using anti-corruption interface, incremental routing, data ownership migration and rollback plan. AWS Strangler Fig supports incremental rather than big-bang migration, but is not required if no extraction happens.

## Extraction trigger ≠ arbitrary number of users
| Trigger_ID | Observe | Evidence needed to justify independent service | Counterexample / non-trigger |
|---|---|---|---|
| ET-01 | Sustained materially different resource curve | Measured CPU/GPU, memory, queue depth, concurrency per workload, cost of scaling together vs apart | 'We might get millions of users' |
| ET-02 | Separate release cadence causes real conflict | Change frequency, coordinated-release lead time/rollback incidents, team ownership clarity | One engineer wants new stack |
| ET-03 | Fault propagation beyond acceptable recovery window | Incident/breaker tests and measured blast radius, agreed RTO | Speculation without resilience tests |
| ET-04 | Demonstrably stable bounded context | Domain ownership, contracts, little cross-context transaction coupling, migration plan | Count of UML classes/agents |
| ET-05 | Legal/contractual segregation requires hardened process/storage | Competent security/legal ruling, rights model, tested isolation boundary | 'Microservice' name alone |
| ET-06 | Team can operate independent deploys | CI/CD, runbooks, tracing, schema migration, operational staffing, on-call and cost approval | Team has many specialists but no on-call |
| ET-07 | External contract stability and reconciliation | APIs/events versioning, idempotent consumers, retries, backfill, drift and unknown effects tests | Assuming exactly-once side effects |

## Architectural fitness gates for extraction
1. **Rights & auth:** independently reviewed action/disclosure checks at every direct/async endpoint, including after revocation.
2. **Data ownership:** no cross-service table writes, no leaking original or derived documents via event payloads.
3. **Consistency:** identify transactional invariants and where eventual consistency is safe; `Unknown` is never silently upgraded to `Delivered` or `Approved`.
4. **Observability:** correlation ID, minimal lawful trace data, durable audit intent, dead-letter investigation and manual recovery playbooks.
5. **Operations:** deployment rollback, backups, resource budgets and independent owner; no Kubernetes prerequisite by default.
6. **Empirically preferable:** measured improvement on triggering condition relative to O2/O3, while no regression on non-compensatory safety gates.

## Anti-patterns prohibited as arguments
`AI agents = microservices`, `one entity = one service`, `one team = one service`, `event-driven for everything`, `shared database across independent services`, `microservices automatically secure`, `Kubernetes required to scale`, `distributed saga reverses legally effective actions`, `technical scalability proves product-market fit`.
