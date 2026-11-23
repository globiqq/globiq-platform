# OCR/CV responsibility for the handoff (interface 0.1)

This is a **summary** of who does what in the OCR handoff, written to match `HANDOFF_SPEC.md`. If the two ever differ, the
specification governs the exchange (and the difference should be reported). It follows the project owner's decision that the OCR/CV side
does **OCR only**.

**It does not edit or replace the original shared OCR/CV guide.** That guide is not part of this package and is unchanged. Where it asks
the OCR side for more than this handoff (candidate fields, field-level understanding, table row relations, per-field partial-failure
reasons), those items are simply **not part of this exchange**. `GUIDE_ADDENDUM_OCR_ONLY.md` is a **proposal** listing the guide lines
that would need to change; it has no effect until the owner decides what to do with the guide.

## You own: OCR / CV only

You return, for each page image you receive:

- the recognized text, **exactly as the engine read it**;
- **line-level** text blocks (`level: "line"`);
- the **reading order** of the blocks;
- each block's **position** in **image pixels, origin top-left** (or `null` when your engine gives none). These pixel boxes are the
  source coordinates; they are kept unchanged and never replaced by anything converted;
- the engine's **actual confidence** when it provides one (otherwise `null`) and, if you use it, a `low_confidence` flag set by a rule
  that belongs to your engine and is written down;
- **image-quality flags** for the page or block (`skewed`, `rotated`, `blurry`, `low_contrast`, `cropped_edge`, `occluded`,
  `unreadable_region`, and `low_confidence` per block);
- the **engine name and version**, and what its confidence means if that is known;
- a **status per page**: `text_found`, `no_text_found` or `failed` (with a failure code and message).

Text that appears inside tables is returned like any other text: separate line blocks with positions and reading order.

## Ragab's side owns

Everything else:

| Ragab's side |
|---|
| Rendering PDF pages to PNG (150 dpi by default), applying and recording the page rotation |
| Deciding which pages need OCR |
| Creating the random opaque `document_id` |
| Validating your response |
| Merging OCR pages with pages that have a text layer: one text source per page, original order kept, and every page marked as coming from OCR or from the PDF text layer |
| Deriving PDF-point coordinates from your pixel boxes when needed (never replacing your pixel boxes) |
| All NLP and interpretation downstream: document type, fields, NER, normalization, tables, party roles |

## You do not do

- classify the document or guess its type;
- identify semantic fields (number, date, party, total, items, …) or propose candidate fields;
- named-entity recognition;
- interpret, correct or normalize values (dates, amounts, units, currencies, digits, spelling);
- infer table headers, rows, columns, cell meaning or relationships between cells;
- regroup lines or words into fields, rows or tables;
- translate, summarize or judge whether text matters;
- render PDFs, decide which pages need OCR, merge your output with text pages, convert coordinates, or change Ragab's pipeline;
- drop or hide low-confidence text.

## If something does not fit

If your engine cannot give line-level blocks, has no positions, uses a confidence you cannot describe, or you think the interface needs
another field: tell Ragab. Do not add keys the validator rejects, and do not move NLP work onto the OCR side to compensate.
