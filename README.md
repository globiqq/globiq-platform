# Globiq OCR component

**Version 1.0** · OCR only · handoff interface 0.1 · offline, CPU only · Windows and Linux

> v1.0 adds a real-document evaluation workflow. OCR and review behaviour are unchanged from v0.9.
> **Real-world validation is pending:** no real document with verified ground truth has been evaluated yet.

Reads the text on page images for the Globiq Document Agent and returns it in Ragab's handoff format
(`ocr_response/0.1`). For each requested page it returns:

- the text exactly as read, as line blocks, in reading order;
- each line's box in the original image's pixels (origin top-left);
- Tesseract's own confidence and a `low_confidence` warning;
- image-quality flags (`rotated`, `skewed`, `blurry`, `low_contrast`, `cropped_edge`, `occluded`, `unreadable_region`);
- a page status (`text_found`, `no_text_found`, `failed`).

It makes no network connections. It does not classify documents, extract fields, normalize values or infer tables;
those belong to Ragab's side (NLP / integration).

> **New to the project?** Read [`HANDOFF.md`](HANDOFF.md) first: current status, how to verify your setup, and the
> prioritized list of open work.

## Documentation

| Document | Read it for |
|---|---|
| [`HANDOFF.md`](HANDOFF.md) | Status, verification checklist, open work, rules of the project |
| [`docs/Asmaa_OCR_CV_Spec.md`](docs/Asmaa_OCR_CV_Spec.md) | Design, decisions, interface details, measured results, limitations |
| [`docs/EVALUATION_METRICS.md`](docs/EVALUATION_METRICS.md) | Exact definition, unit and denominator of every metric |
| [`docs/FIELD_VALIDATION.md`](docs/FIELD_VALIDATION.md) | Field-type validation of critical values for the NLP side: API, rules, measured effect |
| [`docs/LOW_CONFIDENCE.md`](docs/LOW_CONFIDENCE.md) | The `low_confidence` rule: checks, evidence, results, risks on real documents |
| [`docs/REVIEW_DECISIONS.md`](docs/REVIEW_DECISIONS.md) | `review()`: accepted / needs review / rejected for critical values, and how the policy was chosen |
| [`docs/PRODUCTION_READINESS.md`](docs/PRODUCTION_READINESS.md) | Readiness for controlled testing, human-reviewed processing and unattended production: evidence, risks, failure scenarios, recommendation |
| [`docs/REAL_WORLD_DATASET_GUIDE.md`](docs/REAL_WORLD_DATASET_GUIDE.md) | How to collect, register, annotate and evaluate real trade documents; split rules; reproducibility |
| [`docs/GROUND_TRUTH_SCHEMA.md`](docs/GROUND_TRUTH_SCHEMA.md) | The annotation format `globiq_gt/1.0` (with [`ground_truth.schema.json`](docs/ground_truth.schema.json)) |
| [`docs/REAL_WORLD_EVALUATION_RESULTS.md`](docs/REAL_WORLD_EVALUATION_RESULTS.md) | v1.0 results: real-world validation pending; tooling checks on synthetic data; v0.9 vs v1.0 |
| [`docs/CRITICAL_ERROR_ANALYSIS.md`](docs/CRITICAL_ERROR_ANALYSIS.md) | Error classification, per-error records, the most dangerous remaining silent errors |
| [`docs/RELIABILITY_RESULTS_v0.9.md`](docs/RELIABILITY_RESULTS_v0.9.md) | v0.8 vs v0.9 on dev, old test and three held-out sets; per field; reading diffs; test report; architecture confirmation |
| [`docs/implementation_rulings.md`](docs/implementation_rulings.md) | Decisions taken where the specification was silent |
| [`docs/CHANGES_v1.0.md`](docs/CHANGES_v1.0.md), [`docs/CHANGES_v0.9.md`](docs/CHANGES_v0.9.md) | What changed in the last two versions. Earlier change logs and reports are in the git history (one tag per version; `HANDOFF.md` §2 summarizes each version) |
| [`handoff_spec/`](handoff_spec/) | Ragab's interface package (unchanged): specification, schemas, validator, samples |
| [`reports/synthetic-holdout3/ocr_evaluation_report.md`](reports/synthetic-holdout3/ocr_evaluation_report.md) | v0.9 report on held-out 3, the independent synthetic held-out set, scored once (dev and old test: `reports/synthetic-validation/`, `reports/synthetic-test/`) |
| [`reports/realworld_selfcheck/`](reports/realworld_selfcheck/) | v1.0 SYNTHETIC self-check of the real-document tooling (not real-world results) |

