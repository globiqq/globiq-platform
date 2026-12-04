# Stage 07 Output — MVP Closure (conditional; awaiting manual acceptance)

**Status: Implemented — Pending Manual MVP Acceptance.** Date of implementation and automated verification: 2026-12-04. **Manual acceptance has NOT been given.** It can only follow the project owner's own run of the tests in [`OUTPUT_MANUAL_TESTING_GUIDE.md`](OUTPUT_MANUAL_TESTING_GUIDE.md) and the owner's review of the generated Output files. This file must not be read as an approval. **Not production-ready.** No signed approval artifact exists or is claimed. **Stage 06's status is unchanged: it is still *Implemented — Pending Manual MVP Acceptance* and still awaits the owner's own manual run.**

## 1. What was delivered

A separate, deterministic, versioned Stage 07 (`ragab_nlp/output/`, rules `out-0.1.0`, schema `out-0.1`): a **read-only assembler** that turns the Stage 01–06 results of one document into **one complete canonical JSON document** (internal, provisional), with a human-readable summary generated from that JSON and links (with SHA-256) to the existing Stage 06 HTML report and annotated PDF. It copies facts unchanged, keeps processing / interpretation / evidence validation / human review separate, keeps every native stage status, gives a deterministic content identity (`output_id`), runs ten cross-stage consistency checks (OUT-V1…V10) and a stand-alone `--check` for a finished file, and reports problems with stable codes. Also delivered: the **one-command seven-stage walkthrough** (same PDF, Intake → Reading → Understanding (ML) → Extraction → Interpretation → Evidence → Output, combined report with an unticked checklist), a 29-scenario demo runner, 138 automated tests, a beginner manual guide, a test matrix, the contract, the Backend-gaps record and the future-extensions note. Details: [`OUTPUT_IMPLEMENTATION.md`](OUTPUT_IMPLEMENTATION.md), [`OUTPUT_CONTRACT.md`](OUTPUT_CONTRACT.md).

## 2. Owner decisions implemented (2026-12-04)

| Decision | Implemented as |
|---|---|
| **Q1 ACCEPT** freeze Stage 06 ids, statuses, index structure, validation semantics and `resolve()` for the internal MVP; do not modify Stage 06; not production approval; Stage 06 acceptance still pending | Output copies `evidence_id`, the six statuses, references, checks and provenance unchanged and calls `resolve()` for every id (OUT-V5); no Stage 06 file changed (all 792 earlier tests unchanged and passing) |
| **Q2 ACCEPT** internal provisional `out-0.1`, strictly NLP-internal; not the Backend–AI interface, not OI-01, not a production contract; approved outcomes; native statuses preserved | `schema.provisional: true` and a note in every file; `processing_outcome` ∈ processed / partial / not_processed / failed / rejected_inputs; `stage_statuses` carries the six native values |
| **Q3 ACCEPT A+** one JSON per input + generated summary + references to existing Stage 06 files; no new renderer, no duplicated validation | `07_output.json`, `07_output_summary.md` (a pure function of the JSON), `artifacts[]` with SHA-256; Output writes no PDF/HTML (proved in walkthrough Stage 7 and OUT-T24) |
| **Q4 ACCEPT** conservative defaults: keep everything; no eligibility, matching, findings, approval or review; application ids null unless passed; no Backend ids generated | all candidates kept and flagged; vocabulary check OUT-V7 / CHK-2; `application_supplied` slots echo-only (OUT-T23) |
| **Q7** prepare for cross-team review only | proposal kept as a proposal; only a dated status note added at its top; nothing sent; no Backend/Frontend file touched |
| **Q8** no automatic `packing_slip` → `PACKING_LIST`; only `invoice` → `COMMERCIAL_INVOICE`; no adapter | no mapping and no Backend vocabulary in Output (OUT-T27 checks it); no adapter |
| Req. 1 independent of the Backend; not the flat 12-field schema | full item tables, evidence metadata, missing/ambiguous states and all references preserved |
| Req. 2 integration gaps documented, not resolved | [`OUTPUT_BACKEND_INTEGRATION_GAPS.md`](OUTPUT_BACKEND_INTEGRATION_GAPS.md): seven named questions + D-1…D-10 + decision register, all OPEN; manifest OI-31 |
| Req. 3 nullable `attempt_id`, `document_version_id`, `processor_profile_revision` | included; never generated; excluded from `output_id`; do not replace the digest or evidence identity; **no determinism conflict found** (so none deferred) |
| Req. 4 no runtime comparison findings in `out-0.1`; future extensions separate | [`OUTPUT_FUTURE_EXTENSIONS.md`](OUTPUT_FUTURE_EXTENSIONS.md); forbidden-key check; `processed` ≠ approved stated in the file itself |
| Req. 5–7 full implementation, verification, manual guide, seven-stage walkthrough, documentation, status unchanged | this report and the documents listed in section 8 |

