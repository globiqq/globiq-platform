# OCR evaluation report: synthetic-validation

## Dataset

> SYNTHETIC documents generated for this evaluation. Ground truth is exact by construction. These are not real-world accuracy figures.

> validation = development split (layout families 1-3); the only split used for tuning

| | Value | Detail |
|---|---:|---|
| Dataset | synthetic-validation |  |
| Documents scored | 408 | 396 regular, 12 seeded test cases; 408 selected |
| Skipped documents | 0 |  |
| Pages processed | 450 | 428 scored for accuracy (regular documents); 0 without ground truth |
| Failed pages | 3 | 3 expected (seeded corrupt files), 0 unexpected |
| Document types | 4 | bill_of_lading, commercial_invoice, packing_list, purchase_order |

## Overall OCR metrics

Unit and denominator are shown for every rate. Definitions: docs/EVALUATION_METRICS.md, section 9.

| metric | value | numerator / denominator | unit |
|---|---:|---:|---|
| CER (line, whitespace collapsed) | 2.69% | 7,059 / 262,217 | characters |
| Character accuracy | 97.72% | 256,227 / 262,217 | characters |
| WER (raw) | 6.47% | 2,738 / 42,333 | words |
| WER (normalized) | 6.19% | 2,620 / 42,333 | words |
| Exact line accuracy | 92.66% | 14,272 / 15,403 | lines |
| Exact page accuracy | 47.20% | 202 / 428 | pages |
| Detection precision | 87.05% | 13,610 / 15,635 | boxes |
| Detection recall | 69.58% | 13,610 / 19,560 | boxes |
| Detection F1 | 77.34% |  | boxes |
| Critical field accuracy | 89.46% | 8,294 / 9,271 | field values |
| Critical CER | 2.97% | 1,914 / 64,475 | characters |
| Critical accuracy after field validation | 91.24% | 8,459 / 9,271 | field values |

## Text detection

One-to-one matching of OCR line boxes to printed strings at IoU >= 0.5.

| | Value | Detail |
|---|---:|---|
| Printed strings (ground truth) | 19,560 |  |
| OCR line boxes | 15,635 | 97 more ignored (over stamped/cut text only) |
| Matched | 13,610 |  |
| Missing text (not detected at all) | 408 |  |
| Strings inside a merged line box | 5,473 | in 2,496 merged boxes |
| Strings only partly boxed | 69 |  |
| Fragmented strings (split over 2+ boxes) | 61 | 158 boxes |
| Extra boxes over no printed text | 135 |  |
| Duplicate / partial boxes | 0 / 161 |  |
| Mean IoU of matched boxes | 0.800 | n = 13,610 |

## Critical field analysis

Critical values: identifiers (invoice, PO, B/L, container, seal, IBAN, SWIFT, tax ID, HS code, item code), amounts, quantities, dates, currency. Correct = copied exactly; a high confidence never makes a value correct.

Under handoff 0.1 the OCR returns lines, not fields: this measures transcription of printed values, not field extraction.

| | Value | Detail |
|---|---:|---|
| Critical fields tested | 9,271 |  |
| Exact matches | 8,294 | 89.46% |
| Incorrect values | 585 | 30 differ only by spaces |
| Missing (no OCR line over the value) | 187 |  |
| Not visible (stamped or cut) | 205 |  |
| Incorrect values flagged low_confidence | 443 | 75.73% |
| Incorrect values NOT flagged | 142 | 129 differ by more than spaces |

| category | n | correct | wrong | missing | hidden | exact | CER | flagged | unflagged |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| amount | 2,134 | 1,869 | 144 | 36 | 85 | 87.58% | 3.24% | 116 | 28 |
| currency | 198 | 192 | 3 | 3 | 0 | 96.97% | 2.02% | 1 | 2 |
| date | 99 | 84 | 9 | 0 | 6 | 84.85% | 0.89% | 2 | 7 |
| identifier | 1,826 | 1,679 | 128 | 11 | 8 | 91.95% | 1.80% | 94 | 34 |
| quantity | 5,014 | 4,470 | 301 | 137 | 106 | 89.15% | 3.73% | 230 | 71 |

| field | category | n | exact | wrong | unflagged |
|---|---|---:|---:|---:|---:|
| bl_number | identifier | 99 | 96.97% | 2 | 2 |
| container_number | identifier | 99 | 93.94% | 6 | 1 |
| currency | currency | 198 | 96.97% | 3 | 2 |
| hs_code | identifier | 440 | 89.32% | 33 | 4 |
| iban | identifier | 44 | 43.18% | 25 | 10 |
| invoice_number | identifier | 209 | 91.39% | 17 | 4 |
| po_number | identifier | 286 | 94.06% | 16 | 8 |
| shipped_on_board_date | date | 99 | 84.85% | 9 | 7 |
| total_value | amount | 198 | 91.41% | 15 | 1 |

