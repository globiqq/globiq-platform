# OCR handoff specification — interface version 0.1

**Status:** starting technical proposal, approved by the owner as version 0.1. It is **not** a final global project contract and
it does not finalize any other deferred contract. It can change; the `schema_version` fields carry the version.

## Document map: what governs what (no document silently overrides another)

| Document | Role | Effect |
|---|---|---|
| `HANDOFF_SPEC.md` (this file), the two JSON Schemas, the two examples | **The interface** for the OCR handoff 0.1: request, response, coordinates, statuses, validation | Governs the exchange. The validator implements it |
| `OCR_RESPONSIBILITY.md` | A short statement of who does what, written to match this specification | Summary only; if the two ever differ, this specification governs the exchange and the difference is a bug to report |
| `GUIDE_ADDENDUM_OCR_ONLY.md` | A **PROPOSAL** to align the shared OCR/CV guide with the OCR-only boundary | **No effect by itself.** It does not modify or replace the shared guide. The owner decides whether and how the guide is edited |
| The original shared OCR/CV guide (version 0.3, not part of this package) | The project's own document | **Unchanged.** Where it asks the OCR side for more than this specification (candidate fields, field-level understanding, table row relations, per-field partial-failure reasons), those items are **not part of this exchange**, because the owner decided that the OCR side does OCR only. The addendum lists them |

**Who does what**

| | Ragab's side | OCR/CV side |
|---|---|---|
| Render PDF pages to images | yes | no |
| Decide which pages need OCR | yes | no |
| Read the page images (OCR) | no | **yes** |
| Return text, line blocks, order, coordinates, confidence (if the engine has it), image-quality flags | no | **yes** |
| Validate the response, merge OCR pages with text-layer pages | yes | no |
| Classify documents, find fields, NER, interpret or normalize values, infer tables | yes (NLP, later stages) | **never** |

The OCR side reads pictures and reports what is written and where. Everything about what the text *means* happens on Ragab's side.

---

## 1. Transport: folders, no API

```
<handoff>/
  outgoing/                       written by Ragab, read by the OCR side
    <document_id>/
      request.json
      p0001.png  p0002.png ...    only the pages that need OCR (numbers can skip)
  incoming/                       written by the OCR side
    <document_id>/
      response.json
```

`image_file` inside a request is relative to `outgoing/` (for example `d_9f2c41a7b3e8/p0001.png`), always with forward slashes.
There is no absolute path, no drive letter and no `..` anywhere in the interface.

## 2. Document id

`document_id` has the form `d_` followed by 12 lowercase hex characters (`d_9f2c41a7b3e8`). It is random and opaque: it says nothing
about the file name, the document type or where the document came from. **The response must repeat exactly the request's
`document_id`.** A response with a different id is rejected.

## 3. Request (Ragab → OCR) — `ocr_request/0.1`

```json
{
  "schema_version": "ocr_request/0.1",
  "document_id": "d_9f2c41a7b3e8",
  "languages": ["en", "fr"],
  "pages": [
    {"page_number": 1, "image_file": "d_9f2c41a7b3e8/p0001.png",
     "image": {"format": "png", "width": 1240, "height": 1755, "dpi": 150},
     "rotation_applied_deg": 0}
  ]
}
```

- `page_number` is **1-based**, the page's number in the original document. Not every page is sent, so numbers may skip (for example
  only pages 2 and 4 of a four-page document).
- `image.width` / `image.height` are the **actual pixel size of the PNG file**; `dpi` is the resolution it was rendered at
  (150 by default). Pixels are the unit of every coordinate you return.
- `rotation_applied_deg` (0, 90, 180 or 270) is the page's own rotation that was already applied when the image was made. The image
  is upright the way a viewer shows the page. **Do not rotate or resize the image and do not return coordinates for a modified
  copy.** If you work on a processed copy internally, convert your coordinates back to the original pixels before you return them.
- `languages` is an optional hint for your OCR configuration. It is not a document label and says nothing about the document type.

## 4. Response (OCR → Ragab) — `ocr_response/0.1`

