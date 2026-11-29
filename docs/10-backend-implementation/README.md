# Backend Implementation Plan

Source-preserved import of the **Globiq Backend Implementation Plan v1.0** (final planning candidate, 2026-11-27). The original folder is stored unchanged in [`Backend-Implementation-Plan/`](Backend-Implementation-Plan/README.md), with the same folder name, file names and internal paths.

**Status (as imported):** Imported Documentation / Final Planning Candidate v1.0 / Founder Acceptance Pending / Not Implemented.

**Current status (approval ledger):**
- Plan v1.0 accepted (L-023).
- Plan v1.1 Amendment A1 approved (L-024).
- **M0 exited on Founder verification, with independent review NOT_PERFORMED (L-025).**
- WP-M1-01 is **not authorized**.
- No product is implemented, and the 103 product tests are NOT_RUN.

- [Source navigation and reading order](SOURCE_INDEX.md)
- [Migration status](MIGRATION_STATUS.md)
- [Source-of-truth pins and approval ledger (WP-M0-01)](source-of-truth/README.md)
- [Founder approval record (original, unsigned, decision PENDING)](Backend-Implementation-Plan/00_GOVERNANCE/FOUNDER_APPROVAL_RECORD.md). Plan v1.0 was accepted on 2026-11-29 in the [approval ledger](source-of-truth/APPROVAL_LEDGER.md) (L-023).
- [Plan v1.1 Governance Amendment A1: Founder-Led Verification](plan-amendments/v1.1/GOVERNANCE_AMENDMENT.md). **APPROVED** on 2026-11-29, not retroactive (L-024; see the [approval record](plan-amendments/v1.1/APPROVAL_RECORD.md)).

## Purpose and scope

The package plans how the Backend could be built from the [Backend Architecture](../09-backend-architecture/README.md) baseline. Its scope is **Backend only**:
- core domain, API surface, and server-side tenant, role and right enforcement;
- persistence, transactional and audit integrity;
- document workflow, job and storage adapters;
- synthetic catalog browse/read;
- test/CI and backend operational readiness.

It depends on the Backend Architecture package, which remains `CONSOLIDATED / CONDITIONAL / NOT PRODUCTION VALIDATED`.

## Planning structure (as recorded in the source)

| Item | Recorded in source |
| --- | --- |
| Work Packages | **53** proposed executable Backend WPs across milestones **M0–M7**, plus **9** authority- or scope-gated WPs |
| Dependencies | **134** graph edges (124 main path + 10 to gated backlog), no cycles |
| Coverage | 41/41 logical operations, 32/32 invariants, 12/12 modules, 16/16 seams, 11/11 canonical ADRs, 103/103 Stage 11 test candidates |
| Quality | **16** planned Quality Gates and **24** future governance test scenarios |
| Estimates | Delivery dates, SLO/RTO/RPO, cost and framework selection are **TBD** |

These are **planning artifacts**. None of them counts as executed product tests, runtime validation, implementation, approval or deployment.

## Open decisions and approval gates

*As recorded at import. For the current state, see the status block above and the [approval ledger](source-of-truth/APPROVAL_LEDGER.md).*

- **Founder acceptance:** `FOUNDER_APPROVAL_RECORD.md` is an unsigned template. The decision is **PENDING**, and the proposed first Work Package, WP-M0-01, is **not authorized**. Importing this documentation does not start M0.
- **Architecture gates carried forward:**
  - framework selection is still open, and the Stage 10 ADRs remain proposed or recommended;
  - D1.31 is a recommendation only, while D1.01–D1.30 are founder-accepted within their documented scope;
  - Stage 9 product runtime acceptance is not met;
  - the Stage 11 SQL and OpenAPI are design artifacts only.
- **Policy-gated operations:** real customer data and provider use, Finding disposition, emergency admin recovery and commercial-rule publishing need explicit authority. The 9 gated Work Packages stay blocked until that authority exists.

## Planning vs execution

- **Agent material:** the package contains Claude Code agent policies, task templates, CI templates and a `CLAUDE.md` review draft. These are **documentation only**. Nothing was copied to the repository root, and no agent, permission, hook, MCP server or workflow was activated.
- **`tools/check_plan.py`:** a static planning check, imported as a document. It was not run as part of this import.
- **What implementation requires (Plan v1.1):** a per-task `READY`/`IMPLEMENT` authorization, real code and product tests, and [Founder-Led Verification](plan-amendments/v1.1/GOVERNANCE_AMENDMENT.md) (L-024), including its FLV-7 evidence for security-sensitive code. Plan acceptance is recorded (L-023). Independent human code review is no longer mandatory.
