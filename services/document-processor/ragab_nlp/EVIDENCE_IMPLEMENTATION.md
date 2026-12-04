# Stage 06 Evidence — Implementation

**Status: Implemented — Pending Manual MVP Acceptance** (rules `ev-0.1.0`, stage version `0.1`, implemented and automatically verified on 2026-11-29). Not production-ready. Manual acceptance has **not** been given; see [`EVIDENCE_MVP_CLOSURE.md`](EVIDENCE_MVP_CLOSURE.md).

All documents used are **SYNTHETIC**. Nothing here measures accuracy on real documents.

Related: [`EVIDENCE_MANUAL_TESTING_GUIDE.md`](EVIDENCE_MANUAL_TESTING_GUIDE.md) · [`EVIDENCE_TEST_MATRIX.md`](EVIDENCE_TEST_MATRIX.md) · [`EVIDENCE_MVP_CLOSURE.md`](EVIDENCE_MVP_CLOSURE.md) · Stage 05: [`INTERPRETATION_IMPLEMENTATION.md`](INTERPRETATION_IMPLEMENTATION.md)

---

## 1. Purpose and boundaries

Stage 06 makes every candidate value **traceable and comparison-ready**: it takes the references that Extraction produced (and Interpretation preserved), checks them against Reading, binds them to the exact source file, gives each candidate a deterministic **evidence id**, and shows the validated locations on the page.

Evidence validity here is **structural / contextual support for a source location**. It is never business truth.

Stage 06 does **not**: decide matches, create discrepancy findings, run business rules, approve anything, replace human review, change an extracted or interpreted value, invent a missing reference, infer absent evidence, re-extract text, or compare documents. **Stage 07 (Output) and any comparison engine are not implemented.**

## 2. What existed before Stage 06 (repository audit, 2026-11-29)

| Item | State before |
|---|---|
| `ragab_nlp/evidence/` and `ragab_nlp/output/` | empty folders; no Evidence specification |
| References | Extraction gave every extracted value a reference (document id, page, block orders, block number, quote, box, `location_precision: block`, method); Interpretation copied them unchanged. All **153** references on the six demo PDFs were found valid when checked by hand (block exists, box equal to the Reading block, quote in the block text, box inside the page) |
| Version / digest | `document_version` was `null` everywhere. Intake recorded `content_sha256`; Reading carried it as `intake_content_sha256`; Extraction and Interpretation did **not** carry it. A dataset document's id is address-based, so the id alone cannot detect a changed file |
| Approved requirement | `config/record_requirements.json` → `evidence_reference`: document reference, document version, page required; quote and location optional; an explicit "location unavailable" marker allowed; coordinates never invented; the reference must lead to the same value in the same version |
| Rendering | `evaluation/manual_review/inspect_document.py` drew **every block by region**, not per-field evidence |
| `manual_review_output/` | ~20 folders made by `inspect_document.py` (+ `synthetic_pdfs/`, `track_b_demo/`), dated 2026-11-23, made with the **rule-based** classifier (before the ML primary). Stale; **not reused and not modified** |
| Still open | OI-14 (coordinate convention between text layer and OCR), OI-25 (rotated pages: boxes in unrotated space), OI-01 (Ragab–Asmaa contract) |

## 3. Flow

```
PDF (local)
  -> Intake        file validation only (intake_stage.validate_pdf_bytes): size, %PDF header, opens, pages, SHA-256
  -> Reading       pages, blocks (order, bbox, text), tables; carries intake_content_sha256
  -> Understanding ACTIVE ML classifier tfidf-logreg-378bf20cb5e6, threshold 0.26 (missing model = error, no fallback)
  -> Extraction    raw values + source references
  -> Interpretation typed candidates; references copied unchanged
  -> EVIDENCE      inputs: Interpretation + Reading + Extraction (+ the PDF, optional)
                   output: evidence records, ids, index, summary; visual report; annotated PDF copy
```

Evidence **does not re-run** earlier stages and **does not read the PDF's text**. The PDF (if given) is only re-hashed and drawn on.

## 4. Source identity and "version" (decision E1)

