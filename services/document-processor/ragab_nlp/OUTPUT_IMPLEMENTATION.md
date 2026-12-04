# Stage 07 Output — implementation

**Status: Implemented — Pending Manual MVP Acceptance** (implemented and automatically verified 2026-12-04). The project owner has **not** run the manual guide; Stage 06's acceptance is also still pending and is **not** changed by this stage. Nothing here is production approval. All documents are **synthetic**.

Contract: [`OUTPUT_CONTRACT.md`](OUTPUT_CONTRACT.md) · tests: [`OUTPUT_TEST_MATRIX.md`](OUTPUT_TEST_MATRIX.md) · manual guide: [`OUTPUT_MANUAL_TESTING_GUIDE.md`](OUTPUT_MANUAL_TESTING_GUIDE.md) · status and limits: [`OUTPUT_MVP_CLOSURE.md`](OUTPUT_MVP_CLOSURE.md) · Backend questions: [`OUTPUT_BACKEND_INTEGRATION_GAPS.md`](OUTPUT_BACKEND_INTEGRATION_GAPS.md) · future comparison shapes: [`OUTPUT_FUTURE_EXTENSIONS.md`](OUTPUT_FUTURE_EXTENSIONS.md) · pre-implementation analysis: [`OUTPUT_PHASE_PRE_IMPLEMENTATION_REPORT.md`](OUTPUT_PHASE_PRE_IMPLEMENTATION_REPORT.md).

## 1. What it is

A **pure, deterministic, read-only assembler** (`output/output_stage.py`, rules `out-0.1.0`, schema `out-0.1`). It takes the results the earlier stages already produced for **one document** and writes **one complete canonical JSON document**. A human-readable Markdown/console summary is generated from that JSON by `output/output_summary.py`, and the existing Stage 06 HTML report and annotated PDF are **listed** (with their SHA-256), not re-rendered (owner decision Q3, Option A+). Stages 01–06 and the active ML model are unchanged.

```
PDF → Intake → Reading → Understanding (ML) → Extraction → Interpretation → Evidence → Output
                                                                                          │
                          07_output.json  (the single source of truth)  ◄─────────────────┤
                          07_output_summary.md  (generated FROM the JSON)  ◄──────────────┤
                          artifacts[]  → the existing Stage 06 report + annotated PDF  ◄──┘ (listed, not re-rendered)
```

## 2. Files

| File | Role |
|---|---|
| `output/output_stage.py` | `build_output(...)` (assembler), `validate_output()` (`--check`), `run_chain_pdf()`, command line |
| `output/output_summary.py` | `render_summary(doc)` — a pure function of the JSON |
| `output/out-0.1.schema.json` | the versioned JSON Schema (draft 2020-12, producer side; unknown fields allowed) |
| `config/output_rules.json` | outcome vocabulary, error codes, check ids, forbidden keys, id scheme, owner decisions |
| `evaluation/manual_review/run_output_demo.py` | 29 scenarios (OUT-T01…T29) with real PASS/FAIL checks |
| `evaluation/manual_review/run_seven_stage_walkthrough.py` | ONE command: same PDF through all seven stages + combined report |
| `tests/output/` | 138 automated tests (see the test matrix) |
| docs | this file, the contract, the manual guide, the test matrix, the closure report, the gaps and future-extension documents |

New files only. **No earlier code, test or config rule was modified; only documentation entries were added** (`README.md`, `config/manifest.json`, and a dated status note at the top of `BACKEND_AI_INTEGRATION_PROPOSAL.md`). `run_six_stage_walkthrough.py` is **imported** by the seven-stage runner and is not edited.

## 3. How `build_output` works

Inputs: `reading`, `understanding`, `extraction`, `interpretation`, `evidence` (the five results), optional `intake` (a record), `pdf_path` (to re-hash), `artifacts` (+ `artifact_base`), `application_supplied`. Arguments are never modified and no returned object shares mutable state with them (tested).

