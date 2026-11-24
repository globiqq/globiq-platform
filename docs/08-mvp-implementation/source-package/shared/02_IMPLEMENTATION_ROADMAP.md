# Globiq MVP — Practical Implementation Roadmap
**Document:** ROADMAP-01 | **Plan status:** Proposed working sequence, no invented dates or completion claims.

## Delivery principle
**One integrated vertical slice at a time**, with AI/Data and UI development in parallel where the contract is clear. Reuse real repository work; do NOT rebuild the v0.2 mock as a production system. Plan checkpoints are outcomes/demos, not sign-off committees.

## Stage 0 — Repository Inventory & Contract Alignment (START HERE)
**Goal:** establish fact-based CURRENT state, not assumptions.
- **Founder/Backend:** inspect repo, note existing APIs, auth, DB, storage, job flow, code/version state; choose minimal deployment-compatible stack **only after** inventory.
- **Ragab/AI/Data:** provide high-level capability inventory and minimal input/output samples for extraction + trade-derived synthetic catalog; manage his own team tasks internally. He is not obliged to share proprietary model architecture details at kickoff.
- **Mostafa:** inventory UI screens/components, identify what can be reused from designs/mock, confirm essential states/navigation.
- **Aya:** inventory existing tests, set up smoke checklist and synthetic test fixtures.
- **Samar:** inventory repositories, local run prerequisites, CI settings, secrets/environment risks and feasible no-cost development options.
**Deliverable:** a **single 1-page `CURRENT_VS_TARGET.md`** with Existing / Missing / Owner / Dependency and a short agreed contract sketch. **Definition of done:** no one is coding based on an invented codebase state.

## Stage 1 — Document Intelligence Real Vertical Slice (P0, FIRST INTEGRATED DEMO)
| Step | Outcome | Primary owner | Needs | Acceptance signal |
|---|---|---|---|---|
| 1.1 | Protected Trade Case + document version upload/storage + task/status stub | Backend | Staging/local setup, synthetic docs | Case cannot be accessed from other org; v1/v2 separate |
| 1.2 | Real extraction adapter (could begin with safe stub) returning evidence-aware candidates | Ragab/AI/Data | Defined extraction request + permitted sample docs | Structured candidates + explicit unavailable/ambiguous; no fabricated evidence |
| 1.3 | Review and version-specific correction action; simple visible UI | Backend + Mostafa | Candidate fields / Reviewer role | Contributor proposal != approval; v2 unreviewed |
| 1.4 | Reviewer-confirmed version+scope link; qualified comparison rule; Findings | Backend, with Ragab for extraction/matching support | Reviewed docs; domain-safe starter rule | No `MATCHED` without eligible scope; close finding keeps outcome |
| 1.5 | New version changes dependent comparison to `STALE`; explicit Re-check | Backend + Mostafa | Version, review, link, rule | No auto-recheck; previous outcome historical |
| 1.6 | End-to-end test and repeatable local/staging run | Aya + Samar, all fix failures | Steps 1.1–1.5 | Working synthetic demo, actual test report, reproducible setup |

**Do not block first demo on all 15 families.** Invoice + Packing List first is the *engineering sequence*, NOT an unapproved permanent removal of the remaining target families. Additional families become user-supported only after per-type qualification.

## Stage 2 — Marketplace Browse-Only (P0, PARALLEL WHEN DATA HANDOFF IS READY)
| Step | Outcome | Primary owner | Dependency | Acceptance signal |
|---|---|---|---|---|
| 2.1 | Data-source inventory, usage/publication rights check, schema, exploratory country→product→country analysis | Ragab/AI/Data | Trade source provided/approved | Source listed with license/rights/limitations; analysis reproducible |
| 2.2 | **Synthetic** company + product/offer dataset derived from qualified aggregates; export in agreed schema | Ragab/AI/Data | 2.1 | Each record tagged synthetic, source lineage/derivation separated from invented claims; no real firm invention disguised as verified |
| 2.3 | Validated read-only catalog listing + item detail responses | Backend | 2.2 sample/schema | Backend returns safe catalog rows with origin/location provenance; no Search operation |
| 2.4 | Marketplace grid/cards/details, explicit synthetic labels, empty/error states | Mostafa | 2.3 response fixtures | User can browse without typing query; labels are visible |
| 2.5 | Data/render checks, basic performance + deploy smoke | Aya + Samar | 2.2–2.4 | No 'real supplier' claims; CI/staging can display records |

**Dependency warning:** `marketplace_demo.json` in mock v0.2 was manually authored illustrative data. It is NOT the required analyzed/derived catalog. If no qualified trade dataset is available, 2.1–2.2 stay `BLOCKED_BY_SOURCE`; UI/backend can integrate using explicitly marked **temporary fixtures**, but don't claim completion of dataset work.

## Stage 3 — Controlled Document Coverage Expansion (P1; target scope)
- Ragab owns document-type/subtype extraction candidates, per-type samples and evaluation; Backend integrates review/conditional rules, Mostafa supports appropriate display, Aya verifies qualification; Samar keeps repeatable test/deploy.
- Follow agreed 15 target families (12 original guide-based + Credit Note + Receipt + GRN). Distinguish `Receipt` subtype. Work may be batched **by business value/available evidence** rather than implementing 15 independent end-to-end systems.
- For each type/subtype mark: `TARGETED → IN_DEVELOPMENT → QUALIFIED_FOR_LIMITED_USE` or `NOT_YET_QUALIFIED` with evidence. Never label a type **supported** just because its selector exists.
- **Important scope gate:** if any of the 15 cannot qualify by planned MVP release, escalate an explicit product scope/release decision. Do not silently delete a founder-approved target.

## Stage 4 — MVP Stabilization & Release Decision (P0 to publish anything)
- Aya runs real integration, negative-path, permission and regression tests; defects assigned to owners with evidence.
- Samar prepares repeatable staging, secrets isolation, logs, backups/restore where relevant, deploy + rollback, usage/cost caps and health checks.
- Backend confirms protected-state access, safe provider gating, version integrity; Ragab confirms permitted processing and evaluation limits; FE confirms labels and accessible error states.
- Real-doc pilot requires explicit separate data rights/privacy/security approval. Publishing a synthetic demo is NOT an authorization to ingest customer data.
- Document a **short release note**: what actually works, what is mock, what is disabled, known limitations, test outcome, and next priorities.

## Fast sequence (dependencies, not calendar dates)
`Repository truth + shared contract` → `synthetic invoice/packing real vertical slice` → `QA integrated demo`.
In parallel: `trade data rights → Ragab analysis/synthetic export` → `Backend catalog list` → `Mostafa browse UI` → `Aya QA`.
After: `remaining type/subtype qualification` + `staging/security` → `MVP release decision`.

## Workstream working agreement (lightweight)
Each owner sends the other owners: (1) `Done/Next/Blocked`, (2) link to actual commit or artifact, (3) request/response sample for changed boundary, (4) failing test or screenshot if defect. A cross-team interface change is proposed in one short note and acknowledged by affected owners; no standing committees and no fake signoffs.

## First next executable task
**Ask each LLM to audit the code/repo FIRST**, starting with each role pack, and return the 1-page current-vs-target entries. Founder then aligns a single extraction response and minimal catalog row contract; start Stage 1.1–1.3 while Ragab's team develops actual AI/Data capability.
