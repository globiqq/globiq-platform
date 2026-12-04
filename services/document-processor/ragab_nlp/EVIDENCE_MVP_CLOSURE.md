# Stage 06 Evidence — MVP Closure (conditional; awaiting manual acceptance)

**Status: Implemented — Pending Manual MVP Acceptance.** Date of implementation and automated verification: 2026-11-29. **Manual acceptance has NOT been given.** It can only follow the project owner's own run of the tests in [`EVIDENCE_MANUAL_TESTING_GUIDE.md`](EVIDENCE_MANUAL_TESTING_GUIDE.md) and the owner's review of the generated evidence (including the annotated PDFs). This file must not be read as an approval. **Not production-ready.** No signed approval artifact exists or is claimed.

## 1. What was delivered

A separate, deterministic, versioned Stage 06 (`ragab_nlp/evidence/`, rules `ev-0.1.0`) that consumes the Interpretation, Reading and Extraction results of one document, validates every source reference against Reading, binds it to the exact PDF fingerprint (SHA-256), gives each candidate a deterministic evidence id, keeps value status and evidence status separate, and produces an id index, an HTML report and annotated PDF copies. Details: [`EVIDENCE_IMPLEMENTATION.md`](EVIDENCE_IMPLEMENTATION.md). Also delivered: the one-command **six-stage walkthrough** (same PDF, Intake → Reading → Understanding (ML) → Extraction → Interpretation → Evidence, combined report, annotated PDFs) and a 37-scenario demo runner.

## 2. Owner decisions implemented (2026-11-29)

| Decision | Implemented as |
|---|---|
| E1 ACCEPT WITH CLARIFICATION: exact PDF SHA-256 is the content fingerprint; `source_digest` / `application_document_version` (null) / `evidence_source_version` kept distinct; not a business versioning system; changed bytes fail source-identity validation; a future application version can be added beside the digest | `source_identity` block and per-record `document` block; EV-02, EV-03; ids contain the digest; `application_document_version=` parameter reserved |
| E2 ACCEPT: inputs = Interpretation + Reading + Extraction; PDF optional; no re-extraction; identity and input consistency validated first | `build_evidence`; IC-1 (different documents → `rejected_inputs`, no records), IC-2, IC-3 |
| E3 ACCEPT WITH REFINEMENT: six statuses; value status and evidence status separate; detailed checks and actual precision per record; `location_verified` = location only | `evidence_status` vs `value_status`; 16 checks; `location_precision` `block` / `none`; no bare "verified" status (tested) |
| E4 ACCEPT: ambiguous cell without reference → `missing_evidence`, identity kept, page as context only, nothing fabricated | records with `page_context` and no box/quote (tested; shown on the wrapped packing slip) |
| E5 ACCEPT: HTML reports and annotated PDF copies from the real references, raw/interpreted values, field identity, evidence status, block-level precision stated; nothing drawn for invalid/missing; originals never modified; rotated-page limitation reported | `evidence_render.py`; V-1…V-4, T-20, T-27 |
| E6 ACCEPT: `demo_B_purchase_order.pdf` as primary walkthrough; local Intake validation is not a dataset fetch; Stage 01 not modified; one command + individual stage instructions | `run_six_stage_walkthrough.py`; guide part A |
| E7 UPDATE: Stage 05 was manually demonstrated by the owner (47/47 scenarios, 529/529 checks, 41/41 isolated, 6/6 ML end-to-end, 684 passed) | recorded as **owner-reported** (section 6); no signed approval invented |
| Additional defaults ACCEPTED: deterministic ids bound to identity + digest; duplicate references preserved and sharing identity; conflicting candidates independent; scanned-page references at most partially verified; no timestamps; id lookup/index; no comparison engine, findings, human approval or business decision | as described in the implementation document; tests listed in the test matrix (section D) |

## 3. Evidence collected by the assistant (2026-11-29; not manual acceptance)

| Check | Result |
|---|---|
| Stage 06 automated tests | 108 passed (61 core, 12 render, 35 end-to-end with the active ML model including the CLI) |
| Whole project | **792 passed** (684 earlier unchanged + 108 new; no earlier test modified) |
| Evidence demo runner | 37/37 scenarios, 183/183 checks, PASS: 6 end-to-end (invoice ×2, purchase order, packing slip ×2, safe refusal), 27 tamper (including a real rotated copy), 4 visual |
| Reference census | all 153 references of the five demo documents that carry values are `location_verified`; 4 ambiguous wrapped cells are `missing_evidence` (no reference exists) |
| Six-stage walkthrough | `AUTOMATIC CHECKS: PASS (71/71)` on demo B; 40/40 on the safe-refusal PDF |
| Guide commands | all 40 PowerShell blocks run in one fresh session; outputs as documented |
| ML configuration | unchanged (`tfidf-logreg-378bf20cb5e6`, threshold 0.26); a missing model is an error (exit 2), never a rules fallback |
| Earlier stages | Intake, Reading, Understanding, Extraction, Interpretation code unchanged; their tests unchanged |

## 4. Not verified (the honest list)

