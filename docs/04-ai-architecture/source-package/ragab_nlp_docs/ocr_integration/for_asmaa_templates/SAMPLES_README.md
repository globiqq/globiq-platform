# Sample inputs — INTERFACE / TESTING SAMPLES ONLY

These page images are **synthetic** (generated, not photographed real business documents). They are provided so you can run your
pipeline end to end and check your `response.json` against the validator. **They are not a real-world OCR benchmark** and results on them
say little about how an engine performs on real scanned or photographed documents.

## What is here

- `MANIFEST.csv`: `document_id`, `page_number`, `image_file`, width and height in pixels for every image.
- One folder per document: `<document_id>/request.json` and the page images `pNNNN.png`.
- Image paths inside each request are relative to this `sample_inputs/` folder; use `--images-root sample_inputs` with the validator.

## What the samples contain

- A mix of flat-scan style and camera-photo style renderings (the photo style is tilted and blurred, the scan style has speckle noise).
  The printed text may be English or French. Page sizes are not all the same: take the real pixel size from each request.
- Some documents have two pages. One document contains only its **second** page, on purpose: pages that are not sent are skipped, so
  `page_number` can start above 1.
- The **printed text in the images is the OCR input** and is visible to you. Nothing else about the samples is provided: no
  labels, no expected text, no boxes, no source information. The `document_id`s are random.

## What is not here

There is no ground truth. You are not asked to reach any accuracy figure on these samples; the goal is a valid, honest response in the
agreed format (`VALID` from the validator), with the engine's real confidence if it has one and flags where the image is hard to read.