## 3. Evidence collected by the assistant (2026-12-04; not manual acceptance)

| Check | Result |
|---|---|
| Baseline before any change (`python -m pytest ragab_nlp/tests -q -p no:cacheprovider`) | **792 passed** (128 s) |
| Stage 07 automated tests | **138 passed** (core 83 · ML integration + CLI 41 · summary 9 · runners 5) |
| Whole project after the change | **930 passed** (84 s) = 792 earlier (no earlier test modified) + 138 new |
| `run_output_demo.py` | **29/29 scenarios PASS, 159/159 checks** (15 end-to-end, 14 damage/negative, incl. version mismatch OUT-T10, invalid reference OUT-T11, rotated page, simulated scanned page, mixed documents, edited file, command-line errors) |
| `run_seven_stage_walkthrough.py` demo B | **AUTOMATIC CHECKS: PASS (102/102)**; Output `processed`, 28 candidates (24 `location_verified`, 4 `not_required`), 8 on the attention list, `out_bb87125074cf954a` |
| `run_seven_stage_walkthrough.py` demo D (safe refusal) | PASS (61/61); Output `not_processed`, 0 candidates |
| Fake PDF through the walkthrough | stops after Intake; Output `failed` / `INTAKE_REJECTED`; exit 1 |
| Demo documents through Output | A1/A2 37 candidates; B 28; C1 29; C2 38 with 4 `missing_evidence`; D refused; counts equal Stage 06's summaries; 0 differences in raw/interpreted values vs Stages 4–5; every evidence id resolves |
| 12 stored synthetic golden documents (all six types + refusals) | all produce a valid Output with no failed check |
| Determinism | two runs byte-identical (same SHA-256 of `07_output.json`); no timestamp key anywhere; different PDF → different `output_id` |
| Read-only | the PDF and the six earlier stage JSON files are byte-identical before/after (hash comparison) |
| Mutation sanity check | corrupting a raw value inside the assembler (in memory) made Output report `failed` (OUT-V3) and turned OUT-T01, T07, T26 red: the checks can fail |
| Guide commands | all 28 non-manual PowerShell blocks of the manual guide run in one fresh session (result: see section 3.1) |
| ML configuration | unchanged (`tfidf-logreg-378bf20cb5e6`, threshold 0.26); a missing model is exit 2, never a rules fallback |
| Earlier stages | Intake, Reading, Understanding, Extraction, Interpretation, Evidence code and tests unchanged |

### 3.1 Manual-guide verification run
The 28 non-manual PowerShell blocks of `OUTPUT_MANUAL_TESTING_GUIDE.md` (2 further blocks are marked MANUAL-ONLY because they open a browser or PDF viewer, and were **not** run) were extracted mechanically from the file and run, in order, in one fresh `powershell.exe -File` session on 2026-12-04. Result: every block ran without a Python traceback; exit codes `0` ×23 (including the labelled Evidence and Output lines), `1` ×6 (the negative scenarios: the fake-PDF walkthrough, the Output refusal F-08, the non-PDF F-09, the version mismatch F-10 and the two edited-file checks in F-12) and `2` ×4 (the command-line error scenarios), never `-1`; the numbers the guide quotes appeared (`102/102`, `61/61`, `29/29 … 159/159`, `138 passed` ×2, `930 passed in 85.66s`); the only `FAIL` lines were Stage 1 of the fake PDF, which is the expected finding. **One expectation was wrong in that run** (F-15 "same output as the PDF run: False" because the JSON-mode command lacked `--source-pdf`); the guide text and command were corrected and **that block alone was re-run** (`True / True / True`); the whole script was not run a second time. The `£` sign displayed as a replacement character in the captured log only because that log was read through a different code page; the interactive PowerShell runs displayed it correctly.

## 4. Not verified (the honest list)

* **Nothing was run by the project owner.** Manual acceptance of Stage 07 is pending, and so is Stage 06's.
* All documents are **synthetic**. No real trade document was processed; no real-world accuracy is claimed or measured. "Counts equal Stage 06" and "0 differences" mean Output copied the earlier stages faithfully, not that any value is right.
* No OCR / scanned page was processed by a real OCR engine; the scanned case is **simulated** by editing Reading's page status in memory. A real rotated copy was run, but the coordinate question (OI-25) remains open.
* There is no Backend consumer, no Frontend consumer and no adapter, so nothing about *using* `out-0.1` outside this repository was exercised. The Backend facts in the gaps document come from the 2026-12-04 inspection (not re-inspected here, not fetched).
* `run_evidence_demo.py` (37 scenarios) and `run_interpretation_demo.py` were **not** re-run in this task; the 792 earlier pytest tests (which cover that code) were.
* Credit note, shipping order and goods received note are covered only through the stored golden readings, not through a manual demo PDF.
* The outcome rules, error codes, check ids, attention rules and `output_id` scheme are **engineering choices** (listed in `OUTPUT_CONTRACT.md` §10 and manifest OI-31) and have not been reviewed by anyone else.