| condition | field | printed | OCR |
|---|---|---|---|
| clean | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` |
| blur | amount#0 | `389,920.06` | `389.920 06` |
| low_res | iban | `GB58OFXI03603665258293` | `GB580FX103603665258293` |
| skew | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` |
| rot90 | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` |
| rot180 | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` |
| noise_jpeg | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` |
| shadow_low_contrast | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` |
| stamp | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` |
| crop_edge | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` |
| photo | amount#3 | `438,628.60` | `438.628 60` |
| blur | cbm | `7.08` | `7 08` |

## Critical field validation (post-OCR, by field type)

globiq_ocr.field_validation run on each critical value with its field type and the line's low_confidence flag, as the NLP side would after extracting the field. The OCR response is unchanged.

Look-alike characters are corrected only when a checksum confirms it (IBAN, container number); separator repairs only on lines not flagged low_confidence; everything else is a suggestion.

no hints = field type only. convention = the document uses '.' as decimal point and 2 decimals for money (inferable from its other amounts). Details: docs/FIELD_VALIDATION.md.

|  | no hints | convention known |
|---|---:|---:|
| Correct after validation | 84.18% (7,804 / 9,271) | 91.24% (8,459 / 9,271) |
|   accepted as read (OCR exact) | 7,666 | 8,294 |
|   same value, different format | 46 | 70 |
|   corrected to the right value | 92 | 95 |
| Wrong corrections | 2 | 2 |
| Wrong value accepted unchanged | 187 | 161 |
| Wrong value rejected for review | 189 | 257 |
| Correct value rejected (false alarm) | 724 | 0 |
| Missing / not visible | 160 / 205 | 187 / 205 |
| Accepted values that are wrong | 2.36% (189 / 7,993) | 1.89% (163 / 8,622) |
| Values sent to review | 10.25% (913 / 8,906) | 2.89% (257 / 8,879) |
| Wrong values neither flagged nor rejected | 7.17% (37 / 516) | 5.81% (34 / 585) |

## Confidence warning effectiveness (low_confidence)

Positive = the output is wrong. TP wrong+flagged, FP right+flagged, FN wrong+unflagged, TN right+unflagged.

| unit | TP | FP | FN | TN | precision | recall | F1 | miss rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| lines | 780 | 548 | 351 | 13,724 | 58.73% | 68.97% | 63.44% | 31.03% |
| critical values | 443 | 499 | 142 | 7,795 | 47.03% | 75.73% | 58.03% | 24.27% |

## Performance by document type

Types discovered from the dataset metadata. s/page = page-weighted mean of per-document times.

Best: packing_list; worst: bill_of_lading (ranked by line CER, whitespace collapsed (lower is better)).

| type | docs | pages | CER | WER | exact lines | det P / R / F1 | critical | s/page | failed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bill_of_lading | 99 | 132 | 3.35% | 5.38% | 92.18% | 93.1 / 88.4 / 90.7 | 90.41% | 2.53 | 0 |
| commercial_invoice | 99 | 99 | 2.65% | 7.45% | 92.32% | 85.3 / 69.0 / 76.3 | 89.30% | 2.58 | 0 |
| packing_list | 99 | 99 | 2.27% | 6.11% | 93.03% | 87.4 / 66.0 / 75.2 | 88.99% | 2.54 | 0 |
| purchase_order | 99 | 99 | 2.36% | 7.14% | 93.20% | 81.2 / 56.6 / 66.7 | 89.31% | 2.67 | 0 |

## Image quality: damage applied by the generator

Each document is damaged once per condition, so every row covers the same documents.

| condition | docs | pages | CER | WER | exact lines | det P / R / F1 | critical | s/page | failed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| clean | 36 | 39 | 0.85% | 0.25% | 98.98% | 88.6 / 72.7 / 79.9 | 99.41% | 2.37 | 0 |
| blur | 36 | 39 | 16.97% | 42.66% | 38.27% | 85.3 / 56.0 / 67.6 | 35.11% | 3.18 | 0 |
| low_res | 36 | 39 | 0.37% | 0.79% | 98.33% | 88.2 / 70.2 / 78.2 | 99.17% | 1.81 | 0 |
| skew | 36 | 39 | 0.39% | 0.38% | 98.97% | 87.8 / 71.1 / 78.6 | 99.29% | 2.56 | 0 |
| rot90 | 36 | 39 | 0.73% | 0.25% | 98.98% | 88.6 / 72.7 / 79.9 | 99.41% | 2.88 | 0 |
| rot180 | 36 | 39 | 0.85% | 0.25% | 98.98% | 88.6 / 72.7 / 79.9 | 99.41% | 3.10 | 0 |
| noise_jpeg | 36 | 39 | 0.74% | 0.56% | 98.30% | 88.7 / 72.5 / 79.8 | 98.93% | 2.67 | 0 |
| shadow_low_contrast | 36 | 39 | 0.99% | 0.69% | 97.90% | 88.6 / 72.6 / 79.8 | 97.63% | 2.21 | 0 |
| stamp | 36 | 39 | 1.29% | 6.98% | 97.99% | 79.9 / 71.1 / 75.2 | 93.10% | 2.42 | 0 |
| crop_edge | 36 | 39 | 1.99% | 8.53% | 96.06% | 87.5 / 73.8 / 80.1 | 81.14% | 2.06 | 0 |
| photo | 36 | 39 | 4.19% | 10.07% | 86.14% | 85.3 / 60.5 / 70.8 | 81.49% | 3.06 | 0 |

