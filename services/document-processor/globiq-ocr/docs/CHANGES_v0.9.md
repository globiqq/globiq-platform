# Changes in v0.9 — critical reliability

Branch `feat/v0.9-critical-reliability`, tag `v0.9-critical-reliability` (frozen configuration: `v0.9-frozen-config`).
Results: `docs/RELIABILITY_RESULTS_v0.9.md`. Readiness: `docs/PRODUCTION_READINESS.md`.

v0.9 is an incremental upgrade of v0.8. The handoff 0.1 response format, the raw OCR text behaviour and every v0.8
switch are unchanged; v0.8 OCR behaviour is restored with `Thresholds(fill_min_confident_chars=1)`, and v0.8 review
decisions (except measures with a unit) by calling `review()` without `context`.

## Change report

### 1. Number precision from document and column context (Stage 1)

| | |
|---|---|
| Problem | 15 of the 17 silent errors on the v0.8 held-out split: volumes printed `1.68`, read `168`, auto-accepted |
| Root cause | `168` is a valid measure. Measures had no expected precision, and `review()` saw each value alone |
| Files | new `field_validation/context.py`; `field_validation/review.py`; `evaluation/review_eval.py`, `evaluation/fields.py` |
| Solution | `review(..., context=FieldContext(unit, decimals, expected_format, column_values, document_values))`. A declared format (decimals or a mask such as `#,##0.00`) makes a value without it invalid. When ≥ 2 other values of the column (≥ 75% of the readable ones, same unit) share a precision and this value differs, it needs review (`decimals_differ_from_column`); the document's values are used when the column is too small. A measure with a unit and no convention evidence, read as an integer, needs review (`decimal_convention_unknown`). Ambiguous neighbours are not evidence. The value is never changed, no decimal point is ever suggested, magnitude is never used. `Review` reports `expected_format` (decimals, source, unit, support, observed decimals) and `ocr_pass`. |
| Expected benefit | Lost decimal points in volumes and weights reach review instead of the consumer |
| Regression risk | Correct integer measures with a unit and no evidence go to review. Quantities (no unit) are exempt: the first version sent 2 correct quantities to review, which the decision diff caught. |
| Measured (same OCR output, every critical value through v0.8 and v0.9 review) | Dev: 0 decisions changed. Old test: 3 changed, all wrong CBM values now in review; 0 amount / quantity / price / total / package-count decisions changed |

### 2. Cross-field arithmetic (Stage 2)

| | |
|---|---|
| Problem | Remaining silent errors: confident digit misreads in quantities (`5,571` → `5,971`) |
| Root cause | A well-formed misread passes every single-value check |
| Files | new `field_validation/consistency.py`; `context.py` (`consistency_reasons`); `review.py`; evaluation |
| Solution | `line_item_checks`: quantity × unit price = amount at the amount's precision (± one unit in the last place). `total_check`: line amounts add up to the total. A mismatch sends every value of the failing line (or the total) to review; nothing is recomputed into a value; lines with a missing, unreadable or ambiguous value are not checked. The evaluation checks a total only when every line amount of the page was read. |
| Expected benefit | Digit misreads in invoice lines are caught when the line no longer adds up |
| Regression risk | Correct values on a line with one wrong value go to review; real documents with line discounts or tax in the total will mismatch (to review, the safe side) |
| Measured | Old test: silent errors 5 → 0 (with Stage 1). Correct amount / quantity / price / total values newly in review: 9 on dev, 9 on old test; every mismatch was on a document with a really wrong or missing value |
| Not done | Package / weight / volume column totals: the synthetic printed totals are random, so the check cannot be evaluated here |

### 3. Review-reason attribution (Stage 3)

| | |
|---|---|
| Problem | Warning precision 26.6%: where does the review burden come from? |
| Root cause (measured) | The blurry-page rule is the only reason for 89% (dev) / 71% (old test) of the correct values in review, and the only reason for 2 / 3 wrong ones. No line-level signal separates those wrong values |
| Files | `evaluation/review_eval.py`, `evaluation/fields.py`, `evaluation/report_model.py` |
| Solution | The report shows, per reason, the wrong and correct values it sent to review and the values it alone sent. No policy change: removing the blurry-page rule would let its wrong values through |
| Regression risk | None (evaluation only) |

### 4. Sharpening and fill control (Stage 4, with a follow-up)

| | |
|---|---|
| Problem | On Ragab's photographed samples v0.8 returned 112 / 188 / 262 blocks: fragments from dark borders and textures |
| Root cause | The sharpened reading was primary on every blurry page; the fill step added any line with one confident word, even a single character |
| Files | `page_ocr.py` (`choose_passes`, `_fill_evidence`, `assemble_blocks`), `config.py`, `handoff.py`, `cli.py` |
| Solution (default on) | `fill_min_confident_chars = 3`: a line from another pass needs 3 confident letters or digits, **or** must be a number read with confidence (any length). Isolated letters and marks (`a`, `ie`, `T4`, `1’`) are no longer added. Each block records its pass (`Block.source_pass`); `run --trace` writes `ocr_trace.json` (block id → pass, no text) beside the unchanged response. |
| Solution (available, off) | `sharpen_gate`: the sharpened reading is primary only if it reads more confident characters than the v0.7 choice between A and B. `fill_require_agreement`: a filled line must be read alike by two passes. |
| Why two switches are off | Measured on dev: the gate lowered exact reading of unit prices (97.9% → 97.0%), quantities (97.4% → 96.8%) and amounts (99.9% → 99.6%) on blurred pages; the agreement rule lost real lines (line CER 1.20% → 1.42%). Both protect against fragments on real photographs, which cannot be measured without labelled real photos. |
| Follow-up | The first version (gate on, 3-character rule without the number exception) was frozen and run. Per-value reading diffs showed it cost real readings: package counts and quantities `4`, `26` became missing (dev: 26 → 35 missing package counts; held-out: 13 values right → missing), plus the gate losses above. Both were corrected before the final runs; held-out 2 had been seen with the first version, so a held-out 3 was built for the final independent check. |
| Expected benefit | Fewer fragment blocks (dev: spurious blocks 198 → 193) with Amount, Quantity, package count, CBM readings identical to v0.8 on dev |
| Regression risk | Fragments made of digits only can still be filled; with the gate off, the fragment problem on photographed pages is only reduced (Ragab's samples: see the results) |

### 5. Traceability (Stage 5)

`review_block_value(..., trace=ocr_trace)` records the block's OCR pass. Every review result carries raw value,
extracted value, validation status, all reasons, expected format, confidence, source box, page and OCR pass.
`evaluate --build DIR --split holdout --seeds 21,22,23` builds a fresh held-out set.

## Dependencies

None added.