1. **Caller errors** (`ValueError`): a result of the wrong stage, a missing result for a document Reading read, a malformed application label. Everything wrong in the **data** is reported inside the document instead.
2. **Identity (OUT-V1).** All results must name one document id and one digest.
3. **Source file (OUT-V6).** An offered PDF is re-hashed independently of Stage 06's own file check; a difference gives `rejected_inputs`, `source_binding: digest_mismatch`, both digests shown, candidates withheld, evidence **never migrated** to the other file.
4. **Outcome.** The ordered rule list in `OUTPUT_CONTRACT.md` §3.1 decides `processed` / `partial` / `not_processed` / `failed` / `rejected_inputs`; native statuses are copied beside it.
5. **Candidates.** The **Stage 06 records are the spine** (they carry the frozen ids, statuses, references, checks and provenance). For each record Output joins the Extraction node and the Interpretation node by target path to add what Stage 06 deliberately does not carry: the interpreted `currency` object, `assumptions`, rule ids, row alignment, label quotes and ambiguity reasons. Item tables are rebuilt from Interpretation's chains with Extraction's column list and row alignment.
6. **Cross-stage checks OUT-V2…V5, V9** compare the assembled candidates with Evidence, Extraction and Interpretation (raw value and state, interpreted value/type/unit/status, record set and counts, `resolve()` for every id, nothing dropped).
7. **Derived, mechanical fields only:** `navigation` (from Stage 06's `page_drawable` rule), `uncertainty` codes, `attention` counts and reasons, `pages`, `not_covered`. No score, no verdict.
8. **Final checks.** OUT-V7 (no forbidden key; `human_review` null) and OUT-V10 (schema) run on the finished document. Any failed check (except V1/V6) turns the outcome into `failed` and withholds the candidates **with the reason shown** — Output does not deliver data that contradicts itself.
9. **`output_id`** is computed last from the content (§5.3 of the contract).

## 4. Read-only reuse of Stage 06 (nothing duplicated)

`evidence_stage.resolve()` and `sha256_file()`, and `evidence_render.page_drawable()` are **called**, not re-implemented; the Stage 06 HTML report and annotated PDF are produced by the **existing** `evidence_render.write_report_files` when `--report-dir` is given and are only listed. Evidence validation is not repeated: Output re-checks only that Output's copy equals the stages' results.

## 5. Command line

```
python ragab_nlp\output\output_stage.py --pdf <pdf> [--report-dir <dir>] [--out 07_output.json] [--summary-out 07_output_summary.md] [--summary]
python ragab_nlp\output\output_stage.py --reading-json R --understanding-json U --extraction-json E --interpretation-json I --evidence-json V [--intake-json N] [--source-pdf P] [--evidence-report-html H --evidence-annotated-pdf A]
python ragab_nlp\output\output_stage.py --check <07_output.json>
labels (echo only): --attempt-id --document-version-id --processor-profile-revision      other: --declared-type --models-dir
```
Exit codes: **0** processed / partial · **1** not_processed / failed / rejected_inputs (or `--check` found a problem) · **2** program error (unreadable file, wrong kind of JSON, malformed label, missing ML model — **never** a rules fallback). `--pdf` with a non-PDF is an Intake rejection (exit 1, outcome `failed`); with the active model missing it is exit 2.

## 6. Verified results (assistant, 2026-12-04; **not** manual acceptance)

| Check | Result |
|---|---|
| Stage 07 automated tests | **138 passed** (core 83, ML integration + CLI 41, summary 9, runners 5) |
| Whole project | **930 passed** in 84 s (792 earlier tests unchanged + 138 new); baseline re-run at the start of the task: 792 passed in 128 s |
| `run_output_demo.py` | **29/29 scenarios, 159/159 checks PASS** |
| `run_seven_stage_walkthrough.py` (demo B) | **AUTOMATIC CHECKS: PASS (102/102)** — stages 1–6 keep their six-stage numbers (71 checks), Stage 7 adds 24 checks + 7 negative scenarios |
| `run_seven_stage_walkthrough.py` (demo D, safe refusal) | PASS (61/61); outcome `not_processed` |
| Demo documents through Output | A1/A2: 37 candidates each; B: 28 (24 `location_verified`, 4 `not_required`); C1: 29; C2: 38 (4 `missing_evidence`); D: refused, 0 candidates; counts equal Stage 06's summaries |
| Mutation sanity check | corrupting one raw value inside the assembler (in memory) turned OUT-T01, T07 and T26 red and made Output itself report `failed` — the checks can fail |
| ML configuration | unchanged (`tfidf-logreg-378bf20cb5e6`, threshold 0.26); missing model → exit 2 |

Stage 06's own runners (`run_evidence_demo.py`, 37 scenarios) and `run_interpretation_demo.py` were **not** re-run in this task (they write into their own result folders); the pytest suite that covers their code (792 earlier tests) was.

## 7. Limits (see the closure report for the full list)

Synthetic data only; block-level evidence only; ambiguous item cells have no reference (OI-26); scanned/rotated pages are at most partially verified and the scanned case is **simulated** (no OCR engine output exists); `application_document_version` is null; the schema is internal and provisional; the Backend side is unresolved (gaps document); comparison, findings, review and approval do not exist.
