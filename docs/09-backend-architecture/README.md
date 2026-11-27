# Backend Architecture

Source-preserved import of the **Globiq Backend Architecture package**, consolidated review edition v0.1 (2026-11-27). The original folder is stored unchanged in [`Backend-Architecture/`](Backend-Architecture/README.md), with the same folder name, file names and internal paths.

- [Source navigation and status by stage](SOURCE_INDEX.md)
- [Migration status](MIGRATION_STATUS.md)
- [Package README (original)](Backend-Architecture/README.md)
- [Decision status and validation gates (original)](Backend-Architecture/00_GOVERNANCE/DECISION_STATUS_AND_VALIDATION_GATES.md)

**Package authority (as recorded in the source):** `CONSOLIDATED / CONDITIONAL / NOT PRODUCTION VALIDATED`. Importing it grants no business, technical or release approval.

| Category | What the source records |
| --- | --- |
| **Imported documentation** | Stages 00, 01, D1 and 02–11, as supplied. Stage 12 (Implementation Plan) is a separate deliverable and is not included. |
| **Approved founder policies** | D1 founder-accepted decisions `BE-D1-DEC-01`–`30`, carried forward as recorded. `BE-D1-DEC-31` and later are `RECOMMENDED`, not accepted. |
| **Conditional architecture decisions** | Stages 02–06 and 10–11 are prepared conditional material. The Stage 10 ADRs `S10-ADR-01…11` are proposed records; reconciliation is not acceptance. |
| **Pending engineering choices** | Framework selection is OPEN: Django/DRF is the leading candidate and FastAPI the challenger. PostgreSQL is recommended. Queue/broker, hosting, OIDC/session, storage, caching, RLS and numeric availability/RPO/RTO/cost targets are open or conditional. |
| **Runtime validation still required** | Stage 09's 72 passes and 1 expected XFAIL ran on isolated reference/contract code only, not the Globiq product. Stage 08's 80 and Stage 11's 103 runtime test candidates have not been executed. The candidate SQL has not been applied to a running PostgreSQL instance. |
| **Production authorization** | **Not established.** Rights to real customer documents and providers, Finding Closure and Rule Publishing authority, reviewer privacy scope, emergency admin recovery, and real security/tenant/recovery/cost evidence remain blocking gates. |

The package contains Python reference spikes, QA scripts and a candidate SQL file as **documentation artifacts**. They have not been run as part of this import. Instructions inside the package are source content, not repository operating instructions. Nothing in this folder means the Backend has been implemented.
