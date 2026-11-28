# Changes in v1.0 — real-world validation infrastructure

Branch `feat/v1.0-real-world-eval`, tag `v1.0-real-world-eval`. Results: `docs/REAL_WORLD_EVALUATION_RESULTS.md`.
Readiness: `docs/PRODUCTION_READINESS.md`.

**v1.0 changes no OCR and no review behaviour.**

- `src/globiq_ocr` outside the new `realworld/` package is byte-for-byte as at `v0.9-critical-reliability`:
  preprocessing, passes, line building, flags, the handoff 0.1 response, `field_validation` and `config.py`
  (`git diff v0.9-critical-reliability -- src/globiq_ocr ':!src/globiq_ocr/realworld'` is empty).
- Fresh OCR on 132 synthetic documents gave responses identical to v0.9's saved ones (6,479/6,479 blocks).
- The specification says not to change OCR behaviour before a real-world baseline exists, and no real documents
  with ground truth were available. So v1.0 builds and checks the means to measure, and reports real-world
  validation as pending.

## Change report

Each change below says why it was needed. Commits in order: `459eff4`, `aa4966e`, `72f6ec8`, `9e98eeb`, `41cdd9a`,
`84d9c40`, `5fee65b`, plus documentation.

### 1. Dataset registration with untouchable originals (Stage 1, `realworld/dataset.py`)

| | |
|---|---|
| Need | Spec §3: support scanned and digital PDFs, photos and multi-page images. Keep originals, ground truth, predictions, results and error analysis apart. Never modify originals |
| What | `init` / `add`. Each original is copied read-only, with its SHA-256 recorded in `dataset.json` and checked before every run. Pages are rendered once (PDF at a chosen DPI; images keep their pixels and DPI). Each document gets type, split (`dev` / `heldout`), language and quality tags. The dataset carries `source: real` or `synthetic` |
| Risk | None to OCR. A changed original stops the run instead of being evaluated silently |

### 2. Ground-truth format `globiq_gt/1.0` (Stage 1, `realworld/ground_truth.py`, `docs/ground_truth.schema.json`)

| | |
|---|---|
| Need | Spec §4: per value, record document, page, field, exact text, box, type, language, unit and decimals. Cover the 13 critical fields. Ground truth must be what is visible, never OCR output |
| What | Lines in reading order, with `visible` or `unreadable` status. Fields with `visible` / `unreadable` / `not_present` / `ambiguous` status (the team's requested-fields guide), rows and tables, unit, decimals as printed. `draft` / `verified` annotation with a verifier. A validator reports every problem and never guesses. A JSON Schema is provided for annotation tools |
| Risk | Annotation effort. The guide limits it: boxes may be loose, and lines are optional on a page |

### 3. Evaluation runner (Stage 2, `realworld/evaluate.py`)

| | |
|---|---|
| Need | Spec §5: CER, WER, exact lines, box P/R/F1, critical exact, per field, warning precision and recall, silent errors, correct values sent to review, incorrect values not sent to review. Break down by document type, field, quality, language and preprocessing. Spec §9: reproducibility |
| What | Requests use handoff 0.1 with opaque ids. Text and box metrics reuse the v0.9 `score_page`. Each value is located by its box, and read by alignment with its annotated line or as the nearest substring. Review decisions come from OCR-derived context only: column readings, unit, line arithmetic, separator inferred from the OCR text. Rates carry 95% intervals, plus a document-level bootstrap with a fixed seed. Each run records commit, dirty flag, configuration, dataset name, version and hashes, date, seed and versions. Held-out runs are logged |
| Risk | The evaluator could score differently from the v0.9 evaluator. Checked in change 7 |

### 4. Critical error classification (Stage 3, `realworld/errors.py`)

| | |
|---|---|
| Need | Spec §6: classify missing decimals, wrong digits, look-alikes, missing and extra characters, currency, dates, merged cells, reading order, missing short numbers, boxes and fragmentation. For each error, record GT, raw OCR, type, document, page, confidence, pass, validation detected, sent to review. Never fix |
| What | 17 categories. One record per critical error in `critical_errors.csv` and `.md`, including a `silent` flag. "Validation detected" counts validation reasons only; OCR-evidence reasons such as low confidence or a blurry page do not count |

### 5. Reports, comparison and command line (Stage 3, `realworld/report.py`, `compare.py`, `__main__.py`)

| | |
|---|---|
| Need | Spec §7: a v0.9 versus new table separating transcription from review. Spec §8: review-workflow metrics with the reasons for each decision |
| What | `evaluation.md` contains: run record, data, text metrics, critical fields, per field, the four breakdowns, review workflow (documents and fields needing review, false-positive review rate, escapes, accepted readings of unreadable values) and why values went to review. `fields.csv` has one row per value. `compare` produces two tables (transcription; validation and review) with differences, lists every value whose reading changed, and warns when datasets, annotations or sources differ. Commands: `python -m globiq_ocr.realworld init / add / validate / evaluate / compare / selfcheck` |

### 6. Synthetic self-check (Stage 4, `realworld/synthetic_check.py`)

| | |
|---|---|
| Need | With no real data, the tooling still has to be shown to measure correctly. The specification forbids fabricating real results, so the check must be labelled |
| What | Converts generated documents into the real format: lossless TIFF originals, and generator truth as annotations, with stamp-covered or cut values marked `unreadable`. Scores the saved v0.9 responses and compares value by value with the synthetic evaluator. Checks fresh OCR against the saved responses. The dataset is `source: synthetic`, its annotator is "not a person", and every report carries a banner |

### 7. Evaluator fixes found by the self-check (Stage 4)

Each was found before any result was recorded. None changes OCR or review behaviour.

| Fix | Why |
|---|---|
| No language hint in requests by default (`--language-hint` to opt in) | Production requests carry none, so OCR uses English + French. Sending the annotated `en` made OCR English-only: a different system from the one being evaluated |
| Reading order = order of the annotated lines | Ordering by x position read values from the wrong part of upside-down lines (86 values on held-out 3), and broke WER on rotated, skewed and photographed pages (27% instead of 4.7%) |
| `unreadable` lines | Text under stamps and cut edges needs a form that neither credits nor penalises OCR text over it, as in the synthetic evaluation |
| Review context includes cells annotated unreadable | In production nobody knows which cells a person could read; excluding them let the ground truth change the decision inputs |
| Pages without visible text left out of text metrics | Their OCR text was counted as errors with nothing to compare against |

### 8. Smaller additions

- Error category `broken_reading_order`.
- A row in the review-workflow table for accepted readings of unreadable values, so that escape route is not
  hidden.
- A validator warning when the annotator verified their own work.
- Quality tags `noise` and `cropped`.
- `tools/hidden_values_analysis.py`: a synthetic analysis of readings of values a person could not read, and of
  two candidate review rules. Analysis only.

## Unchanged

- OCR pipeline, thresholds and switches.
- The handoff 0.1 response, and `ocr_trace.json`.
- `field_validation` (`review()`, `FieldContext`, consistency).
- `python -m globiq_ocr.cli` commands, including `evaluate --source real`.
- The synthetic generator and datasets.
- Dependencies (`jsonschema` is used only by an optional test, which is skipped when it is not installed).

## Tests

451 pass, up from 372 in v0.9: 79 new for the real-document workflow. Coverage by area is in
`REAL_WORLD_EVALUATION_RESULTS.md`.
