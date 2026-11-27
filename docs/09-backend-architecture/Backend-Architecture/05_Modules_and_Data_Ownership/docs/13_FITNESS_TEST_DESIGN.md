# 13 — Test & Architecture Fitness Plan

**No scenario below was executed on a runnable Backend.** The 40 test candidates are in `registers/STAGE5_FITNESS_TEST_CANDIDATES.csv`. Each has a module owner and expected observable result.

| ID | Test | Owner | Expected |
|---|---|---|---|
| C01 | Deny direct review write from AI adapter | `BE-M06` | AI may return candidate only |
| C02 | Deny frontend direct protected source/DB/AI writes | `EXT-FE` | All state through backend |
| C03 | One active membership per User in MVP | `BE-M01` | Concurrent activation rejected |
| C04 | No inherited document access from AdminGrant | `BE-M01/BE-M02` | Admin-only cannot read detailed result |
| C05 | Viewer summary allowlist does not leak outcome/count/values | `BE-M02` | Lifecycle only with qualified rights |
| C06 | Cross tenant query and list filter | `BE-M02/owners` | No private IDs/metadata leakage |
| C07 | Original v1 byte immutable on v2 | `BE-M04` | Independent DocumentVersion ID/history |
| C08 | Maker attribution survives membership removal/rejoin | `BE-M04/BE-M06` | Person-level independence |
| C09 | AI attempt mismatched version rejected | `BE-M05` | No contaminated candidates |
| C10 | Evidence missing explicitly UNAVAILABLE | `BE-M05` | No invented page/snippet |
| C11 | Reviewer is Maker => deny field review | `BE-M06` | Effect-time guard |
| C12 | Independent correction of AI candidate stays review event | `BE-M06` | No mutation source bytes |
| C13 | Review outcome does not inherit into v2 | `BE-M06` | New version requires fresh review |
| C14 | Reviewer maker either version cannot confirm link | `BE-M07` | Link denied |
| C15 | Shared PO cannot confirm scope by itself | `BE-M07` | No false comparability |
| C16 | Link id from different org/version rejected | `BE-M07` | No linking cross case or tenant |
| C17 | Compare only explicit authorized intent | `BE-M08` | No automatic on upload |
| C18 | Missing UOM/lot/rule => NOT_RUN or INCONCLUSIVE | `BE-M08` | No false MATCHED |
| C19 | Request replay does not duplicate run | `BE-M08` | Idempotency |
| C20 | New explicit recheck produces distinct immutable result | `BE-M08` | Historical run retained |
| C21 | Finding closed with reason does not rewrite outcome | `BE-M09` | Finding/run separate |
| C22 | Contributor cannot invent finding closure authority | `BE-M09` | TBD authority => deny consequential closure |
| C23 | Material maker report triage vs automatic blanket hold | `BE-M10` | Qualified risk policy |
| C24 | Verified system maker conflict immediate guard | `BE-M10` | Hold appropriate affected reliance |
| C25 | Delayed propagation cannot bypass current hold | `BE-M10` | Effect-time authoritative gate |
| C26 | Stale and hold independent | `BE-M08/BE-M10` | Separate axes |
| C27 | Catalog list/detail works without case | `BE-M11` | Independent browse path |
| C28 | Catalog has no Search API | `BE-M11` | Browse-only |
| C29 | Catalog flags synthetic and never fake verified supply | `BE-M11` | No real supplier claim |
| C30 | Unqualified source rights prevent catalog publish | `BE-M11` | Fail closed rights |
| C31 | Audit failure prevents protected committed decision | `BE-M12` | Consistent commit |
| C32 | Audit/metrics do not hold raw invoices unnecessarily | `BE-M12` | Sensitive data minimized |
| C33 | No circular imports involving M06/M07/M08/M10 | `MODULE FITNESS` | Port dependency direction |
| C34 | No cross-module direct writes to another owner record | `MODULE FITNESS` | Owner boundary enforced |
| C35 | Sourcing not imported by trade case creation | `MODULE FITNESS` | No mandatory dependency |
| C36 | No service/framework selected from module diagram | `REVIEW` | No premature implementation |
| C37 | Case comparison readable only in qualified projection | `BE-M02/BE-M08` | Rights checked for derived fields |
| C38 | Revoked membership blocked at execution after pending job | `BE-M01/BE-M02` | No stale right |
| C39 | No real customer data used in integration tests without permission | `QA RELEASE` | Synthetic fixtures only |
| C40 | Receipt subtype not silently treated as payment receipt | `BE-M05` | Not yet qualified |

## Architecture fitness execution plan (Stage6/11)
- Static dependency graph: ban foreign `persistence/internal` imports; expected layers as declared in BE-Mxx ownership.
- Contract adapters: inject faulty AI response for wrong `document_version_id`, missing evidence, forged authorizations, changed rule/version revision.
- Authorization & privacy: compare identical user roles across tenants, revoked membership after request, Viewer list/detail/summarized responses, access to original evidence, audit logs and cached derivatives.
- Transaction/concurrency: simulate last-admin races, late provenance amendment vs review commit, long OCR vs revoked rights, v2 vs recheck, invalid link and duplicates.
- Quality/evaluation: Ragab owns AI/Data evaluation; Aya runs independently labeled permitted fixtures. Never mark mock responses as real OCR results.
- Reliability: unknown outcomes and retries measured after mechanisms chosen. Basic status `UNKNOWN` cannot be treated as successful trade action.

## Exit evidence vs readiness
This is a **verification plan**, not `PASS`. Stage5 can pass a **documentation quality gate** if all owners can identify who writes which state and which Stage6 contract is required; Stage10/11 and implementation QA remain pending.
