# Stage 07 Output — Pre-Implementation Analysis Report

**Date:** 2026-11-29 · **Status: ANALYSIS AND DESIGN REVIEW ONLY. Nothing in Stage 07 is implemented.** Every recommendation below is a **recommendation, not an approved decision**. Stage 06 Evidence is *Implemented — Pending Manual MVP Acceptance*; its owner acceptance has **not** been given and is not claimed here. All documents used by the pipeline are **synthetic**; nothing here is a statement about real-world accuracy.

**Written for:** the project owner and the engineers who will decide on and then build Stage 07 (engineering handoff, English).

**What this task changed in the repository:** only this file was created. No code, test, config, manifest, README, documentation or earlier-stage file was touched. The existing suite was re-run read-only on 2026-11-29: `python -m pytest ragab_nlp/tests -q -p no:cacheprovider` → **792 passed in 50.34 s**, the same number Stage 06 recorded.

**Label legend** (same letters as `config/manifest.json` → `label_legend`): **D** decision by the project owner · **G** stated in a guide · **U** seen in UI images · **P** proposal · **O** open. "Report-local IDs" (OUT-A1, OUT-B1, OD-1, G-1 ...) exist only to make this report traceable; they are not repository IDs.

**Addendum A (2026-12-04):** after this report was written, the sibling Backend repository (`globiq-platform`) was inspected. **Addendum A at the end of this file (sections 20–28)** records the verified Backend findings, corrects one incomplete assumption (the statement that no Backend contract exists was true only of this folder), and adds compatibility and mapping tables and a revised recommendation. Sections 1–19 are unchanged. The Backend-facing proposal is `BACKEND_AI_INTEGRATION_PROPOSAL.md` (a proposal; nothing is agreed with the Backend). Still analysis only: no Stage 07 code, adapter or schema exists.

---

## 1. Executive Summary

1. **Stage 07 has no specification and no code.** `ragab_nlp/output/` is an empty folder. The only repository statements about Output are the README directory-table line, README §6–§7, the shared-delivery list in `01_RAGAB_NLP_DOCUMENT_GUIDE.md`, the information groups in `07_DOCUMENT_AGENT_UI_OUTPUT_GUIDE.md` and `config/record_requirements.json`. **All are labelled P or G; none is an approved Output schema.** What *is* approved (D) are the principles Output must respect: Processed is not Approved; a missing value is not zero; corrections keep the original; the five pairs are closed; the Ragab–Asmaa technical contract is deferred; Stage 06 decisions E1–E7.
2. **Stages 01–06 are built and automatically tested** (792 tests pass). Only **Stage 05** is recorded as manually demonstrated (owner-reported). **Stage 06** is pending. **No closure/acceptance document exists in the repository for Stages 01–04** (only `INTERPRETATION_MVP_CLOSURE.md` and `EVIDENCE_MVP_CLOSURE.md` exist).
3. **Stage 06's real output is a good base but is not a complete Output.** It carries identity, digest, per-candidate value status and evidence status, deterministic evidence ids, an index and `resolve()`. It does **not** carry: the ML classification details (model id, uncalibrated score, alternatives — dropped on refusal), the interpreted **currency object** and **assumptions**, Extraction's **coverage** and **unmapped candidates**, row alignment, page status / OCR flags, and the document-reference candidate's page context. Those live only in the Stage 02–05 results (section 6.2).
4. **Recommended smallest architecture (recommendation only):** Stage 07 is a **pure, deterministic assembler** that reads the existing stage results and the Evidence result, joins them by `evidence_id` and target path, **recomputes nothing**, changes **no** value, status or reference, and writes **one JSON document** (`out-0.1`, internal and provisional). A short human-readable summary is generated from that JSON, and the **Stage 06 HTML report and annotated PDF are linked, not re-rendered** (Option A with reuse, section 8). No change to Stages 01–06 is needed.
5. **Comparison readiness comes from keeping things separate and addressable:** every candidate is addressed by its Stage 06 `evidence_id` plus the exact `source_digest`. A future comparison cites two such handles and never reprocesses a PDF. Output must **not** compute eligibility, matches, findings or approval.
6. **Real conflicts found** (section 4.E): the brief's example pairs are **not among the five closed pairs**; an Output *schema* sits next to the owner's deferral of the technical contract (OI-01); `record_requirements.json` marks `document_version` *required* while no stage supplies it; earlier stages emit `processed_at` timestamps while Stage 06 promises byte-identical output; item columns without a catalogue field have no catalogue id; several documents are stale.
7. **The genuine blockers before coding are decisions, not technology** (sections 14 and 16): freeze the Stage 06 elements Output depends on (OI-30), authorise an *internal provisional* Output schema despite OI-01, and confirm the output scope. Nothing technical blocks the design.

---

## 2. Current Pipeline Readiness

Facts come from the repository and from the real outputs in `ragab_nlp/evaluation/results/six_stage_walkthrough/` (demo B purchase order and the safe-refusal PDF). Per-stage tests were not re-run in this task; only the whole suite was.

| # | Stage | Code | Real output seen | Recorded acceptance | Limits relevant to Output |
|---|---|---|---|---|---|
| 1 | Intake | `intake/intake_stage.py`; the walkthrough calls `validate_pdf_bytes` for a **local** file (dataset fetch unchanged) | `01_intake.json`: `accepted`, `content_sha256`, `document_id` = `doc_` + 12 hex, page count | Built; no closure document found | Dataset document ids are **address-based**, so only the SHA-256 detects a changed file; no declared type, case or version supplied |
| 2 | Reading | `reading/reading_stage.py` | pages with `status` (`text_readable`), `needs_ocr`, `rotation`, blocks (`order`, `block_no`, `bbox`, text), tables; carries `intake_content_sha256`; has **`processed_at`** | Built; no closure document found | OI-25 rotation; OI-14 coordinates; scanned pages flagged, never read (no OCR engine exists) |
| 3 | Understanding (ML) | `understanding/`; **active model `tfidf-logreg-378bf20cb5e6`, threshold 0.26**; a missing model is an error, no rules fallback | `type_resolution` (method, status, detected type, **uncalibrated** score, top alternatives, model version), `parties`, `item_tables`, **`processed_at`** | Built; no closure document found | Scores are **not calibrated** (`probabilities_calibrated: false`); the active model refused 17 of 20 historical test invoices (`ML_MODELS_CURRENT_STATE.md`); OI-27 |
| 4 | Extraction 0.1 | `extraction/` | `header_fields` (raw value, `state`, references), `items` (tables → rows → cells), `unmapped_candidates`, `coverage`, **`processed_at`**; six types; text-layer PDFs only | Built; **no closure document** (OI-29 records the gap) | OI-26: block-level boxes; ambiguous wrapped cells have **no reference** |
| 5 | Interpretation `interp-0.1.0` | `interpretation/` | typed values with `interpretation_status` (8 values), `rule_id`, `reason`, `alternatives`, `assumptions`, **`currency` object**; references copied unchanged | **Manually demonstrated by the owner (owner-reported 2026-11-29: 47/47, 529/529, 684 passed); no signed approval** | six deferred enhancements (DEF-1..6); no currency from a bare symbol |
| 6 | Evidence `ev-0.1.0` | `evidence/evidence_stage.py`, `evidence_render.py`, `config/evidence_rules.json` | `source_identity`, `input_consistency`, 28 records for demo B (24 `location_verified`, 4 `not_required`), `index`, `summary`, `semantics`; **no timestamps** | **Implemented — Pending Manual MVP Acceptance**; OI-30 proposals unresolved | block-level only; `application_document_version` is `null`; scanned ≤ partially verified; rotated pages partially verified and not drawn |
| 7 | Output | **none** (`output/` empty) | none | not started | everything in this report |

Automated state today: **792 passed** (684 earlier + 108 Stage 06), re-confirmed 2026-11-29. Stage 06's runners (37 scenarios, 71-check walkthrough) were run by the earlier session and were **not re-run here**; their numbers are cited from `EVIDENCE_TEST_MATRIX.md`, not re-verified.

**Readiness verdict (recommendation):** the data Stage 07 needs exists and is stable enough to design against. Two things limit it: Stage 06 acceptance and OI-30 are not settled, and no *linked* document pair exists in the demo set (section 11).

---

## 3. Documentation and Contract Audit

### 3.1 What was inspected

| Area | Files |
|---|---|
| Project docs | `documentation/` (00–07, 11, `COMPLETE_READER.md`, subfolders 01–10 and `07_AI_Team_Guides/`). The five top-level guides are byte-identical to their `07_AI_Team_Guides/` copies **except `00_START_HERE_AR.md`** (different title and structure; not relevant to Output) |
| Architecture | `03_Architecture_Draft` (§5 outputs ↔ UI), `05_Architecture_Baseline` (§3 delivery contracts), `06_AI_Implementation_Plan.md` (I01–I06), `09_SOURCES_CHANGES_AND_OPEN_ITEMS.md` |
| Module docs | `ragab_nlp/README.md` (§§2, 4.1, 5–9, 11.6–11.7, 13, 15), `HANDOFF_CONTEXT.md`, `config/manifest.json` (decisions, open items, contract strategy), `record_requirements.json`, `comparison_pairs.json`, `field_states.json`, `field_catalog.json`, `interpretation_rules.json`, `evidence_rules.json` |
| Stage docs | `INTERPRETATION_*` (4 files), `EVIDENCE_*` (4 files), `ML_MODELS_CURRENT_STATE.md`, `MANUAL_TESTING_GUIDE.md` |
| Code and real output | `evidence/evidence_stage.py` (`build_evidence`, `_make_record`, `resolve`, `run_chain`), `run_six_stage_walkthrough.py`, `run_evidence_demo.py`, the status values in each stage's source, and the real JSON of demo B and the safe-refusal PDF |
| Existing Output artifacts | **None.** `ragab_nlp/output/` is empty. `contracts/` holds only the OCR handoff 0.1. `review_compat/` is empty and `tests/comparison_ready/` is an empty folder. Closest prototypes: `run_mvp_demo.py` / `evaluation/results/mvp_demo/` (a human-readable per-document demo report up to Stage 04 — **not** an Output stage) and the Stage 06 HTML report and annotated PDF |

**Not inspected:** `Ai docs/` (a documentation copy), `for_asmaa/` (OCR handoff package), `manual_review_output/` (stale, rule-based, pre-ML), the datasets. **Backend and Frontend code is not in this repository** (`coding/` holds only a notebook), so no Backend/Frontend integration contract exists to audit; only the UI reference images and guide 07 describe the consumer.

### 3.2 Which source is authoritative where documents disagree

| Question | Authoritative source | Why |
|---|---|---|
| What is *decided* | `config/manifest.json` → `decisions_applied` (basis D) and the owner messages recorded there | the register of owner decisions |
| Meaning-level record shape | `config/record_requirements.json` (basis P) | meaning only; it states it is **not** a schema |
| What the stages actually emit | stage code and real JSON | README/closure summaries are secondary (some are stale) |
| Stage 06 statuses and semantics | `evidence_rules.json` + `evidence_stage.py` | code and config agree; documents describe them |
| UI needs | `07_DOCUMENT_AGENT_UI_OUTPUT_GUIDE.md` | UI images are illustrative (U), not a commitment to every button |

### 3.3 Documentation drift found (recorded, nothing edited)

1. README line 3 says "no ML classifier in the pipeline, and no contract between the pipeline stages" and, in the same paragraph, that the ML classifier decides the type; it also lists only some folders as non-empty although `interpretation/` and `evidence/` exist.
2. README §6 still says "Steps 6–9 (Interpretation, Evidence linking, Output, comparison-ready view) are not implemented."
3. `HANDOFF_CONTEXT.md` (2026-11-24) says Stages 5–7 are not started, 369 tests, 26 open items; today: 792 tests, 30 open items.
4. README §15 table lists OI-01..OI-27; the manifest holds 30.
5. `INTERPRETATION_MVP_CLOSURE.md` §8 still says "Stage 06 Evidence has not been started" (true when written, 2026-11-28).
6. The Stage 04 closure document is missing (already OI-29).

None blocks Stage 07, but a Stage 07 reader must trust code and manifest over README summaries.

---

## 4. Approved vs Proposed vs Missing Requirements

All IDs are **report-local**. "Treatment" is my recommendation.

### A. Explicitly approved (owner decisions, basis D)

| ID | Requirement | Source | Status | Proposed MVP treatment | Dependencies | Open decision |
|---|---|---|---|---|---|---|
| OUT-A1 | Pipeline order Intake → Reading → Understanding (ML) → Extraction → Interpretation → Evidence → Output | the brief; `HANDOFF_CONTEXT.md` "Who and what"; README §6 | D (stated by the owner) | Output is last and reads earlier results | Stages 01–06 | none |
| OUT-A2 | *Processed is not Approved*; *Matched is not Approved*; the AI team approves nothing; a human decision is separate | README §1, §7; `comparison_pairs.json` guard G3; guide 07 §4 | D/G | Output holds **no** approval, review decision or "ok" flag | — | none |
| OUT-A3 | A correction keeps the original value; dependent comparisons become stale | manifest `decisions_applied` #5 (D); `record_requirements.json` `human_correction` | D | Output must be able to keep original and corrected values apart later; **no correction in v0.1**, only a null slot | OI-18 | OD-4 |
| OUT-A4 | A missing value is not zero; two missing values are not a successful match | `decisions_applied` #4; `comparison_pairs.json` C1–C2 | D | Output keeps `not_present` etc. distinct; never writes `0` or `""` | — | none |
| OUT-A5 | The technical Ragab–Asmaa contract is **not finalized**; deferred until real extraction/OCR outputs are examined (CM1–CM6, none started) | `decisions_applied` #7 (D, 2026-11-20); OI-01; README §4.1 | D | An Output schema must be labelled **internal, provisional, not the OI-01 contract** | — | **OD-2 (blocking)** |
| OUT-A6 | Stage 06 decisions E1–E7: digest = exact PDF bytes; `application_document_version` (null) and `evidence_source_version` kept distinct; six evidence statuses; value status ≠ evidence status; block-level honesty; deterministic ids; no comparison/findings/approval; changed bytes fail validation; a future backend version goes **beside** the digest | `decisions_applied` #13; `evidence_rules.json` | D (status names, checks, ids are proposals — OI-30) | Output reuses these exactly and invents no new identity or status | OI-30 | **OD-1 (blocking)** |
| OUT-A7 | Stage 05 decisions Q1–Q6 (typed amounts, quantities, tax rates, dates, supported total-weight kg; names/references stay raw; DEF-1..6 deferred) | `decisions_applied` #12; OI-28 | D | Output shows raw and interpreted values side by side; never recomputes | — | none |
| OUT-A8 | The five comparison pairs are confirmed and closed; no pair is added | `decisions_applied` #1; `comparison_pairs.json` G1 | D | Output is **pair-agnostic**; it encodes no pair | — | OD-6 (conflict E-1) |
| OUT-A9 | The 12 core fields unchanged; Invoice = Commercial Invoice = canonical id `invoice`; GRN is its own type | `decisions_applied` #0, #3, #6 | D | Output uses canonical type ids | — | none |
| OUT-A10 | The active type classifier is TF-IDF + Logistic Regression, threshold 0.26; no rules fallback | `decisions_applied` #11; OI-27 | D | Output reports the model id and states the score is **uncalibrated** | — | none |
| OUT-A11 | Do not implement Stage 07 or comparison automatically after Stage 06 | owner message (Stage 06 phase); this brief §14 | D | hard stop after this report | — | none |

