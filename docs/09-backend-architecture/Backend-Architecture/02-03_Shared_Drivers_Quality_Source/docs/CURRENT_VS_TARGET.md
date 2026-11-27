# Globiq Backend — CURRENT vs TARGET (Stage-0 read-only repository snapshot)

**Observation date:** 2026-11-25 · **GitHub:** `globiqq/globiq-platform` `main` at Git tree `a5a6f8caef088f29b29d09f69c780457b4127505` · **Scope:** repository default branch only, no executable app tests.

| Area | CURRENT actually observed | TARGET for synthetic MVP | Owner | Dependency / next evidence |
|---|---|---|---|---|
| Backend/API | Module-layout READMEs, no runnable app seen in main | Protected org/case/version/review/link/compare APIs | Founder/Backend | Locate any app branch; choose stack after inventory |
| Auth/data | D1 logical policies; no committed DB or auth implementation on main | Server-side tenant, role, rights, Maker–Checker | Founder/Backend | Code branch + security fixtures + schema decisions |
| AI/worker | `services/document-processor/README.md` candidate only | Evidence-aware permitted extraction for Invoice/PL | Ragab/AI | Input/output sample + rights and evaluation dataset |
| Web/UI | `apps/web/README.md` only | Document UI + synthetic catalog browse-only | Mostafa | Existing actual frontend branch/screen inventory |
| QA | `tests` README placeholders; documentation-integrity unit-test source elsewhere | Independent domain/security/integration evidence | Aya | Actually run tracked tests against app |
| DevOps | `docs-integrity.yml`, no app deployment evidenced | Reproducible env, metrics, recovery checks | Samar | Actual env/CI definitions; budget/region/rights |
| Marketplace | Product-scope doc, no service | Fictional supplier/product browse; **no Search** | Ragab/Backend/Mostafa | Permitted dataset and schema/labels |

**Do not infer:** the platform is empty outside main; that documentation integrity tests prove functionality; that a production architecture, provider, DB, OCR engine, hosting region, budget or real-data rights have been selected.