| Name | Meaning in the MVP |
|---|---|
| `source_digest` | SHA-256 of the exact original PDF bytes (recorded by Intake, carried by Reading) |
| `evidence_source_version` | `sha256:<digest>` — the content-based version token of this standalone MVP |
| `application_document_version` | the version assigned by the application; **`null`** (unavailable). Never invented |

* Every record carries all three. The digest is **not** presented as a business document-versioning system.
* If the bytes change, the digest changes: evidence built for the old file **fails source-identity validation (EV-02) for the new file** and is never migrated. All evidence ids change too (they contain the digest).
* A future backend-assigned version can be passed (`application_document_version=`) and sits **beside** the digest; EV-03 then checks that references name the same version. Existing ids do not depend on it.

## 5. Output shape

```
{ "stage": "evidence", "version": "0.1", "rules_version": "ev-0.1.0",
  "status": "evidenced" | "not_evidenced" | "rejected_inputs", "reason": ...,
  "document_id", "source",
  "source_identity": { document_id, source_digest{algorithm,value,origin}, evidence_source_version,
                       application_document_version(null), source_file_check{status,file,computed_sha256} },
  "input_consistency": [ IC-1 same document in all three inputs, IC-2 digest present, IC-3 PDF re-hash ],
  "document_identity": { document_type, type_source, type_status },
  "records": [ ... ], "index": { evidence_id: {...} }, "summary": {...}, "semantics": {...}, "notes": [...] }
```

One **record** per header field, per field line (instance) and per item cell:

```
{ "evidence_id": "ev_f341fb37b3277804",
  "target": { kind: header_field | header_field_instance | item_cell, field_id, path: "header/total_value"
              (cells: "item/<table>/<row>/<column>", plus table_id, row_id, column_id, column_label) },
  "document": { document_id, source_digest, evidence_source_version, application_document_version },
  "candidate": { raw_value, extraction_state, interpreted_value, interpreted_type, interpretation_status, unit, alternatives, interpretation_reason },
  "value_status": { extraction_state, interpretation_status },        <- the VALUE
  "evidence_status": "location_verified",                              <- the LOCATION (separate)
  "location_precision": "block" | "none",
  "references": [ { reference_id, as_given{...unchanged...}, reference_status, checks[ {check,result,detail} ] } ],
  "reference_ids": [...distinct...], "record_checks": [ EV-14, EV-15, EV-16 ],
  "provenance": { extraction{stage_version,config_version,location_methods}, interpretation{stage_version,rules_version,rule_id}, reading{reader}, evidence{stage_version,rules_version} },
  "page_context": {...}  (only for an item cell with no reference; context, NOT evidence) }
```

Real example (demo B, `total_value`): raw `£720.60` → interpreted `720.60` (rule INT-A1), `evidence_status: location_verified`, block 31 of page 1, 13 checks passed.

## 6. Validation checks

Each reference gets these checks; each result is `pass`, `fail`, `unavailable` (could not be checked) or `not_applicable`.

| Id | Check | `fail` when | `unavailable` when |
|---|---|---|---|
| EV-01 | document identity | reference names no / another document id | — |
| EV-02 | source digest | PDF given has another SHA-256 than the recorded digest | no valid digest recorded |
| EV-03 | version | reference names a version ≠ the application version | an application version exists but the reference names none |
| EV-04 | page exists | page not an integer in 1..page_count | — |
| EV-05 | text-layer page | — | page not `text_readable`, or text source not the text layer (OI-14) |
| EV-06 | block exists | cited block missing / not a text block / `block_no` disagrees | page missing |
| EV-07 | box in page | not four finite numbers, x0≥x1, y0≥y1, or outside the page (±0.5 pt) | no box (explicit "location unavailable") |
| EV-08 | box = block box | box ≠ the (union of the) Reading block box(es) (±0.01 pt) | no box / blocks unresolved |
| EV-09 | quote traceable | quote not in the cited block text (exact, then white-space collapsed) | no quote (optional) |
| EV-10 | precision label | — | `location_precision` other than `block`: nothing finer can be verified |
| EV-11 | rotation | — | page rotation ≠ 0 (OI-25) |
| EV-12 | single block | — | reference cites several blocks (only the union is verified) |
| EV-13 | candidate vs quote | quote does not contain the candidate's raw value | — |

