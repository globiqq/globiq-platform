# OCR sample set: provenance, diversity and what was shared

Date: 2026-11-21. Purpose: a small set of page images for the OCR/CV side to test the handoff interface 0.1. **Private working note
(not part of `for_asmaa.zip`).** The builder is `build_ocr_samples.py`; the inspection output is `private/inspection.json`.

## Provenance (what is and is not established)

- Source: the `scans` configuration of the dataset used throughout this project (`train` split, 88,799 rows; validation 15,829; test
  15,895). The dataset card on the Hub carries the license tag **apache-2.0** (a card tag, not independently verified).
- Rows are **template-generated** renderings (fictional companies and addresses are visible in the images), degraded to look like scans
  or camera photos. They were not human-reviewed. Whether `scans` rows correspond to the PDFs of the typed configs is not checked (OI-16).
- Every `scans` row carries columns that must not be shared: the document type, a source document id, the ground-truth words, the
  field-label boxes, the profile (`photo`/`scan`) and the degradation parameters. **None of them was written to the shareable folder.**
  The words and boxes columns were never saved anywhere by the builder.

## Diversity inspection (done before building; gate stated in the script)

160 rows from 40 windows of 4 consecutive rows spread across the train split, 140 distinct documents.

| Measure | Result | Gate |
|---|---|---|
| Document types present | 10 of the 13 dataset types (`employment_certificate`, `inventory_report`, `payslip` did not appear in the sampled windows) | at least 8: passed |
| Profiles | photo 52, scan 108 | both, at least 3 rows each: passed |
| Documents with two or more pages fetched completely | 18 | at least 2: passed |
| Page sizes | 1241x1754 (148 rows), 875x1241 (12 rows) | informational |
| Page index | 0: 135, 1: 21, 2: 3, 3: 1 | informational |

The gate thresholds are an operational choice made in the script. The gate passed, so the set was built. Limits: the three small
document types are not covered, the language of each document was not recorded (so French coverage is unknown), and 140 documents are
a very small fraction of the config.

## What was built and shared

10 documents, 13 page images (one per type for 10 types: 6 flat-scan style, 4 photo style; three documents have two pages and one has its
second page only, on purpose; one document is A5-sized). Each image was decoded and re-encoded to PNG at 150 dpi with a fresh encoder; the
result carries only the chunks IHDR, pHYs, IDAT, IEND (checked). File names and ids are random (`d_` + 12 hex). The shareable folder
`staging/sample_inputs/` holds the images, one `request.json` per document and `MANIFEST.csv` (id, page, file, width, height). Visible
printed text is the OCR input and was left as is.

Two images were looked at after building: a photo-style quotation and a flat-scan-style receipt. Both are legible and show only the
printed document.

## What this set is not

Synthetic **interface/testing samples, not a real-world OCR benchmark**. There is no expected text for the OCR side, and none is used here
yet. The private ground truth was not downloaded, so no OCR accuracy can be computed from this set without a new, explicitly approved step.
The id-to-source mapping (`private/id_to_source.json`, with the type and profile of each document) stays here and is never packaged.
