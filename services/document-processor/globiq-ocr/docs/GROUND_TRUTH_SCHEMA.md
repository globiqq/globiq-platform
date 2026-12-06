# Ground-truth annotation format — `globiq_gt/1.0`

One JSON file per registered document: `<dataset>/ground_truth/<doc_id>.json`. The file records what a person can
**see** on the page images, checked by a second person. It is the only thing the evaluator compares OCR output with.

- Structure: [`ground_truth.schema.json`](ground_truth.schema.json) (JSON Schema, draft 2020-12), for annotation tools.
- The rules a schema cannot express are checked by
  `python -m globiq_ocr.realworld validate <dataset>`. Examples: a box must lie inside its page, a visible value's
  text must appear in its line, and line ids must exist. The validator reports every problem with its location and
  never guesses a correction.
- Only documents whose annotation is `verified` are evaluated. Drafts are listed and skipped.

## Rules that decide every case

1. **Annotate what is printed and visible, not what the value should be.**
   - Wrong printed arithmetic is annotated as printed.
   - A typo in the document is annotated with the typo.
   - A value written as `1.68` stays `1.68`, even when the column uses commas.
2. **Never use OCR output as ground truth.** Do not pre-fill annotations from OCR, and do not copy text from an OCR
   run, the response files or the reports. Type from the image. If an annotation tool pre-fills text, it must come
   from the document's own text layer (digital PDFs), and the second person still checks every critical value
   against the image.
3. **Nothing is guessed.**
   - A value a person cannot read completely is `unreadable`, even when the missing part seems obvious. Examples:
     cut by the page edge, covered by a stamp, smudged, too blurred.
   - A value two careful readers read differently is `ambiguous` and is not scored.
4. **Exact text.** Keep spaces, separators, signs, currency symbols and letter case as printed. `1 234,50` and
   `1,234.50` are different annotations.
5. **Lines in reading order.** List a page's lines as a reader reads the upright page: top to bottom, left to right
   within a row, row by row through tables. The evaluator takes reading order from this list, so it also works for
   rotated, skewed and photographed pages, where image positions alone give the wrong order.
6. **Boxes in image pixels** of the registered page image (`pages/<doc_id>/pNNNN.png`), origin top-left,
   `[x0, y0, x1, y1]`. Box what is visible. Never draw outside the image.

## File structure

```json
{
  "schema_version": "globiq_gt/1.0",
  "doc_id": "r_0123456789ab",
  "doc_type": "commercial_invoice",
  "language": "en",
  "annotation": {"status": "verified", "annotator": "A. Elbelsha", "verified_by": "M. Ragab",
                 "verified_on": "2026-12-01", "notes": ""},
  "pages": [
    {"page": 1, "quality": ["photo", "blurry", "stamp"],
     "lines": [
       {"id": "l1", "text": "Invoice No: INV-2026-0042", "bbox": [100, 100, 600, 130]},
       {"id": "l2", "text": "1.68", "bbox": [900, 400, 980, 430]},
       {"id": "l3", "status": "unreadable", "bbox": [900, 450, 990, 480]}
     ]}
  ],
  "fields": [
    {"id": "f1", "page": 1, "name": "invoice_number", "status": "visible", "text": "INV-2026-0042",
     "bbox": [330, 100, 600, 130], "line_id": "l1"},
    {"id": "f2", "page": 1, "name": "cbm", "row": 0, "table": "items", "status": "visible", "text": "1.68",
     "bbox": [900, 400, 980, 430], "line_id": "l2", "unit": "m3", "decimals": 2},
    {"id": "f3", "page": 1, "name": "gross_weight", "row": 0, "table": "items", "status": "unreadable",
     "text": null, "bbox": [900, 450, 990, 480], "line_id": "l3"},
    {"id": "f4", "page": null, "name": "iban", "status": "not_present", "text": null}
  ]
}
```

`python -m globiq_ocr.realworld add` writes a skeleton with `doc_id`, `doc_type`, `language`, the pages and the
document-level quality tags. Annotators fill in `lines`, `fields` and `annotation`.

## Top level

