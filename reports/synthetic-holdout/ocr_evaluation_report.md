# OCR evaluation report: synthetic-holdout

## Dataset

> SYNTHETIC documents generated for this evaluation. Ground truth is exact by construction. These are not real-world accuracy figures.

> holdout = held-out split (layout families 4-6, seeds 11-13); built for v0.8, scored once with the frozen configuration, never used to choose anything

| | Value | Detail |
|---|---:|---|
| Dataset | synthetic-holdout |  |
| Documents scored | 396 | 396 regular, 0 seeded test cases; 396 selected |
| Skipped documents | 0 |  |
| Pages processed | 429 | 427 scored for accuracy (regular documents); 0 without ground truth |
| Failed pages | 0 | 0 expected (seeded corrupt files), 0 unexpected |
| Document types | 4 | bill_of_lading, commercial_invoice, packing_list, purchase_order |

## Overall OCR metrics

Unit and denominator are shown for every rate. Definitions: docs/EVALUATION_METRICS.md, section 9.

| metric | value | numerator / denominator | unit |
|---|---:|---:|---|
| CER (line, whitespace collapsed) | 0.99% | 2,541 / 256,029 | characters |
| Character accuracy | 99.28% | 254,189 / 256,029 | characters |
| WER (raw) | 4.77% | 2,020 / 42,370 | words |
| WER (normalized) | 4.56% | 1,933 / 42,370 | words |
| Exact line accuracy | 94.63% | 17,668 / 18,671 | lines |
| Exact page accuracy | 28.34% | 121 / 427 | pages |
| Detection precision | 95.42% | 17,956 / 18,817 | boxes |
| Detection recall | 88.25% | 17,956 / 20,347 | boxes |
| Detection F1 | 91.70% |  | boxes |
| Critical field accuracy | 88.39% | 8,368 / 9,467 | field values |
| Critical CER | 2.00% | 1,303 / 65,203 | characters |
| Critical accuracy after field validation | 92.15% | 8,724 / 9,467 | field values |

## Text detection

One-to-one matching of OCR line boxes to printed strings at IoU >= 0.5.

| | Value | Detail |
|---|---:|---|
| Printed strings (ground truth) | 20,347 |  |
| OCR line boxes | 18,817 | 135 more ignored (over stamped/cut text only) |
| Matched | 17,956 |  |
| Missing text (not detected at all) | 155 |  |
| Strings inside a merged line box | 2,206 | in 1,044 merged boxes |
| Strings only partly boxed | 30 |  |
| Fragmented strings (split over 2+ boxes) | 51 | 102 boxes |
| Extra boxes over no printed text | 95 |  |
| Duplicate / partial boxes | 0 / 81 |  |
| Mean IoU of matched boxes | 0.818 | n = 17,956 |

## Critical field analysis

Critical values: identifiers (invoice, PO, B/L, container, seal, IBAN, SWIFT, tax ID, HS code, item code), amounts, quantities, dates, currency. Correct = copied exactly; a high confidence never makes a value correct.

Under handoff 0.1 the OCR returns lines, not fields: this measures transcription of printed values, not field extraction.

| | Value | Detail |
|---|---:|---|
| Critical fields tested | 9,467 |  |
| Exact matches | 8,368 | 88.39% |
| Incorrect values | 711 | 297 differ only by spaces |
| Missing (no OCR line over the value) | 76 |  |
| Not visible (stamped or cut) | 312 |  |
| Incorrect values flagged low_confidence | 365 | 51.34% |
| Incorrect values NOT flagged | 346 | 187 differ by more than spaces |

| category | n | correct | wrong | missing | hidden | exact | CER | flagged | unflagged |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| amount | 1,804 | 1,447 | 236 | 8 | 113 | 80.21% | 2.57% | 99 | 137 |
| currency | 198 | 190 | 5 | 3 | 0 | 95.96% | 3.70% | 1 | 4 |
| date | 99 | 98 | 1 | 0 | 0 | 98.99% | 0.10% | 0 | 1 |
| identifier | 1,793 | 1,591 | 179 | 6 | 17 | 88.73% | 1.67% | 120 | 59 |
| quantity | 5,573 | 5,042 | 290 | 59 | 182 | 90.47% | 1.99% | 145 | 145 |