* **Nothing was run by the project owner.** Manual acceptance is pending.
* All documents are **synthetic**. No real trade document was processed; no real-world accuracy is claimed or measured. The 153-of-153 figure says the references are *consistent with Reading* on five synthetic documents, not that the values are right.
* No OCR / scanned page was ever processed by a real OCR engine; the scanned-page case is **simulated** by editing Reading's page status in a copy. Rotated pages: a real rotated copy was run (T-27), but the underlying coordinate question (OI-25) is still open.
* The manual material shows invoice, purchase order and packing slip only. Credit note, shipping order and goods received note are covered by automated tests on stored synthetic readings, not by a manual demo PDF.
* No multi-page *real* PDF exists in the demo set; multi-page behaviour is tested on a two-page PDF generated in a temporary folder.
* The status names, the 16 checks, the tolerances (0.5 pt in-page, 0.01 pt box equality) and the id scheme are **proposals** built on E1–E7 (manifest OI-30); they have not been independently reviewed.

## 5. Known limitations

1. **Block-level precision only.** An item row's block spans the whole row; all its cells share that box. No line, word or cell boxes exist and none are fabricated.
2. **Ambiguous item cells have no reference** (Extraction 0.1 limit): `missing_evidence`, page context only.
3. **Scanned/OCR pages**: at most `location_partially_verified` (OI-14). **Rotated pages**: partially verified, no highlight (OI-25).
4. **`application_document_version` is not supplied** (null). The digest is a content token, not business versioning. A dataset document's id is address-based; only the digest detects a changed file, and only when the PDF is offered for re-hashing (otherwise the binding rests on the digest Reading carried from Intake).
5. `location_verified` never means a value is true, correct or approved. A human still decides.
6. The `evaluation/results/evidence_demo/` and `six_stage_walkthrough/` folders are generated output and can be regenerated; the old `manual_review_output/` folders (2026-11-23, rule-based classifier) are **stale and unused**.
7. Stage 03's own command line exits `0` for an unresolved document (unchanged behaviour); Stages 04–06 exit `1`.
8. Intake has no command line for a local file; the walkthrough calls Intake's file checks (`validate_pdf_bytes`) directly. This was deliberate (Stage 01 unchanged) and is stated everywhere it is shown.

## 6. Stage 05 status note (owner-reported, 2026-11-29)

The owner reported running the Stage 05 manual demonstration from the documented `run_interpretation_demo.py` commands: 47/47 scenarios, 529/529 checks, 41/41 isolated, 6/6 active-ML end-to-end, 684 passed, 0 failed. Stage 05 may therefore be described as **manually demonstrated by the owner for the graduation MVP (owner-reported)**. No signed approval and no results sheet were provided or invented, and the full Stage 05 guide (C-, P-, X-, N-tests) was not reported as run, so [`INTERPRETATION_MVP_CLOSURE.md`](INTERPRETATION_MVP_CLOSURE.md) keeps its own status line and only carries a dated note. Not production readiness.

## 7. Stage 07 handoff (Output) — what can be relied on, what cannot

**Can be relied on** (all tested):
* Each candidate has an `evidence_id`; `result["index"][id]` gives `document_id`, `source_digest`, `evidence_source_version`, `target_path` (field, field line, or table/row/column), `pages`, `reference_ids`, `evidence_status`, `location_precision`, `interpretation_status`.
* `resolve(result, id, expected_source_digest=…, expected_document_id=…)` returns the record only for the stated digest/document; otherwise `version_mismatch` / `document_mismatch` and no record — evidence never silently moves to a newer file.
* Candidate (`candidate`, `value_status`), evidence (`references`, `evidence_status`) are separate objects; conflicting candidates are separate records; ambiguous values keep their alternatives and are never selected.
* The output is deterministic (no timestamps), so two runs can be compared byte for byte.

**Cannot be assumed**:
* `location_verified` is **not** a fact check, and Evidence validity is not business truth.
* There is no cross-document matching, no comparison, no finding, no human-reviewed value, no approval. Those shapes are only described in `config/record_requirements.json` and `config/comparison_pairs.json` (five pairs, configuration only).
* No application document version exists yet; the Ragab–Asmaa / backend contract (OI-01) is still deferred, so any Stage 07 record layout is an internal proposal, not an agreed contract.

**Decisions Stage 07 will need from the owner** (nothing was decided here): how the application version will be supplied and compared with the digest; the exact shape of human review / correction and "requires re-check" freshness; the shape of a comparison finding and its preconditions (`documentation/…06_DOCUMENT_COMPARISON_AND_DRAFTING.md`); whether partially verified or missing evidence blocks a comparison; what the UI shows for block-level boxes.

## 8. Decisions needed from the owner

1. Run the guide (parts A and B) and report PASS/FAIL per test — the only way to move from "Pending Manual MVP Acceptance".
2. Review and approve or change the proposals in OI-30 (statuses, checks, tolerances, id scheme; whether the new config file requires a `config_version` bump).
3. Decide whether credit note, shipping order and goods received note need manual demo PDFs before acceptance.
4. Decide whether the stale `manual_review_output/` folders should be regenerated, archived or left alone.

## 9. Next step

Wait for the owner's manual results. **Stage 07 Output has not been started**; no comparison logic, discrepancy finding, human approval or business decision was implemented.
