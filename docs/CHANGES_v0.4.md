# Changes from v0.3 to v0.4

Two pieces of work: the component now runs and is tested on Windows, and the evaluation metrics were audited and
corrected. **The OCR itself did not change.** The engine, Tesseract configuration, preprocessing, quality flags and
`low_confidence` rule are identical to v0.3, so every OCR output is the same. Only the way it is measured and reported
changed.

## 1. Windows support

| Change | Where | Why |
|---|---|---|
| Fonts used by the test-document generator are bundled in `fonts/` (DejaVu, Liberation, Carlito, Caladea, FreeFont), with their licences and a SHA-256 manifest | `fonts/`, `evaluation/generator.py` | The generator used Linux system font paths. Bundling makes the generated documents identical on Windows and Linux. |
| Font and Tesseract-data paths resolved in one place: `TESSDATA_PREFIX` first, then the OS default | `platform_paths.py`, `engines/tesseract.py` | Paths were hard-coded for Linux |
| Tests use the bundled fonts; the POSIX file-permission test is skipped on Windows | `tests/` | Windows does not enforce POSIX modes |
| The evaluation runner no longer imports the POSIX-only `resource` module unconditionally; peak memory is reported as "not measured" on Windows | `evaluation/run.py` | `evaluate` failed on Windows |
| New test: bundled fonts match `fonts/SHA256SUMS`, and the generator uses only bundled fonts | `tests/test_fonts.py` | Guards the determinism above |

## 2. Evaluation metrics corrected

Full definitions and a before/after table: `docs/EVALUATION_METRICS.md`.

| Problem in v0.3 | Fix |
|---|---|
| Box "IoU ≥ 0.5: 100%" was computed only over lines holding exactly one printed string. Merged lines and missed strings were left out. | New `evaluation/detection.py`: one-to-one greedy matching at IoU ≥ 0.5, with precision, recall, F1, IoU statistics, coverage, and a count of every unmatched string and box by cause (merged, duplicate, partial, spurious, missed). Test-split recall is 66.8%, not 100%. The old figure is still reported, labelled as not a detection accuracy. |
| Line CER denominator left out the spaces between strings that the numerator could count | Consistent denominator (whitespace collapsed on both sides) plus a whitespace-free variant. The legacy figure is still reported. |
| Reading-order CER/WER were averaged from per-page rates | Summed from counts |
| WER mixed tokenization artefacts (e.g. `EXPORTER:` vs `EXPORTER .`) with real errors | Raw WER kept; normalized WER added, with its four operations published. Digits, separators, currency and case are never normalized. |
| No field-level evaluation | New `evaluation/fields.py`: exact transcription of every critical printed value (identifiers, amounts, quantities, dates, currency) against the generator truth. Missing and hidden values stay in the denominator. |
| Warning metrics had no TN, F1 or false-negative rate | Full confusion matrix at line level and field-value level |
| Percentages printed without numerators, denominators or units; two different `crop_edge` metrics shown side by side | New `evaluation/report.py`: every rate as `x% (n / N)` with its unit; page flags (pages) and line warnings (wrong lines) kept apart |
| Timing "p95" was over per-document averages and unlabelled | Labelled as per-document, nearest-rank p95, page-weighted mean added, timed section described, hardware recorded on fresh runs |
| Dev/test independence not checked | New `evaluation/leakage.py`: report-only overlap check. The dataset was not changed. |
| Report did not say clearly that all data is synthetic | A synthetic-data banner and a limitations section in every report |

Existing JSON keys and the CLI output are unchanged, so older scripts keep working. New keys were added beside them.

## 3. Tests

76 tests in v0.3 → 126 in v0.4 (50 new). None of the existing tests was edited for the metric work. The new tests use
small hand-computed examples and cover empty inputs, completely wrong output, missing, extra, merged, duplicate and
partially overlapping boxes, whitespace and punctuation, O vs 0, missing decimal separators, wrong currency symbols
and missing critical fields.

## 4. Reports

`reports/ocr_eval_{dev,test}.{md,json}` were regenerated from the saved v0.3 OCR responses (`--rescore`), so they
describe exactly the same OCR output as before, measured correctly.

## 5. Other

- `pyproject.toml`: version 0.4.0; dependencies now match what the code imports (removed `pdfplumber`, `pydantic`,
  `pypdf`); evaluation and development dependencies listed as extras.