## Image quality: flags raised by the OCR pipeline

Pages grouped by the quality flags the pipeline itself set (a page can carry several). 'none' = no page flag. Time per flag is not separable (N/A).

| page flag | docs | pages | CER | WER | exact lines | det P / R / F1 | critical | s/page | failed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| rotated | 72 | 78 | 0.79% | 0.25% | 98.98% | 88.6 / 72.7 / 79.9 | 99.41% | N/A | 0 |
| skewed | 75 | 81 | 2.25% | 5.13% | 93.09% | 86.6 / 65.7 / 74.7 | 90.56% | N/A | 0 |
| blurry | 72 | 75 | 10.64% | 26.50% | 63.02% | 85.3 / 58.2 / 69.2 | 58.11% | N/A | 0 |
| low_contrast | 60 | 63 | 3.62% | 8.78% | 87.61% | 88.4 / 69.2 / 77.7 | 86.71% | N/A | 0 |
| cropped_edge | 28 | 28 | 2.59% | 11.15% | 95.02% | 86.2 / 72.3 / 78.6 | 77.27% | N/A | 0 |
| occluded | 36 | 39 | 1.29% | 6.98% | 97.99% | 79.9 / 71.1 / 75.2 | 93.10% | N/A | 0 |
| unreadable_region | 12 | 12 | 6.90% | 18.31% | 77.19% | 89.9 / 65.1 / 75.5 | 75.81% | N/A | 0 |
| none | 117 | 129 | 0.63% | 0.59% | 98.52% | 88.7 / 72.3 / 79.7 | 98.89% | N/A | 0 |

## Character confusion analysis

Character alignment of every line: 256,227 correct, 1,320 substitutions, 4,670 deletions, 1,069 insertions. ∅ = no character (deletion or insertion), ␠ = space.

| actual -> predicted | count | % of errors | % of substitutions |
|---|---:|---:|---:|
| ␠ -> ∅ | 323 | 4.6% | - |
| . -> ∅ | 262 | 3.7% | - |
| : -> ∅ | 224 | 3.2% | - |
| r -> ∅ | 198 | 2.8% | - |
| , -> ∅ | 197 | 2.8% | - |
| e -> ∅ | 174 | 2.5% | - |
| , -> . | 173 | 2.5% | 13.1% |
| ∅ -> ␠ | 163 | 2.3% | - |
| a -> ∅ | 158 | 2.2% | - |
| t -> ∅ | 154 | 2.2% | - |
| i -> ∅ | 149 | 2.1% | - |
| 2 -> ∅ | 141 | 2.0% | - |
| 3 -> ∅ | 140 | 2.0% | - |
| . -> ␠ | 134 | 1.9% | 10.2% |
| 4 -> ∅ | 125 | 1.8% | - |
| n -> ∅ | 107 | 1.5% | - |
| C -> ∅ | 103 | 1.5% | - |
| S -> ∅ | 103 | 1.5% | - |
| 8 -> ∅ | 99 | 1.4% | - |
| P -> ∅ | 93 | 1.3% | - |

| look-alike pair | one way | other way |
|---|---:|---:|
| O/0 | O->0 10 | 0->O 14 |
| I/1 | I->1 73 | 1->I 3 |
| l/1 | l->1 0 | 1->l 7 |
| S/5 | S->5 6 | 5->S 12 |
| B/8 | B->8 1 | 8->B 3 |
| G/6 | G->6 0 | 6->G 1 |
| ,/. | ,->. 173 | .->, 2 |
| $/5 | $->5 0 | 5->$ 2 |

## Reliability

Times are per document (process_request time / its pages); per-page latency is not measured (see N/A).

Timed: request validation, PNG decoding, preprocessing, OCR, quality checks, response validation.

| | Value | Detail |
|---|---:|---|
| Average time per page | 2.58 s | page-weighted mean |
| Median time per page | 2.54 s | median of per-document means |
| Maximum time per page | 4.18 s | largest per-document mean |
| Successful page rate | 99.33% | 447 / 450 |
| Failed page rate | 0.67% | 3 / 450 |
| Skipped documents | 0 |  |
| Timing source |  | saved run (rescore: timings copied from the run that produced the responses) |
| Hardware |  | not recorded for the run that produced these timings |

## Not available

Per-page processing time (max, p95 per page): process_request handles a whole document; only its total time is measured. Times are reported per document (mean seconds per page); for one-page documents this equals the page time.

OCR accuracy before vs after preprocessing: the pipeline has no switch to run OCR without its preprocessing; adding one would change the OCR logic, which is out of scope. A valid comparison needs that switch and a fresh OCR run.

Real-document accuracy: this run evaluates synthetic documents only; no figure here is a real-world accuracy.

Document date as a critical field: only shipped_on_board_date is labelled as a date field in the generator truth.