## Requirements

- Python 3.11 or newer
- Tesseract 5 with the `eng`, `fra` and `osd` language data
- Python packages: `pip install -r requirements.txt`

### Windows

1. Install Tesseract 5 from the UB Mannheim build (<https://github.com/UB-Mannheim/tesseract/wiki>). During
   installation, tick **French** under *Additional language data*. If you missed it, see step 3.
2. Add `C:\Program Files\Tesseract-OCR` to `PATH`, then open a **new** PowerShell window and check:
   ```powershell
   tesseract --version      # 5.x
   tesseract --list-langs   # must include eng, fra, osd
   ```
3. If `fra` is missing and you cannot write to `Program Files`: copy the whole `tessdata` folder to a folder you own,
   add `fra.traineddata` from <https://github.com/tesseract-ocr/tessdata_fast>, and point Tesseract at it:
   ```powershell
   setx TESSDATA_PREFIX "C:\Users\<you>\tessdata"     # then open a new PowerShell window
   ```
   The component reads `TESSDATA_PREFIX` first, then `C:\Program Files\Tesseract-OCR\tessdata`.
4. In the project folder:
   ```powershell
   pip install -r requirements.txt
   $env:PYTHONPATH = "src"          # needed in every new PowerShell window for the CLI
   ```

### Linux (Ubuntu)

```bash
sudo apt install tesseract-ocr tesseract-ocr-eng tesseract-ocr-fra tesseract-ocr-osd
pip install -r requirements.txt
export PYTHONPATH=src
```

## Verify the installation

```bash
python -m pytest -q
```

Expected: **231 passed** on Linux; **230 passed, 1 skipped** on Windows (the POSIX file-permission test). The fonts used
to generate test documents are bundled in `fonts/` and checked against `fonts/SHA256SUMS`, so results match across
machines.

## Answer Ragab's requests

Ragab writes `outgoing/<document_id>/request.json` and the page PNGs. The component writes
`incoming/<document_id>/response.json`:

```bash
python -m globiq_ocr.cli run --outgoing path/to/outgoing --incoming path/to/incoming
python -m globiq_ocr.cli run --outgoing path/to/outgoing --incoming path/to/incoming --document d_xxx   # one document
```

Try it on Ragab's samples:

```bash
python -m globiq_ocr.cli run --outgoing handoff_spec/sample_inputs --incoming out/incoming
```

It prints `VALID` or the rejection reason per document and exits 0 only if every response is valid. Every response is
checked with Ragab's validator before it is written; an invalid response is never written. To check one yourself:

```bash
python handoff_spec/ocr_handoff_validator.py --request outgoing/d_xxx/request.json --response incoming/d_xxx/response.json
```

From Python:

```python
from pathlib import Path
import json
from globiq_ocr.handoff import process_request

req = json.loads(Path("outgoing/d_xxx/request.json").read_text(encoding="utf-8"))
resp = process_request(req, Path("outgoing"))   # dict in ocr_response/0.1 format
```

## What a response looks like

```json
{
  "schema_version": "ocr_response/0.1",
  "document_id": "d_a5a0bc5aecb9",
  "engine": {"name": "tesseract", "version": "5.3.4",
             "confidence_semantics": "Tesseract 5.3.4 LSTM word confidence, 0-100 ... lowest word confidence among its words.",
             "low_confidence_rule": "Set on a line when the lowest ... word confidence in the line is below 80 ..."},
  "pages": [{"page_number": 1, "status": "text_found", "failure": null,
             "image": {"width": 1241, "height": 1754, "coordinate_system": "image_pixels_top_left"},
             "quality_flags": ["skewed"],
             "blocks": [{"block_id": "p1-b0003", "reading_order": 3, "level": "line",
                         "text": "Summit Partners Ltd", "bbox": [64.4, 214.3, 264.1, 232.7],
                         "confidence": 95.0, "quality_flags": []}]}]
}
```

Responses for Ragab's 10 sample documents are in `handoff_spec/incoming/`.

## Evaluation

The generated synthetic dataset (about 230 MB) is not stored in the repository; build it once:

```bash
python -m globiq_ocr.cli evaluate --build eval/ocr                               # 816 documents, a few minutes
python -m globiq_ocr.cli evaluate --data eval/ocr --split test --limit 30        # quick check
python -m globiq_ocr.cli evaluate --data eval/ocr --split validation             # families 1-3 (the tuning split)
python -m globiq_ocr.cli evaluate --data eval/ocr --split test                   # families 4-6 (old test split), ~12 min
python -m globiq_ocr.cli evaluate --build eval/ocr_holdout --split holdout      # held-out split: families 4-6, new seeds
python -m globiq_ocr.cli evaluate --data eval/ocr_holdout --split holdout       # score it (once per version)
python -m globiq_ocr.cli evaluate --data eval/ocr --split test --rescore         # re-score saved responses, no OCR
```

Options: `--source synthetic|real` (default synthetic; the two are never mixed), `--report DIR` (default `reports`),
`--format table|json` (`json` prints the previous one-line summary), `--no-charts`. `--split dev` still works and is the
same as `validation`.

The command prints a report like a classification report — overall metrics with numerators and denominators, results
by document type, by image condition and by detected quality flag, critical-field analysis, warning effectiveness,
character confusion pairs, reliability, and every metric that cannot be measured, as N/A with the reason. It also
writes, in `reports/<source>-<split>/` (for example `reports/synthetic-test/`):

| File | Contents |
|---|---|
| `ocr_evaluation_report.txt` / `.md` / `.html` | The report (HTML is self-contained, charts embedded) |
| `ocr_evaluation_report.json` | Every number, with numerator and denominator |
| `character_confusion.csv`, `character_confusion_matrix.csv` | All character error pairs; actual × predicted matrix |
| `per_document.csv` | One row per document, skipped documents included with the reason |
| `charts/*.png` | CER and WER by document type, quality conditions, precision vs recall, confusion heatmap, time distribution (needs `pip install matplotlib`; optional) |

The previous files (`reports/ocr_eval_<split>.md/.json`, `reports/ocr_scores_<split>.json`) are still written, but
are not shipped in the repository (they are large and duplicate the report above). A run overwrites earlier reports
for the same split; copy them first if you want to compare.

**Real documents (v1.0):** use the real-document workflow. It registers originals read-only, takes annotations in
`globiq_gt/1.0`, writes predictions, results and error analysis per run, and compares versions. See
`docs/REAL_WORLD_DATASET_GUIDE.md`:

```powershell
python -m globiq_ocr.realworld init D:\globiq-data\rw --name globiq-realworld --version 0.1
python -m globiq_ocr.realworld add D:\globiq-data\rw invoice.pdf --doc-type commercial_invoice --split dev --language en --quality digital_pdf
python -m globiq_ocr.realworld validate D:\globiq-data\rw
python -m globiq_ocr.realworld evaluate D:\globiq-data\rw --split dev --run-id dev-001
python -m globiq_ocr.realworld compare RUN_A\results\evaluation.json RUN_B\results\evaluation.json --labels v0.9 v1.1
python -m globiq_ocr.realworld selfcheck eval\ocr eval\selfcheck_dev --split dev     # SYNTHETIC tooling check only
```

The older path, a manifest entry with `"source": "real"` and generator-style truth `items`, still works with
`evaluate --source real`. It has no field annotations or verification status.

**All current numbers are synthetic-data results.** They are not real-world accuracy figures, and they do not
justify unattended production use (`docs/PRODUCTION_READINESS.md`). v0.9 on held-out 3, the independent held-out set,
scored once (v0.8 vs v0.9 on every split: `docs/RELIABILITY_RESULTS_v0.9.md`):

| Metric | Value |
|---|---|
| CER / character accuracy | 1.13% / 99.16% (of 255,134 characters) |
| WER, raw / normalized | 4.90% / 4.68% (of 42,354 words) |
| Exact lines / exact pages | 94.89% (17,847 / 18,808) / 29.67% (127 / 428) |
| Detection precision / recall / F1 (IoU ≥ 0.5) | 95.81% / 88.39% / 91.95% |
| Critical values copied exactly (visible) / critical CER | 91.87% (8,559 / 9,316) / 2.19% |
| Critical values: accepted / needs review / rejected / missing | 7,101 / 1,907 / 187 / 121 (of 9,316) |
| Wrong critical values auto-accepted / accuracy of accepted values | 1 of 512 wrong values / 99.99% |
| Wrong lines flagged `low_confidence` (recall / precision) | 55.25% (531 / 961) / 50.19% |
| Seconds per page: median / p95 | 2.79 / 5.4 (loaded 2-core container) |

Metric definitions: [`docs/EVALUATION_METRICS.md`](docs/EVALUATION_METRICS.md).

## Project layout

```
globiq-ocr/
  src/globiq_ocr/
    handoff.py          request -> response, page checks, validation, folder mode
    page_ocr.py         one page: passes, lines, confidence, flags
    preprocess.py       straighten, orientation, deskew, enlarge, cleaned copy
    quality.py          blur, contrast, skew, edge cut, coloured marks
    layout.py           words -> lines, row reading order
    engines/            engine interface + Tesseract adapter
    field_validation/   field-type checks of extracted values for the NLP side (IBAN, container, amounts, dates...)
    text_signals.py     text-shape checks that add low_confidence (never change text)
    safety.py           private temp folder, log redaction
    platform_paths.py   bundled fonts and Tesseract data folder (Windows / Linux)
    vendor/             Ragab's validator, unchanged
    evaluation/         generator, degrade, run, metrics, detection, fields, confusion, leakage,
                        report_model (terminal/Markdown), report_files (JSON/HTML/CSV/charts), report (detailed)
    cli.py              run | ocr | evaluate
  tests/                unit and end-to-end tests (pytest)
  fonts/                generator fonts, licences, SHA256SUMS
  handoff_spec/         Ragab's package, unchanged, plus incoming/ responses for his 10 samples
  reports/              v0.9 synthetic reports (dev, old test, held-out 3; Markdown, JSON, CSV) and the v1.0
                        synthetic self-check
  tools/                analysis scripts referenced from the docs
  docs/                 specification, metric definitions, rulings, v1.0 real-document workflow, change logs
```

## Field validation (for the NLP side)

The OCR returns text exactly as read. After Ragab's side extracts a field, `globiq_ocr.field_validation.validate`
checks it against its field type: IBAN and container numbers are corrected only when a checksum proves the reading,
numbers only when exactly one repair fits and the line was not flagged `low_confidence`; everything else is returned as
`invalid` with suggestions. No global character replacement. See [`docs/FIELD_VALIDATION.md`](docs/FIELD_VALIDATION.md).

```python
from globiq_ocr.field_validation import validate
validate("iban", "GB580FX103603665258293").value        # 'GB58OFXI03603665258293' (checksum-confirmed)
validate("amount", "5141", decimal_separator=".", decimals=2).reason   # 'wrong_decimals' -> review
```

`validate()` says whether a value is well formed; `review()` says what may be done with it (v0.8). It returns
**accepted / needs_review / rejected** with the raw value, extracted value, validation status, every reason, the line
confidence and the source box. A format or checksum pass alone never accepts a value, and a correction is never
auto-accepted. See [`docs/REVIEW_DECISIONS.md`](docs/REVIEW_DECISIONS.md).

```python
from globiq_ocr.field_validation import review_block_value
r = review_block_value("amount", "1,234.56", block, page, decimal_separator=".", decimals=2)
r.decision, r.reasons, r.source_box
```

v0.9: pass what the document says about the field. Context is evidence for review, never a correction:

```python
from globiq_ocr.field_validation import FieldContext, review
from globiq_ocr.field_validation.consistency import line_item_checks
review("measure", "168", context=FieldContext(unit="m3", column_values=["15.58", "13.54", "9.37"])).decision
# 'needs_review' (decimals_differ_from_column); '168' is never turned into '1.68'
line_item_checks([{"quantity": "5,971", "unit_price": "12.40", "amount": "69,080.40"}], decimal_separator=".")
# [{'quantity': ('line_arithmetic_mismatch',), ...}] -> pass as FieldContext(consistency_reasons=...)
```

## Security in brief

- Pages are treated as untrusted data; their text is never acted on (including instructions addressed to an AI).
- Request paths are confined to the images folder; PNGs are checked by content, size and pixel count.
- No document text appears in logs.
- Temporary files live in a private folder that is deleted afterwards, even after an error.
- Nothing is stored except the response.

Details: specification section 9.