Record-level checks:

| Id | Check | `fail` when |
|---|---|---|
| EV-14 | extraction consistency | raw value or extraction state differs from Extraction's, or the target is absent from Extraction |
| EV-15 | reference preserved | Interpretation's reference list ≠ Extraction's (altered, added, removed) |
| EV-16 | table identity (cells) | row / column not in Extraction, table or page differs, or the cell's reference page ≠ its row's page |

Input consistency: **IC-1** the three inputs name the same document (otherwise `rejected_inputs`, no records); **IC-2** a valid digest is present; **IC-3** the PDF file's SHA-256 equals it.

## 7. Evidence status (decision E3)

| Status | Meaning |
|---|---|
| `location_verified` | every applicable check passed; block-level; **location support only** |
| `location_partially_verified` | nothing failed, something could not be checked (scanned/OCR page, rotated page, no quote/box, precision ≠ block, several blocks, no digest) |
| `invalid_reference` | at least one check failed (also: a record-level check failed) |
| `missing_evidence` | the value state needs evidence (extracted / ambiguous / unreadable) but no reference exists |
| `not_required` | state `not_present` / `not_applicable`, no reference |
| `not_available` | state `not_processed_failed`, or the document was refused |

Precedence: with references → the worst reference status (`invalid_reference` > `location_partially_verified` > `location_verified`); a record-level failure always gives `invalid_reference`. Without references → by extraction state. There is **no bare `verified`** status: a found quote only ever gives `location_verified`.

**Value status and evidence status are separate.** An ambiguous value can have a valid location (`ambiguous / location_verified`, e.g. a bare `£`) and is never shown as confirmed.

Document-level: `evidenced`; `not_evidenced` (Interpretation refused — type unresolved/unsupported — or Reading unavailable: no records, empty index); `rejected_inputs` (IC-1 failed).

## 8. Identity, duplicates, conflicts

* `reference_id = ref_ + 16 hex of SHA-256(scheme, source_digest, document_id, page, block_orders, block_no, box rounded to 3 decimals, quote)`. Identical references — including duplicate entries inside one field — **share** it; the duplicates are **preserved** in `references`.
* `evidence_id = ev_ + 16 hex of SHA-256(scheme, source_digest, document_id, target path, distinct reference ids)`. No timestamp, no status, no value: it names *where* and *which file*, not an opinion about the value. Two fields in the same block get different ids. A different digest gives entirely different ids.
* **Conflicting candidates** (several lines of one field, e.g. two tax amounts) are separate records (`header/tax_amount#0`, `#1`); no record "selects" one.
* The output has **no timestamps**: identical input gives byte-identical output.

## 9. Comparison-ready contract (what Stage 07 / a future comparison can rely on)

* A comparison references each side by **evidence id**. `result["index"][evidence_id]` gives: `document_id`, `source_digest`, `evidence_source_version`, `target_path`, `kind`, `pages`, `reference_ids`, `evidence_status`, `location_precision`, `interpretation_status` and the position of the full record.
* `resolve(result, evidence_id, expected_source_digest=…, expected_document_id=…)` returns the record only if the caller's expected digest/document matches; otherwise `version_mismatch` / `document_mismatch` and **no record**. Evidence never silently switches to a newer version.
* **Separate things** (never merged in one object): the *candidate* (`candidate`, `value_status`), the *evidence* (`references`, `evidence_status`), the *human-reviewed value* (not implemented; the shape is only described in `record_requirements.json`) and any *finding* (not implemented).
* No cross-document matching exists in Stage 06.

## 10. Visual inspection (decision E5)

`evidence/evidence_render.py` reuses the technique of `inspect_document.py` (PyMuPDF, boxes scaled by dpi/72, page drawn in memory or on a **copy**, no overlay on rotated or non-text-layer pages) but is driven by the **per-field references**. The six-stage runner also calls `inspect_document.build_html` and `write_overlay_pngs` **unchanged** for the Understanding visuals. `inspect_document.py` itself was not modified.