## 5. Known limitations

1. **Block-level precision only** (inherited): a candidate's box is the whole text block; `navigation.granularity` is never finer.
2. **Ambiguous item cells have no reference** (Extraction 0.1 limit, OI-26): `missing_evidence`, page context only.
3. **Scanned/OCR pages** are at most partially verified (OI-14); **rotated pages** are never drawn (OI-25).
4. `application_document_version` is null; the digest is a content token, not business versioning; a dataset document id is address-based.
5. `processed` is processing only. `location_verified` is location support only. The classifier score is uncalibrated. None of these says a value is true, correct or approved.
6. `out-0.1` is **internal and provisional**; it is not the Backend interface and cannot be sent to the Backend as is (gaps document).
7. `--check` verifies schema, vocabulary, the content identity and internal counts of a finished file; it cannot know whether the facts inside are right, and the schema check is `unavailable` (never silently passed) if `jsonschema` is not installed.
8. The generated result folders `evaluation/results/output_demo/` and `seven_stage_walkthrough/` can be regenerated at any time.

## 6. Stage 05 / Stage 06 status notes (unchanged)

Stage 05 Interpretation: owner-reported as manually demonstrated (47/47 scenarios, 529/529 checks, 684 passed); no signed approval exists. **Stage 06 Evidence: *Implemented — Pending Manual MVP Acceptance*; the owner has not run its manual guide; this task did not mark it accepted and did not change it.** Stage 07 depends on Stage 06 (the seven-stage demonstration includes it), so Stage 07 cannot reasonably be called accepted before Stage 06 is.

## 7. Backend reconciliation — recorded, not resolved

The findings of the 2026-12-04 cross-repository reconciliation (Addendum A of the pre-implementation report) are carried unchanged into [`OUTPUT_BACKEND_INTEGRATION_GAPS.md`](OUTPUT_BACKEND_INTEGRATION_GAPS.md). Still open, and **not** decided here: the canonical `total_value`; quantity scope and units; net/gross/total weight semantics; Backend evidence storage constraints; the `UNREADABLE` schema/code mismatch; the missing result ingress; partial-result behaviour; `packing_slip` vs `PACKING_LIST` (no mapping, per Q8); the Backend lead's review of the proposal (Q7). They block Backend integration; they did not block Stage 07.

## 8. Files created or changed

**New:** `output/output_stage.py`, `output/output_summary.py`, `output/out-0.1.schema.json`, `config/output_rules.json`, `evaluation/manual_review/run_output_demo.py`, `evaluation/manual_review/run_seven_stage_walkthrough.py`, `tests/output/` (5 files), `OUTPUT_IMPLEMENTATION.md`, `OUTPUT_CONTRACT.md`, `OUTPUT_MANUAL_TESTING_GUIDE.md`, `OUTPUT_TEST_MATRIX.md`, `OUTPUT_MVP_CLOSURE.md`, `OUTPUT_BACKEND_INTEGRATION_GAPS.md`, `OUTPUT_FUTURE_EXTENSIONS.md`; generated (re-creatable) `evaluation/results/output_demo/`, `evaluation/results/seven_stage_walkthrough/`, `evaluation/results/output_manual/`.
**Documentation edits only (no code, no config rule):** `README.md` (status, tree, section 11.8, counts), `config/manifest.json` (file entry, `implementation_status`, decision entry, OI-31, history), `BACKEND_AI_INTEGRATION_PROPOSAL.md` (a dated status note at the top).
**Not touched:** Stages 01–06 code and tests, the active ML model and its artifacts, `documentation/`, datasets, sample PDFs, `prepearing_for_the_project/Trying_company_data.py`, `D:\montage_never_used_2`, the Backend (`globiq-platform`), the Frontend, the OCR package. No ZIP was created.

## 9. Decisions needed from the owner

1. Run the guide (Parts A and B) and report PASS/FAIL per test — the only way to move Stage 07 from "Pending Manual MVP Acceptance". Also run the Stage 06 guide: it is still pending.
2. Review the engineering choices in `OUTPUT_CONTRACT.md` §10 (partial triggers, `not_processed` vs `failed` for OCR-only documents, withholding on a failed check, attention rules, `output_id` scope, label name) and whether `output_rules.json` needs a `config_version` bump (OI-31).
3. Decide whether and when to send `BACKEND_AI_INTEGRATION_PROPOSAL.md` to the Backend lead (Q7: prepared only), and the semantic questions in the gaps document (canonical total, quantity scope, weight semantics, packing slip vs packing list).
4. Decide whether credit note, shipping order and goods received note need manual demo PDFs.

## 10. Next step

**STOP.** Wait for the owner's manual results. No adapter, Backend ingress, document comparison, finding, human approval, OCR or production deployment was implemented, and nothing was sent to the Backend.
