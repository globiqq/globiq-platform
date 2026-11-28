# Backend Architecture — source navigation

**Imported folder:** [`Backend-Architecture/`](Backend-Architecture/) — 459 original files in the supplied package; all 459 committed (see [migration status](MIGRATION_STATUS.md)).
**Master manifest (original):** [`00_GOVERNANCE/FILE_MANIFEST_SHA256.csv`](Backend-Architecture/00_GOVERNANCE/FILE_MANIFEST_SHA256.csv). It verifies 458 of 458 entries against the supplied folder.
**Original package register:** [`00_GOVERNANCE/ORIGINAL_PACKAGE_REGISTER.csv`](Backend-Architecture/00_GOVERNANCE/ORIGINAL_PACKAGE_REGISTER.csv). It lists the ten stage ZIPs the package was consolidated from; those ZIPs are not stored in Git.

## Read first (original)

- [README](Backend-Architecture/README.md) · [README (AR)](Backend-Architecture/README_AR.md)
- [Architecture stage index](Backend-Architecture/00_GOVERNANCE/ARCHITECTURE_STAGE_INDEX.md)
- [Decision status and validation gates](Backend-Architecture/00_GOVERNANCE/DECISION_STATUS_AND_VALIDATION_GATES.md)
- [Release scope and non-claims](Backend-Architecture/00_GOVERNANCE/RELEASE_SCOPE_AND_NONCLAIMS.md)
- [Implementation-plan boundary](Backend-Architecture/00_GOVERNANCE/IMPLEMENTATION_PLAN_BOUNDARY.md)

## Stages (status as recorded in the source stage index)

| Stage | Folder | Status in source |
| --- | --- | --- |
| 00 | [`00_Intake_Source_Inventory/`](Backend-Architecture/00_Intake_Source_Inventory/) | Partial consolidation; not separately signed off |
| 01 | [`01_System_Context_and_MVP_Scope/`](Backend-Architecture/01_System_Context_and_MVP_Scope/) | Working consolidation; not separately signed off |
| D1 | [`D1_Identity_Authorization_and_Trust_Boundaries/`](Backend-Architecture/D1_Identity_Authorization_and_Trust_Boundaries/) | Conditional; 30 founder-accepted decisions; D1.31+ recommendations only |
| 02–03 | [`02-03_Shared_Drivers_Quality_Source/`](Backend-Architecture/02-03_Shared_Drivers_Quality_Source/), [`02_…`](Backend-Architecture/02_Requirements_and_Architecture_Drivers/), [`03_…`](Backend-Architecture/03_Quality_Attributes_and_Workloads/) | Prepared conditional; joint original package kept intact |
| 04 | [`04_Domain_and_Data_Model/`](Backend-Architecture/04_Domain_and_Data_Model/) | Prepared conditional |
| 05 | [`05_Modules_and_Data_Ownership/`](Backend-Architecture/05_Modules_and_Data_Ownership/) | Prepared conditional |
| 06 | [`06_Interactions_and_API_Contracts/`](Backend-Architecture/06_Interactions_and_API_Contracts/) | Prepared conditional; not a frozen API |
| 07 | [`07_Candidate_Architecture_and_Technology/`](Backend-Architecture/07_Candidate_Architecture_and_Technology/) | Candidates; not selected or validated |
| 08 | [`08_Reliability_Security_and_Operations/`](Backend-Architecture/08_Reliability_Security_and_Operations/) | Prepared; tests NOT_RUN |
| 09 | [`09_Architecture_Validation_Evidence/`](Backend-Architecture/09_Architecture_Validation_Evidence/) | Partial evidence on reference/contract code only; product runtime gate OPEN |
| 10 | [`10_ADRs_and_Conditional_Baseline/`](Backend-Architecture/10_ADRs_and_Conditional_Baseline/) | Prepared conditional; ADRs not accepted |
| 11 | [`11_Detailed_Backend_Design/`](Backend-Architecture/11_Detailed_Backend_Design/) | Prepared conditional; SQL/API not executed in production |
| 12 | Not included in this package | Implementation Plan: separate deliverable, imported separately as [`docs/10-backend-implementation/`](../10-backend-implementation/README.md) |

Duplicate-content copies across stages (36 groups, e.g. Stage 06 contract examples reused in Stages 09 and 11) are kept exactly as delivered.
