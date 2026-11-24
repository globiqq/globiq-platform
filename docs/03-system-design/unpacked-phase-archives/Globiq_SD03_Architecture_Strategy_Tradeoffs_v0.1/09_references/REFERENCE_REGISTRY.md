# Source registry — distinction between user sources and external technical references
**Status:** `DRAFT / LANE A / RESEARCH ONLY / NO APPROVED ARCHITECTURE OR BUILD`  
**Version/date:** v0.1 / 2026-10-25  
**Baseline:** BA00–BA09 Conditional; SD00–SD02 derived studies; no new rights or business permissions.  
**Selected MVP, technology, service topology:** `NONE`.

## User-owned authority chain
| Priority | Source | Use | Not an authority for |
|---|---|---|---|
| 1 | `Globiq_Final_Business_Analysis_BA00-BA09_Complete_Package.zip` — BA09-04,05,06 plus source chapters | Original business semantics, SP option statuses, HC 01–12 | Chosen MVP/deployment |
| 2 | `Globiq_Discovery_v0.1.pdf` — RJ-01/RJ-02, DQ-012 | Vision and field-validation boundary | Production feasibility proof |
| 3 | `Globiq_SD01_Architecture_Drivers_and_QAS_v0.1.zip` — AD01…12; QAS01…30 | Derived quality pressure hypotheses | Test executions or performance targets |
| 4 | `Globiq_SD02_Context_Domain_Trust_Boundaries_v0.1.zip` — DOM01…26, trust boundary study | Candidate semantics and scope lines | Approved logical services |
| 5 | `system-design-skill.zip` / SKILL.md | Analysis method and ADR framework | Business authority |

## Independent external architectural reading (not Globiq evidence)
| Source | URL | How used |
|---|---|---|
| Martin Fowler — *Monolith First* (2015) | https://martinfowler.com/bliki/MonolithFirst.html | Rationale to postpone distributed premium |
| Martin Fowler — *Microservice Trade-Offs* (2015) | https://martinfowler.com/articles/microservice-trade-offs.html | Benefits of release autonomy and distributed cost |
| Stefan Tilkov — *Don't start with a monolith* (2015) | https://martinfowler.com/articles/dont-start-monolith.html | Counter-argument; avoids dogmatism |
| Microsoft — Microservices Architecture Style | https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/microservices | Design and operations challenges |
| Microsoft — Data considerations for microservices | https://learn.microsoft.com/en-us/azure/architecture/microservices/design/data-considerations | Data ownership and distributed consistency |
| AWS — Strangler Fig Pattern | https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/strangler-fig.html | Optional incremental extraction |
| AWS — Transactional Outbox | https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html | Candidate durable publication pattern |
| Microsoft — Saga Design Pattern | https://learn.microsoft.com/en-us/azure/architecture/patterns/saga | Conditional multi-transaction coordination with warnings |
| OpenTelemetry — Documentation | https://opentelemetry.io/docs/ | Correlated observability option; not selected |

*Research desk review date 2026-10-25. Product-specific claims are derived from user project baselines, not these general technical articles.*