### B. Existing proposed requirements (basis P/G — not approved)

| ID | Requirement | Source | Status | Proposed MVP treatment | Dependencies | Open decision |
|---|---|---|---|---|---|---|
| OUT-B1 | "Output must show: identity, header fields, item rows, raw and interpreted values, state, evidence, unreadable/unsupported parts"; step 8: "a per-document structured result including failed or unsupported parts" | README §7 and §6 | P (documented concept) | adopt as the content list of `out-0.1` | Stages 02–06 | OD-2 |
| OUT-B2 | Shared delivery per document: identity and version; header field list; item rows; raw and interpreted value; state per field; evidence location; reason for uncertainty; list of unreadable or unsupported parts | `01_RAGAB_NLP_DOCUMENT_GUIDE.md` "التسليم المشترك — P" | P | adopt; "version" can only be the digest plus a null application version | OI-14, OI-20 | OD-2, OD-4 |
| OUT-B3 | Information groups: Document context, Extracted fields, Comparison check, Finding, Human review record. The guide says these **do not fix** a JSON/DB schema or endpoint | guide 07 §2 | P | Output covers *Document context* and *Extracted fields* only; the other three are **future-only** slots | — | OD-4 |
| OUT-B4 | Distinguish Processing status (Uploaded/Ready, Processing, Processed; Failed/Partial proposed), Field/Check status, Human review status, Change freshness (Current / Requires re-check, proposed); no single vague status | guide 07 §4; Architecture Baseline §3 | P/G | separate facets in Output; never one Boolean | — | OD-2 |
| OUT-B5 | Meaning-level requirements: document identity, field instance (raw, interpreted, unit, currency, state, ambiguity reason, evidence), line-item row, evidence reference, processing outcome ("a failed page is Not processed/Failed, never Not present"; "a partial result is still delivered"; "the result lists unreadable and unsupported parts") | `record_requirements.json` | P | use as the checklist of meanings Output must preserve | — | none |
| OUT-B6 | `output/` = "the per-document result and a comparison-**ready** view (no comparison logic)" | README §5 table | P | adopt; "comparison-ready" = addressable candidates + identity, not a comparison | OUT-A8 | OD-3 |
| OUT-B7 | The comparison-ready view links via references, versions, roles and scope — never by document type or an order number alone | README §6 step 9; guide 06 "before any comparison" | G/P | Output carries the identifiers a comparison needs; it does not link documents | — | none |
| OUT-B8 | I01: fix transport of request/result/error with document version and case reference; I02: show validation results with source, values and uncertainty, distinguishing processing/check/review | Implementation Plan §8 | P (plan, not executed) | Output provides the *result and error* part; transport is out of scope | Backend/Frontend (not in repo) | OD-2 |
| OUT-B9 | Document Agent → application response = results, checks, evidence and limits, **not** a human-approval event | Architecture Baseline §3 | P (candidate baseline) | encode in a `semantics` block | — | none |
| OUT-B10 | Stage 06 closure's handoff: what Output can rely on and what it cannot assume | `EVIDENCE_MVP_CLOSURE.md` §7 | P | used as the input contract (section 6) | OI-30 | OD-1 |
| OUT-B11 | Comparison result categories and independent statuses (`matched_within_checked_scope`, `potential_mismatch`, `insufficient_data`, `not_comparable`; `not_applicable`, `not_run`, `failed`) | `comparison_pairs.json` | P | **not produced** by Output; only referenced in the conceptual example | N04 / OI-03 | none |

### C. Missing requirements (nothing in the repository specifies these)

| ID | Missing | Why it matters | Proposed MVP treatment |
|---|---|---|---|
| OUT-C1 | The Output schema itself (names, nesting, version policy) | a consumer cannot be built without it | section 9 draft, pending OD-2 |
| OUT-C2 | A top-level processing-outcome vocabulary for the whole document | stage statuses differ (section 10); the UI needs one honest summary without a Boolean | section 10 proposal |
| OUT-C3 | A machine-readable error/warning model | I01 mentions "error" but defines none; stage `reason` fields are free text | section 10 proposal: stable codes + free-text detail |
| OUT-C4 | Output's own identity and reprocessing semantics (re-reading never produces approval; the same bytes should give the same result) | needed for citation and later "requires re-check" | deterministic `output_id`, no timestamps in the core |
| OUT-C5 | How the application supplies `case_reference`, `application_document_version`, `processing_run_reference` | required by `record_requirements.json`, supplied by nobody | optional pass-through arguments, `null` otherwise, never invented |
| OUT-C6 | Where Output lives for the consumer (file, API, DB) and retention | Backend/Frontend not in the repository | out of scope; Output is a file with a documented shape |
| OUT-C7 | How unsupported fields, types and pages are expressed | required by OUT-B1/B2 | use Extraction `coverage` + `unmapped_candidates` + page statuses (section 10) |
| OUT-C8 | "Download Report" content and format | guide 07 §4: "not settled" | out of scope; link Stage 06 reports |
| OUT-C9 | Counter semantics (unique files vs runs) | guide 07 §1 | application concern; Output exposes only per-document counts |
| OUT-C10 | Language of human-readable text | English first (Architecture Baseline §1) | English only in v0.1 |

### D. Deferred (intentionally outside the Graduation MVP)

| ID | Capability | Source of deferral |
|---|---|---|
| OUT-D1 | Document comparison, findings, `potential_mismatch` generation | README §9, `comparison_pairs.json`, OI-03 (owner of N04), Stage 06 not-implemented list |
| OUT-D2 | Human review, corrections, "Requires re-check" freshness | `review_compat/` empty, OI-18, `decisions_applied` #5 (shape only) |
| OUT-D3 | The general Ragab–Asmaa / Backend technical contract | OI-01, decision D 2026-11-20 |
| OUT-D4 | Scanned/OCR and mixed PDFs, real OCR output | OI-14, OI-20, OI-24; no OCR engine output exists |
| OUT-D5 | Line/word/cell-level evidence boxes | OI-26, OI-30(c) |
| OUT-D6 | Application document version, case/run references, permissions, retention | OI-01, OI-18 |
| OUT-D7 | Contract drafting, L/C compliance, UCP 600/ISBP 821 rules, financial reconciliation, agentic workflows | guide 06; `comparison_pairs.json` G2/G4 |
| OUT-D8 | Types other than the six supported (invoice, purchase order, packing slip, shipping order, credit note, goods received note) | OI-13, OI-10 |

### E. Conflicting or inconsistent requirements (not silently resolved)

| ID | Conflict | Sources | Recommendation (needs the owner) |
|---|---|---|---|
| **E-1** | **The brief's example pairs are not configured pairs.** "Purchase Order vs Commercial Invoice" and "Commercial Invoice vs Packing List" are comparisons *described* in guide 06 ("kept in scope") but listed in `comparison_pairs.json` under `not_configured`. The five closed pairs are Invoice↔Packing **Slip**, Invoice↔Shipping Order, Packing Slip↔Shipping Order, Credit Note↔Invoice, GRN↔PO. `packing_slip` is explicitly **not** equated with an international Packing List. Guard G1: "No new comparison pairs." | brief §5; guide 06; `comparison_pairs.json` | Output stays **pair-agnostic**; the conceptual example in section 7 uses the configured pair Invoice ↔ Packing Slip (OD-6) |
| **E-2** | **A schema versus the deferred contract.** Decision D (2026-11-20): no general technical contract is finalized and "no config file may be read as a transport schema"; yet Output necessarily defines a result shape and I01 asks for one. Precedent: the OCR handoff 0.1, a *starting proposal* approved as an exception on 2026-11-21 | manifest `contract_strategy`; README §4.1 | ask for an explicit, narrow authorisation: *internal, provisional, versioned `out-0.1`, not the OI-01 contract* (OD-2) |
| **E-3** | **`document_version` is "required" but nobody supplies it.** `record_requirements.json` requires it in document identity and evidence references; Intake supplies none; Evidence carries `application_document_version: null` and a digest-based `evidence_source_version` | `record_requirements.json`; E1 | Output carries the three Stage 06 names as they are; `null` is shown, never filled (OD-4) |
| **E-4** | **Determinism versus timestamps.** Reading, Understanding and Extraction results contain `processed_at`; Interpretation (as inspected) and Evidence contain none; Stage 06 promises byte-identical output | real JSON; `EVIDENCE_IMPLEMENTATION.md` §8 | the Output core contains **no** timestamps; earlier stages' `processed_at` stay in their own files (engineering default) |
| **E-5** | **Status vocabulary proliferation.** Intake `accepted/rejected`; Reading `completed/failed` plus per-page `text_readable/image_only/failed`; Understanding `understood/not_understood`; Extraction `extracted/type_unresolved/unsupported_type/not_processed`; Interpretation 8 `interpretation_status` values plus `interpreted/not_interpreted`; Evidence 6 evidence statuses plus `evidenced/not_evidenced/rejected_inputs`; UI guide: *Extracted/Ambiguous/Matched/Mismatch/Insufficient data* and *Uploaded/Processing/Processed/Failed/Partial*; plus the six `field_states.json` names | all sources | Output **maps without collapsing**: keep each stage's native status and add a small facet set (section 10); no single Boolean |
| **E-6** | **Order of stages.** The UI shows "Data Extraction" before "Document Classification"; the pipeline classifies first | guide 07 §5 | the guide itself calls the UI order a display choice; Output lists stages in pipeline order |
| **E-7** | **Document id schemes differ.** Local file: `doc_` + 12 hex of the SHA-256; dataset document: address-based id | `EVIDENCE_IMPLEMENTATION.md` §2, §4 | Output copies `document_id` and the digest; consumers must not assume the id embeds the digest |
| **E-8** | **Item cells are not uniformly identified.** An item cell's `field_id` is a catalogued id (`quantity`, `unit_price`, `item_description`) **or** a column id (`col_amount`) when the column has no catalogue field; `original_field_name` is then `null` (seen in the real demo B record) | real Evidence record | Output exposes both `field_id` and `column_id` and marks uncatalogued columns; a comparison must not assume a catalogue id (gap G-6) |
| **E-9** | **Stale documents** | section 3.3 | informational |

---

## 5. Stage 07 Responsibilities and Boundaries

**Recommended role:** *Output turns the already-validated results of Stages 01–06 into one trustworthy, structured, reviewable per-document result, addressable by evidence id, that a Backend, a Frontend and a future comparison can consume without reprocessing the PDF.* It is a **presentation and packaging stage**, not an analysis stage.

### 5.1 Candidate responsibilities (candidates, not approvals)

| # | Candidate responsibility | Recommendation | Basis |
|---|---|---|---|
| 1 | A canonical structured JSON result | **in** | OUT-B1/B2 |
| 2 | Document identity and version information (document id, digest, evidence source version, `application_document_version` null, optional application-supplied references) | **in** (as carried; nothing new) | E1, OUT-C5 |
| 3 | Detected document type, how it was decided, declared-vs-detected conflict, ML model id and **uncalibrated** score | **in** | OUT-B2, OUT-A10 |
| 4 | Extracted fields and original (raw) values | **in** | OUT-B1 |
| 5 | Interpreted values with status, rule id, reason, alternatives, assumptions and currency object | **in** | OUT-A7 |
| 6 | Field (extraction) and interpretation statuses | **in** | OUT-B4 |
| 7 | Evidence ids and evidence validation statuses | **in** | OUT-A6 |
| 8 | Resolvable source references (page, block, box, quote, digest) | **in** | OUT-B5 |
| 9 | Item tables, rows and individual cells with identity | **in** | OUT-B5 |
| 10 | Warnings and unresolved information (ambiguity, missing evidence, unmapped labels, failed/OCR pages) | **in** | OUT-B2 |
| 11 | Processing lifecycle and per-stage statuses | **in**, native values preserved | OUT-B4 |
| 12 | Machine-readable error information | **in** (codes proposed, section 10) | OUT-C3 |
| 13 | A human-readable summary | **in**, generated from the JSON, never a second source of truth | demonstration need |
| 14 | Frontend-ready review data | **in only as the same JSON**; no UI-specific counters or screens | OUT-C9 |
| 15 | Backend integration contract / endpoints | **out** (OI-01) | OUT-A5 |
| 16 | New rendering of highlights | **out**; link Stage 06 artifacts | brief §6 |

### 5.2 Output versus neighbouring responsibilities

| Concern | Belongs to | Output's behaviour |
|---|---|---|
| PDF reading | Stage 02 | reads Reading's page statuses; never reads the PDF |
| Document classification | Stage 03 | copies type and ML metadata; no re-classification |
| Extraction | Stage 04 | copies raw values/states/references; no re-extraction |
| Interpretation | Stage 05 | copies typed values/statuses; no re-interpretation |
| Evidence validation | Stage 06 | copies evidence statuses/ids/checks; no re-validation. Output may run **self-consistency checks across stage results** (section 9.4), which are not new business or evidence checks |
| Human approval / review | the application (D) | `human_review` is `null`; no approval vocabulary |
| Business-rule validation | none (deferred) | none |
| Document comparison / discrepancy generation | future comparison stage (OI-03) | none; handles only |
| L/C compliance, drafting, agentic workflows | out of MVP | none |