* `write_annotated_pdf` → `<name>_evidence_annotated.pdf`: the original pages + boxes + one legend page. Green = `location_verified`, orange = `location_partially_verified`. Label = field name; a trailing `?` marks a value that is not confirmed (ambiguous); a box is dashed only when **every** value in it is unconfirmed.
* `build_html_report` → `evidence_report.html`: page images with the same boxes, then one row per record (raw value, interpreted value, value status, evidence status, source page/block/box, evidence id, failed/unavailable checks, all checks).
* **Never drawn**: `invalid_reference`, `missing_evidence`, `not_required`, `not_available`.
* **Refused**: if the PDF's SHA-256 differs from the evidence's source digest, no highlight and no annotated file are produced (the HTML shows only a banner and the table).
* The output is always a **new file**; passing the original path as the output raises an error. The original PDF is never modified (tested byte-for-byte).
* Boxes are **block-level**: the whole text block holding the value (an item row's block spans the whole row). They are labelled so; no word or cell boxes are fabricated.
* A visual report is a **review aid, not authoritative evidence**.

## 11. Files

**Created**

| File | Role |
|---|---|
| `ragab_nlp/evidence/evidence_stage.py` | the stage: `build_evidence`, `check_reference`, `resolve`, `run_chain`, CLI |
| `ragab_nlp/evidence/evidence_render.py` | annotated PDF copies, HTML report, per-stage box builders |
| `ragab_nlp/config/evidence_rules.json` | statuses, check ids, tolerances, id scheme, owner decisions E1–E7, "not implemented" list |
| `ragab_nlp/tests/evidence/` | `evidence_fixtures.py`, `test_evidence_core.py` (61), `test_evidence_render.py` (12), `test_evidence_integration_ml.py` (35) |
| `ragab_nlp/evaluation/manual_review/run_evidence_demo.py` | 37 scenarios with real checks |
| `ragab_nlp/evaluation/manual_review/run_six_stage_walkthrough.py` | one PDF through all six stages + combined report |
| `ragab_nlp/EVIDENCE_*.md` (4 files) | this document, manual guide, test matrix, closure |

**Modified**: `ragab_nlp/config/manifest.json` and `ragab_nlp/README.md` (Stage 06 entries only), `ragab_nlp/INTERPRETATION_MVP_CLOSURE.md` (one dated owner-reported note). **Not modified**: Intake, Reading, Understanding, Extraction, Interpretation code, the active ML model, `documentation/`, datasets, sample PDFs, `inspect_document.py`, `manual_review_output/`.

## 12. Command line

```
python ragab_nlp/evidence/evidence_stage.py --pdf <pdf> --summary [--out evidence.json] [--report-dir <folder>]
python ragab_nlp/evidence/evidence_stage.py --reading-json R --extraction-json E --interpretation-json I [--source-pdf <pdf>] [--application-version V] [--report-dir <folder>] [--summary] [--out ...]
```

Exit codes: `0` evidenced (invalid references are *reported*, they are not a program failure); `1` not_evidenced / rejected_inputs; `2` error (missing ML model — no rules fallback —, unreadable or wrong-kind JSON, bad arguments). JSON files are read with `utf-8-sig` and may hold a list with one result.

## 13. Limitations (honest list)

1. **Block-level only.** No line, word or cell boxes; an item row's cells all share the row's block box.
2. **Ambiguous item cells have no reference** (Extraction 0.1 limit): `missing_evidence`, with page context only.
3. **Scanned / OCR pages** are at most `location_partially_verified` (OI-14); no OCR output was ever seen by this project. **Rotated pages**: boxes are in unrotated space (OI-25): partially verified, nothing drawn.
4. **`application_document_version` is not supplied.** The digest is a content token, not a business versioning system. A dataset document's id is address-based; only the digest detects a changed file, and only when the PDF is offered for re-hashing (otherwise the binding rests on the digest carried by Reading).
5. The statuses, checks, tolerances and id scheme are **proposals** built on decisions E1–E7; they have not been independently reviewed (manifest OI-30).
6. Synthetic data only; no real trade document; nothing about real-world accuracy.
7. `evaluation/results/evidence_demo/` and `six_stage_walkthrough/` are generated by the runners and can be regenerated; the `manual_review_output/` files remain stale (pre-ML) and are not used.
8. Stage 03's own command line exits `0` for an unresolved document (existing behaviour, unchanged); Stages 04–06 exit `1`.
