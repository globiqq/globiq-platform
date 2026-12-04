# OCR/CV handoff package — interface 0.1

This folder is everything you need to build the OCR side of the Document Agent handoff. It is a **starting proposal (version 0.1)**,
not a final project contract.

## Your job in one paragraph

You receive page **images** (PNG) and a small `request.json` for each document. You read the text in the images with an OCR engine of
your choice and write a `response.json` with: the recognized text exactly as read, one block per text **line**, the reading order, each
line's position in **image pixels** (origin top-left), the engine's own confidence **only if it has one**, and flags describing the
image quality. You name your engine and its version. **That is all.** You do not classify documents, identify fields, run NER,
interpret or normalize values, or work out tables. Rendering PDFs to images, choosing which pages need OCR, validating your
response, merging it with the text pages and all the NLP are on Ragab's side. Read `docs/OCR_RESPONSIBILITY.md` first, then
`docs/HANDOFF_SPEC.md` (the interface that governs the exchange). `docs/GUIDE_ADDENDUM_OCR_ONLY.md` is only a proposal for the
owner to review; no document in this package overrides another, and none edits the original shared guide.

## What is in the folder

| Path | What it is |
|---|---|
| `docs/OCR_RESPONSIBILITY.md` | What you do, what you do not do, and what Ragab's side does (a summary that matches the specification) |
| `docs/HANDOFF_SPEC.md` | **The interface that governs the exchange**: request, response, coordinates, statuses, confidence, flags, validation, and a map of which document governs what |
| `docs/GUIDE_ADDENDUM_OCR_ONLY.md` | A **PROPOSAL** showing how the original shared OCR/CV guide could be aligned with the OCR-only boundary. It does **not** modify or replace that guide (which is not in this package and is unchanged) and has no effect on the exchange |
| `schemas/ocr_request.schema.json`, `schemas/ocr_response.schema.json` | JSON Schemas (structure only) |
| `examples/example_request.json`, `examples/example_response.json` | A valid request and a valid response, including a low-confidence block, a block without a box, an empty page and a failed page |
| `tools/ocr_handoff_validator.py` | The validator Ragab's side uses too (Python standard library only) |
| `sample_inputs/` | Page images and request files to try your pipeline on. **Synthetic interface/testing samples, not real-world OCR benchmarks.** See `sample_inputs/SAMPLES_README.md` |
| `CHECKSUMS.sha256` | SHA-256 of every file here, to check nothing was changed in transit |

## How to try it

1. Look at `sample_inputs/MANIFEST.csv` and one request, for example `sample_inputs/<document_id>/request.json`.
2. For each request, read every image it lists (paths are relative to `sample_inputs/`) with your OCR engine.
3. Write `incoming/<document_id>/response.json` (create the `incoming/` folder next to `sample_inputs/`). Use exactly the same
   `document_id` as the request and one entry for **every** requested page.
4. Check it:

   ```
   python tools/ocr_handoff_validator.py --request sample_inputs/<document_id>/request.json --images-root sample_inputs --response incoming/<document_id>/response.json
   ```

   `VALID` means the structure and the cross-checks against the request pass. Warnings are not failures but should be read.
5. Send the `incoming/` folder back to Ragab.

## The rules you are most likely to trip over

- **Pages are 1-based** and only the pages that need OCR are sent, so numbers can skip.
- **Coordinates are pixels of the image file you were given**, origin at the top-left, `[x0, y0, x1, y1]`. Do not rotate, crop or resize
  the image and then report coordinates for the changed copy; convert back to the original pixels. Never send PDF points: Ragab's side
  keeps your pixel boxes unchanged and derives any point values itself.
- **Text is returned as the engine read it.** No correction, no normalization, no dropping of doubtful text.
- **Confidence is optional and keeps the engine's meaning.** Use `null` if the engine has none. Set `low_confidence` only by a rule that
  belongs to your engine and that you wrote down in `engine.low_confidence_rule`. Low confidence is never a failed page.
- **No extra keys.** The validator rejects any key that is not in the specification (for example `fields`, `table`, `entities`
  or any key that names what a document is).
- **Every requested page must be answered exactly once**, even if it failed (`status: "failed"` with a `failure` code and message) or has
  no text (`status: "no_text_found"`).

If something in the interface does not fit your engine, do not work around it quietly: tell Ragab so the interface can be changed
deliberately.
