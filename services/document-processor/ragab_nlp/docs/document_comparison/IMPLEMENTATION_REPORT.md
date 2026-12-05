# Implementation report — Document Comparison 0.1 (Phase 08)

**Completion status: `Implemented — Pending Owner Manual Verification`.** No owner acceptance exists or is claimed. All documents behind every result are **synthetic**; no real-world accuracy, production readiness or Backend integration is claimed. Labels: **[EXECUTED]** run by the assistant and observed, **[FACT]** checked in code/files, **[DEFAULT]** an engineering default nobody approved, **[OPEN]** owner decision.

## 1. What was built
A deterministic, rule-based **Document Comparison Engine** that consumes two finished Stage 07 (`out-0.1`) Output files under a *declared* relationship and writes (a) a machine-readable result (`cmp-0.1`) and (b) a human-readable report. It runs after the seven stages, which were **not modified**. No ML model, no PDF access, no Backend call. Design: [`ARCHITECTURE.md`](ARCHITECTURE.md); contract: [`COMPARISON_CONTRACT.md`](COMPARISON_CONTRACT.md).

## 2. Directories and files created or modified
**Created (all new; nothing existing was edited):**
* `ragab_nlp/comparison/` — `__init__.py`, `run_comparison.py` (CLI), `contracts/cmp-0.1.schema.json`, `models/{vocabulary,document_view}.py`, `pairing/pair_policy.py`, `normalization/normalizers.py`, `rules/checks.py`, `engine/{compare,items,findings}.py`, `validation/{input_validation,result_check}.py`, `reporting/report.py`
* `ragab_nlp/config/comparison_rules.json` (rule catalogue `cmp-rules-0.1.0`; the only new file in `config/`)
* `ragab_nlp/tests/comparison/` — 6 test files, `comparison_support.py`, `stage_source_hashes.json`, `golden_outputs/` (11 real Stage 07 outputs + README)
* `ragab_nlp/evaluation/comparison_fixtures/` — `fixture_pdf_builder.py`, `fixture_catalog.py`, `build_fixtures.py`, `run_fixture_pipeline.py`, `run_comparison_cases.py`, `dataset_candidate_cases.json`, `pdfs/` (32 PDFs), `manifests/` (34 case manifests + `FIXTURE_INDEX.json`)
* `ragab_nlp/evaluation/comparison_manual_review/OWNER_CHECKLIST.md` (unticked)
* `ragab_nlp/evaluation/results/comparison/` — **generated**: `stage_outputs/` (32 seven-stage runs, ≈34 MB), `results/` (41 cases × `.json` + `.md`), `cases_summary.{json,md}`, `pipeline_summary_last_invocation.json`. Regenerable; deletable.
* `ragab_nlp/docs/document_comparison/` — the 11 requested documents.

**Modified:** none of the existing files. **Deliberately not edited** (they still say "no comparison exists"): `README.md`, `config/manifest.json`, `HANDOFF_CONTEXT.md`, `config/comparison_pairs.json`. **Side effect of running the existing suite:** an existing Stage 07 test regenerates `evaluation/results/output_demo/` (24 files) — existing behaviour, see [`KNOWN_LIMITATIONS.md`](KNOWN_LIMITATIONS.md) §D20.

## 3. Pair types
**All five configured pairs implemented**, none added, none unsupported: `grn_po` (first target, GP-xx), `invoice_packing_slip` (IP-xx), `invoice_shipping_order` (IS-xx), `packing_slip_shipping_order` (PS-xx), `credit_note_invoice` (CI-xx). **Unsupported combinations are refused, not approximated** [EXECUTED, tested]: purchase order ↔ invoice, credit note ↔ purchase order, GRN ↔ invoice, packing slip ↔ purchase order, shipping order ↔ credit note, two documents of one type; `packing_slip` is not mapped to `PACKING_LIST`. Gaps reported, not filled: the brief's other examples (PO ↔ commercial invoice, Invoice ↔ Packing List) are not among the five closed pairs.

## 4. Rules implemented
Normalisation N-TEXT/N-REF/N-NAME/N-DECIMAL/N-UNIT/N-DATE; value kinds reference, name, description, date, receipt date, count, weight, role note, currency, money; six quantity policies (equal, received-vs-ordered, invoice-vs-packing, invoice-vs-shipping-order, packing-vs-shipping-order, credit-vs-invoiced); unit rules (default flag-and-compare / `--strict-units` / one side / different, never converted); currency basis; row alignment (join on item code only; untrusted rows never joined); trust guard (no MISMATCH on unverified evidence or untrusted rows); required-check logic and overall category. Full text: [`RULE_CATALOG.md`](RULE_CATALOG.md). **No tolerance, no conversion, no aggregation, no tax/total arithmetic.**