**Hard boundary rules (recommendation):** Output (a) never changes, rounds, normalises, drops or invents a value, status, reference or box; (b) never turns `location_verified` into "verified", "correct" or "approved"; (c) never fills a null (`application_document_version`, case reference, currency); (d) never merges conflicting candidates; (e) never emits a Boolean `success`.

---

## 6. Stage 06 → Stage 07 Input Contract

### 6.1 What Stage 07 can safely consume (taken from the real demo B output and `evidence_stage.py`)

| Element | Where in Stage 06 output | What it means | Why it matters to Output | Safe to copy as-is? |
|---|---|---|---|---|
| Document ID | `document_id`, `source_identity.document_id`, each record's `document` | the document's id, identical across Reading, Extraction, Interpretation (checked by IC-1) | the primary key of the Output; a mismatch means "different documents" | yes; do not assume it embeds the digest (E-7) |
| SHA-256 source digest | `source_identity.source_digest {algorithm, value, origin}` | SHA-256 of the exact PDF bytes recorded by Intake and carried by Reading | binds every candidate to one file; changed bytes = different evidence | yes |
| Evidence source version | `source_identity.evidence_source_version` = `sha256:<digest>` | the content-based version token of this standalone MVP | stands in for a version until the application supplies one | yes, labelled "content token, not business versioning" |
| Application document version | `source_identity.application_document_version` (currently `null`) | assigned by the application; unavailable | must stay `null`; never filled | yes (null) |
| Source file check | `source_identity.source_file_check.status`: `verified`, `not_checked`, `digest_mismatch` (from `evidence_stage.py`) | whether an offered PDF was re-hashed and matched | decides whether highlights may be trusted | yes |
| Input consistency | `input_consistency[]` IC-1 (same document in all inputs), IC-2 (digest present), IC-3 (PDF re-hash) | whether the three inputs agree | basis of `rejected_inputs` | yes |
| Evidence ID | `records[].evidence_id` (`ev_` + 16 hex of SHA-256 over scheme, digest, document id, target path, distinct reference ids) | names *where* and *which file*, not an opinion about the value | the stable handle for a candidate | yes; **never regenerate** |
| Evidence index | `index{evidence_id → record position, document_id, source_digest, evidence_source_version, target_path, kind, pages, reference_ids, evidence_status, location_precision, interpretation_status}` | the lookup table | what a future comparison cites | yes |
| `resolve()` | `evidence_stage.resolve(result, id, expected_source_digest, expected_document_id)` → `resolved / not_found / version_mismatch / document_mismatch` | returns the record only for the expected digest/document; never switches version | the rule consumers must follow | yes — Output should call it in its self-checks |
| Field identity | `target {kind: header_field | header_field_instance | item_cell, field_id, path}` | `header/<field>`, `header/<field>#i` (conflicting candidates), `item/<table>/<row>/<column>` | where the candidate lives | yes |
| Item-cell identity | `target.table_id`, `row_id`, `column_id`, `column_label`, `original_field_name` | table/row/column | needed to compare "the same item" later | yes, with gap G-6 |
| Raw values | `candidate.raw_value` | text exactly as read | OUT-A: raw first | yes |
| Interpreted values | `candidate.interpreted_value`, `interpreted_type`, `unit`, `alternatives`, `interpretation_reason` | typed value from Stage 05 | OUT-A7 | yes, **but incomplete** (G-2) |
| Extraction state | `value_status.extraction_state` (`extracted`, `not_present`, `unreadable`, `ambiguous`, `not_applicable`, `not_processed_failed`) | availability | "missing is not zero" | yes |
| Interpretation status | `value_status.interpretation_status` (8 values) | what Stage 05 did | the *value* facet | yes |
| Evidence status | `evidence_status` (6 values) | **location support only** | the *location* facet | yes, with its `semantics` text |
| Location precision | `location_precision` `block` / `none` | the honest granularity | UI must show "block-level" | yes |
| References | `references[] {reference_id, as_given{page_number, block_orders, block_no, quote, bbox, ...}, reference_status, checks[EV-01..EV-13]}`; `record_checks` EV-14..16 | the source locations and why a status was given | what "View Source" needs | yes |
| Missing / ambiguous evidence | `missing_evidence` record with `page_context` (context, not evidence) | nothing was invented | Output must not show a box | yes |
| Failed checks | `summary.failed_checks`, `unavailable_checks` | the reasons | the uncertainty list | yes |
| Unresolved document types | `status = not_evidenced`, `records = []`, `index = {}`, `document_identity.type_status = unresolved` | safe refusal | Output returns `not_processed` | yes |
| Provenance | `records[].provenance` (stage versions, rules versions, rule ids) | which code produced what | audit trail | yes |
| Semantics | `semantics` block | the sentences that prevent misreading | copy verbatim | yes |

### 6.2 Contract gaps (Evidence does not carry these; Output would have to join other stages)

| Gap | What is missing in the Stage 06 result | Where it lives | Recommendation |
|---|---|---|---|
| **G-1** Classification details | model id, uncalibrated score, `top` alternatives, decision rule, declared type and conflict; on a refusal even the detected candidate | `03_understanding.json` → `type_resolution` | Output joins Understanding (read-only) |
| **G-2** Interpretation extras | the `currency` sub-object (`status`, `symbol`, `code`, `rule_id`, `reason`) and `assumptions`; e.g. demo B `total_value` is `720.60` but the *currency* meaning (`£` is ambiguous) is only in Interpretation | `05_interpretation.json` | Output joins Interpretation by target path. Without this, "£720.60 → 720.60" could be misread as currency-resolved |
| **G-3** Row-level state | `alignment` (`resolved` / ambiguous), `alignment_count`, `alignment_basis` per row | Extraction/Interpretation `rows[]` | join by `row_id` |
| **G-4** Coverage and unmapped labels | which fields the type claims (`coverage`), and labels found but not mapped (e.g. `REQUESTED BY: Anne Dodsworth`) | `04_extraction.json` | join; these are the "unsupported/unmapped parts" of OUT-B2 |
| **G-5** Page status | per-page `status`, `needs_ocr`, `rotation`, `page_count`; Reading summary | `02_reading.json` | join |
| **G-6** Uncatalogued item columns | `field_id` = `col_amount` with `original_field_name = null` | Extraction/Interpretation cells | expose `field_id` and `column_id`, flag `catalogued: false`; do not invent a catalogue id |
| **G-7** Intake facts | file name, size, format, encryption, repair flags, warnings | `01_intake.json` (walkthrough form) | optional join; local Intake validation is not a dataset fetch |
| **G-8** Timestamps | `processed_at` only in Reading/Understanding/Extraction | stage results | keep out of the deterministic core (E-4) |
| **G-9** No Output-level identity | no id for the assembled result | — | `output_id` (deterministic), section 9 |
| **G-10** Nothing carries `case_reference`, `processing_run_reference`, application version | — | the application | slots, `null` |

None of these gaps requires changing Stages 01–06 **if** Output is allowed to read all six stage results (recommendation). The alternative — extending Evidence to carry them — would modify Stage 06 and is **not** recommended.

### 6.3 What must not be equated (restated as Output rules)

`location_verified` ≠ correct business value · Evidence validation ≠ human review · Interpretation ≠ approval · classification ≠ acceptance of the document · the digest ≠ an application versioning system · a stage's `reason` text ≠ a stable code.

**Provenance preservation:** every candidate in Output keeps `evidence_id`, the document id, `source_digest`, `evidence_source_version`, `application_document_version`, `references[].reference_id` and the unmodified `as_given` reference, and the `provenance` block (stage and rules versions).

---

## 7. Comparison-Ready Output Design

### 7.1 Twelve things Output must expose independently

| # | Needed by a comparison | Proposed Output property (see section 9) | Origin | Note |
|---|---|---|---|---|
| 1 | Document identity | `document.document_id`, `source_identity.source_digest` | Intake/Reading/Evidence | the pair key is *(document id, digest)* |
| 2 | Document type | `classification.document_type`, `type_source`, `type_status` | Understanding/Extraction | canonical ids (`invoice`, `packing_slip`, ...) |
| 3 | Document version | `source_identity.evidence_source_version`, `application_document_version` (null) | Evidence | version honesty (E1) |
| 4 | Field identity | `target.field_id`, `target.path`, `target.instance_index` | Evidence | `header/<field>#i` for conflicting candidates |
| 5 | Candidate value | `raw_value`, `extraction_state` | Extraction | raw first |
| 6 | Normalised/interpreted value | `interpreted.value/type/unit/status/currency/assumptions` | Interpretation | never merged into the raw value |
| 7 | Value uncertainty | `value_status`, `alternatives`, `uncertainty[]` | Extraction/Interpretation | ambiguity is never resolved |
| 8 | Evidence ID | `evidence_id` | Evidence | the handle |
| 9 | Evidence validation status | `evidence_status`, `location_precision`, failed/unavailable checks | Evidence | separate from #7 |
| 10 | Reference to the original source | `references[]` (page, block, bbox, quote, digest) | Evidence | block-level |
| 11 | Table / row / cell identity | `table_id`, `row_id`, `column_id`, `column_label`, `catalogued` | Evidence/Interpretation | gap G-6 |
| 12 | Missing and unsupported data | `state = not_present/...`, `not_covered_fields`, `unmapped_candidates`, `missing_evidence` | Extraction/Evidence | never `0` |

### 7.2 Conceptual only: how a future finding could cite two Output candidates

> **CONCEPTUAL ILLUSTRATION — NOT PRODUCED BY ANY CODE, NOT A FINDING, NOT AN APPROVED SHAPE.** Values 100 and 110 Cartons come from the documentation example (`01_RAGAB_NLP_DOCUMENT_GUIDE.md`, `07_DOCUMENT_AGENT_UI_OUTPUT_GUIDE.md` §3). The pair is a configured one (Invoice ↔ Packing Slip). Angle-bracket values are placeholders, not runtime ids.

```json
{
  "CONCEPT_ONLY": "illustration of what a future Comparison stage could store; Stage 07 does not create it",
  "pair_id": "invoice_packing_slip",
  "check": "item quantity (concept)",
  "result_category": "potential_mismatch",
  "sides": [
    {
      "role": "invoice",
      "document_id": "<document_id from Output A>",
      "source_digest": "<sha256 from Output A>",
      "evidence_id": "<evidence_id of Output A's quantity cell>",
      "target": {"field_id": "quantity", "table_id": "<...>", "row_id": "<...>", "column_id": "col_quantity"},
      "raw_value": "100", "interpreted_value": "100",
      "value_status": {"extraction_state": "extracted", "interpretation_status": "interpreted"},
      "evidence_status": "location_verified"
    },
    {
      "role": "packing_slip",
      "document_id": "<document_id from Output B>",
      "source_digest": "<sha256 from Output B>",
      "evidence_id": "<evidence_id of Output B's quantity cell>",
      "target": {"field_id": "quantity", "table_id": "<...>", "row_id": "<...>", "column_id": "col_quantity"},
      "raw_value": "110", "interpreted_value": "110",
      "value_status": {"extraction_state": "extracted", "interpretation_status": "interpreted"},
      "evidence_status": "location_verified"
    }
  ],
  "preconditions_not_established_by_output": ["same transaction", "same item", "same unit", "partial shipment context"],
  "requires_human_review": true,
  "decision": null
}
```

What this shows: the finding cites **handles, not copies of the PDF**; each side resolves independently with `resolve(result, evidence_id, expected_source_digest=…)`; a changed PDF yields `version_mismatch` and the finding would be marked stale. What Output does **not** supply: the proof the two documents belong together (guide 06: "a repeated order number or a similar name is not enough").

### 7.3 UI navigation from an Output field to its highlight (concept)

Output field → `evidence_id` → `references[0].as_given` (page, `bbox`, quote) + `source_digest` → the viewer loads the PDF **whose SHA-256 equals** that digest (otherwise refuses) → draws the block rectangle in PDF points on that page (Stage 06 already does this in `evidence_render.py`) → shows the quote and the label "block-level". For `missing_evidence`, `invalid_reference`, rotated or scanned pages: **no highlight**, the reason is shown instead (this is Stage 06 behaviour and Output should expose it as `navigation: {available: false, reason}`).

### 7.4 Implications of block-level (not word-level) precision

* The highlighted rectangle is **the whole text block**. For an item row, the block spans the whole row, so every cell of that row highlights the same rectangle; the user must rely on the quote and the column label.
* A header value in a multi-line block (an address, a summary box) highlights the whole block.
* Output must therefore state `location_precision: "block"` for every candidate and never compute or imply a tighter box.
* A comparison finding can truthfully say "this block"; it cannot say "this digit".
* Ambiguous wrapped item cells have no reference at all in Extraction 0.1 (OI-26); they appear as `missing_evidence` with page context only.
* These limits are acceptable for a graduation MVP **if stated** in the Output `semantics` and the demo.

---

## 8. Output Format Alternatives

Effort and risk are my estimates, not measurements.

| Criterion | **A — JSON only** | **B — JSON + HTML report** | **C — JSON + HTML + annotated PDF** | **A+ (recommended): JSON + generated summary + links to Stage 06 artifacts** |
|---|---|---|---|---|
| Implementation effort | lowest | medium (a new HTML view) | highest (a new view + PDF handling) | low (JSON + a small text summary + an artifact list) |
| Complexity / maintenance | low | medium; a second presentation to keep consistent with the JSON | high; two presentations | low–medium |
| Backend integration | best (one machine-readable result) | same JSON; HTML ignored | same JSON | same JSON |
| Frontend integration | needs a UI to display | HTML not reusable by a real UI | PDF overlay not reusable by a real UI | same JSON; the existing Stage 06 files are a stopgap |
| Support for future comparison | full (it is the handle source) | same | same | same |
| Explainability for the graduation discussion | weak alone | good | best | good: summary + existing Stage 06 visuals |
| Reuse of Stage 06 visualisation | none | partial/duplicated | duplicated | **full reuse by reference** |
| Risk of duplicating Stage 06 responsibilities | none | **high** (rendering) | **high** (rendering and annotation) | none |

**Recommendation (not a decision):** **A+**. Output writes the JSON (the single source of truth), generates a short Markdown/console summary *from that JSON*, and lists the Stage 06 HTML report and annotated PDF in an `artifacts` block with their file names and SHA-256 (so a consumer can detect a stale artifact). No new renderer. If the owner prefers **B** or **C** for the demonstration, they can be added later because the JSON already holds everything they need. Whether to pick A, A+, B or C is decision **OD-3**.