```json
{
  "schema_version": "ocr_response/0.1",
  "document_id": "d_9f2c41a7b3e8",
  "engine": {"name": "<your engine>", "version": "<its version>",
             "confidence_semantics": "<what its confidence number means, or null>",
             "low_confidence_rule": "<the rule that sets low_confidence, or null>"},
  "pages": [
    {"page_number": 1, "status": "text_found", "failure": null,
     "image": {"width": 1240, "height": 1755, "coordinate_system": "image_pixels_top_left"},
     "quality_flags": ["skewed"],
     "blocks": [
       {"block_id": "p1-b0000", "reading_order": 0, "level": "line", "text": "INVOICE",
        "bbox": [142.0, 463.0, 335.0, 504.0], "confidence": 0.97, "quality_flags": []}
     ]}
  ]
}
```

Complete examples are in `example_request.json` and `example_response.json` (valid, and they include a low-confidence block, a block
without a box, an empty page and a failed page).

**Every page that was requested must appear exactly once** in the response, whatever its outcome. Extra pages, missing pages and
duplicate pages make the whole response invalid.

**Only the keys listed here are allowed.** Unknown keys are rejected on purpose: the response is OCR output only. There are no keys for
a document type, fields, entities, tables, rows, columns or cells, and none may be added.

### 4.1 `engine`

`name` and `version` are required. `confidence_semantics` and `low_confidence_rule` are optional (`null` when not applicable); see
section 7.

### 4.2 Page `status`

| status | meaning | `failure` | `image` | `blocks` |
|---|---|---|---|---|
| `text_found` | the page was read and has text | `null` | required | at least one |
| `no_text_found` | the page was read successfully and contains no text | `null` | required | empty |
| `failed` | the page could not be processed | `{"code": ..., "message": ...}` (required) | may be `null` | empty |

A page with low-confidence text is still `text_found`. **Low confidence is never a failure.** Use `failed` only when you could not
process the page at all (unreadable file, engine error, time-out). Suggested `failure.code` values: `image_unreadable`,
`engine_error`, `timeout`, `unsupported_image`; any short non-empty string is accepted.

### 4.3 Blocks

- **Line-level is the standard:** one block per text line as your engine reports lines. `level` is `"line"`. The field exists so that
  `"word"` output can be supported later; do not send word-level blocks unless Ragab asks. If your engine cannot produce line-level
  output, stop and tell Ragab instead of choosing a grouping.
- **Do not group** lines or words into fields, rows, columns, cells, paragraphs-with-meaning or tables. Report what you see, line by line.
- `block_id`: any non-empty string, unique within the response (`p1-b0000` is the suggested pattern).
- `reading_order`: integer ≥ 0, unique within the page. It is the order in which a person reads the page, as your engine determines it
  (usually top to bottom, left to right). You do not need to decide what a table or a column means; just give your engine's order.
- `text`: **exactly as recognized.** Do not correct it, normalize it, change case, strip accents, fix digits (`O`/`0`, `1`/`l`), join
  broken words or "improve" anything. If a character is doubtful, keep what the engine returned and use the flags in section 7.
  Do not drop low-confidence text.
- `bbox`: see section 5; may be `null` when your engine gives no position for that text.
- `confidence`: see section 7; may be `null`.

## 5. Coordinates

- **Unit:** pixels of the image file named in the request.
- **Origin:** the top-left corner of the image. `x` grows to the right, `y` grows downward.
- **Box:** `[x0, y0, x1, y1]` with `x0 <= x1` and `y0 <= y1`: the axis-aligned rectangle around the text (for tilted text, the
  smallest axis-aligned rectangle that contains it). `[x0, y0]` is the top-left corner and `[x1, y1]` the bottom-right corner.
- **Not normalized:** values are pixels, not fractions of the width/height. (A response whose boxes all look like fractions gets a
  warning.)
- **Inside the image:** `0 <= x <= width`, `0 <= y <= height`. Overshoots of up to 2 pixels are tolerated; larger ones are reported.
- **`image` in each non-failed page** repeats the pixel size you read (`width`, `height`) and `coordinate_system` must be the exact
  string `image_pixels_top_left`. The size must equal the request's size; if it does not, the response is rejected because the
  coordinates could not be matched to the page.
- **Rotation:** the image is already upright (`rotation_applied_deg` says what was applied). If the *content* of the picture is itself
  turned or skewed (a scanned page placed crooked), say so with the page flag `rotated` or `skewed`; the box is still the
  axis-aligned rectangle in image pixels.