## 5. Synthetic fixtures
32 PDFs (31 generated + the existing safe-refusal demo copied) · 34 case manifests (each declares `synthetic: true`, the fixture-assumption relationship, SHA-256 of both PDFs, intent, intended result) · 7 dataset-candidate cases from the audit package (read-only, experimental). Coverage: correct matches; same-template and different-layout matches; quantity discrepancies; missing fields; ambiguous dates; partial receipt, over-receipt, partial shipment, short shipment, partial credit, credit exceeding the invoice; different units; a currency symbol that differs; suspicious table rows; an item on one side only; one invoice with two packing slips; unsupported combinations; a classifier-refused document; an unresolved relationship; unverified dataset candidates. [`SYNTHETIC_FIXTURE_GUIDE.md`](SYNTHETIC_FIXTURE_GUIDE.md) lists them and how they were made (including that the unchanged classifier first refused several drafts and the fixture *text* — not the classifier — was made more dataset-like).

## 6. Automated tests — actual results [EXECUTED]
| Run | Command | Result |
|---|---|---|
| Comparison tests | `python -m pytest ragab_nlp\tests\comparison -q -p no:cacheprovider` | **145 passed** (≈20 s; includes 10 end-to-end tests through the seven real stages) |
| Existing suite, **before** any comparison test existed (regression baseline, stages unchanged) | `python -m pytest ragab_nlp\tests --ignore=ragab_nlp\tests\comparison` | **930 passed** (96 s) |
| Whole suite, final | `python -m pytest ragab_nlp\tests -q -p no:cacheprovider` | **1075 passed** (104.67 s; §6.1) |
| Cases vs intended results | `python ragab_nlp\evaluation\comparison_fixtures\run_comparison_cases.py` | **MET 40, UNJUDGED 1, NOT_MET 0** (41 cases: 34 synthetic + 7 dataset) |
| Fixture reproducibility | `build_fixtures.py --check` | byte-identical (31 generated PDFs) |
| Stage guard | `test_boundaries_and_regression.py` | 8 passed: 56 stage/config files equal their SHA-256 snapshot |
| The owner's PowerShell commands | the guide's steps 1–12 | executed in Windows PowerShell 5.1 against a fresh folder; results as quoted in the guide |

§6.1 The final whole-suite run, executed after the last code edit, printed `1075 passed in 104.67s` (930 existing + 145 comparison).
Requirement-to-test mapping and what is **not** tested: [`TEST_MATRIX.md`](TEST_MATRIX.md).

## 7. End-to-end demonstrations [EXECUTED] (real PDFs → seven unchanged stages → comparison)
| Case | Real result |
|---|---|
| G01 GRN ↔ PO, clean | `matched_within_checked_scope`; `GP-01/12/13` MATCH; `GP-03` MISSING_VALUE reported; qualifiers `UNITS_NOT_STATED`, `RELATIONSHIP_ASSUMED_BY_FIXTURE` |
| G02 / IP02 different layouts | matched (equality never used layout) |
| G03 GRN ordered 500 vs PO 550 | `GP-12` **MISMATCH** (500 vs 550), overall `potential_mismatch` |
| G04 partial receipt 468/550 | `GP-13` **REQUIRES_REVIEW** `RECEIVED_LESS_THAN_ORDERED` |
| G07 / CI04 reference differs under an assumed link | **MISMATCH** — the assumption does not hide it |
| IP04 / IP07a / IP07b | partial shipments → REQUIRES_REVIEW; shipments not summed |
| IP03 vs IP03b | undocumented 10-vs-9 → MISMATCH; 10 ordered/9 shipped/0 backordered → REQUIRES_REVIEW |
| IP05 `EA` vs `BOX`; CI05 `$` vs `£` | NOT_COMPARABLE, nothing converted |
| G10 / IS03 row with an empty cell | `insufficient_data`; no MISMATCH asserted; counterpart item AMBIGUOUS |
| G11 refused document | refused, `DOCUMENT_NOT_PROCESSED`, score 0.2501 < 0.26 preserved |
| G12 / U02 unsupported pair; G13 no relationship | refused (`PAIR_NOT_CONFIGURED`, `RELATIONSHIP_UNRESOLVED`) |
| DS01 audit S01 | matched (experimental, unverified) · DS02 S02 → `potential_mismatch` (documented partial receipt) · DS03/DS04/DS04alt → refused, classifier refusal preserved · DS05 S05 → `insufficient_data` (lost row, shifted column), **not** matched · DS03alt → `insufficient_data` (a unit printed on one side only), no expectation declared |
Per-case reports: `evaluation/results/comparison/results/<case>.md`; summary: `cases_summary.md`.