| field | category | n | exact | wrong | unflagged |
|---|---|---:|---:|---:|---:|
| bl_number | identifier | 99 | 87.88% | 9 | 0 |
| container_number | identifier | 99 | 93.94% | 4 | 1 |
| currency | currency | 198 | 95.96% | 5 | 4 |
| hs_code | identifier | 385 | 80.26% | 68 | 45 |
| iban | identifier | 88 | 56.82% | 38 | 11 |
| invoice_number | identifier | 220 | 95.91% | 9 | 1 |
| po_number | identifier | 286 | 96.50% | 10 | 0 |
| shipped_on_board_date | date | 99 | 98.99% | 1 | 1 |
| total_value | amount | 198 | 88.89% | 21 | 4 |

| condition | field | printed | OCR |
|---|---|---|---|
| clean | cbm#0 | `1.68` | `168` |
| blur | amount#1 | `471,790.62` | `47179062` |
| low_res | cbm#0 | `1.54` | `154` |
| skew | amount#5 | `6,569.84` | `6,969.84` |
| rot90 | cbm#0 | `1.68` | `168` |
| rot180 | cbm#0 | `1.68` | `168` |
| noise_jpeg | cbm#0 | `1.68` | `168` |
| shadow_low_contrast | cbm#0 | `1.68` | `168` |
| stamp | cbm#0 | `1.68` | `168` |
| crop_edge | cbm#0 | `1.68` | `168` |
| photo | cbm | `51.75` | `5175` |
| clean | hs_code#0 | `8208.67.33` | `8208 67 33` |

## Critical field validation (post-OCR, by field type)

globiq_ocr.field_validation run on each critical value with its field type and the line's low_confidence flag, as the NLP side would after extracting the field. The OCR response is unchanged.

Look-alike characters are corrected only when a checksum confirms it (IBAN, container number); separator repairs only on lines not flagged low_confidence; everything else is a suggestion.

no hints = field type only. convention = the document uses '.' as decimal point and 2 decimals for money (inferable from its other amounts). Details: docs/FIELD_VALIDATION.md.

|  | no hints | convention known |
|---|---:|---:|
| Correct after validation | 85.53% (8,097 / 9,467) | 92.15% (8,724 / 9,467) |
|   accepted as read (OCR exact) | 7,783 | 8,368 |
|   same value, different format | 95 | 111 |
|   corrected to the right value | 219 | 245 |
| Wrong corrections | 1 | 3 |
| Wrong value accepted unchanged | 173 | 134 |
| Wrong value rejected for review | 165 | 218 |
| Correct value rejected (false alarm) | 649 | 0 |
| Missing / not visible | 70 / 312 | 76 / 312 |
| Accepted values that are wrong | 2.10% (174 / 8,271) | 1.55% (137 / 8,861) |
| Values sent to review | 8.96% (814 / 9,085) | 2.40% (218 / 9,079) |
| Wrong values neither flagged nor rejected | 12.86% (84 / 653) | 8.72% (62 / 711) |

## Critical value review decisions (accepted / needs review / rejected)

field_validation.review on each visible critical value as OCR read it at its printed position, with the covering line's confidence and flags and the page's flags. A format check alone never accepts a value.

Same value, other format: the transcription differs from the print but the extracted canonical value equals the printed value ('8911 46 92' for '8911.46.92'). Warning recall = wrong values not accepted / wrong values. Brackets: Wilson 95% interval (values on one page are not independent; see the bootstrap intervals for headline numbers). Details: docs/REVIEW_DECISIONS.md.

|  | convention known | no hints |
|---|---:|---:|
| Accepted, correct | 6,792 | 6,342 |
| Accepted, same value, other format | 46 | 46 |
| Accepted, WRONG VALUE (silent error) | 0 | 3 |
| Needs review, wrong (caught) | 382 | 445 |
| Needs review, correct (review burden) | 1,576 | 2,026 |
| Needs review, same value, other format | 65 | 49 |
| Rejected, wrong (caught) | 218 | 168 |
| Rejected, correct (false rejection) | 0 | 0 |
| Missing (no OCR line over the value) | 76 | 76 |
| Critical warning recall (wrong values) | 100.00% (600 / 600) [99.36%, 100.00%] | 99.51% (613 / 616) [98.58%, 99.83%] |
|   same, counting format differences as wrong | 93.53% (665 / 711) [91.48%, 95.11%] | 93.11% (662 / 711) [91.01%, 94.75%] |
| Critical warning precision | 26.77% (600 / 2,241) [24.98%, 28.65%] | 22.81% (613 / 2,688) [21.26%, 24.43%] |
| Accuracy of accepted values | 100.00% (6,838 / 6,838) [99.94%, 100.00%] | 99.95% (6,388 / 6,391) [99.86%, 99.98%] |
| Auto-accept rate | 74.69% (6,838 / 9,155) [73.79%, 75.57%] | 69.81% (6,391 / 9,155) [68.86%, 70.74%] |

