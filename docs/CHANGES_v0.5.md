# Changes from v0.4 to v0.5 — evaluation report

**The OCR did not change.** No change to the engine, preprocessing, quality flags, `low_confidence` rule, response
schema or handoff interface. The reports in `reports/` were regenerated from the same saved OCR responses (`--rescore`);
every v0.4 figure is reproduced exactly (test: CER 2.53%, WER 9.25% / 8.62%, detection P 85.75% / R 66.77%, critical
values 84.29%).

## New

| What | Where |
|---|---|
| Terminal report in the style of a classification report: dataset, overall metrics with numerator / denominator / unit, detection, critical fields, warning confusion matrix, by document type, by image condition, by detected quality flag, character confusion, reliability, and a "Not available" section with reasons | `evaluation/report_model.py` |
| Report files per run in `reports/<source>-<split>/`: JSON, Markdown, HTML (self-contained, charts embedded), TXT, character confusion CSV and matrix CSV, per-document CSV, charts | `evaluation/report_files.py` |
| Character alignment and confusion analysis (substitutions, deletions, insertions; look-alike pairs such as O/0, I/1, S/5, B/8) | `evaluation/confusion.py` |
| New metrics: character accuracy, exact page accuracy, critical-value CER, fragmented strings, success / failure rate split into expected and unexpected, skipped documents | `metrics.py`, `fields.py`, `detection.py`, `run.py` |
| Groupings by document type (discovered from metadata), damage condition, and pipeline-detected quality flag | `run.py` |
| Real-document support: manifest field `source`; pages without ground truth are counted for time and failures only | `run.py` |
| Documents that cannot be scored are reported as skipped with a reason instead of stopping the run | `run.py` |

## CLI

```
python -m globiq_ocr.cli evaluate --data PATH --split validation|dev|test|all [--source synthetic|real]
                                  [--report reports] [--rescore] [--format table|json] [--no-charts]
```

- `--split validation` is a new name for `dev` (families 1–3, the tuning split). Existing names still work.
- **Changed default output:** the command now prints the report tables. The previous one-line JSON summary is
  `--format json`. All previous files (`ocr_eval_<split>.json/.md`, `ocr_scores_<split>.json`) are still written.
- `--source real` writes its previous-format files with a `_real` suffix so it never overwrites synthetic results.
- Charts need matplotlib, which is optional (`pip install matplotlib`). Without it the reports are complete, minus the
  images.

## Fixed while doing this

- `--rescore` used to run the OCR again for any document missing from the saved scores file; it now only re-scores
  saved responses and reports the rest as skipped.
- The dev/test leakage check crashed on manifest entries without generator metadata (real documents).
- A missing saved-scores file no longer stops `--rescore`; timings are then reported as not available.

## Tests

143 tests (126 in v0.4; 17 new): character alignment and confusion, character accuracy, exact pages, critical CER,
fragmented boxes, console encoding fallback, and an end-to-end CLI test on a hand-built dataset covering document-type
and image-quality grouping, failed pages, missing ground truth, skipped documents, real documents, an empty selection,
the `validation` alias, `--format json`, and every report file.
