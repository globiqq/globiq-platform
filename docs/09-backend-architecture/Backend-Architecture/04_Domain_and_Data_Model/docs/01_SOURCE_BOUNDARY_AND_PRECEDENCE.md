# 01 — Sources, authority and scope

## Verified source references (read from actual uploaded archives)

| ID | Exact source | Evidentiary role | Authority caveat |
|---|---|---|---|
| SK-S4 | `Backend-Architecture-Skill(1).zip` → `01-core/architecture-workflow.md`, `03-templates/domain-data-model.md`, `02-concepts/data-modeling.md` | Stage 4 method: conceptual → logical → physical; identity, relationship, invariants, owner, access and consistency | Method, not product approval |
| MVP-SC | `source_restore/Globiq_MVP_Implementation_Roadmap_v1.0.zip` → `shared/01_SHARED_SYSTEM_CONTEXT_EN.md` | Current synthetic-first two capabilities and Golden Path | Working build context, not released code |
| MVP-IF | Same ZIP → `shared/03_OWNERSHIP_AND_INTERFACES.md` | Backend/AI/Data/FE/QA/DevOps ownership and preliminary interface | Candidate contracts |
| MVP-AG | Same ZIP → `shared/05_ACCEPTANCE_AND_RELEASE_GATES.md` | Required negative paths, version/link and catalog gates | Test plans, not passed integration tests |
| MVP-TRACE | Same ZIP → `shared/06_DECISION_TRACE_AND_OPEN_ASSUMPTIONS.md` | Historical Search superseded; 15 targeted families | Preserve original source decisions |
| BA09 | `source_restore/Globiq_Business_Analysis.zip` → `BA09/08_BA0902_INTEGRATED_BUSINESS_SEMANTICS.md` and `BA09/14_BA0906_DESIGN_EXPLORATION_AND_UML_BOUNDARIES.md` | Legal/trade/domain distinctions; exploration limitations | Conditional research, no approved implementation schema |
| SD02 | `source_restore/Globiq_System_Design.zip` nested `Globiq_SD02_Context_Domain_Trust_Boundaries_v0.1.zip` → `03_domain/DOMAIN_LANGUAGE_AND_INVARIANTS.md` | Conceptual language, RJ-01/RJ-02, rights, actor distinctions | DRAFT, conceptual only; multiplicities unset |
| SD05 | Same outer ZIP, nested `Globiq_SD05_Data_AI_Integration_Boundaries_v0.1.zip` → `02_data/DATA_OWNERSHIP_AND_LIFECYCLE.md` and `EVIDENCE_PASSPORT_AND_DERIVATIVE_RULES.md` | Evidence passport, derived rights, lifecycle | Design candidates, NOT schema/rights decision |
| SD06 | Same outer ZIP, nested `Globiq_SD06_Behavioral_Modeling_UML_v0.1.1_Review_Patch.zip` → `04_explainers/class/UML-CL-01.md` | High-level conceptual UML, no attributes or cardinality authority | Explicitly forbids treating diagram as DB classes/FKs |
| D1 | `Globiq_Backend_D1_Conditional_Baseline_v0.1.zip` → `docs/01_DECISION_REGISTER.md` + `docs/02_PERMISSION_MATRIX.md` | 30 accepted policy decisions, separate recommended design | CONDITIONAL; no production rights |
| S23 | `Globiq_Backend_S02_S03_Drivers_Quality_Workload_v0.1.zip` → `docs/02_STAGE2_REQUIREMENT_QUALITY_AND_DRIVERS.md` | P0 drivers, honest workload unknowns | Prepared/conditional; no measured targets |
| GIT | Connected `globiqq/globiq-platform`, branch `main`, inspected in prior stage | Repo has docs/scaffold; no runnable API/worker/web verified in designated paths | No code implementation claims; other branches not excluded |

## Precedence / conflict handling
1. Current documented founder MVP direction in **MVP-SC + MVP-TRACE** governs **scope**: Invoice ↔ Packing List first and separate synthetic browse-only Marketplace; **no Search/Chatbot/Agentic Workflow** for MVP.
2. D1 controls **review, linking, roles, organization and recovery policy** inside agreed synthetic workstream; recommendations in D1 package are not founder-signed.
3. BA09 / SD02 / SD05 / SD06 supply business semantics and future constraints; do **not** silently promote exploration vocabulary to physical implementation.
4. Early documents mentioning multi-country trade regulations, real supplier verification or Search are **historical/broader vision**; not authority to add a feature here.
5. Physical schemas, storage, APIs, tenancy enforcement mechanism, provider, retention policy, real-data rights are OPEN until their correct review gate.

## Explicit non-claims
- Product has **not** proved real OCR accuracy, a working backend, real document rights or customer readiness on verified main branch.
- A catalog name/price/origin is NOT evidence of a real firm or real commercial offer.
- A qualified comparison is NOT evidence of physical shipment, legal compliance, bank acceptance, customs clearance or payment.
- Logical cardinalities below are **MVP modeling candidates** where original BA/SD intentionally did not fix them.
