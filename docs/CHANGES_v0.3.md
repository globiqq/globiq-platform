# Changes from v0.2 (field extraction) to v0.3 (OCR only, handoff 0.1)

Reason: Ragab's handoff package (interface 0.1) fixes the owner's decision that the OCR side does **OCR only**. Every change
below follows from `handoff_spec/docs/HANDOFF_SPEC.md` and `OCR_RESPONSIBILITY.md`, or from problems found while running
his samples and the new evaluation. v0.2 is kept in git under the tag `v0.2-fields`.

## 1. Removed (now Ragab's side, or no longer needed)

| Removed | Was in | Why |
|---|---|---|
| Document type detection | `doctype.py` | Handoff section 9: the OCR side never classifies |
| Candidate fields, label→value search, 12-field dictionary | `extract.py`, `dictionary.py`, `layout.find_value_for_label` | No fields on the OCR side |
| Six field states (`extracted`, `ambiguous`, `unreadable`, `not_present`, …) | `states.py` | Field absence is a semantic decision on Ragab's side |
| Normalization of numbers, dates, units | `normalize.py` | Handoff section 9: no interpretation or normalization |
| Table detection, rows, columns, totals | `tables.py`, table-aware reading order | Handoff section 9: table text is returned as ordinary lines |
| PDF intake, text layer, PDF rendering, JPEG input | `intake.py`, `render.py` | Ragab renders PDFs and sends PNG pages at 150 DPI |
| Text-layer vs pixels cross-check | `pipeline.py` | No PDFs reach the OCR side |
| Own output schema (pydantic), file digest in output | `schema.py` | The response format is Ragab's; no extra keys are allowed |
| Look-alike confidence threshold | `config.py` | Only used to mark field values ambiguous |

The dictionary of trade terms survives only inside the evaluation generator (`evaluation/trade_fields.py`).

## 2. New

| New | Where |
|---|---|
| Handoff 0.1 input/output: reads `outgoing/<id>/request.json` + PNG pages, writes `incoming/<id>/response.json` | `handoff.py` |
| Ragab's validator vendored unchanged; every request is validated on arrival and every response before it is written | `vendor/`, `handoff.py` |
| Line blocks with text as read, row reading order, boxes in original image pixels (top-left origin), engine confidence | `page_ocr.py`, `layout.row_order` |
| `engine` block: name, version, `confidence_semantics`, `low_confidence_rule` (`null` when not applicable) | `page_ocr.py` |
| Page statuses `text_found` / `no_text_found` / `failed` with codes `image_unreadable`, `unsupported_image`, `timeout`, `engine_error`; one bad page never stops the others | `handoff.py` |
| Page quality flags `rotated`, `skewed`, `blurry`, `low_contrast`, `cropped_edge`, `occluded`, `unreadable_region`; block flags `low_confidence`, `occluded` | `page_ocr.py`, `quality.py` |
| Request safety: relative paths only, inside the images folder; PNG by content; size must match the request; byte and pixel limits | `handoff.py` |
| Languages from the request hint; default English + French (Ragab's samples may be French) | `handoff.py` |
| `run` command for the folder exchange; `ocr` command for one request | `cli.py` |
| Responses for Ragab's 10 sample documents, all VALID with 0 warnings | `handoff_spec/incoming/` |

## 3. Changed in reading and flags

| Change | Why (found how) |
|---|---|
| No "blank page" shortcut: `no_text_found` is decided by running OCR | One of Ragab's faint samples was wrongly reported empty |
| Words join the row with the nearest median centre | A tall title word merged two neighbouring rows |
| Orientation turn kept only if the page reads better turned; an unsure "upright" answer is double-checked for upside-down | Low-resolution upright pages were being turned 180°; one upside-down test page was missed |
| Dark print areas (coloured header bars) inverted in the cleaned pass | Ragab's credit-note sample: the white text on the blue header was largely misread (median line confidence 84 → 92, low-confidence lines 42 → 28 after the fix) |
| Perspective correction for a whole photographed sheet on a plain background, with strict safety checks | Requested by the camera-style samples; checks added after it was seen to cut a dark sidebar or a page corner on three of them, so on those it now stays off |
| `blurry` decided by letter-edge width instead of a gradient-share score | The old score flagged only 21% of blurred pages and raised false alarms on noisy pages; now 97% and 0% (development set) |
| `occluded` confirmed only when at least 30% of the words under a coloured mark read weakly, or dark strokes cross it | Coloured header bars were being reported as stamps because one weak logo letter was enough |
| `unreadable_region` computed on the upright, deskewed copy with ruling lines and solid dark fills removed | False alarms on skewed pages and at the corners of a tilted header bar (sample d_b5e781b16a85) |
| `cropped_edge` needs at least two ink runs on the same edge | A single line touching the edge raised the flag; the cut test condition did not cut |

## 4. Evaluation

| v0.2 | v0.3 |
|---|---|
| Field accuracy, field-state accuracy, P/R/F1 per field, at 300 DPI | Line CER, reading-order CER/WER, coverage, exact lines, box IoU, `low_confidence` recall/precision, flag rates per condition, page status, time, memory, at 150 DPI in handoff format |
| Reports `eval_*.md`, `sweep_*`, `psm/` | Reports `ocr_eval_dev.md`, `ocr_eval_test.md` (v0.2 reports remain under the tag) |
| — | Two scoring bugs fixed during this work: the reference reading order and the join order of merged lines were taken from the rotated image instead of the upright page, which made rotated and skewed pages look far worse than they were |
| — | `evaluate --rescore` re-scores saved responses without re-running OCR |

## 5. Documentation

- Spec rewritten as v0.3 OCR-only (`docs/Asmaa_OCR_CV_Spec.md`).
- `README.md` rewritten for the folder exchange.
- `docs/implementation_rulings.md` now lists v0.3 rulings; v0.2 rulings remain under the tag.
- `requirements.txt` drops pdfplumber, pypdf and pydantic.
