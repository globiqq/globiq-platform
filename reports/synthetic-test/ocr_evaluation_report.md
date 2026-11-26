# OCR evaluation report: synthetic-test

## Dataset

> SYNTHETIC documents generated for this evaluation. Ground truth is exact by construction. These are not real-world accuracy figures.

> test = old test split (layout families 4-6, seeds 1-3); seen by earlier versions and used to diagnose the v0.8 line splitting, so not independent for v0.8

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
| CER (line, whitespace collapsed) | 0.95% | 2,401 / 251,973 | characters |
| Character accuracy | 99.26% | 250,106 / 251,973 | characters |
| WER (raw) | 5.40% | 2,276 / 42,150 | words |
| WER (normalized) | 5.19% | 2,189 / 42,150 | words |
| Exact line accuracy | 95.28% | 17,659 / 18,534 | lines |
| Exact page accuracy | 37.32% | 156 / 418 | pages |
| Detection precision | 95.03% | 17,845 / 18,779 | boxes |
| Detection recall | 87.87% | 17,845 / 20,308 | boxes |
| Detection F1 | 91.31% |  | boxes |
| Critical field accuracy | 89.88% | 8,424 / 9,372 | field values |
| Critical CER | 2.10% | 1,363 / 64,921 | characters |
| Critical accuracy after field validation | 93.72% | 8,783 / 9,372 | field values |

## Text detection

One-to-one matching of OCR line boxes to printed strings at IoU >= 0.5.

| | Value | Detail |
|---|---:|---|
| Printed strings (ground truth) | 20,308 |  |
| OCR line boxes | 18,779 | 95 more ignored (over stamped/cut text only) |
| Matched | 17,845 |  |
| Missing text (not detected at all) | 211 |  |
| Strings inside a merged line box | 2,226 | in 1,083 merged boxes |
| Strings only partly boxed | 26 |  |
| Fragmented strings (split over 2+ boxes) | 31 | 63 boxes |
| Extra boxes over no printed text | 211 |  |
| Duplicate / partial boxes | 0 / 60 |  |
| Mean IoU of matched boxes | 0.815 | n = 17,845 |

## Critical field analysis

Critical values: identifiers (invoice, PO, B/L, container, seal, IBAN, SWIFT, tax ID, HS code, item code), amounts, quantities, dates, currency. Correct = copied exactly; a high confidence never makes a value correct.

Under handoff 0.1 the OCR returns lines, not fields: this measures transcription of printed values, not field extraction.

| | Value | Detail |
|---|---:|---|
| Critical fields tested | 9,372 |  |
| Exact matches | 8,424 | 89.88% |
| Incorrect values | 661 | 256 differ only by spaces |
| Missing (no OCR line over the value) | 87 |  |
| Not visible (stamped or cut) | 200 |  |
| Incorrect values flagged low_confidence | 329 | 49.77% |
| Incorrect values NOT flagged | 332 | 189 differ by more than spaces |

| category | n | correct | wrong | missing | hidden | exact | CER | flagged | unflagged |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| amount | 2,002 | 1,697 | 195 | 19 | 91 | 84.77% | 2.82% | 81 | 114 |
| currency | 198 | 194 | 1 | 3 | 0 | 97.98% | 2.02% | 0 | 1 |
| date | 99 | 99 | 0 | 0 | 0 | 100.00% | 0.00% | 0 | 0 |
| identifier | 1,870 | 1,612 | 239 | 8 | 11 | 86.20% | 2.09% | 126 | 113 |
| quantity | 5,203 | 4,822 | 226 | 57 | 98 | 92.68% | 1.82% | 122 | 104 |

| field | category | n | exact | wrong | unflagged |
|---|---|---:|---:|---:|---:|
| bl_number | identifier | 99 | 95.96% | 3 | 1 |
| container_number | identifier | 99 | 93.94% | 3 | 2 |
| currency | currency | 198 | 97.98% | 1 | 1 |
| hs_code | identifier | 473 | 71.88% | 127 | 82 |
| iban | identifier | 66 | 72.73% | 18 | 12 |
| invoice_number | identifier | 220 | 94.55% | 11 | 0 |
| po_number | identifier | 264 | 91.29% | 23 | 7 |
| shipped_on_board_date | date | 99 | 100.00% | 0 | 0 |
| total_value | amount | 198 | 81.31% | 33 | 25 |

