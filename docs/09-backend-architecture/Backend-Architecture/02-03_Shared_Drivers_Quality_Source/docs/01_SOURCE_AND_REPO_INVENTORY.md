# 01 — Source discipline & repository observations

## Source precedence
1. Current founder-accepted `BE-D1-DEC-01..30` from `Globiq_Backend_D1_Conditional_Baseline_v0.1.zip` control policy. Later D1 recommendations including DEC-31 are NOT accepted business policies.
2. `Globiq_MVP_Implementation_Roadmap_v1.0.zip`: `shared/01_SHARED_SYSTEM_CONTEXT_EN.md`, `shared/02_IMPLEMENTATION_ROADMAP.md`, `shared/03_OWNERSHIP_AND_INTERFACES.md`, `shared/05_ACCEPTANCE_AND_RELEASE_GATES.md`, `shared/06_DECISION_TRACE_AND_OPEN_ASSUMPTIONS.md` — latest current MVP direction.
3. `Globiq_System_Design.zip` nested SD01 (drivers/QAS), SD03 (candidate topology), SD07 (security), SD08 (capacity/operability), SD09 (audit/readiness). Inherited exploratory/non-approved status preserved.
4. `Backend-Architecture-Skill(1).zip` `01-core/architecture-workflow.md`, `01-core/architecture-drivers-and-quality-attributes.md`, `02-concepts/workload-and-capacity-model.md`, `03-templates/architecture-driver-register.md` and `03-templates/quality-attribute-scenario.md` — method, not Globiq authority.
5. Connected GitHub repository `globiqq/globiq-platform` default branch `main` at **git tree SHA** `a5a6f8caef088f29b29d09f69c780457b4127505` — direct code-file observations as of 2026-11-25.

## GitHub read-only inventory — observed on MAIN only
| Area | Observed main branch | Consequence |
|---|---|---|
| Repository | Private monorepo `globiqq/globiq-platform`, `main` tree 1,228 entries/1,005 blobs | Use as current known source tree, not proof of deployment |
| Documentation | **965** files under `docs/` | Rich source migration does not mean operational software exists |
| `apps/api` | Architecture READMEs in `apps/api/` and `src/globiq/...`; no server source in main | Cannot infer app endpoints, ORM, auth, DB or installed language |
| `apps/web` | README only | Cannot infer usable FE framework or working routes |
| `services/document-processor` | README only | No executable OCR/extraction worker evidenced |
| `tests` | Quality/architecture/AI eval README placeholders | No application test suite observed in main |
| `.github/workflows` | `docs-integrity.yml` | Documentation CI only, not evidence of API tests |
| `scripts/docs_integrity` | Python scripts + local unit-test source | Test code for documentation validation, not end-to-end MVP |
| `docs/00-governance/adr/0001...` | Monorepo/domain-modular core **Proposed**, no approver/date | Do not call accepted topology |

**Observed source URLs:** `https://github.com/globiqq/globiq-platform/tree/main/apps/api`, `/tree/main/apps/web`, `/tree/main/services/document-processor`, `/tree/main/tests`, `/blob/main/docs/00-governance/adr/0001-monorepo-modular-core.md`, and `/blob/main/README.md`.

**Limit:** branch `main` is not evidence about unmerged branches, developer machines or deployed applications. No code was executed or CI checked. Existing repo README explicitly says apps not runnable on main.

## Known current vs target (read-only baseline)
| Area | Existing evidenced | Target behavior | Owner | Next evidence |
|---|---|---|---|---|
| Tenant identity/roles | D1 design docs; no runnable auth in main | Server enforced Active Membership + action/resource/data rights | Founder/Backend | Actual source branch, first synthetic deny test |
| Versioned documents | Models in roadmap/docs | Immutable DocumentVersion; never inherit review | Founder/Backend | API/schema review and migration evidence |
| AI extraction | Architectural README only | Evidence-aware field candidates/unknown states | Ragab | Permitted synthetic fixture + contract run |
| Review & link | D1 logical design | Version maker/checker, exact qualified link | Founder/Backend | Deterministic negative tests |
| Comparison & findings | Logical contracts | Rule-qualified explicit run, stale/re-check separate | Founder/Backend | Running vertical slice |
| Marketplace browse | Working plan; no app seen in main | Synthetic source-traced browse list/detail, no Search | Ragab/Backend/Mostafa | Qualified catalog export and browse contract |
| Quality | Test plans and docs-integrity scripts | Aya executed security/contract/end-to-end tests | Aya | Actual run logs + independent oracle |
| Ops | SD08 proposals, no deployment on main | Reproducible local/staging + restore drill | Samar | Config/process and measured drill |

## Critical reconciliation
Earlier SD01/SD03 papers predate the current chosen MVP and preserve research-wide RJ-01/RJ-02 ideas. Their 12 ADs / 30 QAS are **upstream references**, not the literal scope of this Stage 2–3 pack. This pack narrows to chosen Document Intelligence + browse-only synthetic catalog and adds latest D1 security constraints. Nothing in this reconciliation silently closes BA09/SD09 inherited gates.
