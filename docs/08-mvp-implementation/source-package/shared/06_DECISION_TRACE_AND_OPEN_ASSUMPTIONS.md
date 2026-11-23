# Decision Trace, Precedence and Assumptions
**Document:** TRACE-01 | Created for v1.0 role-handoff plan (2026-11-06).

## Sources actually reviewed for this plan
- `Globiq_D08_GateA_Lean_Baseline_v1.6.zip` — Document Agent semantics, founder decisions, human review, target family count, Gate B handoff.
- `Globiq_D08_GateB_Golden_Path_Contract_Draft_v0.1.zip` — earlier **candidate** workflow/contract, including historical Search; not technical freeze.
- `Globiq_GateB_Mock_First_v0.2.zip` — current local mock scope, 18 synthetic/mock tests reported, browse-only Marketplace, handwritten demo catalog; **not** real integration/derived dataset.
- `Globiq_System_Design.zip` — specifically reviewed SD05 AI vs deterministic/human responsibility and integration semantics, SD08 environment boundaries (both architecture candidates, not production implementation).
- `AI Architecture & Implementation plan.txt` — latest founder scope statement: analyze country export/import product flows; generate fictional company dataset; browse-only Marketplace; retain Document Agent.
- **Latest user message** — new team owner split: Founder Backend, Ragab whole AI/Data and team, Mostafa Frontend/UI, Aya Testing, Samar DevOps.

## Source-precedence reconciliation (critical)
| Earlier proposal | Current authoritative treatment | What remains |
|---|---|---|
| Basic keyword supplier/product Search (MVP-D09), Supplier Location Country **search filter** (GA-07), `GET /catalog/search` in Gate B v0.1 | **Superseded for current MVP** by browse-only Marketplace (as recorded in mock v0.2). Do NOT build/search by default. | Supplier location may be display metadata, distinct from goods origin, with source. Historic decision remains traceable if future Search returns. |
| Previous team records named another person Backend owner | **Founder is now Backend owner.** | Ragab owns entire AI/Data workstream and delegated team, Mostafa FE/UI, Aya QA, Samar DevOps. |
| 12 original document types | **15 targeted families** after Credit Note, Receipt and GRN, with Receipt subtypes. | Per-family/subtype release qualification still required; exact original type names should be copied from authoritative source register, not reconstructed from memory here. |
| Gate A extensive 7-signoff process | Founder requested **lean AI role-perspective review** and working semantic baseline v1.6. | No fabricated human engineer signatures; use lightweight task acceptance and actual tests instead. |
| Gate B v0.1 / mock v0.2 | Integration guidance and test illustration. | No final OpenAPI freeze, no demonstrated real OCR/production auth/real catalog. |

## Key decisions retained in Document Agent
- GA-02: four role presets and server permissions.
- GA-05: structured authorized Reviewer approval, auditable finding disposition separate from comparison outcome.
- GA-06: assisted evidence-gated document linking + explicit authorized version/scope confirmation.
- GA-08: dependent comparisons `STALE` after material change; explicit Re-check.
- GA-09: independent canonical status axes and contextual UI.
- GA-17: corrections/review bound to document version, no auto carry-forward.
- GA-19: Credit Note / Receipt / GRN targets, explicit Receipt subtype and independent qualification.
- MVP-D04/D06/D07: controlled synthetic-first rights, independent evaluation, private org workspaces.

## Open IMPLEMENTATION CHOICES (not founder blockers by default)
- Existing codebase and current technology, deployment provider, storage, auth library, background-job strategy; select after repo inventory.
- AI OCR/model/provider/pipeline architecture and team staffing — exclusively Ragab's internal choice; no forced architecture.
- Concrete request/response JSON schema/paths; source evidence locator; concurrency/idempotency; choose minimal compatible shape and test it.
- Trade source identity/rights, synthesis method/seed, data completeness and candidate provider costs; not supplied as proven inputs to this roadmap.
- Which qualified additional document families can pass before public MVP release; do not imply all 15 are already supported.

## Escalation threshold
Only bring a decision back to founder when it changes **MVP promises**, handling of sensitive/real data, org access boundaries, major cost, outside-facing legal/commercial claims, or forces scope reduction. Otherwise role owners decide and leave a short engineering note.

## Truthful current status at creation
This pack documents **roles, task order and proposed contract**. No repo access, new integration run, customer-document processing, trade dataset transformation, production deployment or test execution is claimed here. Previous mock artifacts and their own reports remain separate.
