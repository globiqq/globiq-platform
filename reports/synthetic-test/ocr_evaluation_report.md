# OCR evaluation report: synthetic-test

## Dataset

> SYNTHETIC documents generated for this evaluation. Ground truth is exact by construction. These are not real-world accuracy figures.

> test = held-out split (layout families 4-6); not used for tuning

| | Value | Detail |
|---|---:|---|
| Dataset | synthetic-test |  |
| Documents scored | 408 | 396 regular, 12 seeded test cases; 408 selected |
| Skipped documents | 0 |  |
| Pages processed | 439 | 418 scored for accuracy (regular documents); 0 without ground truth |
| Failed pages | 3 | 3 expected (seeded corrupt files), 0 unexpected |
| Document types | 4 | bill_of_lading, commercial_invoice, packing_list, purchase_order |

## Overall OCR metrics

Unit and denominator are shown for every rate. Definitions: docs/EVALUATION_METRICS.md, section 9.

| metric | value | numerator / denominator | unit |
|---|---:|---:|---|
| CER (line, whitespace collapsed) | 2.53% | 6,447 / 254,650 | characters |
| Character accuracy | 97.80% | 249,043 / 254,650 | characters |
| WER (raw) | 9.25% | 3,897 / 42,150 | words |
| WER (normalized) | 8.62% | 3,632 / 42,150 | words |
| Exact line accuracy | 89.83% | 14,005 / 15,591 | lines |
| Exact page accuracy | 36.12% | 151 / 418 | pages |
| Detection precision | 85.75% | 13,560 / 15,814 | boxes |
| Detection recall | 66.77% | 13,560 / 20,308 | boxes |
| Detection F1 | 75.08% |  | boxes |
| Critical field accuracy | 84.29% | 7,900 / 9,372 | field values |
| Critical CER | 5.16% | 3,350 / 64,921 | characters |
| Critical accuracy after field validation | 88.72% | 8,315 / 9,372 | field values |

## Text detection

One-to-one matching of OCR line boxes to printed strings at IoU >= 0.5.

| | Value | Detail |
|---|---:|---|
| Printed strings (ground truth) | 20,308 |  |
| OCR line boxes | 15,814 | 60 more ignored (over stamped/cut text only) |
| Matched | 13,560 |  |
| Missing text (not detected at all) | 475 |  |
| Strings inside a merged line box | 6,256 | in 2,903 merged boxes |
| Strings only partly boxed | 17 |  |
| Fragmented strings (split over 2+ boxes) | 47 | 96 boxes |
| Extra boxes over no printed text | 172 |  |
| Duplicate / partial boxes | 0 / 66 |  |
| Mean IoU of matched boxes | 0.809 | n = 13,560 |

## Critical field analysis

Critical values: identifiers (invoice, PO, B/L, container, seal, IBAN, SWIFT, tax ID, HS code, item code), amounts, quantities, dates, currency. Correct = copied exactly; a high confidence never makes a value correct.

Under handoff 0.1 the OCR returns lines, not fields: this measures transcription of printed values, not field extraction.

| | Value | Detail |
|---|---:|---|
| Critical fields tested | 9,372 |  |
| Exact matches | 7,900 | 84.29% |
| Incorrect values | 1,026 | 271 differ only by spaces |
| Missing (no OCR line over the value) | 246 |  |
| Not visible (stamped or cut) | 200 |  |
| Incorrect values flagged low_confidence | 635 | 61.89% |
| Incorrect values NOT flagged | 391 | 248 differ by more than spaces |

| category | n | correct | wrong | missing | hidden | exact | CER | flagged | unflagged |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| amount | 2,002 | 1,576 | 263 | 72 | 91 | 78.72% | 6.59% | 151 | 112 |
| currency | 198 | 185 | 3 | 10 | 0 | 93.43% | 6.23% | 2 | 1 |
| date | 99 | 98 | 1 | 0 | 0 | 98.99% | 0.19% | 1 | 0 |
| identifier | 1,870 | 1,472 | 356 | 31 | 11 | 78.72% | 5.00% | 223 | 133 |
| quantity | 5,203 | 4,569 | 403 | 133 | 98 | 87.81% | 4.71% | 258 | 145 |