## 8. Defects found in my own work while building and testing (all fixed; each has a test)
1. Unusable input + a relationship claim raised `TypeError` (None digest) → fixed; refusal tests.
2. The overall category could say *matched* although a **supporting** check was REQUIRES_REVIEW — caught by the result validator's own invariant (RES-4) → any REQUIRES_REVIEW now blocks *matched*.
3. A field Output marks `not_present` was reported as a *present* value → now `present: false`, no evidence id.
4. `comparison_id` changed when the same files lived in another folder → locations are excluded from the identity (as Output's `output_id` does).
5. Files written by Windows PowerShell with a byte-order mark crashed `--check` → BOM-tolerant readers.
6. One **expectation revised** after seeing the engine (IP03) — reason in the fixture guide; no other expectation was changed.

## 9. Outstanding problems / limitations (full list: [`KNOWN_LIMITATIONS.md`](KNOWN_LIMITATIONS.md))
Stage 07 `processed` over broken tables (engine adds conservative checks only) · shipping-order issuer and GRN buyer missing in Output · units rarely printed (unit policy **[OPEN]**) · currency is a bare symbol · block-level evidence · Extraction depends on PDF block structure · no aggregation, no arithmetic, no tolerance · every business rule is a REQUIRES_REVIEW default · text-layer PDFs only · human review not implemented · the "stages unchanged before the snapshot" claim rests on file times and my record (no version control) · `README.md`/`manifest.json`/`HANDOFF_CONTEXT.md` not updated.

## 10. Proposed but **unimplemented** changes to Stage 07 or earlier stages (each needs your explicit approval)
(1) carry Stage 03 issuer/parties into Output; (2) an attention reason for unaligned/ambiguous rows; (3) a unit policy and `uom` check; (4) business document version; (5) cell-level evidence. Nothing was changed.

## 11. Backend integration gaps
[`BACKEND_INTEGRATION_GAPS.md`](BACKEND_INTEGRATION_GAPS.md): no interface, no NLP ingress, hard-wired review slice, flat 12-field schema, pair vocabulary mismatch, relationship ownership, document version, human review, evidence storage, partial results. **Nothing was sent to or changed in the Backend.**

## 12. Decisions
**Taken by me as unapproved defaults:** unit policy (compare + flag; `--strict-units` available) · material vs supporting checks · required checks per pair · any REQUIRES_REVIEW blocks *matched* · shortfall reason codes · experimental mode for category-3 candidates · supporting date rule (early receipt only). **Open for you:** the list in `OWNER_CHECKLIST.md` §D.

## 13. Constraint compliance
| Constraint | Evidence |
|---|---|
| seven stages unchanged; thresholds/model unchanged | 56-file SHA-256 snapshot test; only `config/comparison_rules.json` was modified under the stage and config folders today; the classifier's 0.26 asserted |
| no invented evidence / verified relationships | RES-4; `independently_verified` const `false`; tests |
| partial/ambiguous never a confirmed match | REQUIRES_REVIEW/AMBIGUOUS policies; tests G04, G09, IP04, G10 |
| Backend untouched | no Backend file read or written in this phase |
| no ML | import test (no sklearn/joblib/numpy/torch …) |
| no overwriting of historical artifacts | audit folder only read (no file there modified today); runners refuse to overwrite fixtures/results |
| no silent broadening of the pair catalogue | config + rules identical sets (tested) |
| no production/acceptance claim | status line, every document |
| source code separate from generated output | layout test |

## 14. Next steps for you
Follow [`MANUAL_TESTING_GUIDE.md`](MANUAL_TESTING_GUIDE.md) (12 steps, PowerShell) and tick [`OWNER_CHECKLIST.md`](../../evaluation/comparison_manual_review/OWNER_CHECKLIST.md) yourself; then decide the open items. I will not start Human Review, touch a stage, or contact the Backend until you do.
