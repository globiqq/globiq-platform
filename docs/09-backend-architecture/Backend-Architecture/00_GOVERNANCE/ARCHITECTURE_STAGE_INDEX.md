# Architecture Stage Index — Authoritative navigation and explicit statuses

| Stage | Folder | Prepared material | Truth status |
|---|---|---|---|
| 00 | `00_Intake_Source_Inventory/` | Source/repo reference inventory | **PARTIAL CONSOLIDATION** — not separately signed off |
| 01 | `01_System_Context_and_MVP_Scope/` | MVP/context and stakeholder boundary | **WORKING CONSOLIDATION** — not separately signed off |
| D1 | `D1_Identity_Authorization_and_Trust_Boundaries/` | Identity, review independence, holds and access; 30 accepted founder decisions | **CONDITIONAL**; D1.31+ are recommendations, not approved |
| 02 | `02_Requirements_and_Architecture_Drivers/` | 16 drivers + traceability | **PREPARED CONDITIONAL** |
| 03 | `03_Quality_Attributes_and_Workloads/` | 20 QAS, 18 workload inputs TBD, proposed test oracles | **PREPARED CONDITIONAL** |
| 04 | `04_Domain_and_Data_Model/` | 36 entities, relationships, 32 invariants | **PREPARED CONDITIONAL** |
| 05 | `05_Modules_and_Data_Ownership/` | 12 logical responsibility blocks and boundaries | **PREPARED CONDITIONAL** |
| 06 | `06_Interactions_and_API_Contracts/` | 41 logical operations, examples/schemas | **PREPARED CONDITIONAL** |
| 07 | `07_Candidate_Architecture_and_Technology/` | Alternatives, proposed ADRs, proposed stack and spikes | **CANDIDATES — not selected/validated** |
| 08 | `08_Reliability_Security_and_Operations/` | Failure, safety, audit, recovery, runbooks | **PREPARED; tests NOT_RUN** |
| 09 | `09_Architecture_Validation_Evidence/` | 72 PASS + 1 expected XFAIL **on reference/contract only** | **PARTIAL EVIDENCE; product runtime gate OPEN** |
| 10 | `10_ADRs_and_Conditional_Baseline/` | 11 canonical ADRs and decision reconciliation | **PREPARED CONDITIONAL; ADRs not accepted** |
| 11 | `11_Detailed_Backend_Design/` | Candidate SQL, interfaces, API draft, tests, implementation boundaries | **PREPARED CONDITIONAL; SQL/API not production executed** |
| 12 | Not included | Complete implementation plan / agent work packages / roadmap | **SEPARATE NEXT DELIVERABLE — NOT FINISHED** |

### Stage 2 & 3
They were authored as **one source package**. Its original bytes and internal relative links are preserved in `02-03_Shared_Drivers_Quality_Source/`. The Stage 02 and 03 folders are separate navigation entries, avoiding false claims of independent source packages.

### Stage 13
Feedback and evolution **during implementation**, out of scope of this design baseline; not considered completed.