| field | category | n | exact | wrong | unflagged |
|---|---|---:|---:|---:|---:|
| bl_number | identifier | 99 | 89.90% | 5 | 0 |
| container_number | identifier | 99 | 87.88% | 6 | 2 |
| currency | currency | 198 | 93.43% | 3 | 1 |
| hs_code | identifier | 473 | 65.33% | 153 | 91 |
| iban | identifier | 66 | 68.18% | 21 | 11 |
| invoice_number | identifier | 220 | 85.00% | 32 | 5 |
| po_number | identifier | 264 | 82.58% | 46 | 12 |
| shipped_on_board_date | date | 99 | 98.99% | 1 | 0 |
| total_value | amount | 198 | 73.74% | 48 | 24 |

| condition | field | printed | OCR |
|---|---|---|---|
| clean | hs_code#0 | `8911.46.92` | `8911 46 92` |
| blur | amount#0 | `301,794.58` | `301, 704.58` |
| low_res | cbm#2 | `11.61` | `1161` |
| skew | cbm#2 | `21.80` | `2180` |
| rot90 | hs_code#0 | `8911.46.92` | `8911 46 92` |
| rot180 | hs_code#0 | `8911.46.92` | `8911 46 92` |
| noise_jpeg | cbm#2 | `11.61` | `1161` |
| shadow_low_contrast | iban | `GB09QLPP21218148541625` | `GBO9QLPP21218148541625` |
| stamp | hs_code#0 | `3096.22.64` | `3096.22 64` |
| crop_edge | hs_code#0 | `8911.46.92` | `8911 46 92` |
| photo | amount#1 | `2,924.86` | `29248` |
| clean | iban | `GB09QLPP21218148541625` | `GBO9QLPP21218148541625` |

## Critical field validation (post-OCR, by field type)

globiq_ocr.field_validation run on each critical value with its field type and the line's low_confidence flag, as the NLP side would after extracting the field. The OCR response is unchanged.

Look-alike characters are corrected only when a checksum confirms it (IBAN, container number); separator repairs only on lines not flagged low_confidence; everything else is a suggestion.

no hints = field type only. convention = the document uses '.' as decimal point and 2 decimals for money (inferable from its other amounts). Details: docs/FIELD_VALIDATION.md.

|  | no hints | convention known |
|---|---:|---:|
| Correct after validation | 82.90% (7,769 / 9,372) | 88.72% (8,315 / 9,372) |
|   accepted as read (OCR exact) | 7,384 | 7,900 |
|   same value, different format | 146 | 161 |
|   corrected to the right value | 239 | 254 |
| Wrong corrections | 9 | 10 |
| Wrong value accepted unchanged | 214 | 192 |
| Wrong value rejected for review | 348 | 409 |
| Correct value rejected (false alarm) | 603 | 0 |
| Missing / not visible | 229 / 200 | 246 / 200 |
| Accepted values that are wrong | 2.79% (223 / 7,992) | 2.37% (202 / 8,517) |
| Values sent to review | 10.63% (951 / 8,943) | 4.58% (409 / 8,926) |
| Wrong values neither flagged nor rejected | 6.69% (64 / 956) | 5.95% (61 / 1,026) |

## Confidence warning effectiveness (low_confidence)

Positive = the output is wrong. TP wrong+flagged, FP right+flagged, FN wrong+unflagged, TN right+unflagged.

| unit | TP | FP | FN | TN | precision | recall | F1 | miss rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| lines | 1,105 | 573 | 481 | 13,432 | 65.85% | 69.67% | 67.71% | 30.33% |
| critical values | 635 | 600 | 391 | 7,300 | 51.42% | 61.89% | 56.17% | 38.11% |

## Performance by document type