| Key | Required | Meaning |
|---|---|---|
| `schema_version` | yes | `globiq_gt/1.0` |
| `doc_id` | yes | The id given at registration (`r_` + first 12 hex digits of the original's SHA-256). Must match the dataset manifest |
| `doc_type` | yes | One of: `commercial_invoice`, `proforma_invoice`, `packing_list`, `bill_of_lading`, `air_waybill`, `certificate_of_origin`, `purchase_order`, `customs_declaration`, `letter_of_credit`, `credit_note`, `inspection_certificate`, `health_certificate`, `other`. Must match the manifest |
| `language` | yes | Main language of the document, ISO 639-1 (`en`, `fr`, `ar`, …). Used for the breakdowns. It is not sent to OCR (see the dataset guide) |
| `annotation` | yes | See below |
| `pages` | yes | One entry per annotated page |
| `fields` | yes | The annotated values (may be empty while drafting) |

## `annotation`

| Key | Required | Meaning |
|---|---|---|
| `status` | yes | `draft` (not evaluated) or `verified` (evaluated) |
| `annotator` | yes; non-empty when verified | Who typed the annotation |
| `verified_by` | when verified | A different person, who checked every critical value against the image |
| `verified_on` | when verified | `YYYY-MM-DD` |
| `notes` | no | Free text. Never put document content here |

If the annotator and the verifier are the same person, the validator warns.

## `pages[]`

| Key | Required | Meaning |
|---|---|---|
| `page` | yes | Page number, from 1, as registered |
| `quality` | no | Tags for this page. Known tags: `clean_scan`, `low_res_scan`, `digital_pdf`, `photo`, `blurry`, `rotated`, `skewed`, `low_contrast`, `shadow`, `stamp`, `signature`, `handwriting`, `overlapping_text`, `multi_column`, `table`, `crumpled`, `fax`, `colour_background`, `watermark`, `noise`, `cropped`. Unknown tags give a warning. Results are broken down by these tags |
| `lines` | no | Every text line on the page, in reading order. Needed for CER, WER, exact-line, box and reading-order metrics. Pages without lines are scored on fields only, and the report says so |

### `lines[]`

| Key | Required | Meaning |
|---|---|---|
| `id` | yes | Unique within the page |
| `status` | no | `visible` (default) or `unreadable` |
| `text` | when visible | The line exactly as printed |
| `bbox` | yes | The visible extent of the line |

An `unreadable` line is text a person cannot read: under a stamp, cut off, smudged. OCR text over it is neither
credited nor penalised in the text metrics. It is still listed so the evaluator knows the region is text and not
background.

Granularity: one line is one visual line of text. In tables, annotate each cell as its own line. That is how a
person reads them, and it lets the evaluator tell merged cells from fragmented ones.

## `fields[]`

| Key | Required | Meaning |
|---|---|---|
| `id` | yes | Unique in the file |
| `page` | yes, except `not_present` | Page number |
| `name` | yes | Field name, lower-case. See the lists below |
| `row` | for repeated table values | 0-based row of the item table, so that `quantity` in row 3 is `quantity#3` |
| `table` | no | Table name when a page has more than one table (default: one table per page). Column context is taken per page and table |
| `status` | yes | `visible`, `unreadable`, `not_present`, `ambiguous` (below) |
| `text` | when visible | Exactly as printed. Must appear in the referenced line |
| `bbox` | strongly recommended | Box of the value itself, or of its cell. A loose box is accepted: the evaluator picks the OCR block holding the box centre or ≥ 30% of the box |
| `line_id` | recommended | The line holding the value. With it, the evaluator reads the value by aligning the OCR text with the annotated line, as it did on synthetic data |
| `unit` | if printed | The unit printed next to the value or in the column header: `kg`, `m3`, `pcs`, … |
| `decimals` | if applicable | Number of decimals **as printed** (`1.68` → 2, `1,200` → 0) |
| `note` | no | Free text, never document content |

### Status

| Status | When | How it is scored |
|---|---|---|
| `visible` | A person can read the whole value | Exact match with the OCR reading at that place. Equivalent readings are counted separately: same characters, different spaces, or same value. Then the review decision is checked: accepted, needs review, rejected, missing |
| `unreadable` | A person cannot read it completely | Not in transcription accuracy. If OCR returns text there and review **accepts** it, it is counted as an accepted reading with nothing to verify against (it appears in the review-workflow table) |
| `not_present` | The document has no such value | Counted, not scored |
| `ambiguous` | Careful readers disagree on what is printed | Counted, not scored. Add a `note` saying why |

### Field names

**Critical fields (v1.0 list).** Each comes with the review decision of `field_validation.review()`.

| Name | Meaning |
|---|---|
| `invoice_number` | Invoice number |
| `invoice_date`, `issue_date`, `date`, `shipped_on_board_date`, `expiry_date` | Dates (any of them counts as "Date") |
| `currency` | Currency code or symbol printed for the amounts |
| `quantity` | Quantity of an item line (with `row`) |
| `unit_price` | Unit price of an item line |
| `amount` | Line amount |
| `total_value` | Document total |
| `net_weight`, `gross_weight` | Weights (per line with `row`, or totals without) |
| `cbm` | Volume |
| `hs_code` | HS / tariff code |
| `container_number` | ISO 6346 container number |
| `iban` | IBAN |

**Other known fields with a validator.** They are evaluated and reported per field, but are not in the critical
totals: `package_count`, `bl_number`, `po_number`, `seal_number`, `item_code`, `supplier_tax_id`, `swift`, and the
other names in `evaluation/validation_eval.py`.

**Known text fields.** Transcription only: `supplier_name`, `buyer_name`, `consignee`, `shipper`, `notify_party`,
`incoterms`, `uom`, `item_description`, `vessel`, `voyage`, `port_of_loading`, `port_of_discharge`,
`country_of_origin`, `manufacturer`, `issuing_authority`, `package_type`, `payment_terms`, `carrier`, `destination`.

Other names are accepted with a warning and evaluated as text.

## Verification checklist (second person)

1. Every critical value on the page is annotated, and every annotated value is on the page.
2. Each critical value's text was compared character by character with the image, including separators and spaces.
3. Every value that is cut, covered or smudged is `unreadable`, not completed.
4. The boxes cover the values.
5. The lines are in reading order.
6. `python -m globiq_ocr.realworld validate <dataset>` shows no errors for the document.
7. Set `status` to `verified`, and fill in `verified_by` and `verified_on`.

An annotation corrected after a run changes the ground-truth hash in the next run record. The comparison tool then
warns that the two runs are not on the same ground truth.
