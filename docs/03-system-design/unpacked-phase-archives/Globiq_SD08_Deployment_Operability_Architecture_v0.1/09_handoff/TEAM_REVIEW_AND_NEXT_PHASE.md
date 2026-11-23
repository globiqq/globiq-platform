# Cross-role review instructions and SD-09 handoff

| Team role | Read first | Must challenge / deliver next |
|---|---|---|
| Founder / Product | ADR-004, topologies, open decisions, SLO / RTO / RPO worksheets | Scope/alternative, business criticality, budget, actual operational coverage (not unilateral legal rights) |
| Backend / Full-stack | DU inventory, failure & replay, rollout | Boundary and queue/schema version proof; internal state vs external observation; database options |
| AI Engineers | D-2/D-3, signals and AI fallback, scope of source rights | Measured tokens/latency/cost, provider rights and independent oracle; no agent authority |
| Data analyst/engineer | RD-02..08, restore integrity and telemetry | Backup version graph, minimal metrics, data retention/read rights, restore fixtures |
| Testing engineer | Drill register, QAS map, SD07 negative tests | Execute fixtures only in permitted environment; report actual results not assumptions |
| DevOps engineer | Deployment options, operator signals, release/rollback, DR | Provider and region choices after approval, CI/CD and IaC feasibility, restore timings/cost |
| UI/UX engineer | Safe degraded states and unknown effect status | Display Pending/Unknown/Unverified accurately, accessible recovery and owner feedback |
| Security/domain/legal reviewers | Policy and telemetry boundary, rights/backup region, ADR | Legitimate processing/disclosure bases, privilege, safe logging, threat and residual-risk signoff |

## Inputs to SD-09 Integrated Architecture Review
- This v0.1 package plus SD-06 v0.1.1 corrections and SD-07 v0.1 unresolved testing.
- Outstanding decision register (22 gates), candidate evidence experiments, runtime topology choices, recovery, incident and scaling caveats.
- Do NOT classify SD-00..SD-08 as approved production architecture. SD-09 should reconcile IDs, render sources, obtain qualified review, record conflicts and separate Lane-A deliverables from Lane-B blockers.

## Suggested formal review agenda
(1) Reconfirm status and BA09 source scope, (2) discuss OP-01/02/03, (3) challenge effect-time rights and Unknown, (4) evaluate OP-04 recovery and DR-01/03/04, (5) validate telemetry minimization, (6) compare D-1/D-3 operational cost, (7) assign decision/experiment owners, (8) establish SD-09 gate statuses.