| condition | field | printed | OCR |
|---|---|---|---|
| clean | hs_code#0 | `8911.46.92` | `8911 46 92` |
| blur | amount#2 | `418,416.48` | `41841648` |
| low_res | cbm#2 | `11.61` | `1161` |
| skew | cbm#2 | `21.80` | `2180` |
| rot90 | hs_code#0 | `8911.46.92` | `8911 46 92` |
| rot180 | hs_code#0 | `8911.46.92` | `8911 46 92` |
| noise_jpeg | cbm#2 | `11.61` | `1161` |
| shadow_low_contrast | iban | `GB09QLPP21218148541625` | `GBO9QLPP21218148541625` |
| stamp | hs_code#0 | `3096.22.64` | `3096.22 64` |
| crop_edge | hs_code#0 | `8911.46.92` | `8911 46 92` |
| photo | amount#2 | `4,820.92` | `4820.92` |
| clean | iban | `GB09QLPP21218148541625` | `GBO9QLPP21218148541625` |

## Critical field validation (post-OCR, by field type)

globiq_ocr.field_validation run on each critical value with its field type and the line's low_confidence flag, as the NLP side would after extracting the field. The OCR response is unchanged.

Look-alike characters are corrected only when a checksum confirms it (IBAN, container number); separator repairs only on lines not flagged low_confidence; everything else is a suggestion.

no hints = field type only. convention = the document uses '.' as decimal point and 2 decimals for money (inferable from its other amounts). Details: docs/FIELD_VALIDATION.md.

|  | no hints | convention known |
|---|---:|---:|
| Correct after validation | 87.51% (8,201 / 9,372) | 93.72% (8,783 / 9,372) |
|   accepted as read (OCR exact) | 7,863 | 8,424 |
|   same value, different format | 138 | 147 |
|   corrected to the right value | 200 | 212 |
| Wrong corrections | 0 | 5 |
| Wrong value accepted unchanged | 149 | 120 |
| Wrong value rejected for review | 137 | 177 |
| Correct value rejected (false alarm) | 603 | 0 |
| Missing / not visible | 82 / 200 | 87 / 200 |
| Accepted values that are wrong | 1.78% (149 / 8,350) | 1.40% (125 / 8,908) |
| Values sent to review | 8.14% (740 / 9,090) | 1.95% (177 / 9,085) |
| Wrong values neither flagged nor rejected | 9.78% (61 / 624) | 6.96% (46 / 661) |

## Critical value review decisions (accepted / needs review / rejected)

field_validation.review on each visible critical value as OCR read it at its printed position, with the covering line's confidence and flags and the page's flags. A format check alone never accepts a value.

Same value, other format: the transcription differs from the print but the extracted canonical value equals the printed value ('8911 46 92' for '8911.46.92'). Warning recall = wrong values not accepted / wrong values. Brackets: Wilson 95% interval (values on one page are not independent; see the bootstrap intervals for headline numbers). Details: docs/REVIEW_DECISIONS.md.

