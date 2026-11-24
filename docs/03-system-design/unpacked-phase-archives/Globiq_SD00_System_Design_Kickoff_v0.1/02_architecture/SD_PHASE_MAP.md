# Proposed Globiq System Design Delivery Map (SD-00…SD-09)

**Status:** Work plan for discussion; phases may overlap, re-order or loop. This is a proposed new program, not a BA09-approved implementation sequence.

| Phase | Goal | Principal artifacts | Gate |
|---|---|---|---|
| SD-00 — Intake & Governance | Reconcile sources, define scope and authority | Charter, baseline ledger, SD decision/questions, diagram plan | Only Lane A authorized |
| SD-01 — Drivers & Quality | Extract FR/QR influences, conflicting scenarios, risks, business authority | Trace matrix, QAS register, risk & decision backlog | Driver evidence and ownership labeled |
| SD-02 — Context & Domain | Identify external roles, trust/disclosure boundaries, domain semantic distinctions | Context maps, vocabulary, C4 L1 conceptual, candidate use cases & class concept view | No assumed integration/identity authority |
| SD-03 — Options & Strategy | Contrast SP-A/B/C/D (C+ variant), RJ01 separately; modular vs distributed candidates if justified | Option matrix, trade-offs, draft ADRs, model candidates | Reject unqualified winner |
| SD-04 — Logical Responsibilities & Contracts | Identify responsibilities and relevant collaboration without selecting deployment or API prematurely | Potential C4 L2/L3, context/contract candidates, state ownership | Decisions that depend on rights remain proposed |
| SD-05 — Data, AI & Integration Boundaries | Document sources/rights, ownership, evaluation oracles and integration failure modes; hand to AI specialists for deep design | Data lineage, trust boundaries, AO-to-baseline comparison, model evaluation plans, integration contracts | G06-02…05; independent test oracles |
| SD-06 — Behavior & Diagram Engineering | Build reviewed non-duplicate UML sequence/activity/state/class/use-case and system process diagrams | Diagram registry, `.puml`/`.mmd`, reviews & exported previews | Same behavior semantically coherent across views |
| SD-07 — Security, Quality & Verification | Threat models, privacy, concurrency, idempotency, observability, availability/cost/latency quality scenarios | Threat register, quality scenarios and test oracles, coverage map | No fabricated SLA/false pass |
| SD-08 — Deployment & Operability Options | Conditional topologies, release/environment strategy, migration, cost and recovery | Deployment alternative views, DevOps concern maps, draft runbooks | No claimed production approval |
| SD-09 — Design Review & Handoff | Cross-functional design review, source mapping, unresolved decisions, specialization contracts | Integrated design pack, ADR statuses, role packets, action register | Founder approves only selected scoped architecture when gates allow |

## Design/diagram order within the program
Early UML-EX-01…06 are conceptual and useful from SD-02. Full count targets and runtime-level diagrams are a **planning backlog**, not permitted implementation specifications until relevant SD drivers/decisions are established. The team can review diagram models as its primary meeting interface while keeping the backing documentation.

## Disciplined fast delivery
Parallel lanes: documentation/source mapping, C4 conceptual, domain UML, AI evaluation planning and threat model can progress in parallel if they share one canonical trace/decision ledger. No hard-won human decision gets hidden behind a diagram.