---

## 9. Proposed JSON Schema and Example

### 9.1 Principles

1. **Additive, lossless, read-only:** every value comes from a stage result and is copied unchanged; Output adds only identity, grouping, a small number of derived *counts* and mechanical *reason lists*.
2. **Native statuses kept** next to any grouped facet.
3. **No timestamps** in the deterministic core; `output_id` is derived from the content.
4. **Open enumerations:** a consumer treats an unknown status as "needs attention", never as success.
5. **Existing field names reused wherever they exist** (`document_id`, `source_digest`, `evidence_id`, `evidence_status`, `value_status`, `extraction_state`, `interpretation_status`, `raw_value`, `interpreted_value`, `reference_id`, `location_precision`, `table_id`, `row_id`, `column_id`).

### 9.2 Property origins (legend for the example)

| Group | Origin |
|---|---|
| `source_identity`, `document.document_id`, evidence ids/statuses, references, checks, `provenance` | **source-derived** (Stage 06) |
| `classification` (model id, score, alternatives, declared type) | **source-derived** (Stage 03) |
| `interpreted.currency`, `assumptions`, `rule_id`, row `alignment`, `not_covered_fields`, `unmapped_candidates` | **source-derived** (Stage 05 / Stage 04) |
| `pages` | **source-derived** (Stage 02) |
| `schema`, `output_id`, `output_status`, `attention`, `uncertainty[]`, `errors[]`, `artifacts`, `semantics` | **proposed** (Output) |
| `application_supplied.*` | **application-supplied** (null unless the caller passes them) |
| `human_review`, `comparison`, `findings` | **future-only** (always `null`/absent in v0.1) |

### 9.3 Example

> **PROPOSED CONTRACT — NOT IMPLEMENTED.** Illustrative values from the synthetic demo B (£720.60 total; ambiguous currency). Identifiers in angle brackets are placeholders; they are **not** runtime results. Only a few candidates are shown.

```json
{
  "schema": {"name": "globiq.document_output", "version": "0.1.0-proposed", "status": "PROPOSED - NOT IMPLEMENTED", "provisional": true,
             "note": "internal Output contract; not the Ragab-Asmaa / Backend contract (OI-01)"},
  "output_id": "<out_ + hash(schema version, source digest, stage/rules versions, all evidence ids)>",
  "output_status": {
    "processing_outcome": "processed",
    "reason_codes": [],
    "source_binding": "bound_and_rechecked",
    "stage_statuses": {"intake": "accepted", "reading": "completed", "understanding": "understood", "extraction": "extracted",
                       "interpretation": "interpreted", "evidence": "evidenced"},
    "human_review": null
  },
  "document": {"document_id": "<from Stage 06>", "page_count": 1, "file_name": "<optional, from Intake>"},
  "source_identity": {
    "source_digest": {"algorithm": "sha256", "value": "<sha256 from Stage 06>"},
    "evidence_source_version": "sha256:<same digest>",
    "application_document_version": null
  },
  "application_supplied": {"case_reference": null, "processing_run_reference": null, "application_document_version": null},
  "classification": {
    "document_type": "purchase_order", "type_source": "auto_detected", "type_status": "detected",
    "declared_type": null, "conflict": null,
    "method": "ml_tfidf_logreg", "model_version": "tfidf-logreg-378bf20cb5e6",
    "score": {"value": "<from Stage 03>", "kind": "probability_uncalibrated", "threshold": 0.26},
    "alternatives": ["<top candidates from Stage 03>"]
  },
  "pages": [{"page_number": 1, "status": "text_readable", "needs_ocr": "no", "rotation": 0}],
  "header_fields": [
    {
      "evidence_id": "<ev_... from Stage 06>",
      "target": {"kind": "header_field", "field_id": "total_value", "path": "header/total_value"},
      "raw_value": "£720.60",
      "extraction_state": "extracted",
      "interpreted": {"value": "720.60", "type": "decimal", "unit": null, "status": "interpreted", "rule_id": "INT-A1",
                      "reason": "'.' followed by 2 digit(s) is a decimal mark", "alternatives": [], "assumptions": [],
                      "currency": {"status": "ambiguous", "code": null, "symbol": "£", "rule_id": "INT-C3"}},
      "value_status": {"extraction_state": "extracted", "interpretation_status": "interpreted"},
      "evidence": {"evidence_status": "location_verified", "location_precision": "block",
                   "reference_ids": ["<ref_...>"], "failed_checks": [], "unavailable_checks": [],
                   "references": [{"page_number": 1, "block_orders": [31], "block_no": 25, "quote": "£720.60", "bbox": ["<x0>", "<y0>", "<x1>", "<y1>"]}]},
      "navigation": {"available": true, "granularity": "block"},
      "uncertainty": [{"code": "CURRENCY_AMBIGUOUS", "source": "interpretation.currency", "detail": "the bare symbol '£' does not establish a currency"}]
    }
  ],
  "item_tables": [
    {"table_id": "p1_t1", "rows": [
      {"row_id": "p1_t1_r1", "page_number": 1, "alignment": "resolved",
       "cells": [
         {"evidence_id": "<ev_...>", "target": {"kind": "item_cell", "field_id": "quantity", "column_id": "col_quantity", "column_label": "Qty", "catalogued": true},
          "raw_value": "44", "extraction_state": "extracted",
          "interpreted": {"value": "44", "type": "decimal", "status": "interpreted"},
          "value_status": {"extraction_state": "extracted", "interpretation_status": "interpreted"},
          "evidence": {"evidence_status": "location_verified", "location_precision": "block"}},
         {"evidence_id": "<ev_...>", "target": {"kind": "item_cell", "field_id": "col_amount", "column_id": "col_amount", "column_label": "Amount", "catalogued": false},
          "raw_value": "£319.88", "extraction_state": "extracted"}
       ]}
    ]}
  ],
  "not_covered": {"covered_fields_note": "<Extraction coverage.not_covered_note>", "covered": {"header": ["<ids>"], "item": ["<ids>"]},
                  "unmapped_candidates": [{"label_quote": "REQUESTED BY", "raw_value": "<value>", "page_number": 1}]},
  "attention": {
    "candidates": 28,
    "by_value_status": {"interpreted": 12, "passed_through": 11, "ambiguous": 1, "not_present": 4},
    "by_evidence_status": {"location_verified": 24, "not_required": 4},
    "needs_attention": [{"evidence_id": "<ev_...>", "reasons": ["interpretation_status=ambiguous"]}],
    "note": "counts are mechanical; they are not a verdict and not a success rate"
  },
  "artifacts": [{"kind": "evidence_report_html", "file": "<path>", "sha256": "<sha256>"}, {"kind": "annotated_pdf", "file": "<path>", "sha256": "<sha256>"}],
  "errors": [{"code": "APPLICATION_VERSION_NOT_SUPPLIED", "severity": "info", "stage": "evidence", "detail": "application_document_version is null"}],
  "semantics": {"processed_is_not_approved": true,
                "location_verified": "location support only; not factual correctness and not human approval",
                "block_level": "a highlight marks the whole text block that contains the value",
                "score": "the classifier score is uncalibrated and is not a probability of correctness"},
  "stage_versions": {"extraction": "0.1", "interpretation": "interp-0.1.0", "evidence": "ev-0.1.0", "config_version": "0.4.1"},
  "future_only": {"human_review": null, "comparison": null, "findings": null}
}
```

### 9.4 Cross-stage self-checks Output would run (proposed; consistency only, no new business rule)

| Id | Check | On failure |
|---|---|---|
| OUT-V1 | all inputs present and name the same `document_id` and digest | `rejected_inputs` |
| OUT-V2 | every Evidence record appears exactly once; counts equal Evidence `summary` | `failed` (internal inconsistency) |
| OUT-V3 | each `raw_value`/`extraction_state` equals Extraction's and Evidence's | `failed` |
| OUT-V4 | each interpreted value/status equals Interpretation's | `failed` |
| OUT-V5 | each `evidence_id` resolves via `resolve()` with the document's own digest | `failed` |
| OUT-V6 | the offered PDF (if any) re-hashes to the recorded digest | `rejected_inputs` |
| OUT-V7 | no approval/finding/match/Boolean-success key exists anywhere | `failed` |
| OUT-V8 | a refused document has zero candidates | `failed` |

### 9.5 Evolution and backward compatibility

* `schema.version` follows semver; **additive** fields and new enum values are minor changes; renaming, removing or re-meaning a field is major.
* Consumers must ignore unknown fields and treat unknown enum values as "needs attention".
* Stage 06 names (`evidence_id`, statuses, `reference_id`) are **never renamed in Output**; if OI-30 changes them, Output's `schema.version` changes with them (reason OD-1 asks to freeze first).
* `schema.provisional = true` stays until OD-2 and OI-01 allow otherwise.
* `stage_versions` lets a consumer detect that a stage changed behaviour.

---

## 10. Status and Error Model

### 10.1 Proposed top-level facets (naming is a proposal)

* **`processing_outcome`** — `processed` · `partial` · `not_processed` · `failed` · `rejected_inputs`. Aligns with the UI guide's *Processed / Failed / Partial (proposed)*. Processing only; **not** acceptance.
  * `processed` — every stage reached its normal success status and no page was excluded.
  * `partial` — delivered, but some page(s) failed, or need OCR, or Extraction could not process part of the document (listed).
  * `not_processed` — safe refusal: type unresolved/unsupported, or Reading unavailable; **zero candidates**.
  * `failed` — a stage failed, was rejected, or an internal self-check (OUT-V2..V5, V7, V8) failed.
  * `rejected_inputs` — inputs belong to different documents, or the offered PDF's digest differs; **candidates withheld** (recommendation), both digests shown.
* **`source_binding`** — `bound_and_rechecked` · `bound_not_rechecked` (digest from Intake via Reading, no PDF offered) · `digest_mismatch` · `no_digest`.
* **`stage_statuses`** — each stage's **native** status, unmodified.
* **`attention`** — mechanical counts and per-candidate reason lists (ambiguous, invalid, unsupported, missing/partial evidence, unmapped labels); explicitly **not** a verdict.
* **`human_review`** — `null` (the application records it; no approval state is invented).
* No `success: true/false` anywhere.

### 10.2 Scenario table

| # | Scenario | Stage statuses (native) | `processing_outcome` | Candidates delivered? | Error/warning codes (proposed) | Safe behaviour |
|---|---|---|---|---|---|---|
| 1 | Successful processing (demo B) | accepted / completed / understood / extracted / interpreted / evidenced | `processed` | yes | `APPLICATION_VERSION_NOT_SUPPLIED` (info) | show counts, no "approved" |
| 2 | Partially interpreted (some `passed_through`, `unsupported`, `invalid`) | as 1 | `processed` | yes | per-candidate `uncertainty` | statuses preserved; unsupported ≠ missing |
| 3 | Ambiguous values (bare `£`) | as 1 | `processed` | yes | `CURRENCY_AMBIGUOUS` etc. | stays ambiguous; no code invented |
| 4 | Missing fields | as 1 | `processed` | yes | none | `not_present` shown, never `0`/`""` |
| 5 | Unsupported fields (outside `coverage`, unmapped labels) | as 1 | `processed` | yes | `UNMAPPED_LABEL` (info) | listed under `not_covered`; "no state claimed" |
| 6 | Unsupported document type | extraction `unsupported_type` | `not_processed` | no | `TYPE_UNSUPPORTED` | type shown, nothing extracted |
| 7 | ML unresolved classification (demo D) | extraction `type_unresolved`, interpretation `not_interpreted`, evidence `not_evidenced` | `not_processed` | no | `TYPE_UNRESOLVED` | uncalibrated top-3 shown; **no rules fallback** |
| 8 | Reading failure | reading `failed` | `failed` | no | `READING_FAILED` (+stage reason) | nothing downstream; reason verbatim |
| 9 | Intake rejection (not a PDF) | intake `rejected` | `failed` | no | `INTAKE_REJECTED` (+failure code) | stop; nothing read |
| 10 | Extraction failure / part not processed | extraction `not_processed` or per-page `not_processed_failed` | `failed` (whole) or `partial` (some pages) | those processed | `EXTRACTION_NOT_PROCESSED` | "Not processed", never "Not present" |
| 11 | Invalid Evidence references | evidenced | `processed` | yes, with `invalid_reference` | `EVIDENCE_INVALID_REFERENCE` per candidate | value kept; **no navigation**; counted in `attention` |
| 12 | Source digest mismatch | evidence evidenced with every reference invalid, `source_file_check = digest_mismatch` | `rejected_inputs` | **withheld** | `SOURCE_DIGEST_MISMATCH` | both digests shown; evidence never migrated |
| 13 | Inputs of different documents | evidence `rejected_inputs` | `rejected_inputs` | no | `INPUTS_DIFFERENT_DOCUMENTS` | nothing delivered |
| 14 | Partially verified locations | evidenced | `processed` | yes | `EVIDENCE_PARTIAL` + EV-id | navigation limited with reason |
| 15 | Missing evidence (wrapped cells) | evidenced | `processed` | yes | `EVIDENCE_MISSING` | candidate kept, page context only, no box |
| 16 | Scanned page needing OCR (simulated only) | reading page `image_only`, `needs_ocr = yes` | `partial` | text pages only | `PAGE_NEEDS_OCR` | not recorded as "field missing" (guide 01) |
| 17 | Rotated page | page `rotation ≠ 0` | `processed` | yes (partially verified) | `PAGE_ROTATED` (OI-25) | no highlight |
| 18 | Missing application document version | evidenced | `processed` | yes | `APPLICATION_VERSION_NOT_SUPPLIED` (info) | `null`, digest shown |
| 19 | Missing ML model (program error) | — | no Output result | — | process error, exit code 2 | inherited behaviour; never a fallback |

### 10.3 Error object (proposed)

`{"code": "<stable UPPER_SNAKE>", "severity": "error|warning|info", "stage": "<stage>", "target": "<evidence_id or path, optional>", "detail": "<stage reason verbatim>"}`. Codes are stable; `detail` is free text copied from the stage. **No approval, review or business-rule codes exist.**

### 10.4 Safe behaviour summary