|  | convention known | no hints |
|---|---:|---:|
| Accepted, correct | 6,914 | 6,466 |
| Accepted, same value, other format | 86 | 86 |
| Accepted, WRONG VALUE (silent error) | 5 | 4 |
| Needs review, wrong (caught) | 332 | 382 |
| Needs review, correct (review burden) | 1,510 | 1,958 |
| Needs review, same value, other format | 61 | 52 |
| Rejected, wrong (caught) | 177 | 137 |
| Rejected, correct (false rejection) | 0 | 0 |
| Missing (no OCR line over the value) | 87 | 87 |
| Critical warning recall (wrong values) | 99.03% (509 / 514) [97.74%, 99.58%] | 99.24% (519 / 523) [98.05%, 99.70%] |
|   same, counting format differences as wrong | 86.23% (570 / 661) [83.40%, 88.65%] | 86.38% (571 / 661) [83.56%, 88.79%] |
| Critical warning precision | 24.47% (509 / 2,080) [22.67%, 26.36%] | 20.52% (519 / 2,529) [18.99%, 22.14%] |
| Accuracy of accepted values | 99.93% (7,000 / 7,005) [99.83%, 99.97%] | 99.94% (6,552 / 6,556) [99.84%, 99.98%] |
| Auto-accept rate | 76.37% (7,005 / 9,172) [75.49%, 77.23%] | 71.48% (6,556 / 9,172) [70.55%, 72.39%] |

| field | category | visible | accepted ok | accepted WRONG | caught | review burden | missing | warn recall | accepted acc. |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| amount | amount | 843 | 630 | 0 | 77 | 125 | 10 | 100.00% | 100.00% |
| bl_number | identifier | 99 | 79 | 0 | 3 | 16 | 1 | 100.00% | 100.00% |
| cbm | quantity | 1,011 | 792 | 3 | 50 | 161 | 5 | 94.34% | 99.62% |
| container_number | identifier | 99 | 74 | 0 | 3 | 19 | 3 | 100.00% | 100.00% |
| currency | currency | 198 | 162 | 0 | 1 | 32 | 3 | 100.00% | 100.00% |
| gross_weight | quantity | 1,095 | 862 | 0 | 57 | 171 | 3 | 100.00% | 100.00% |
| hs_code | identifier | 469 | 270 | 0 | 3 | 70 | 2 | 100.00% | 100.00% |
| iban | identifier | 66 | 35 | 0 | 16 | 13 | 0 | 100.00% | 100.00% |
| invoice_number | identifier | 219 | 177 | 0 | 11 | 31 | 0 | 100.00% | 100.00% |
| item_code | identifier | 467 | 329 | 0 | 53 | 85 | 0 | 100.00% | 100.00% |
| net_weight | quantity | 600 | 441 | 0 | 45 | 106 | 1 | 100.00% | 100.00% |
| package_count | quantity | 1,050 | 830 | 0 | 18 | 188 | 12 | 100.00% | 100.00% |
| po_number | identifier | 264 | 200 | 0 | 23 | 41 | 0 | 100.00% | 100.00% |
| quantity | quantity | 1,349 | 1,028 | 2 | 31 | 243 | 36 | 93.94% | 99.81% |
| seal_number | identifier | 99 | 81 | 0 | 0 | 16 | 2 | N/A | 100.00% |
| shipped_on_board_date | date | 99 | 81 | 0 | 0 | 18 | 0 | N/A | 100.00% |
| supplier_tax_id | identifier | 66 | 54 | 0 | 1 | 11 | 0 | 100.00% | 100.00% |
| swift | identifier | 11 | 9 | 0 | 0 | 2 | 0 | N/A | 100.00% |
| total_value | amount | 194 | 132 | 0 | 33 | 29 | 0 | 100.00% | 100.00% |
| unit_price | amount | 874 | 648 | 0 | 84 | 133 | 9 | 100.00% | 100.00% |

## 95% intervals (document-level bootstrap)

Whole documents resampled with replacement, 1,000 times, fixed seed. Sampling variation inside this dataset only; says nothing about documents unlike these.

| metric | estimate | 95% interval | documents |
|---|---:|---:|---:|
| CER (line) | 0.96% | 0.77% – 1.19% | 396 |
| WER (normalized) | 5.19% | 4.44% – 5.98% | 396 |
| Exact line accuracy | 95.28% | 94.58% – 96.00% | 396 |
| Detection F1 | 91.31% | 90.23% – 92.40% | 396 |
| Critical exact transcription | 91.84% | 90.26% – 93.26% | 396 |
| Critical warning recall (review decisions) | 99.03% | 98.03% – 99.80% | 396 |
| Critical warning precision (review decisions) | 24.47% | 20.59% – 28.94% | 396 |
| Accuracy of accepted critical values | 99.93% | 99.86% – 99.99% | 396 |

