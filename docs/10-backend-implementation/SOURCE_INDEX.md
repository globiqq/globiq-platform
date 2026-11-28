# Backend Implementation Plan v1.0 — source navigation

**Imported folder:** [`Backend-Implementation-Plan/`](Backend-Implementation-Plan/), with 161 original files, all committed (see [migration status](MIGRATION_STATUS.md)).

**Root manifest (original):** [`FILE_MANIFEST_SHA256.csv`](Backend-Implementation-Plan/FILE_MANIFEST_SHA256.csv). It verifies 160 of 160 entries.

**Original archive:** `Backend-Implementation-Plan.zip` (SHA-256 `1f866ef177a4c6c7402709198cb9b845e77adea41ca0f05a7bf9a9260c9f6496`) is identical to the folder, member by member. It is not stored in Git.

## Reading order

1. [README](Backend-Implementation-Plan/README.md) · [README (AR)](Backend-Implementation-Plan/README_AR.md)
2. Governance:
   - [package index and source precedence](Backend-Implementation-Plan/00_GOVERNANCE/PACKAGE_INDEX.md)
   - [authority and evidence status](Backend-Implementation-Plan/00_GOVERNANCE/AUTHORITY_AND_EVIDENCE_STATUS.md)
   - [delivery status and no-go](Backend-Implementation-Plan/00_GOVERNANCE/DELIVERY_STATUS_AND_NO_GO.md)
   - [architecture package dependency](Backend-Implementation-Plan/00_GOVERNANCE/ARCHITECTURE_PACKAGE_DEPENDENCY.md)
3. [Founder approval record](Backend-Implementation-Plan/00_GOVERNANCE/FOUNDER_APPROVAL_RECORD.md) (unsigned; decision **PENDING**)
4. [Master execution plan](Backend-Implementation-Plan/04_Final_Handoff/02_MASTER_EXECUTION_PLAN.md), then the remaining Stage 12.4 handoff documents
5. The preserved source stages below, for detail and authority
6. [Source-of-truth pins](source-of-truth/README.md): pinned paths, hashes and recorded decision statuses for Backend work (WP-M0-01, repo-authored)

## Structure

| Folder | Stage | Content |
| --- | --- | --- |
| [`00_GOVERNANCE/`](Backend-Implementation-Plan/00_GOVERNANCE/) | — | Approval ledger, provenance, source archive hashes, import recommendations |
| [`01_Strategy/`](Backend-Implementation-Plan/01_Strategy/) | 12.1 | Original strategy package (own manifest, 7 entries) |
| [`02_Work_Breakdown/`](Backend-Implementation-Plan/02_Work_Breakdown/) | 12.2 | Work Package cards and registers, including [`WORK_PACKAGE_MASTER.csv`](Backend-Implementation-Plan/02_Work_Breakdown/registers/WORK_PACKAGE_MASTER.csv) and [`DEPENDENCY_EDGES.csv`](Backend-Implementation-Plan/02_Work_Breakdown/registers/DEPENDENCY_EDGES.csv) (own manifest, 21 entries) |
| [`03_Agents_Team_Quality/`](Backend-Implementation-Plan/03_Agents_Team_Quality/) | 12.3 | Agent operating policy, team RACI, quality gates and templates; documentation only (own manifest, 34 entries) |
| [`04_Final_Handoff/`](Backend-Implementation-Plan/04_Final_Handoff/) | 12.4 | Consolidated plan, milestone gates, handoffs, [`registers/`](Backend-Implementation-Plan/04_Final_Handoff/registers/), [`policy_gates/`](Backend-Implementation-Plan/04_Final_Handoff/policy_gates/) (9) and [`task_packets/`](Backend-Implementation-Plan/04_Final_Handoff/task_packets/) (53) |
| [`tools/`](Backend-Implementation-Plan/tools/) | — | `check_plan.py`, a static plan check stored as a document; it was not executed |

The package's own conflict rule applies: if a synthesized Stage 12.4 card disagrees with its preserved source register, the register is the source, and an exception is opened rather than rewriting source.
