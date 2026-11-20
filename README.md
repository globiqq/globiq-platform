# Globiq OCR/CV component

Offline OCR and field extraction for the Globiq Document Agent. It reads English trade documents (PNG, JPEG, PDF) and
returns JSON with the text as read, reading order, tables, evidence boxes and candidate fields. Each field carries
one of six states: `extracted`, `ambiguous`, `unreadable`, `not_present`, `not_applicable`, `not_processed`.

It runs entirely on the local CPU and makes no network connections. It never invents, corrects or completes a value.
Design and measured results: [`docs/Asmaa_OCR_CV_Spec.md`](docs/Asmaa_OCR_CV_Spec.md).

This component does not compare documents, decide whether a difference matters, check authenticity, or provide a
UI, API or storage. Those belong to other workstreams.

## Requirements

- Python 3.11 or newer
- Tesseract 5 with the `eng` and `osd` language files
- Python packages: `opencv-python numpy pillow pytesseract pypdfium2 pdfplumber pypdf pydantic reportlab pytest`

Check your setup:

```bash
tesseract --version          # 5.x
tesseract --list-langs       # must include eng and osd
```

On Ubuntu: `sudo apt install tesseract-ocr tesseract-ocr-eng tesseract-ocr-osd`, then
`pip install -r requirements.txt`.

The build environment had only Tesseract's small "fast" English model. The more accurate "best" model
(`eng.traineddata` from the `tessdata_best` repository) can be dropped into the tessdata folder. If you switch, re-run the
evaluation, because thresholds were set on the fast model.

## Read a document

```bash
cd globiq-ocr
PYTHONPATH=src python3 -m globiq_ocr.cli extract path/to/invoice.pdf -o invoice.json
PYTHONPATH=src python3 -m globiq_ocr.cli extract scan.jpg --type packing_list     # type known by the caller
```

Exit code 0 means the file was processed (fully or partly); 2 means it was rejected. A JSON result is written in
both cases, with the reason. From Python:

```python
from globiq_ocr.pipeline import process_file
result = process_file("invoice.pdf")            # pydantic model
for f in result.fields:
    print(f.name, f.row_ref, f.state, f.raw_text, f.reasons)
```

## Output in brief

```json
{
  "status": "processed",
  "type": {"value": "commercial_invoice", "method": "title_match", "evidence": "COMMERCIAL INVOICE"},
  "fields": [
    {"name": "invoice_number", "level": "header", "row_ref": null, "state": "extracted",
     "raw_text": "INV-2024-0876", "label_text": "Invoice No:", "normalized": null,
     "evidence": [{"page": 0, "box": {"px": [1652, 357, 1960, 389], "rel": [0.666, 0.102, 0.79, 0.111]},
                   "source": "ocr", "pass_id": "A"}],
     "score": {"engine": "tesseract", "value": 96.0, "kind": "tesseract_word_conf_min"},
     "alternatives": [], "reasons": []},
    {"name": "quantity", "level": "line", "row_ref": 0, "state": "ambiguous",
     "raw_text": "1000", "reasons": ["passes_disagree"],
     "alternatives": [{"raw_text": "100", "reason": "other_pass_or_location"}]}
  ],
  "business_authority": "none",
  "external_effect": "none"
}
```

Some rules to keep in mind when reading results:

- `raw_text` is exactly what was read. `normalized` is filled only when the conversion is unambiguous, and names its
  method.
- `score` is Tesseract's own word confidence (lowest word of the value). It is not a probability of being correct.
  The spec reports what each score band meant on the test set.
- Boxes are in the pixel frame of the page as uploaded (PDF pages at 300 DPI), plus fractions of page size.
- `uncertainties` lists, in plain words, every field and page that needs a human look.

## Run the tests

```bash
PYTHONPATH=src:tests python3 -m pytest -q
```

## Run the evaluation

```bash
# generate the synthetic dataset (about 690 samples, a few minutes)
PYTHONPATH=src python3 -m globiq_ocr.cli evaluate --build eval/data
# development split (layout families 1-3), used for tuning
PYTHONPATH=src python3 -m globiq_ocr.cli evaluate --data eval/data --split dev --report reports
# held-out split (families 4-5), for reporting
PYTHONPATH=src python3 -m globiq_ocr.cli evaluate --data eval/data --split test --report reports
```

Reports are written to `reports/eval_<split>.json`, with per-document scores in `reports/scores_<split>.json`.

### Evaluating your own documents

Put each document next to a label file named `<name>.truth.json`, and list them in `manifest.json`:

```json
[{"id": "inv001", "file": "inv001.pdf", "truth": "inv001.truth.json", "condition": "real_scan",
  "doc_type": "commercial_invoice", "family": 0, "split": "test", "special": null}]
```

A label file holds the expected value and state of each field. Line-item fields are keyed `name#row`, and their
`box_px` is required so rows can be matched by location:

```json
{"doc_id": "inv001", "doc_type": "commercial_invoice", "family": 0, "special": null,
 "page_lines": [["COMMERCIAL INVOICE", "Invoice No: INV-1"]],
 "table_rows": [],
 "fields": {
   "invoice_number": {"state": "extracted", "raw_text": "INV-1", "page": 0, "box_px": [600, 350, 900, 390],
                      "acceptable_states": ["extracted"]},
   "po_number": {"state": "not_present", "raw_text": null, "page": null, "box_px": null,
                 "acceptable_states": ["not_present"]},
   "quantity#0": {"state": "extracted", "raw_text": "100", "page": 0, "box_px": [1050, 980, 1130, 1020],
                  "acceptable_states": ["extracted"]}}}
```

Then run `evaluate --data your_folder --split test`. Labels should be written by someone who has not seen the
component's output.

## Project layout

```
src/globiq_ocr/        pipeline modules (intake, render, quality, preprocess, engines, layout, tables,
                       dictionary, extract, states, normalize, schema, pipeline, cli, safety)
src/globiq_ocr/evaluation/   generator, degrade, metrics, run
tests/                 unit, pipeline and security tests
docs/                  spec and implementation plan
reports/               evaluation reports
```