| field | category | visible | accepted ok | accepted WRONG | caught | review burden | missing | warn recall | accepted acc. |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| amount | amount | 730 | 481 | 0 | 114 | 128 | 6 | 100.00% | 100.00% |
| bl_number | identifier | 99 | 73 | 0 | 9 | 14 | 3 | 100.00% | 100.00% |
| cbm | quantity | 1,081 | 812 | 0 | 76 | 174 | 19 | 100.00% | 100.00% |
| container_number | identifier | 99 | 78 | 0 | 3 | 15 | 2 | 100.00% | 100.00% |
| currency | currency | 198 | 162 | 0 | 5 | 28 | 3 | 100.00% | 100.00% |
| gross_weight | quantity | 1,154 | 878 | 0 | 64 | 200 | 6 | 100.00% | 100.00% |
| hs_code | identifier | 377 | 253 | 0 | 5 | 56 | 0 | 100.00% | 100.00% |
| iban | identifier | 88 | 42 | 0 | 35 | 8 | 0 | 100.00% | 100.00% |
| invoice_number | identifier | 220 | 177 | 0 | 9 | 34 | 0 | 100.00% | 100.00% |
| item_code | identifier | 376 | 269 | 0 | 39 | 68 | 0 | 100.00% | 100.00% |
| net_weight | quantity | 704 | 527 | 0 | 48 | 124 | 0 | 100.00% | 100.00% |
| package_count | quantity | 1,145 | 899 | 0 | 12 | 200 | 18 | 100.00% | 100.00% |
| po_number | identifier | 286 | 225 | 0 | 10 | 51 | 0 | 100.00% | 100.00% |
| quantity | quantity | 1,307 | 981 | 0 | 47 | 247 | 16 | 100.00% | 100.00% |
| seal_number | identifier | 99 | 81 | 0 | 2 | 15 | 1 | 100.00% | 100.00% |
| shipped_on_board_date | date | 99 | 80 | 0 | 1 | 18 | 0 | 100.00% | 100.00% |
| supplier_tax_id | identifier | 77 | 63 | 0 | 0 | 14 | 0 | N/A | 100.00% |
| swift | identifier | 55 | 45 | 0 | 0 | 10 | 0 | N/A | 100.00% |
| total_value | amount | 197 | 143 | 0 | 21 | 33 | 0 | 100.00% | 100.00% |
| unit_price | amount | 764 | 523 | 0 | 100 | 139 | 2 | 100.00% | 100.00% |

## Why critical values went to review (convention known)

Per reason: wrong and correct values it sent to review or rejected; 'only' = values it alone sent. A rule whose 'only correct' count is large and 'only wrong' small is where the review burden comes from; removing it would let its 'only wrong' values through unreviewed.

| reason | wrong values | correct values | only reason: wrong | only reason: correct |
|---|---:|---:|---:|---:|
| page_blurry | 232 | 1,424 | 14 | 1,152 |
| line_low_confidence | 320 | 423 | 1 | 107 |
| confidence_below_threshold | 253 | 236 | 0 | 0 |
| separator_repaired | 171 | 0 | 161 | 0 |
| repair_needs_review | 104 | 0 | 0 | 0 |
| line_arithmetic_mismatch | 37 | 65 | 2 | 28 |
| decimals_differ_from_column | 50 | 5 | 11 | 0 |
| whitespace_around_separator | 49 | 0 | 0 | 0 |
| wrong_decimals | 42 | 0 | 0 | 0 |
| decimal_convention_unknown | 31 | 0 | 4 | 0 |
| bad_characters | 30 | 0 | 0 | 0 |
| lookalike_checksum_confirmed | 28 | 0 | 8 | 0 |
| bad_format | 15 | 0 | 1 | 0 |
| unexpected_whitespace | 14 | 0 | 1 | 0 |
| line_occluded | 0 | 9 | 0 | 6 |
| checksum_failed | 5 | 0 | 0 | 0 |
| unknown_currency | 5 | 0 | 0 | 0 |
| wrong_length | 3 | 0 | 0 | 0 |
| total_mismatch | 0 | 3 | 0 | 1 |

## 95% intervals (document-level bootstrap)

Whole documents resampled with replacement, 1,000 times, fixed seed. Sampling variation inside this dataset only; says nothing about documents unlike these.