Types discovered from the dataset metadata. s/page = page-weighted mean of per-document times.

Best: bill_of_lading; worst: purchase_order (ranked by line CER, whitespace collapsed (lower is better)).

| type | docs | pages | CER | WER | exact lines | det P / R / F1 | critical | s/page | failed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bill_of_lading | 99 | 121 | 1.85% | 5.95% | 92.76% | 93.9 / 85.6 / 89.5 | 91.25% | 2.61 | 0 |
| commercial_invoice | 99 | 99 | 2.59% | 9.39% | 89.71% | 84.5 / 66.9 / 74.6 | 84.51% | 2.58 | 0 |
| packing_list | 99 | 99 | 2.60% | 8.60% | 90.28% | 82.3 / 61.7 / 70.5 | 85.61% | 2.58 | 0 |
| purchase_order | 99 | 99 | 3.19% | 13.58% | 85.99% | 80.9 / 54.9 / 65.4 | 77.42% | 2.61 | 0 |

## Image quality: damage applied by the generator

Each document is damaged once per condition, so every row covers the same documents.

| condition | docs | pages | CER | WER | exact lines | det P / R / F1 | critical | s/page | failed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| clean | 36 | 38 | 0.39% | 3.02% | 96.27% | 87.3 / 68.6 / 76.9 | 94.25% | 2.37 | 0 |
| blur | 36 | 38 | 15.97% | 43.88% | 39.90% | 84.7 / 57.4 / 68.4 | 34.51% | 3.27 | 0 |
| low_res | 36 | 38 | 0.55% | 2.72% | 96.30% | 87.6 / 68.1 / 76.7 | 95.54% | 2.11 | 0 |
| skew | 36 | 38 | 0.33% | 3.05% | 96.27% | 85.5 / 67.0 / 75.1 | 93.90% | 2.54 | 0 |
| rot90 | 36 | 38 | 0.39% | 3.02% | 96.27% | 87.3 / 68.6 / 76.9 | 94.25% | 2.87 | 0 |
| rot180 | 36 | 38 | 0.39% | 3.02% | 96.27% | 87.3 / 68.6 / 76.9 | 94.25% | 3.09 | 0 |
| noise_jpeg | 36 | 38 | 0.39% | 2.00% | 97.22% | 87.5 / 68.7 / 76.9 | 96.24% | 2.66 | 0 |
| shadow_low_contrast | 36 | 38 | 0.44% | 2.97% | 96.54% | 87.3 / 68.6 / 76.8 | 94.13% | 2.23 | 0 |
| stamp | 36 | 38 | 0.95% | 12.05% | 95.72% | 77.4 / 67.9 / 72.3 | 88.73% | 2.40 | 0 |
| crop_edge | 36 | 38 | 1.23% | 6.48% | 95.04% | 87.3 / 71.9 / 78.9 | 78.17% | 2.08 | 0 |
| photo | 36 | 38 | 6.52% | 19.67% | 74.28% | 83.8 / 59.7 / 69.8 | 63.26% | 2.94 | 0 |

## Image quality: flags raised by the OCR pipeline

Pages grouped by the quality flags the pipeline itself set (a page can carry several). 'none' = no page flag. Time per flag is not separable (N/A).

| page flag | docs | pages | CER | WER | exact lines | det P / R / F1 | critical | s/page | failed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| rotated | 72 | 76 | 0.39% | 3.02% | 96.27% | 87.3 / 68.6 / 76.9 | 94.25% | N/A | 0 |
| skewed | 73 | 77 | 3.39% | 11.23% | 86.04% | 84.5 / 63.1 / 72.3 | 78.90% | N/A | 0 |
| blurry | 72 | 76 | 11.25% | 31.78% | 57.49% | 84.2 / 58.6 / 69.1 | 48.88% | N/A | 0 |
| low_contrast | 42 | 44 | 1.18% | 6.30% | 91.71% | 86.5 / 67.6 / 75.9 | 90.75% | N/A | 0 |
| cropped_edge | 15 | 15 | 1.49% | 8.26% | 94.81% | 85.1 / 71.6 / 77.8 | 69.89% | N/A | 0 |
| occluded | 36 | 38 | 0.95% | 12.05% | 95.72% | 77.4 / 67.9 / 72.3 | 88.73% | N/A | 0 |
| unreadable_region | 10 | 10 | 13.00% | 28.39% | 71.26% | 86.0 / 52.7 / 65.4 | 45.64% | N/A | 0 |
| none | 127 | 135 | 0.52% | 3.00% | 96.37% | 87.7 / 69.2 / 77.3 | 93.62% | N/A | 0 |