When unresolved or when Evidence validation fails, Output **delivers what is true and withholds what cannot be trusted**: a refused document has no candidates; invalid references are shown as invalid and never highlighted; a source mismatch withholds candidates; an unknown stage status is surfaced as "needs attention".

---

## 11. Seven-Stage MVP Demonstration Plan

### 11.1 Seven-stage demonstration (proposed)

`PDF → Intake → Reading → Understanding (ML) → Extraction → Interpretation → Evidence → Output`

* **Primary document:** `demo_B_purchase_order.pdf` (the Stage 06 primary; 28 candidates; one ambiguous currency; two item rows with ten cells).
* **Other documents (existing, synthetic):** `demo_A1_invoice.pdf`, `demo_A2_invoice.pdf`, `demo_C1_packing_slip.pdf`, `demo_C2_packing_slip_wrapped.pdf` (four `missing_evidence` cells), `demo_D_safe_refusal.pdf` (ML refusal).
* **One command (proposed name):** `python ragab_nlp\evaluation\manual_review\run_seven_stage_walkthrough.py` — reuses the six-stage runner's functions, adds stage 7, and writes the same folder layout plus `07_output.json`, `07_output_summary.md` and an updated combined report with an **unticked** checklist.
* **Reviewed artifacts:** the structured JSON; the readable summary (table of field · raw · interpreted · value status · evidence status · page/block, with `?` on ambiguous values and an "attention" section at the top); the **existing** Stage 06 HTML report and annotated PDF, linked.
* **Acceptance checks** are real checks with PASS/FAIL (section 12), each with at least one negative case.
* **No linked document pair exists** in the demo set: A1/A2 invoices and C1/C2 packing slips are separate synthetic documents, not verified as belonging to one transaction. A comparison-readiness demonstration can therefore show two independent Outputs and two resolvable handles (as Stage 06's T-26 does with demo B and demo A1), **not** a real Invoice↔Packing Slip comparison. A linked pair would have to be created or approved (OD-5).

## 12. Proposed Manual Test Matrix

**Proposed — nothing has been run.**

Inputs: A1/A2 invoices, B purchase order, C1/C2 packing slips, D refusal, `fake.pdf` (non-PDF), "tampered copy" = an in-memory copy of real stage output damaged in exactly one way (as Stage 06's tamper scenarios do), "rotated copy" = a real rotated copy of demo B.

| Test | Purpose | Input | Expected behaviour | Required output | Acceptance criteria |
|---|---|---|---|---|---|
| OUT-T01 | happy path, purchase order | B | `processed`; 28 candidates; counts equal Evidence summary (24 `location_verified`, 4 `not_required`) | `07_output.json`, summary | outcome and counts equal; no failed OUT-V check |
| OUT-T02 | invoice | A1, A2 | `processed`; 37 candidates each | JSON | counts equal Evidence summaries |
| OUT-T03 | packing slip | C1 | `processed`; 29 candidates | JSON | counts equal |
| OUT-T04 | wrapped cells → `missing_evidence` | C2 | four candidates kept with `missing_evidence`, page context only, no box | JSON + summary | no fabricated box/quote; `navigation.available = false` |
| OUT-T05 | ML safe refusal | D | `not_processed`, zero candidates; classification shows uncalibrated top-3 | JSON | `candidates = 0`; reason `TYPE_UNRESOLVED`; no fallback to rules |
| OUT-T06 | non-PDF input (negative) | `fake.pdf` | `failed` at Intake; nothing downstream | error object | `INTAKE_REJECTED`; exit code ≠ 0; no candidates |
| OUT-T07 | raw value preservation | all five documents | every `raw_value` equals Extraction's and Evidence's byte-for-byte | pass/fail table | 0 differences |
| OUT-T08 | interpreted value, currency and assumptions preservation | B, A1 | `interpreted` incl. `currency` and `assumptions` equal Interpretation's | table | 0 differences; `£` still ambiguous |
| OUT-T09 | evidence-id resolution | B | every `evidence_id` resolves with the document's own digest | table | all `resolved` |
| OUT-T10 | **document version mismatch (negative)** | B + a *different* PDF offered | `rejected_inputs`, candidates withheld, both digests shown | JSON | `SOURCE_DIGEST_MISMATCH`; no candidate present; Stage 06 `resolve()` with the other digest gives `version_mismatch` |
| OUT-T11 | **invalid Evidence reference (negative)** | tampered copy of B (e.g. block 999) | record kept as `invalid_reference`, failed check listed, no navigation; other candidates unaffected | JSON | `EVIDENCE_INVALID_REFERENCE` on exactly that candidate; outcome still `processed` |
| OUT-T12 | rotated page | rotated copy of B | every candidate partially verified, `PAGE_ROTATED`, no highlight claimed | JSON | no `location_verified`; no box shown |
| OUT-T13 | scanned page (simulated) | B with Reading page edited in memory | `partial`; `PAGE_NEEDS_OCR`; stated as simulated | JSON | no "field missing" for the OCR page |
| OUT-T14 | inputs of two documents (negative) | A1 interpretation + B reading | `rejected_inputs`, no candidates | JSON | `INPUTS_DIFFERENT_DOCUMENTS` |
| OUT-T15 | ambiguity kept | B | currency stays `ambiguous`, no code; listed in `attention` | JSON + summary | `?` marker in the summary |
| OUT-T16 | missing value ≠ zero | B | `not_present` fields shown as such | JSON | no `0`, no `""` for them |
| OUT-T17 | unmapped labels and coverage | B | `REQUESTED BY` listed under `unmapped_candidates`; coverage copied; no state claimed | JSON | list equals Extraction's |
| OUT-T18 | item identity | B, A1 | `table_id/row_id/column_id/column_label` kept; uncatalogued column flagged `catalogued: false` | JSON | row/cell counts equal Extraction's |
| OUT-T19 | conflicting candidates stay separate | stage fixture with two tax lines (hand-built, as in Stage 06 tests) | `header/tax_amount#0` and `#1` separate | JSON | none merged or selected |
| OUT-T20 | determinism | B twice; A1 vs B | identical bytes for identical input; no timestamps; different digest → different `output_id` | file hashes | equal / different as stated |
| OUT-T21 | no approval/comparison vocabulary | all | recursive key scan finds no approved/match/finding/success-Boolean key | pass/fail | none found |
| OUT-T22 | multi-facet status, no single Boolean | all | `processing_outcome`, `source_binding`, native `stage_statuses` present; no `success` | pass/fail | as stated |
| OUT-T23 | application-supplied slots | B with and without values passed | `null` by default; a passed value is copied and never changes ids | JSON | ids identical in both runs |
| OUT-T24 | artifact links | B | Stage 06 HTML/PDF listed with SHA-256; original PDF byte-identical afterwards | JSON | hashes match files; PDF unchanged |
| OUT-T25 | summary equals JSON | B | every number and `?` marker in the summary equals the JSON | pass/fail | 0 differences |
| OUT-T26 | schema validation and unknown-field tolerance | all outputs | outputs validate against the (future) schema file; a stub reader ignores an added unknown field | pass/fail | all valid |
| OUT-T27 | comparison-ready handles (no comparison) | A1 + C1 (independent runs) | two Outputs; each handle resolves to its own document/digest/target; **no** comparison or finding produced | table | no finding key; handles resolve independently |
| OUT-T28 | read-only guarantee | all | stage JSONs and PDFs byte-identical before/after Output | hashes | equal |
| OUT-T29 | command-line errors (negative) | wrong-kind JSON; missing ML model | exit code 2 with a clear message; no rules fallback | console | as stated |
| OUT-T30 | one-command seven-stage run | B (and D) | seven `[PASS]` stages, combined report, unticked checklist | folder + report | every automatic check passes; checklist untouched |

---

## 13. Risks, Limitations and Dependencies

"Blocks" columns: **Design** = cannot design; **Impl.** = should be settled before coding to avoid rework; **Grad.** = prevents claiming graduation MVP acceptance; otherwise **deferrable**.

| ID | Risk / limitation / dependency | Design | Impl. | Grad. | Notes |
|---|---|---|---|---|---|
| R1 | Stage 06 owner manual acceptance pending | no | partly (see R2) | **yes** (the seven-stage demo includes Stage 06) | the owner has not run the guide |
| R2 | OI-30 proposals (status names, checks, tolerances, id scheme) unresolved | no | **yes** — Output reuses these names; changing them later forces an Output schema change | no | OD-1 |
| R3 | `application_document_version` not supplied | no | no | no | `null` is honest; deferrable (OI-01) |
| R4 | Block-level evidence precision | no | no | no | must be stated in Output and the demo; deferrable (OI-26) |
| R5 | Missing references on ambiguous item cells | no | no | no | `missing_evidence` is the honest result; deferrable |
| R6 | Synthetic-only testing | no | no | wording only | no real-world accuracy claim; real PDFs are Track B (OI-23) |
| R7 | Scanned and rotated pages | no | no | no | partially verified, not drawn; no OCR engine output exists (OI-14, OI-24, OI-25) |
| R8 | Schema duplication/drift (Output repeats data from five stages) | no | mitigated by read-only assembly + OUT-V checks | no | the main design risk; no new data source |
| R9 | Backend/Frontend not in the repository; no consumer contract | no | no | integration claims | Output can only claim "a documented file shape" |
| R10 | Deferred Ragab–Asmaa contract (OI-01) | no | **yes** until OD-2 authorises an internal provisional schema | no | decision D 2026-11-20 |
| R11 | ML refusal rate (active model refused 17 of 20 historical test invoices) | no | no | demo wording | many real runs would end `not_processed`; honest; include demo D; OI-27 |
| R12 | No linked document pair in the demo set | no | no | for a "comparison" demonstration only | OD-5 |
| R13 | Conflict E-1 (pairs not configured) | no | no | no | OD-6; Output is pair-agnostic |
| R14 | Determinism vs earlier timestamps (E-4) | no | no | no | exclude timestamps from the core |
| R15 | Evidence omits fields Output needs (G-1..G-5) | no | no | no | solved by reading all stage results; Stage 06 unchanged |
| R16 | Stale documentation (section 3.3) | no | no | no | informational |
| R17 | Owner is the only tester of manual acceptance | no | no | **yes** for the claim "manually accepted" | unchanged rule: nothing is marked accepted until the owner runs and reviews |

**Not blockers (can safely be deferred):** R3–R7, R9 (except integration claims), R11, R13–R16.

---

## 14. Open Issues and Decision Register

### 13.1 New decisions (report-local, for the owner)

| ID | Decision | Blocks coding? | Section |
|---|---|---|---|
| OD-1 | Freeze the Stage 06 elements Output depends on (status names, check ids' meaning, `evidence_id`/`reference_id` scheme, index shape) or change them *now* | **yes** | 16, Q1 |
| OD-2 | Authorise an internal, provisional, versioned Output schema `out-0.1` despite OI-01, and approve (or change) the processing-outcome vocabulary and error-code style | **yes** | 16, Q2 |
| OD-3 | Output format: A, A+ (recommended), B or C | yes (small) | 16, Q3 |
| OD-4 | Defaults: facts-only (no comparison-eligibility flag), all candidates kept and flagged, application-supplied slots `null`, `human_review` `null` | confirm (low) | 16, Q4 |
| OD-5 | Demonstration set: keep the existing four documents, or create/approve a linked invoice ↔ packing-slip pair | no | 16, Q5 |
| OD-6 | Pair conflict E-1: confirm Output is pair-agnostic | no | 16, Q6 |

### 13.2 Existing open items that touch Stage 07

| Item | Relevance | Status in this report |
|---|---|---|
| OI-01 Ragab–Asmaa technical contract | any Output schema | OD-2 |
| OI-03 owner of comparison aggregation (N04) | who consumes Output for comparison | out of scope |
| OI-14 evidence coordinate convention / page identity | evidence precision for OCR pages | deferred |
| OI-18 review/correction permissions and retention | `human_review`, corrections | deferred |
| OI-20 mixed-PDF workflow and ownership of the merged per-document result | **Output is the natural place of the merged result**; ownership undecided | deferred; text-layer PDFs only |
| OI-25 rotation | partially verified pages | deferred |
| OI-26 Extraction 0.1 limits | missing references | deferred |
| OI-29 Stage 04 documentation discrepancies | missing closure document | informational |
| OI-30 Stage 06 proposals | Output inputs | OD-1 |
| *(proposed OI-31, not created)* | Stage 07 limits and proposals — to be added **with** the implementation, not in this task | — |

---

## 15. Recommended Minimal MVP Scope (recommendation, not a decision)

**In (Output 0.1):**
* one `out-0.1` JSON per document from the six existing stage results (read-only), with the sections of section 9;
* identity, digest, classification (with the uncalibrated-score statement), page statuses, header candidates, item tables/rows/cells, evidence ids/statuses/references, attention counts, not-covered/unmapped lists, `errors[]`, `semantics`, `stage_versions`, `artifacts`;
* deterministic `output_id`, no timestamps in the core;
* the OUT-V1..V8 cross-stage self-checks;
* a generated Markdown/console summary and links to the existing Stage 06 HTML/PDF;
* a command line and a Python function (`build_output(...)`), exit codes 0 processed/partial, 1 not_processed/rejected/failed, 2 program error (same convention as Stages 04–06);
* the seven-stage runner, automated tests, a beginner manual guide, test matrix, implementation document and a **conditional** closure document ("Implemented — Pending Manual MVP Acceptance").

**Out (explicitly):** comparison, findings, matching, eligibility flags, human review/corrections/approval, API/endpoints/DB, UI screens, new highlight rendering, application version invention, OCR, new document types, new pairs, any change to Stages 01–06, any config bump unless the owner decides.

---

## 16. Exact Owner Questions Before Coding

Decision-by-exception: only decisions that change what is built. Nothing already approved is asked again.

**Q1 — Freeze what Stage 07 will depend on (OD-1, blocking).**
*In simple words:* Stage 06's status names (`location_verified`, ...), its id scheme and its index are *proposals* (OI-30). Output will copy them.
*Why it matters:* if you change them after Output exists, the Output schema must change too.
*Alternatives:* (a) accept them as they are for the MVP; (b) change them first (then Stage 06 is touched, tests change).
*Recommendation:* (a), and run the Stage 06 manual guide first or in parallel; Output cannot be called accepted before Stage 06 is.
*Impact:* (a) no rework; (b) a Stage 06 revision before coding.

**Q2 — May we create an *internal, provisional* Output schema, and do you accept the proposed status vocabulary? (OD-2, blocking).**
*In simple words:* Output needs a defined shape. Your decision of 2026-11-20 says the technical contract is not to be finalized. I propose a clearly labelled internal `out-0.1` that is **not** the Ragab–Asmaa or Backend contract (like the OCR handoff 0.1 exception), with `processing_outcome` ∈ {processed, partial, not_processed, failed, rejected_inputs} and stable error codes.
*Why it matters:* without it there is nothing to build; with a wrong name set the UI may confuse "processed" with "accepted".
*Alternatives:* (a) authorise `out-0.1` as proposed; (b) authorise it with a different vocabulary you supply; (c) no schema — a human-readable report only.
*Recommendation:* (a).
*Impact:* (a)/(b) full Stage 07; (c) no machine-readable result, no comparison readiness.

**Q3 — Output format (OD-3).**
*Alternatives:* A JSON only · **A+ JSON + generated summary + links to Stage 06 HTML/PDF (recommended)** · B JSON + new HTML · C JSON + HTML + new annotated PDF.
*Recommendation:* A+. *Impact:* B and C add a second rendering layer and the risk of duplicating Stage 06. *Blocking:* yes, but the answer is short.

**Q4 — Confirm the safe defaults (OD-4).**
Output (i) states facts only: **no** "ready for comparison" or "usable" flag, because that is a policy (guide 06: partial/missing evidence and partial shipments need review) that belongs to the future comparison; (ii) keeps and flags every candidate — nothing is dropped except when inputs are rejected; (iii) leaves `case_reference`, `processing_run_reference` and `application_document_version` `null` unless passed in; (iv) keeps `human_review` `null`. *Recommendation:* confirm all four. *Impact:* if you want an eligibility flag, a rule set must be approved first (it is a business policy).

**Q5 — Demonstration set (OD-5, not blocking).**
Use the existing four documents, or create/approve a linked Invoice ↔ Packing Slip pair so the demo can show two Outputs belonging to one transaction (still **no** comparison)? *Recommendation:* existing four now; a linked pair only if you want that story in the defence.

**Q6 — Confirm Output is pair-agnostic (OD-6, not blocking).**
Your brief names Purchase Order ↔ Commercial Invoice and Commercial Invoice ↔ Packing List, but the closed pairs are Invoice↔Packing **Slip**, Invoice↔Shipping Order, Packing Slip↔Shipping Order, Credit Note↔Invoice, GRN↔PO. *Recommendation:* Output encodes no pair; examples use a configured pair. *Impact:* none on code.

---

## 17. Implementation Roadmap After Approval (recommendation)

| Step | Work | Gate |
|---|---|---|
| R0 | Owner answers Q1–Q6; (recommended) owner runs the Stage 06 manual guide | decisions recorded; no invented approvals |
| R1 | Write the Output specification document + a JSON Schema file for `out-0.1`; add `config/output_rules.json` (status vocabulary, error codes, check ids) — new files only | owner reviews the draft |
| R2 | `output/output_stage.py`: `build_output(...)` assembler, `OUT-V1..V8` checks, deterministic `output_id`, command line | automated tests green |
| R3 | `output/output_summary.py`: Markdown/console summary generated from the JSON; `artifacts` listing of Stage 06 files | summary equals JSON (OUT-T25) |
| R4 | Tests: core (synthetic stage fixtures), integration with the **active ML model** on the demo PDFs, tamper cases | existing 792 tests unchanged and passing |
| R5 | `run_seven_stage_walkthrough.py` (reuses the six-stage functions), combined report, unticked checklist | one-command run passes its automatic checks |
| R6 | Documents: implementation, beginner manual guide with verified PowerShell blocks, test matrix, conditional closure | commands verified in a fresh session |
| R7 | README, manifest (new OI-31, status text; `config_version` per owner's decision), memory notes | no earlier-stage file changed |
| R8 | **STOP.** Owner runs and reviews; nothing is marked accepted by the assistant | owner results |

Not in the roadmap: comparison, findings, review/corrections, API, UI.

---

## 18. Graduation MVP Acceptance Criteria (proposed; the owner decides and signs)

Acceptance is **the owner's** after running the commands; the assistant never marks it.

1. **One command** runs the seven stages on `demo_B_purchase_order.pdf` and writes the combined report, the JSON, the summary and the links to the Stage 06 visuals; **every automatic check passes** and the checklist is left **unticked**.
2. The JSON validates against the schema and passes OUT-V1..V8.
3. For all five demo documents with values, **every raw value and interpreted value equals the earlier stages'**, and every `evidence_id` resolves with the document's own digest.
4. The safe-refusal document gives `not_processed`, zero candidates and no rules fallback.
5. **Version mismatch** gives `rejected_inputs` with candidates withheld; **an invalid reference** is shown as invalid and never highlighted; a missing-evidence cell has no box.
6. No key anywhere means approval, match, finding or success; `human_review` is `null`; the ambiguous `£` stays ambiguous.
7. Two runs on identical input produce identical bytes; a different PDF produces a different `output_id`.
8. The original PDFs and all earlier-stage results are byte-identical after the run.
9. Every limitation of sections 7.4 and 13 is stated in `semantics`, the summary or the guide: block-level precision, null application version, synthetic data, scanned/rotated limits.
10. The 792 existing tests still pass, plus the new Stage 07 tests, executed and reported with real numbers.
11. The closure document says **"Implemented — Pending Manual MVP Acceptance"** until the owner has run and reviewed it, and states that Stage 06's acceptance status is whatever the owner has recorded.
12. No production-readiness claim, no accuracy claim, no comparison implemented.

---

## 19. Traceability

| Topic | Repository source |
|---|---|
| Pipeline order, role of Output | `README.md` §5 table, §6, §7; `HANDOFF_CONTEXT.md` |
| Output content (identity, fields, rows, raw/interpreted, state, evidence, unreadable/unsupported) | `README.md` §7; `01_RAGAB_NLP_DOCUMENT_GUIDE.md` (shared delivery); `record_requirements.json` |
| UI information groups and statuses | `07_DOCUMENT_AGENT_UI_OUTPUT_GUIDE.md` §2, §4–§6 |
| Delivery contracts and "no single vague status" | `05_Architecture_Baseline` §3; `06_AI_Implementation_Plan.md` I01–I03 |
| Contract deferral (OI-01) | `manifest.json` `contract_strategy`, `decisions_applied` #7; README §4.1 |
| Pairs, result categories, guards | `comparison_pairs.json`; `06_DOCUMENT_COMPARISON_AND_DRAFTING.md` |
| Stage 06 contract | `evidence/evidence_stage.py`; `evidence_rules.json`; `EVIDENCE_IMPLEMENTATION.md`; `EVIDENCE_MVP_CLOSURE.md` §7; real files in `evaluation/results/six_stage_walkthrough/` |
| ML classifier facts | `ML_MODELS_CURRENT_STATE.md`; `03_understanding.json` (real) |
| Open items | `manifest.json` `open_items` (OI-01, 03, 14, 18, 20, 25, 26, 29, 30) |

**HARD STOP:** no Stage 07 code, test, runner, config or schema file was created. Next step is the owner's answers to Q1–Q6.


---

# ADDENDUM A — Cross-repository reconciliation with the Globiq Backend (2026-12-04)

**Status: ANALYSIS AND DOCUMENTATION ONLY.** Sections 1–19 above are unchanged and keep their original date and decision history. This addendum adds what was found when the sibling Backend repository was inspected on 2026-12-04. Every statement marked **[V]** was read in a file and the path is given; **[N]** means not verified. Every recommendation is a **recommendation, not an approval**. Nothing was implemented, no Backend or Frontend file was changed, and no Stage 07 code, schema file or adapter exists. The accompanying Backend-facing document is [`BACKEND_AI_INTEGRATION_PROPOSAL.md`](BACKEND_AI_INTEGRATION_PROPOSAL.md) (a **proposal**, not agreed with the Backend).

## 20. Scope, method and revisions examined

**Method.** Read-only inspection of both repositories. No test of the Backend was run, no Backend process was started, nothing was fetched from a remote, and no Frontend file was examined beyond locating its document-review mock data.

| Item | Examined | Revision / fingerprint |
|---|---|---|
| Backend repository | local clone `globiq-platform`, branch `main`, working tree clean | `16957c76b738da5186c2810795c1c306503bbf48` (merge of PR #56, 2026-12-03 05:38 +02:00). Remote branches (`origin/feat/wp-m3-07-o22`, `origin/docs/*`, `origin/chore/*`) **not examined** [N]; the clone was **not** fetched, so a newer `origin/main` may exist [N] |
| Backend result contract | `docs/09-backend-architecture/Backend-Architecture/06_Interactions_and_API_Contracts/contracts/schemas/extraction_result.schema.json`, `$id` `…/conditional/stage6/v0.1/…`, description "Candidate contract for synthetic MVP only; no endpoint/production approval" | SHA-256 `13cd86ed36ae3225…`; the two other copies in the Backend docs (`09_Architecture_Validation_Evidence/inputs/stage6/…`, `11_Detailed_Backend_Design/source_stage6_contracts/…`) are **byte-identical** [V] |
| Backend request contract | same folder, `extraction_request.schema.json` | `9cfb70112d1a555e…` |
| Backend code | `apps/api/src/globiq/capabilities/trade_execution/documents/` — `mock_extractor.py` (`cdcbd4f676fb5b8e…`), `extraction_models.py` (`ce4d57d15e8773af…`), `extraction.py` (`7bdf74bf27540e01…`), `models.py`, `scope_review_models.py`, `evidence_read.py`, `urls.py`, `staging.py`; `…/platform/authorization/scope_review_authority.py` | last commit touching `extraction_models.py`: `b477980` |
| Backend documents | `docs/09…/06_BACKEND_AI_DOCUMENT_PROCESSOR.md`, `12_CONTRACT_VERSIONING_AND_EVOLUTION.md`, `18_ROLES_HANDOFF.md`; `docs/08-mvp-implementation/source-package/shared/03_OWNERSHIP_AND_INTERFACES.md`; `docs/10-backend-implementation/source-of-truth/WP-M3-07_MAPPING_ATTESTATION_R1.md`; synthetic fixture `tests/fixtures/synthetic/invoice_pl/IV-01.content.json` | — |
| Frontend | `apps/web/src/pages/dashboard/documents/docData.js`, `DocValidation.jsx` (mock data only) | — |
| NLP repository (not under git) | `config/record_requirements.json` (`1f3c6caadd856064…`), `field_catalog.json` (`6788ab71bd680bb5…`), `field_states.json` (`3b92c0a642fece5e…`), `comparison_pairs.json` (`005f83d20fc709a7…`), `document_types.json` (`f1217c69500fed92…`), `extraction_rules.json` (`7aa01430815ffd43…`), `interpretation_rules.json` (`bacca9d0022ec6c7…`), `evidence_rules.json` (`c3ec62e9d0f4b225…`), `manifest.json` (`17885b8c24c1ed03…`); real Stage 04–06 outputs `evaluation/results/six_stage_walkthrough/demo_B_purchase_order/` and `evaluation/results/evidence_demo/demo_A1_invoice/evidence.json`; this report | file hashes are the first 16 hex characters of SHA-256 as found on 2026-12-04 |

## 21. Verified Backend findings

| # | Finding | Source [V] |
|---|---|---|
| B1 | The Backend–AI contract is a **candidate**: request and result schemas v0.1, "synthetic MVP only; no endpoint/production approval". Transport is "not decided". | schema `description`; `06_BACKEND_AI_DOCUMENT_PROCESSOR.md` |
| B2 | Only **two document families** exist: `COMMERCIAL_INVOICE` and `PACKING_LIST` (model enum, request-schema enum, extractor profiles `profile-syn-inv-r1` / `profile-syn-pl-r1`). | `models.py` `Family`; `mock_extractor.py` `PROFILES` |
| B3 | **Twelve fixed field keys**, in this order: `supplier_name, buyer_name, invoice_number, po_number, total_value, currency, incoterms, item_description, quantity, uom, net_weight, gross_weight`. A valid result must contain **exactly these twelve, in this order**. | `mock_extractor.py` `FIELD_KEYS`, `validate_result` |
| B4 | **One candidate per key per attempt** (unique `(attempt, field_key)`); `field_key` is limited to the twelve by a database check. There is no row, table, level or scope column. Item-level keys (`item_description`, `quantity`, `uom`) therefore hold **one value per document**. The only reviewed line construct uses the single selectors `/fields/item_description`, `/fields/quantity`, `/fields/uom`. | `extraction_models.py`; `scope_review_authority.py` `FIELDS`; mapping attestation R1 |
| B5 | **Value states**: the JSON schema lists five (`PRESENT, AMBIGUOUS, MISSING, UNAVAILABLE, NOT_APPLICABLE`); the code and database allow **six** (adds `UNREADABLE`, with the fixed reason `FIELD_DECODER_UNREADABLE`). The schema and the code **disagree**. | schema vs `VALUE_STATES` |
| B6 | **Value rules.** `PRESENT` needs a raw string (≤256 chars), a normalized value that is a string (≤256) **or an integer** (|v| ≤ 10^12), and a `uom` that is null or ≤32 chars. The schema also allows a JSON *number*, but the code accepts only `int`: a decimal such as 2498.12 must be sent as a **string**. `AMBIGUOUS` has no normalized value and no `uom`. `MISSING`, `UNAVAILABLE`, `NOT_APPLICABLE` carry no raw value. A reason text exists **only** for `UNREADABLE`. `NOT_APPLICABLE` is accepted **only** for `PACKING_LIST` with `total_value`, `currency` or `incoterms`, and is **required** exactly there. | `validate_result`; `extract_candidate_values` constraint |
| B7 | **Evidence cannot be stored today.** The schema allows `AVAILABLE` with `page` and `snippet`, but the table has no page, snippet or box column, and a database check plus `validate_result` force every candidate to `evidence_status = "UNAVAILABLE"` with the fixed reason `FICTIONAL_FIXTURE_NO_SOURCE_PDF`. The read path returns only the status and the reason. | `FieldCandidate`; `extract_candidate_contract`; `field_candidates()` |
| B8 | **Identities are Backend-generated**: `attempt_id` (UUID), `version_id` (UUID), `document_id`; each attempt records the version's **SHA-256 digest** (64 hex), a `profile` and a `pipeline`. The extractor reads the bytes only after checking `sha256(data) == fixture.digest`. | `ExtractionAttempt`; `staging.py` |
| B9 | **Pipeline version is pinned**: a database check requires `pipeline = "mock-syn-v1"` and `profile` ∈ the two profiles. A real NLP `pipeline_version` would be rejected. The producer grant is also fixed to `globiq.local.mock-syn-v1`. | `extract_attempt_profile`; `extract_grant_subject` |
| B10 | **No result ingress and no extraction route.** `process()` runs only the fixed in-process mock ("No result ingress."). The only document routes are `…/document-uploads` and `…/commit`. The extractor input is a JSON fixture (`"source_file": "NONE_NO_PDF_OR_IMAGE"`): **no PDF or image is processed by anything in the Backend today**. | `extraction.py` docstring; `urls.py`; `IV-01.content.json` |
| B11 | **Attempt lifecycle** is `REQUESTED → COMPLETED \| FAILED` with failure codes `SOURCE_UNAVAILABLE` and `INVALID_RESULT` only. The schema's `processing_status` also lists `UNKNOWN`, which the attempt model cannot hold. There is no partial status. | `extract_attempt_lifecycle` |
| B12 | Review, provenance, rights, audit and scope-review flows are guarded, append-only and fail-closed; the Backend project rules forbid editing them casually. **Nothing in this analysis touches them.** | `CLAUDE.md` of `globiq-platform`; `scope_review*.py` |
| B13 | **Ownership**: the AI/Data lane owns candidate production, evidence and uncertainty proposals; the Backend owns eligibility, rights, identities, validation, storage, review and comparison. "Ragab can design any suitable internals"; only the payload and error semantics are shared. The Backend–AI interface is to be reviewed by the Founder, the NLP owner and QA. A contract change needs a new version or an ADR. | `03_OWNERSHIP_AND_INTERFACES.md`; `18_ROLES_HANDOFF.md`; `12_CONTRACT_VERSIONING_AND_EVOLUTION.md` |
| B14 | **Frontend** document pages use example data only ("Replace with the Backend responses when the API is ready") and show a *Confidence %* column and a compliance verdict. The Backend contract forbids an invented confidence. | `docData.js`; `06_BACKEND_AI_DOCUMENT_PROCESSOR.md` |

## 22. Corrected assumptions and confirmed conflicts

| # | Earlier statement (this report) | Status after inspection |
|---|---|---|
| C1 | §3 (inspection note) and R9 / OUT-B8 / OUT-C6: "Backend and Frontend code is not in this repository … no consumer contract exists." | **Correct for the `ragab_nlp` folder, incomplete overall.** A separate Backend repository with a candidate result contract and Django code exists (B1, B10). The statement must not be read as "no Backend contract exists". |
| C2 | §16 Q2: the internal `out-0.1` is "not the Ragab–Asmaa or Backend contract (OI-01)". | **Still true, but a Backend candidate contract now exists to align with.** `out-0.1` stays internal and provisional; alignment is a separate adapter question (§26). |
| C3 | §16 Q6 / OUT-E: the brief's pairs (PO ↔ Commercial Invoice, Invoice ↔ Packing List) are not among the five closed pairs. | **Partly explained, not resolved.** Invoice ↔ Packing List *is* the Backend's first slice. NLP supports `invoice` but **not** `packing_list`; the closed pair is Invoice ↔ **Packing Slip**, and the owner's config says a Packing Slip is not automatically a Packing List (§25). |
| C4 | §6 / §9: Output covers six document types. | **Unchanged.** The Backend covers two; at most `invoice` maps today (§23, §25). |
| C5 | §9 examples: decimals as strings, no confidence. | **Confirmed compatible** with B6 and B14. |
| C6 | §9: application-supplied slots are null by default. | **Confirmed compatible and useful**: the Backend generates `attempt_id`, `version_id` and a profile revision that the NLP side must echo, never invent (B8). |
| C7 | §3 / OUT-B5: `record_requirements.json` requires a document version that nothing supplies. | **Confirmed, and now traceable**: the Backend's `version_id` is the natural supplier (§24.4). |

**Confirmed conflicts** (details in §23–§24): D-1 families (2 vs 6); D-2 cardinality (single value per key vs rows); D-3 evidence storage prohibited by the Backend today; D-4 `UNREADABLE` in code but not in schema; D-5 `invalid` / `unsupported` interpretation and `not_processed_failed` have no safe Backend state; D-6 pinned `pipeline = mock-syn-v1`; D-7 no ingress; D-8 `partial` has no Backend equivalent; D-9 schema allows a number but code accepts only an integer; D-10 NLP "not covered" is not the Backend's "not applicable".

## 23. Compatibility matrix

**Legend.** *Exact match* = same id, meaning and type, copy without change. *Safe transformation* = deterministic, lossless for the target's meaning. *Conditional transformation* = valid only under a stated condition or an agreement. *Unsupported* = no honest Backend representation exists today. *Missing* = the Backend has no slot, or the NLP side has no value.

### 23.1 The twelve core keys (individually confirmed)

The twelve NLP ids in `field_catalog.json → core_fields` are **identical to the Backend keys, in the same order** [V: checked programmatically on 2026-12-04]. Identical names do not establish identical semantics, so each key is assessed separately. "Evidence" means the Backend evidence slot (B7).

| # | NLP id (level, catalogue) | Backend key | Meaning and semantics | Type and cardinality | Presence / applicability | Normalization | Mapping |
|---|---|---|---|---|---|---|---|
| 1 | `supplier_name` (header) | `supplier_name` | Party as written; NLP resolves the issuer role and may leave it ambiguous/unresolved | text, 1 per document | NLP `invoice`, `credit_note`, `purchase_order`, `packing_slip`, GRN cover it; Backend requires it for both families | none (`passed_through`) | **Exact match** for a resolved value; role ambiguity → `AMBIGUOUS` (§24.1) |
| 2 | `buyer_name` (header) | `buyer_name` | Party as written, separate from Consignee | text, 1 | covered for `invoice`, `packing_slip`; not for GRN or shipping order | none | **Exact match** |
| 3 | `invoice_number` (header; also generic `document_reference`) | `invoice_number` | Reference code exactly as written | text, 1 | covered for `invoice`; **not covered** for `packing_slip` / `credit_note` / `purchase_order` | none | `invoice`: **Exact match**. `PACKING_LIST`: the Backend requires the key but NLP does not cover it for a packing slip → **Missing** (send `UNAVAILABLE`, never `MISSING`) |
| 4 | `po_number` (header) | `po_number` | Order reference as written (also used for a GRN's PO reference) | text, 1 | covered for `invoice`, `packing_slip`, `purchase_order`, GRN | none | **Exact match** |
| 5 | `total_value` (header; siblings `subtotal`, `total_before_tax`, `total_after_tax` exist) | `total_value` | Document total; NLP keeps four distinct totals and the scope of each | NLP interpreted value is a decimal **string**; Backend: string ≤256 or int | `invoice` covered; `packing_slip` not covered; Backend marks it `NOT_APPLICABLE` (required) for `PACKING_LIST` | NLP: separators and the currency symbol removed by named rules (`INT-A1…`); Backend: no rule stated | **Conditional**: send the decimal as a **string** (never a float, B6); which of the NLP totals is "the" `total_value` is a **semantic question** (Q-S1) |
| 6 | `currency` (header) | `currency` | Explicit code or name only; a bare symbol stays ambiguous | text code, 1 | `invoice` covered; not covered for `packing_slip`; `NOT_APPLICABLE` for `PACKING_LIST` | NLP code only when explicit (`INT-C…`) | **Safe transformation** (`€` alone → `AMBIGUOUS`, raw kept, no normalized value) |
| 7 | `incoterms` (header) | `incoterms` | Text as written, place/edition when stated | text, 1 | `invoice`, `shipping_order` covered; `NOT_APPLICABLE` for `PACKING_LIST` | none | **Exact match** |
| 8 | `item_description` (item cell, one per row) | `item_description` | Per-row description with item code in NLP | text; **N per document** vs Backend **1** | covered for `invoice`, `packing_slip`, … | none | **Unsupported** for multi-row documents (D-2: no honest single value; joining rows would invent one). **Conditional** only for a document with exactly one item row, if the Backend agrees (BD-6) |
| 9 | `quantity` (item cell / scope-dependent) | `quantity` | A number tied to an item, package or shipment **and its unit**; NLP also has `quantity_ordered/shipped/received/…` | decimal string; N vs 1 | covered for `invoice`, `packing_slip`, `credit_note`, … | NLP: plain integer / grouped decimal rules | **Conditional** (one row only; scope of the quantity must be agreed) |
| 10 | `uom` (item cell) | `uom` | Unit as written | text; N vs 1 | covered for `invoice`, `packing_slip`; not for GRN | none | **Conditional**; note the Backend also carries a `uom` *attribute* on every candidate (for `quantity` it is the unit), whereas NLP's `unit` on the quantity candidate is `null` and the unit is a separate cell → joining them needs the NLP row alignment (**Conditional**) |
| 11 | `net_weight` (scope-dependent) | `net_weight` | Number, unit **and scope** (item vs whole shipment) | decimal + unit; scope-dependent | `packing_slip`, `shipping_order` covered; `invoice` **not covered** | weight rules, bare `t`/`ton` ambiguous | **Conditional**; the **scope has no Backend slot** (information lost). For an invoice → `UNAVAILABLE` (not covered ≠ missing) |
| 12 | `gross_weight` (scope-dependent) | `gross_weight` | same | same | same | same | same as 11 |

**Cross-cutting applicability fact [V].** For the Backend, a result must carry all twelve keys; for NLP, a key outside a type's coverage is reported as **not covered, never as absent**. The only honest Backend state for "not covered" is `UNAVAILABLE`.

### 23.2 Envelope fields (Backend `extraction_result` v0.1)

| Backend field | Type / required | NLP source | Mapping |
|---|---|---|---|
| `attempt_id` | string, required | none (Backend-generated, B8) | **Missing on NLP side** — echo the value from the Backend request; never invent |
| `document_version_id` | string, required | `application_document_version` (always null today) | **Missing on NLP side** — echo; keep the NLP `source_digest` and `evidence_source_version` **beside** it |
| `processing_status` | `COMPLETED \| FAILED \| UNKNOWN` | `processing_outcome` | see §24.3 |
| `pipeline_version` | string, required | `stage_versions` (extraction `0.1`, `interp-0.1.0`, `ev-0.1.0`, `config_version 0.4.1`) | **Conditional** — a composed string is possible, but the Backend pins `mock-syn-v1` (B9) |
| `field_candidates[]` | array, 0..n | header/item candidates | the twelve-key projection (§23.1) |
| `…field_key` | enum of 12 | `field_id` | exact for the twelve; the other NLP fields (about 32 more, e.g. `dates_by_role`, `subtotal`, `tax_amount`, `payment_terms`, `unit_price`) are **Unsupported** by the Backend (additional properties and keys rejected) |
| `…value_state` | enum | `extraction_state` + `interpretation_status` | §24.1 |
| `…raw_value` | string \| null | `raw_value` | **Exact match** (verbatim) |
| `…normalized_value` | string \| number \| null | `interpreted_value` | **Safe transformation** when the interpretation status is `interpreted`/`passed_through`; numbers as strings (B6) |
| `…uom` | string \| null | `unit` / the `uom` cell | **Conditional** (see row 10) |
| `…evidence.status` | `AVAILABLE \| UNAVAILABLE` | `evidence_status` | §24.2 |
| `…evidence.reason` | string \| null | none as one string | **Conditional**; the Backend forces a fixed constant (B7) |
| `…evidence.page` | int ≥ 1 \| null | `references[].page_number` (1-based) | **Exact match** when a reference exists |
| `…evidence.snippet` | string \| null | `references[].quote` | **Exact match** (real source text) |
| *(no slot)* | — | `evidence_id`, `reference_ids`, `bbox`, `location_precision`, `block_orders`, `zone`, `region`, `text_source` | **Missing** on the Backend; see §24.5 |

## 24. State, evidence, outcome and identity translation

### 24.1 Value-state mapping (NLP → Backend `value_state`)

Rule: a state is mapped only when the Backend state **means the same thing**. Where no state does, the case is **Unsupported** and must be reported, not coerced.

| NLP extraction_state | NLP interpretation_status | Backend value_state | Class | Note |
|---|---|---|---|---|
| `extracted` | `interpreted` | `PRESENT` (raw, normalized = interpreted value as string/int) | Safe | |
| `extracted` | `passed_through` | `PRESENT` (normalized = raw) | Safe | |
| `extracted` | `ambiguous` | `AMBIGUOUS` (raw kept, normalized null, `uom` null) | Safe | alternatives and reason lost (no slot) |
| `ambiguous` | `ambiguous` | `AMBIGUOUS` | Safe | |
| `extracted` | `invalid` (e.g. 31/04/2025) | **none** | **Unsupported** | `PRESENT` would assert a usable value; `AMBIGUOUS` means "several plausible readings", which is false |
| `extracted` | `unsupported` (no rule for this unit/format) | **none** | **Unsupported** | `PRESENT` needs a normalized value that does not exist |
| `not_present` | `not_present` | `MISSING` | Safe | only because NLP states it after the part was inspected (`field_states.json`) |
| `unreadable` | — | `UNREADABLE` | **Conditional** | exists in the Backend **code** but not in the **schema** (D-4) → blocked until the schema is aligned; **never** mapped to `MISSING` or `UNAVAILABLE` |
| `not_applicable` | `not_applicable` | `NOT_APPLICABLE` | **Conditional** | the Backend accepts it only for `PACKING_LIST` × {`total_value`, `currency`, `incoterms`}; elsewhere the whole result is rejected (`INVALID_RESULT`) |
| *(not covered by the type)* | — | `UNAVAILABLE` | Safe | not covered ≠ missing; no reason slot |
| `not_processed_failed` | `not_processed` | **none** per field | **Unsupported** | the Backend has only whole-attempt `FAILED` (B11) |

### 24.2 Evidence mapping (NLP Stage 06 → Backend `evidence`)

| NLP evidence_status | Meaning (NLP) | Backend representation | Class |
|---|---|---|---|
| `location_verified` | all checks passed; **block-level** location only; not truth, not approval | `AVAILABLE`, `page` + `snippet` = the quote | **Conditional** — **prohibited today** (B7) |
| `location_partially_verified` | no check failed but at least one could not complete (OCR page, rotated page, quote or box absent, several blocks, no digest) | `AVAILABLE` would **overstate**; `UNAVAILABLE` would **understate** | **Unsupported** (needs a Backend decision, BD-3) — must not be silently upgraded |
| `invalid_reference` | a check failed | `UNAVAILABLE` with a truthful reason; the reference is **not** forwarded | Conditional (reason slot, BD-3) |
| `missing_evidence` | the state requires evidence but none exists (e.g. ambiguous wrapped cell) | `UNAVAILABLE` with a truthful reason | Conditional |
| `not_required` | value absent/not applicable, no location expected | `UNAVAILABLE` with a truthful reason | Conditional |
| `not_available` | evidence could not be produced | `UNAVAILABLE` with a truthful reason | Conditional |

**Hard rule kept.** `AVAILABLE` is never sent while the Backend contract or its database checks prohibit it, and the Backend's fixed reason `FICTIONAL_FIXTURE_NO_SOURCE_PDF` is **false for a real PDF**, so it must not be reused for real results either. Both are Backend decisions (BD-3).

### 24.3 Processing outcome

| NLP `processing_outcome` (proposed §10) | Backend `processing_status` | Class |
|---|---|---|
| `processed` | `COMPLETED` | Safe — but "completed" never means approved, in both contracts |
| `partial` | none (`COMPLETED` hides the failed part; `FAILED` discards delivered data) | **Unsupported** (BD-10) |
| `not_processed` (e.g. safe refusal, zero candidates) | `FAILED` (failure code from the Backend's two codes) | Conditional — not a source fault, so `SOURCE_UNAVAILABLE` would be wrong; semantics needed |
| `failed` | `FAILED` | Safe |
| `rejected_inputs` (digest mismatch, stage ids disagree) | **nothing is sent** | the adapter reports locally; no result for the Backend to store |
| *(Backend) `UNKNOWN`* | produced by the Backend for time-outs | never produced by NLP |

### 24.4 Version identity

| Concept | NLP | Backend | Relation |
|---|---|---|---|
| Content digest | `source_digest` = SHA-256 of the exact PDF bytes | attempt and version `digest` = SHA-256 hex of the exact stored bytes (today: the fixture JSON) | **Compatible in kind** (both 64-hex SHA-256); equal **only if** the Backend stores and hashes the same PDF bytes [N: not possible today, B10] |
| Version | `application_document_version` always `null`; `evidence_source_version = sha256:<digest>` | `version_id` (UUID) and `document_version_id` string, Backend-generated | the NLP side must **echo** the Backend value into `application_supplied`, keep it **beside** the digest, never derive it from the digest, never invent it |
| Attempt | none | `attempt_id` | echo only |
| Profile | none (`config_version 0.4.1`) | `family_profile_revision`, `profile-syn-*-r1` | echo; the NLP side does not decide profile qualification |
| Late result | — | a response late after v2 must keep v1 attribution or be quarantined | requires the echoed ids **and** the digest to match |

### 24.5 Currency, units, confidence and information loss

* **Currency:** NLP keeps `currency` as its own field with an ambiguity state; the Backend has the same key, so the representation is aligned **provided a bare symbol is sent as `AMBIGUOUS`**. NLP's richer currency object (symbol, rule id, status) is lost.
* **Units:** the Backend carries one `uom` text per candidate (≤32 chars). NLP's weight unit and the quantity unit live in different places; scope (item/shipment) has no slot.
* **Confidence:** none is sent, none is invented. The classifier score is uncalibrated and belongs to the document classification, not to a field. The Frontend mock's *Confidence %* column has **no honest source** in either contract.

**Where information would be lost in a projection (complete list):** (1) level/scope; (2) table, row and column ids, and every row after the first; (3) evidence ids, reference ids, boxes, location precision, multiple references, check results, the difference between verified and partially verified; (4) interpretation status, rule id, reason, alternatives, assumptions; (5) the currency object; (6) reasons for `MISSING`/`UNAVAILABLE`/`NOT_APPLICABLE`; (7) not-covered versus unavailable; (8) classification model, score, alternatives, type conflict; (9) page statuses, OCR flags, `text_source`; (10) a partial outcome; (11) stage and config versions; (12) attention counts and uncertainty lists; (13) about 32 NLP fields beyond the twelve.

**Collapses that must never happen:** unreadable → missing; not covered → missing; invalid/unsupported → present or ambiguous; partial → completed without a flag; partially verified → available; unavailable → not applicable; a refusal → a source failure.

## 25. Can `packing_slip` be mapped to Backend `PACKING_LIST`? — **Not approved; Unsupported today**

Evidence **against** equivalence (all [V]):

1. `document_types.json`: `packing_slip` — "Dataset label named in the pairs. **Not automatically equal to a complete international Packing List.**" and `packing_list` — "The dataset config `packing_slip` is **NOT evidence of Packing List coverage**." Both are `core_confirmed` **separate** types.
2. `comparison_pairs.json` closes five pairs, all with `packing_slip`; none with `packing_list`. `extraction_rules.json → supported_types` lists `packing_slip` and **not** `packing_list`; no dataset sample exists for `packing_list`.
3. The owner's decision of 2026-11-20 merges only **Invoice = Commercial Invoice** (alias decision, basis D). **No equivalent decision exists for Packing Slip / Packing List.**
4. Field coverage differs: NLP `packing_slip` does **not** cover `invoice_number`, `total_value`, `currency`, `incoterms`; the Backend `PACKING_LIST` profile requires `invoice_number` and forces the other three to `NOT_APPLICABLE`. NLP "not covered" is not the Backend's "not applicable" (D-10).
5. The Backend `PACKING_LIST` profile is a synthetic revision (`profile-syn-pl-r1`); the Backend's own rule is that an unqualified profile is rejected.

**Determination.** Matching names are not evidence. The mapping is **not approved**. Options for the owner (decision **D-PL**, not made here): (a) keep `packing_slip` ≠ `PACKING_LIST` and exclude the Backend's packing slice from the first integration; (b) the owner decides that a specific document form is a Packing List and adds `packing_list` support later (new work, new samples, new tests); (c) the Backend renames or adds a family for the dataset's packing slip. The same-name mapping `invoice → COMMERCIAL_INVOICE` is **supported by the owner's alias decision**, and still needs the Backend's agreement because Proforma Invoice is a separate NLP type with no Backend family.

## 26. Ownership boundaries, integration design, risks and blockers

### 26.1 Minimal integration design (recommendation)

```
PDF bytes ─► Stages 01–06 ─► out-0.1 (internal, rich, unchanged)
                               │
                               └─► [NLP-side adapter, later, pure function]
                                     input: out-0.1 + Backend request ids
                                     output: extraction_result v0.1 candidate + a loss report
                                                     │  (transport/ingress: Backend-defined)
                                                     ▼
                                     Backend ingress ─► Backend validation ─► FieldCandidate rows
                                                              (human review, audit: untouched)
```

| Responsibility | NLP-side adapter (proposed) | Requires a Backend change/decision |
|---|---|---|
| Extraction, interpretation, evidence | stays in Stages 04–06; unchanged | — |
| Build `field_candidates` for the twelve keys | yes: copy raw verbatim, normalized as string, state per §24.1 | — |
| Echo `attempt_id`, `document_version_id`, profile, digest | yes (read from the request; never generate) | the request must reach NLP (BD-1) |
| Refuse unsupported cases | yes: emit a **loss report** and send nothing wrong | decide what to do with `invalid`/`unsupported`/`partial`/`UNREADABLE` (BD-4, BD-10) |
| Evidence `AVAILABLE` with page + snippet | can produce | persist it and drop the fixed constant (BD-3) |
| Accept a real `pipeline_version` | can supply | relax the `mock-syn-v1` check (BD-2) |
| Transport, producer identity, rights, attempt state | no | yes: ingress and trusted producer identity (BD-1) |
| Row cardinality | can send one row only if told | decide the rule (BD-6) |
| Human review, audit, authorization, storage | **never** | unchanged Backend flows |

### 26.2 Risks and blockers

| # | Risk / blocker | Blocks |
|---|---|---|
| RK-1 | The Backend contract is conditional and may change; a mapping built now can go stale | Backend integration only |
| RK-2 | Evidence storage is prohibited (B7); no honest real-result evidence can be stored | Backend integration |
| RK-3 | No ingress, no transport, no real PDF in the Backend (B10) | Backend integration |
| RK-4 | Single-value cardinality (B4) makes a multi-row invoice unrepresentable | Backend integration (scope) |
| RK-5 | Pinned `pipeline = mock-syn-v1` (B9) | Backend integration |
| RK-6 | Packing List equivalence undecided (§25) | the Invoice ↔ Packing List demo and the packing part of any integration |
| RK-7 | Schema/code disagreements (B5, B6) show the contract is not yet implementation-ready | Backend integration |
| RK-8 | The Frontend mock shows a confidence percentage nothing can honestly supply | UI expectation, not Stage 07 |
| RK-9 | The Backend clone was not fetched; remote branches unexamined | accuracy of this analysis |
| RK-10 | All data on both sides is synthetic; no real-world claim is made | claims |

**Nothing found here blocks Stage 07 `out-0.1` from being built independently.**

## 27. Revised MVP implementation recommendation (recommendation, not approval)

**Decision history preserved.** §15 (minimal scope), §16 (Q1–Q6) and §17 (roadmap R0–R8) still stand as recommended. This addendum changes them only as follows:

1. **Build `out-0.1` independently, as recommended, with one additive precaution:** reserve the `application_supplied` slots for `attempt_id`, `document_version_id` and `family_profile_revision` (all `null` unless passed in; never generated by NLP). No Backend-shaped field is added to the core.
2. **Do not build the adapter or any Backend projection** until the Backend agrees a contract (§26).
3. **Keep Output's field ids as the Stage 04 ids** (already identical to the Backend's twelve keys).
4. **Q6 is re-stated**, not answered: Output stays pair-agnostic (recommended), but the Backend's first slice is Invoice ↔ Packing **List**, which NLP does not support; see D-PL (§25).
5. **Q5 (demo set)** is unaffected for Stage 07 (four existing documents). A Backend-facing demo needs D-PL first.
6. Two **new** owner questions, neither blocking Stage 07: **Q7** — is the owner willing to send `BACKEND_AI_INTEGRATION_PROPOSAL.md` to the Backend lead as a proposal; **Q8 (D-PL)** — the packing slip / packing list decision above.

### 27.1 Final determination

**Can Stage 07 `out-0.1` be implemented independently now, deferring the adapter?** **Yes — once the owner has answered Q1 and Q2** (and, shortly, Q3 and Q4). No Backend decision is needed to build `out-0.1`.

| # | Item | Result |
|---|---|---|
| 1 | Confirmed compatible | the twelve core ids and order; `raw_value` verbatim; decimals as strings; the SHA-256 digest idea; 1-based pages; quote as snippet; no invented confidence; "processed is not approved"; ownership split (NLP produces, Backend validates/stores/reviews); null-by-default application ids |
| 2 | Confirmed incompatible | D-1 … D-10 (§22) |
| 3 | Unresolved semantic questions | Q-S1 which NLP total is `total_value`; scope of `quantity` and weights; whether Invoice ↔ Packing List is the intended first pair; how NLP "not covered" should read to a Backend user; whether `partial` is wanted |
| 4 | Changes required in the NLP implementation | none to Stages 01–06; Stage 07 gains the optional pass-through ids (§27 item 1); later, an adapter and its tests |
| 5 | Changes requiring Backend agreement | BD-1 … BD-11 (proposal §7) |
| 6 | Decisions that truly block Stage 07 | **Q1** (freeze OI-30 names/ids/index) and **Q2** (authorise an internal provisional `out-0.1`); Q3 and Q4 are short confirmations |
| 7 | Decisions that block only the Backend integration | Q7, Q8 (D-PL), and BD-1 … BD-11 |
| 8 | Recommended sequence | 1) owner answers Q1–Q4; 2) Stage 07 per §17 (R1–R8) with the optional ids; 3) in parallel, the owner decides whether to send the proposal; 4) Backend lead answers BD-1…BD-11 in writing; 5) adapter specification, then adapter and integration tests; 6) Backend ingress on its own schedule |