| metric | estimate | 95% interval | documents |
|---|---:|---:|---:|
| CER (line) | 1.00% | 0.82% – 1.19% | 396 |
| WER (normalized) | 4.56% | 3.94% – 5.24% | 396 |
| Exact line accuracy | 94.63% | 93.84% – 95.32% | 396 |
| Detection F1 | 91.70% | 90.56% – 92.81% | 396 |
| Critical exact transcription | 91.40% | 89.88% – 92.68% | 396 |
| Critical warning recall (review decisions) | 100.00% | 100.00% – 100.00% | 396 |
| Critical warning precision (review decisions) | 26.77% | 23.08% – 31.35% | 396 |
| Accuracy of accepted critical values | 100.00% | 100.00% – 100.00% | 396 |

## Layout quality

Reading order: pairs of consecutive printed strings (visual row order) held by different OCR blocks; correct when the blocks come in the same order. Table cells: line-item values (unit price, amount, HS code, item code, ...) whose covering block is exactly the cell's text.

| | Value | Detail |
|---|---:|---|
| Reading order (consecutive strings in order) | 99.97% | 18,239 / 18,244 |
| Table cells read as their own exact block | 73.74% | 7,312 / 9,916 |

## Confidence warning effectiveness (low_confidence)

Positive = the output is wrong. TP wrong+flagged, FP right+flagged, FN wrong+unflagged, TN right+unflagged.

| unit | TP | FP | FN | TN | precision | recall | F1 | miss rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| lines | 526 | 550 | 477 | 17,118 | 48.88% | 52.44% | 50.60% | 47.56% |
| critical values | 365 | 378 | 346 | 7,990 | 49.13% | 51.34% | 50.21% | 48.66% |

## Performance by document type

Types discovered from the dataset metadata. s/page = page-weighted mean of per-document times.

Best: commercial_invoice; worst: bill_of_lading (ranked by line CER, whitespace collapsed (lower is better)).

| type | docs | pages | CER | WER | exact lines | det P / R / F1 | critical | s/page | failed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bill_of_lading | 99 | 132 | 1.20% | 2.70% | 95.77% | 98.0 / 96.2 / 97.1 | 91.93% | 3.02 | 0 |
| commercial_invoice | 99 | 99 | 0.82% | 5.08% | 93.99% | 94.8 / 88.9 / 91.8 | 87.00% | 3.13 | 0 |
| packing_list | 99 | 99 | 0.88% | 4.60% | 95.31% | 94.2 / 85.4 / 89.6 | 89.61% | 3.22 | 0 |
| purchase_order | 99 | 99 | 1.03% | 7.27% | 93.17% | 94.6 / 83.1 / 88.5 | 84.52% | 3.12 | 0 |

## Image quality: damage applied by the generator

Each document is damaged once per condition, so every row covers the same documents.

| condition | docs | pages | CER | WER | exact lines | det P / R / F1 | critical | s/page | failed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| clean | 36 | 39 | 0.57% | 2.97% | 96.37% | 96.8 / 90.5 / 93.5 | 93.84% | 2.56 | 0 |
| blur | 36 | 39 | 4.22% | 13.36% | 79.18% | 88.1 / 70.2 / 78.1 | 72.24% | 5.10 | 0 |
| low_res | 36 | 39 | 0.57% | 2.28% | 97.05% | 96.8 / 90.2 / 93.4 | 95.82% | 2.23 | 0 |
| skew | 36 | 39 | 0.53% | 3.07% | 96.49% | 96.4 / 90.1 / 93.2 | 93.61% | 2.67 | 0 |
| rot90 | 36 | 39 | 0.57% | 2.97% | 96.37% | 96.8 / 90.5 / 93.5 | 93.84% | 3.14 | 0 |
| rot180 | 36 | 39 | 0.57% | 2.97% | 96.37% | 96.8 / 90.5 / 93.5 | 93.84% | 3.44 | 0 |
| noise_jpeg | 36 | 39 | 0.65% | 2.99% | 95.86% | 96.8 / 90.4 / 93.5 | 93.03% | 3.00 | 0 |
| shadow_low_contrast | 36 | 39 | 0.61% | 2.87% | 96.43% | 96.8 / 90.5 / 93.5 | 93.96% | 2.39 | 0 |
| stamp | 36 | 39 | 0.65% | 8.90% | 96.14% | 93.0 / 91.5 / 92.2 | 74.68% | 2.58 | 0 |
| crop_edge | 36 | 39 | 0.83% | 5.82% | 96.49% | 94.9 / 90.9 / 92.9 | 79.44% | 2.26 | 0 |
| photo | 36 | 39 | 1.07% | 4.71% | 92.06% | 95.2 / 86.2 / 90.5 | 87.92% | 4.90 | 0 |

## Image quality: flags raised by the OCR pipeline