## Character confusion analysis

Character alignment of every line: 249,043 correct, 2,016 substitutions, 3,591 deletions, 840 insertions. ∅ = no character (deletion or insertion), ␠ = space.

| actual -> predicted | count | % of errors | % of substitutions |
|---|---:|---:|---:|
| ∅ -> ␠ | 456 | 7.1% | - |
| . -> ␠ | 317 | 4.9% | 15.7% |
| . -> ∅ | 312 | 4.8% | - |
| : -> ∅ | 234 | 3.6% | - |
| , -> ∅ | 199 | 3.1% | - |
| 6 -> ∅ | 173 | 2.7% | - |
| 3 -> ∅ | 166 | 2.6% | - |
| , -> . | 150 | 2.3% | 7.4% |
| 8 -> ∅ | 150 | 2.3% | - |
| 1 -> ∅ | 145 | 2.2% | - |
| 2 -> ∅ | 135 | 2.1% | - |
| 5 -> ∅ | 135 | 2.1% | - |
| 0 -> ∅ | 130 | 2.0% | - |
| 4 -> ∅ | 128 | 2.0% | - |
| 9 -> ∅ | 119 | 1.8% | - |
| i -> ∅ | 106 | 1.6% | - |
| o -> ∅ | 95 | 1.5% | - |
| r -> ∅ | 93 | 1.4% | - |
| C -> ∅ | 84 | 1.3% | - |
| M -> ∅ | 79 | 1.2% | - |

| look-alike pair | one way | other way |
|---|---:|---:|
| O/0 | O->0 7 | 0->O 41 |
| I/1 | I->1 14 | 1->I 20 |
| l/1 | l->1 0 | 1->l 13 |
| S/5 | S->5 5 | 5->S 38 |
| B/8 | B->8 4 | 8->B 1 |
| Z/2 | Z->2 0 | 2->Z 3 |
| G/6 | G->6 2 | 6->G 0 |
| ,/. | ,->. 150 | .->, 0 |
| $/5 | $->5 0 | 5->$ 2 |

## Reliability

Times are per document (process_request time / its pages); per-page latency is not measured (see N/A).

Timed: request validation, PNG decoding, preprocessing, OCR, quality checks, response validation.

| | Value | Detail |
|---|---:|---|
| Average time per page | 2.60 s | page-weighted mean |
| Median time per page | 2.52 s | median of per-document means |
| Maximum time per page | 4.17 s | largest per-document mean |
| Successful page rate | 99.32% | 436 / 439 |
| Failed page rate | 0.68% | 3 / 439 |
| Skipped documents | 0 |  |
| Timing source |  | saved run (rescore: timings copied from the run that produced the responses) |
| Hardware |  | not recorded for the run that produced these timings |

## Not available

Per-page processing time (max, p95 per page): process_request handles a whole document; only its total time is measured. Times are reported per document (mean seconds per page); for one-page documents this equals the page time.

OCR accuracy before vs after preprocessing: the pipeline has no switch to run OCR without its preprocessing; adding one would change the OCR logic, which is out of scope. A valid comparison needs that switch and a fresh OCR run.

Real-document accuracy: this run evaluates synthetic documents only; no figure here is a real-world accuracy.

Document date as a critical field: only shipped_on_board_date is labelled as a date field in the generator truth.