## Layout quality

Reading order: pairs of consecutive printed strings (visual row order) held by different OCR blocks; correct when the blocks come in the same order. Table cells: line-item values (unit price, amount, HS code, item code, ...) whose covering block is exactly the cell's text.

| | Value | Detail |
|---|---:|---|
| Reading order (consecutive strings in order) | 99.92% | 18,104 / 18,118 |
| Table cells read as their own exact block | 74.65% | 7,520 / 10,074 |

## Confidence warning effectiveness (low_confidence)

Positive = the output is wrong. TP wrong+flagged, FP right+flagged, FN wrong+unflagged, TN right+unflagged.

| unit | TP | FP | FN | TN | precision | recall | F1 | miss rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| lines | 466 | 457 | 409 | 17,202 | 50.49% | 53.26% | 51.84% | 46.74% |
| critical values | 329 | 360 | 332 | 8,064 | 47.75% | 49.77% | 48.74% | 50.23% |

## Performance by document type

Types discovered from the dataset metadata. s/page = page-weighted mean of per-document times.

Best: bill_of_lading; worst: purchase_order (ranked by line CER, whitespace collapsed (lower is better)).

| type | docs | pages | CER | WER | exact lines | det P / R / F1 | critical | s/page | failed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bill_of_lading | 99 | 121 | 0.65% | 2.70% | 97.42% | 98.3 / 96.2 / 97.2 | 95.80% | 2.82 | 0 |
| commercial_invoice | 99 | 99 | 0.90% | 4.78% | 95.21% | 94.5 / 88.4 / 91.3 | 90.70% | 2.84 | 0 |
| packing_list | 99 | 99 | 0.92% | 4.80% | 95.83% | 93.3 / 85.1 / 89.0 | 90.62% | 2.84 | 0 |
| purchase_order | 99 | 99 | 1.38% | 9.70% | 92.69% | 94.0 / 82.8 / 88.0 | 84.00% | 2.90 | 0 |

## Image quality: damage applied by the generator

Each document is damaged once per condition, so every row covers the same documents.

| condition | docs | pages | CER | WER | exact lines | det P / R / F1 | critical | s/page | failed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| clean | 36 | 38 | 0.39% | 3.02% | 96.85% | 97.0 / 90.2 / 93.4 | 94.25% | 2.37 | 0 |
| blur | 36 | 38 | 4.67% | 14.73% | 79.53% | 88.3 / 69.4 / 77.7 | 70.66% | 4.68 | 0 |
| low_res | 36 | 38 | 0.54% | 2.69% | 96.83% | 96.8 / 89.5 / 93.0 | 95.66% | 2.11 | 0 |
| skew | 36 | 38 | 0.33% | 3.05% | 96.85% | 96.6 / 89.8 / 93.1 | 93.90% | 2.56 | 0 |
| rot90 | 36 | 38 | 0.39% | 3.02% | 96.85% | 97.0 / 90.2 / 93.4 | 94.25% | 2.89 | 0 |
| rot180 | 36 | 38 | 0.39% | 3.02% | 96.85% | 97.0 / 90.2 / 93.4 | 94.25% | 3.06 | 0 |
| noise_jpeg | 36 | 38 | 0.39% | 2.00% | 97.65% | 97.0 / 90.2 / 93.5 | 96.24% | 2.67 | 0 |
| shadow_low_contrast | 36 | 38 | 0.46% | 3.02% | 97.08% | 96.9 / 90.3 / 93.5 | 94.13% | 2.19 | 0 |
| stamp | 36 | 38 | 0.71% | 14.33% | 96.90% | 86.2 / 89.8 / 88.0 | 88.73% | 2.36 | 0 |
| crop_edge | 36 | 38 | 0.62% | 6.48% | 96.70% | 95.7 / 90.8 / 93.2 | 78.52% | 2.07 | 0 |
| photo | 36 | 38 | 1.50% | 5.30% | 93.64% | 95.9 / 86.8 / 91.1 | 88.15% | 4.38 | 0 |

