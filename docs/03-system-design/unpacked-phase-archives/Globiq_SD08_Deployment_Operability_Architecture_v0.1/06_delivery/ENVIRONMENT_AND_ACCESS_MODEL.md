# Proposed environment boundaries (not actual deployed infrastructure)
| Environment | Data and actions | Required restrictions | Approval status |
|---|---|---|---|
| Local developer | Synthetic/minimal fixtures | No real trade evidence or live effect secrets | Candidate |
| CI | Synthetic contract/negative fixtures | Secrets not echoed; no live providers; ephemeral token | Candidate |
| Integration sandbox | Synthetic or separately permissioned scope | Provider simulation and replay tests; strict network isolation | Candidate |
| Staging | Production-like shape only if authorized | No assumption that production data can be copied; no live commercial actions | Candidate |
| Production | Real permitted selected capability only | Scope, rights, region, SLO, capacity, incident and release gates signed | **Blocked** |
| Isolated recovery drill | Synthetic or authorized restored dataset | No unapproved export of backups; hard block external effects | Candidate |

Environment separation is logical and access-governed; number of cloud accounts/projects/regions depends on approved provider and cost. External effect adapters in tests must default to simulators or allowlisted endpoints.
