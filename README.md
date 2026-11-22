# Globiq OCR component (OCR only, handoff 0.1)

Reads the text on page images for the Globiq Document Agent and returns it in Ragab's handoff format
(`ocr_response/0.1`). For each requested page it returns:

- the text exactly as read, as line blocks;
- the reading order;
- each line's box in the original image's pixels;
- Tesseract's own confidence;
- image-quality flags;
- a page status.

It runs entirely on the local CPU and makes no network connections. It does not classify documents, extract fields,
normalize values or infer tables; that is Ragab's side.

Design, decisions and measured results: [`docs/Asmaa_OCR_CV_Spec.md`](docs/Asmaa_OCR_CV_Spec.md).
What changed from the field-extraction version: [`docs/CHANGES_v0.3.md`](docs/CHANGES_v0.3.md).

## Requirements

- Python 3.11 or newer
- Tesseract 5 with `eng`, `fra` and `osd` (plus any language Ragab may send as a hint)
- `pip install -r requirements.txt`

On Ubuntu: `sudo apt install tesseract-ocr tesseract-ocr-eng tesseract-ocr-fra tesseract-ocr-osd`.

```bash
tesseract --version      # 5.x
tesseract --list-langs   # must include eng, fra, osd
```

## Answer Ragab's requests

Ragab writes `outgoing/<document_id>/request.json` and the page PNGs. This writes `incoming/<document_id>/response.json`:

```bash
cd globiq-ocr
PYTHONPATH=src python3 -m globiq_ocr.cli run --outgoing /path/to/outgoing --incoming /path/to/incoming
PYTHONPATH=src python3 -m globiq_ocr.cli run --outgoing ... --incoming ... --document d_xxx   # one document
```

It prints `VALID` or the rejection reason per document and exits 0 only if every response is valid. A response is checked
with Ragab's own validator before it is written; an invalid response is never written.

Check a response yourself:

```bash
python3 handoff_spec/ocr_handoff_validator.py --request outgoing/d_xxx/request.json --response incoming/d_xxx/response.json
```

From Python:

```python
from pathlib import Path
import json
from globiq_ocr.handoff import process_request

req = json.loads(Path("outgoing/d_xxx/request.json").read_text())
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

```bash
PYTHONPATH=src python3 -m globiq_ocr.cli evaluate --build eval/ocr              # generate 816 test documents
PYTHONPATH=src python3 -m globiq_ocr.cli evaluate --data eval/ocr --split dev   # families 1-3
PYTHONPATH=src python3 -m globiq_ocr.cli evaluate --data eval/ocr --split test  # families 4-6, held out
```

Reports go to `reports/ocr_eval_<split>.md`. `--rescore` scores the saved responses again without re-running OCR.

## Tests

```bash
PYTHONPATH=src python3 -m pytest tests -q
```

## Security in brief

- Pages are treated as untrusted data and their text is never acted on.
- Request paths are confined to the images folder, and PNGs are checked by content and size.
- No document text appears in logs.
- All temporary files are kept in a private folder that is deleted afterwards, even after an error.
- Nothing is stored except the response.

Details: spec section 9.