## Image quality: flags raised by the OCR pipeline

Pages grouped by the quality flags the pipeline itself set (a page can carry several). 'none' = no page flag. Time per flag is not separable (N/A).

| page flag | docs | pages | CER | WER | exact lines | det P / R / F1 | critical | s/page | failed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| rotated | 72 | 76 | 0.39% | 3.02% | 96.85% | 97.0 / 90.2 / 93.4 | 94.25% | N/A | 0 |
| skewed | 73 | 77 | 0.90% | 4.13% | 95.34% | 96.3 / 88.4 / 92.2 | 91.16% | N/A | 0 |
| blurry | 72 | 76 | 3.09% | 10.02% | 87.11% | 92.4 / 78.1 / 84.7 | 79.40% | N/A | 0 |
| low_contrast | 42 | 44 | 0.70% | 4.52% | 95.69% | 95.5 / 86.3 / 90.6 | 92.87% | N/A | 0 |
| cropped_edge | 15 | 15 | 0.48% | 8.26% | 97.66% | 92.8 / 90.4 / 91.6 | 70.70% | N/A | 0 |
| occluded | 36 | 38 | 0.71% | 14.33% | 96.90% | 86.2 / 89.8 / 88.0 | 88.73% | N/A | 0 |
| unreadable_region | 2 | 2 | 1.63% | 4.17% | 97.41% | 100.0 / 95.1 / 97.5 | 94.64% | N/A | 0 |
| none | 127 | 135 | 0.46% | 3.00% | 96.95% | 97.0 / 90.0 / 93.4 | 93.66% | N/A | 0 |

## Character confusion analysis

Character alignment of every line: 250,106 correct, 594 substitutions, 1,273 deletions, 534 insertions. ∅ = no character (deletion or insertion), ␠ = space.

| actual -> predicted | count | % of errors | % of substitutions |
|---|---:|---:|---:|
| ∅ -> ␠ | 347 | 14.4% | - |
| . -> ␠ | 193 | 8.0% | 32.5% |
| . -> ∅ | 174 | 7.2% | - |
| , -> ∅ | 81 | 3.4% | - |
| M -> ∅ | 69 | 2.9% | - |
| 3 -> ∅ | 66 | 2.8% | - |
| 1 -> ∅ | 60 | 2.5% | - |
| 6 -> ∅ | 49 | 2.0% | - |
| ␠ -> ∅ | 46 | 1.9% | - |
| 2 -> ∅ | 44 | 1.8% | - |
| 5 -> ∅ | 44 | 1.8% | - |
| 8 -> ∅ | 40 | 1.7% | - |
| 0 -> O | 39 | 1.6% | 6.6% |
| 0 -> ∅ | 38 | 1.6% | - |
| C -> ∅ | 36 | 1.5% | - |
| : -> ∅ | 35 | 1.5% | - |
| P -> ∅ | 35 | 1.5% | - |
| o -> ∅ | 33 | 1.4% | - |
| r -> ∅ | 31 | 1.3% | - |
| 5 -> S | 30 | 1.2% | 5.1% |

| look-alike pair | one way | other way |
|---|---:|---:|
| O/0 | O->0 1 | 0->O 39 |
| I/1 | I->1 13 | 1->I 10 |
| l/1 | l->1 0 | 1->l 14 |
| S/5 | S->5 0 | 5->S 30 |
| Z/2 | Z->2 0 | 2->Z 1 |
| ,/. | ,->. 9 | .->, 0 |

## Reliability

Times are per document (process_request time / its pages); per-page latency is not measured (see N/A).

Timed: request validation, PNG decoding, preprocessing, OCR, quality checks, response validation.

| | Value | Detail |
|---|---:|---|
| Average time per page | 2.85 s | page-weighted mean |
| Median time per page | 2.56 s | median of per-document means |
| Maximum time per page | 5.96 s | largest per-document mean |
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