**Smallest viable cross-team plan.** (1) Stage 07 `out-0.1` now, NLP only. (2) One short written proposal to the Backend lead, limited to the blocking items for an **invoice-only** first slice: ingress and producer identity, real `pipeline_version`, truthful evidence storage with page and snippet, `UNREADABLE` in the schema, and a single-row rule. (3) After written agreement, a pure adapter on the NLP side. Nothing else is requested.

**STOP.** No Stage 07 code, adapter, ingress, schema file or test was written, and no Backend or Frontend file was modified. Waiting for the owner's decisions (Q1–Q4 for Stage 07; Q7–Q8 for the Backend track).

## 28. Traceability (addendum)

| Topic | Source |
|---|---|
| Backend result/request contract | `globiq-platform` `docs/09-backend-architecture/Backend-Architecture/06_Interactions_and_API_Contracts/contracts/schemas/` |
| Backend processor prose, ownership, versioning | `…/docs/06_BACKEND_AI_DOCUMENT_PROCESSOR.md`, `12_…`, `18_…`; `docs/08-mvp-implementation/source-package/shared/03_OWNERSHIP_AND_INTERFACES.md` |
| Backend code facts B2–B11 | `apps/api/src/globiq/capabilities/trade_execution/documents/` (`models.py`, `mock_extractor.py`, `extraction_models.py`, `extraction.py`, `urls.py`, `staging.py`, `scope_review_models.py`), `platform/authorization/scope_review_authority.py` |
| NLP field, state, type, pair facts | `config/field_catalog.json`, `field_states.json`, `document_types.json`, `comparison_pairs.json`, `extraction_rules.json`, `interpretation_rules.json`, `evidence_rules.json`, `record_requirements.json` |
| Real NLP outputs | `evaluation/results/evidence_demo/demo_A1_invoice/evidence.json`; `evaluation/results/six_stage_walkthrough/demo_B_purchase_order/` |
