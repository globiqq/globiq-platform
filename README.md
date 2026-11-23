# Globiq OCR component

**Version 0.4** · OCR only · handoff interface 0.1 · offline, CPU only · Windows and Linux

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
| [`docs/implementation_rulings.md`](docs/implementation_rulings.md) | Decisions taken where the specification was silent |
| [`docs/CHANGES_v0.4.md`](docs/CHANGES_v0.4.md), [`docs/CHANGES_v0.3.md`](docs/CHANGES_v0.3.md) | What changed in each version |
| [`handoff_spec/`](handoff_spec/) | Ragab's interface package (unchanged): specification, schemas, validator, samples |
| [`reports/ocr_eval_test.md`](reports/ocr_eval_test.md) | Latest held-out evaluation report (synthetic data) |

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

Expected: **126 passed** on Linux; **125 passed, 1 skipped** on Windows (the POSIX file-permission test). The fonts used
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

## Evaluation (synthetic documents)

The generated dataset (about 230 MB) is not stored in the repository; build it once:

```bash
python -m globiq_ocr.cli evaluate --build eval/ocr                          # 816 documents, a few minutes
python -m globiq_ocr.cli evaluate --data eval/ocr --split test --limit 30   # quick check
python -m globiq_ocr.cli evaluate --data eval/ocr --split dev               # families 1-3 (tuning)
python -m globiq_ocr.cli evaluate --data eval/ocr --split test              # families 4-6 (held out), ~10 min on 2 cores
python -m globiq_ocr.cli evaluate --data eval/ocr --split test --rescore    # re-score saved responses, no OCR
```

Reports are written to `reports/ocr_eval_<split>.md` (readable) and `.json` (every number with its numerator and
denominator). A run overwrites the reports in `reports/`; copy them first if you want to compare.

**All evaluation numbers are synthetic-data results.** They describe behaviour under controlled conditions and are not
real-world accuracy figures. Latest held-out test results (`reports/ocr_eval_test.md`):

| Metric | Value |
|---|---|
| Line CER | 2.53% (6,447 / 254,650 characters) |
| Reading-order WER, raw / normalized | 9.25% / 8.62% (of 42,150 words) |
| Box detection precision / recall (IoU ≥ 0.5, one-to-one) | 85.8% / 66.8% |
| Critical values (identifiers, amounts, quantities, dates, currency) copied exactly | 84.3% (7,900 / 9,372) |
| Wrong critical values without a `low_confidence` warning | 391 of 1,026 |
| `low_confidence` on lines: recall / precision | 69.7% / 65.8% |
| Page status correct | 439 / 439 |
| Seconds per page (per-document mean): median / p95 | 2.52 / 3.51 |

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
    safety.py           private temp folder, log redaction
    platform_paths.py   bundled fonts and Tesseract data folder (Windows / Linux)
    vendor/             Ragab's validator, unchanged
    evaluation/         generator, degrade, run, report, metrics, detection, fields, leakage
    cli.py              run | ocr | evaluate
  tests/                unit and end-to-end tests (pytest)
  fonts/                generator fonts, licences, SHA256SUMS
  handoff_spec/         Ragab's package, unchanged, plus incoming/ responses for his 10 samples
  reports/              latest evaluation reports (dev, test)
  docs/                 specification, metric definitions, rulings, change logs
```

## Security in brief

- Pages are treated as untrusted data; their text is never acted on (including instructions addressed to an AI).
- Request paths are confined to the images folder; PNGs are checked by content, size and pixel count.
- No document text appears in logs.
- Temporary files live in a private folder that is deleted afterwards, even after an error.
- Nothing is stored except the response.

Details: specification section 9.