**Your pixel boxes are the source coordinates.** Ragab's side stores each `bbox` exactly as you returned it, in pixels. When it needs PDF
points it computes a separate, *derived* value from your pixel box (points = pixels × 72 / dpi, plus the rotation handling); that value
never replaces your `bbox` and is never sent back to you. You never convert coordinates to points, and you never send anything but pixels.

## 6. Blocks without a box, empty and failed pages

- A block may have `"bbox": null`. Its text is kept; later stages simply cannot use its position.
- A page with no text is `no_text_found` with `"blocks": []`.
- A failed page has `"image": null` (or the image size if you know it), `"blocks": []` and a `failure`.

## 7. Confidence and low confidence

- `confidence` is **optional** and keeps **the engine's own meaning**. Do not invent a value when the engine gives none (use `null`),
  and do not rescale it to look like a percentage. It may be 0–1, 0–100, a log-probability, per word averaged per line, …: whatever the
  engine reports.
- Put what you know about it in `engine.confidence_semantics` (scale, level: character/word/line, how the line value was obtained). If
  you send confidence values and leave this `null`, the validator warns.
- **There is no universal threshold.** You may add the block flag `low_confidence` only according to a rule that belongs to your
  engine, and that rule must be written in `engine.low_confidence_rule` (for example "the engine's line confidence is below 0.5").
  If you do not set the flag, leave `low_confidence_rule` as `null`.
- **Never discard a low-confidence block.** Keep the text and flag it; Ragab's side decides what to do with it.

## 8. Quality flags (image conditions, not meaning)

Page-level `quality_flags` (a list, possibly empty), describing the image: `skewed`, `rotated`, `blurry`, `low_contrast`,
`cropped_edge` (text cut off at an edge), `occluded` (something covers text, for example a stamp), `unreadable_region` (a part of the
page could not be read).
Block-level `quality_flags`: `low_confidence` (section 7), `occluded`, `unreadable_region`.
Unknown flags are accepted with a warning and kept. Flags describe what you can see in the picture; they never say what a text means.
A part that could not be read must not be reported as if the document did not contain it.

## 9. What the OCR side never does

Classify the document, decide its type, identify fields (number, date, total, party, …), run NER, interpret or normalize values (dates,
amounts, units, currencies), infer table headers, rows, columns, cell meaning or relationships, translate, correct spelling, decide
whether a text is business-relevant, or modify the page images. Text inside a table is returned like any other text: line blocks with
positions and order.

## 10. Validation

`ocr_handoff_validator.py` (standard library only; tested with Python 3.14) checks requests and responses with the same rules Ragab's integration
uses:

```
python ocr_handoff_validator.py --request outgoing/d_xxx/request.json --images-root outgoing
python ocr_handoff_validator.py --request outgoing/d_xxx/request.json --response incoming/d_xxx/response.json
```

Exit code 0 = valid, 1 = invalid, 2 = a file could not be read. Add `--json` for machine-readable output.

**Errors** (response rejected, nothing from it is merged): wrong `schema_version`; `document_id` not opaque-shaped or different from the
request; unknown/missing key; missing, extra or duplicate page; `status` not one of the three; `failed` page without `failure`;
`failure` on a non-failed page; `text_found` without blocks; blocks on an empty/failed page; image size different from the request;
wrong `coordinate_system`; duplicate `block_id` or `reading_order`; bad `bbox` (not four finite numbers, or `x1 < x0`, `y1 < y0`); non-string
`text`; non-numeric `confidence`; unusable `level`.

**Warnings** (kept, reported): confidence without `confidence_semantics`; `low_confidence` flag without a documented rule or without a
confidence value; boxes outside the image; boxes that look normalized; unknown quality flag; pages not in ascending order; empty text.

The JSON Schemas (`ocr_request.schema.json`, `ocr_response.schema.json`) describe the structural part; the validator also checks what a
schema cannot (document id match, requested pages, duplicates, image size, uniqueness).

## 11. Versioning

This is interface **0.1**. A change that alters the meaning of a field or adds/removes a required field will get a new
`schema_version`. Ragab's side rejects a response whose `schema_version` it does not know.