Pages grouped by the quality flags the pipeline itself set (a page can carry several). 'none' = no page flag. Time per flag is not separable (N/A).

| page flag | docs | pages | CER | WER | exact lines | det P / R / F1 | critical | s/page | failed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| rotated | 72 | 78 | 0.57% | 2.97% | 96.37% | 96.8 / 90.5 / 93.5 | 93.84% | N/A | 0 |
| skewed | 73 | 79 | 0.79% | 3.86% | 94.33% | 95.9 / 88.3 / 91.9 | 90.80% | N/A | 0 |
| blurry | 72 | 78 | 2.65% | 9.03% | 86.07% | 91.9 / 78.2 / 84.5 | 80.08% | N/A | 0 |
| low_contrast | 44 | 47 | 0.71% | 3.78% | 94.86% | 94.9 / 85.9 / 90.2 | 92.84% | N/A | 0 |
| cropped_edge | 16 | 16 | 0.73% | 8.36% | 97.11% | 90.6 / 88.0 / 89.3 | 70.69% | N/A | 0 |
| occluded | 36 | 39 | 0.65% | 8.90% | 96.14% | 93.0 / 91.5 / 92.2 | 74.68% | N/A | 0 |
| none | 128 | 140 | 0.65% | 2.92% | 96.37% | 97.0 / 90.8 / 93.8 | 93.19% | N/A | 0 |

## Character confusion analysis

Character alignment of every line: 254,189 correct, 576 substitutions, 1,264 deletions, 701 insertions. ∅ = no character (deletion or insertion), ␠ = space.

| actual -> predicted | count | % of errors | % of substitutions |
|---|---:|---:|---:|
| ∅ -> ␠ | 394 | 15.5% | - |
| . -> ∅ | 207 | 8.2% | - |
| . -> ␠ | 133 | 5.2% | 23.1% |
| , -> ∅ | 96 | 3.8% | - |
| ␠ -> ∅ | 85 | 3.4% | - |
| 3 -> ∅ | 65 | 2.6% | - |
| o -> ∅ | 65 | 2.6% | - |
| 1 -> ∅ | 61 | 2.4% | - |
| ∅ -> o | 57 | 2.2% | - |
| M -> ∅ | 48 | 1.9% | - |
| r -> ∅ | 45 | 1.8% | - |
| 2 -> ∅ | 41 | 1.6% | - |
| 5 -> ∅ | 41 | 1.6% | - |
| t -> ∅ | 41 | 1.6% | - |
| 8 -> ∅ | 36 | 1.4% | - |
| : -> ∅ | 36 | 1.4% | - |
| P -> ∅ | 35 | 1.4% | - |
| 5 -> S | 33 | 1.3% | 5.7% |
| ∅ -> P | 31 | 1.2% | - |
| C -> ∅ | 31 | 1.2% | - |

| look-alike pair | one way | other way |
|---|---:|---:|
| O/0 | O->0 19 | 0->O 25 |
| I/1 | I->1 30 | 1->I 10 |
| l/1 | l->1 0 | 1->l 1 |
| S/5 | S->5 0 | 5->S 33 |
| B/8 | B->8 0 | 8->B 1 |
| G/6 | G->6 0 | 6->G 1 |
| ,/. | ,->. 5 | .->, 0 |

## Reliability

Times are per document (process_request time / its pages); per-page latency is not measured (see N/A).

Timed: request validation, PNG decoding, preprocessing, OCR, quality checks, response validation.

| | Value | Detail |
|---|---:|---|
| Average time per page | 3.12 s | page-weighted mean |
| Median time per page | 2.78 s | median of per-document means |
| Maximum time per page | 6.52 s | largest per-document mean |
| Successful page rate | 100.00% | 429 / 429 |
| Failed page rate | 0.00% | 0 / 429 |
| Skipped documents | 0 |  |
| Timing source |  | this run |
| Hardware |  | Linux-6.18.44-fc-v880-x86_64-with-glibc2.39, 2 logical CPUs, Python 3.13.18 |

## Not available

Per-page processing time (max, p95 per page): process_request handles a whole document; only its total time is measured. Times are reported per document (mean seconds per page); for one-page documents this equals the page time.

OCR accuracy before vs after preprocessing: the pipeline has no switch to run OCR without its preprocessing; adding one would change the OCR logic, which is out of scope. A valid comparison needs that switch and a fresh OCR run.

Real-document accuracy: this run evaluates synthetic documents only; no figure here is a real-world accuracy.

Document date as a critical field: only shipped_on_board_date is labelled as a date field in the generator truth.
