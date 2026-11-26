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
| CER (line, whitespace collapsed) | 0.99% | 2,537 / 256,030 | characters |
| Character accuracy | 99.28% | 254,194 / 256,030 | characters |
| WER (raw) | 4.78% | 2,027 / 42,370 | words |
| WER (normalized) | 4.57% | 1,938 / 42,370 | words |
| Exact line accuracy | 94.62% | 17,669 / 18,673 | lines |
| Exact page accuracy | 28.10% | 120 / 427 | pages |
| Detection precision | 95.40% | 17,957 / 18,823 | boxes |
| Detection recall | 88.25% | 17,957 / 20,347 | boxes |
| Detection F1 | 91.69% |  | boxes |
| Critical field accuracy | 88.39% | 8,368 / 9,467 | field values |
| Critical CER | 2.00% | 1,301 / 65,203 | characters |
| Critical accuracy after field validation | 92.15% | 8,724 / 9,467 | field values |

## Text detection

One-to-one matching of OCR line boxes to printed strings at IoU >= 0.5.

| | Value | Detail |
|---|---:|---|
| Printed strings (ground truth) | 20,347 |  |
| OCR line boxes | 18,823 | 137 more ignored (over stamped/cut text only) |
| Matched | 17,957 |  |
| Missing text (not detected at all) | 152 |  |
| Strings inside a merged line box | 2,208 | in 1,045 merged boxes |
| Strings only partly boxed | 30 |  |
| Fragmented strings (split over 2+ boxes) | 51 | 102 boxes |
| Extra boxes over no printed text | 99 |  |
| Duplicate / partial boxes | 0 / 81 |  |
| Mean IoU of matched boxes | 0.818 | n = 17,957 |

## Critical field analysis

Critical values: identifiers (invoice, PO, B/L, container, seal, IBAN, SWIFT, tax ID, HS code, item code), amounts, quantities, dates, currency. Correct = copied exactly; a high confidence never makes a value correct.

Under handoff 0.1 the OCR returns lines, not fields: this measures transcription of printed values, not field extraction.

| | Value | Detail |
|---|---:|---|
| Critical fields tested | 9,467 |  |
| Exact matches | 8,368 | 88.39% |
| Incorrect values | 712 | 297 differ only by spaces |
| Missing (no OCR line over the value) | 75 |  |
| Not visible (stamped or cut) | 312 |  |
| Incorrect values flagged low_confidence | 366 | 51.40% |
| Incorrect values NOT flagged | 346 | 187 differ by more than spaces |

| category | n | correct | wrong | missing | hidden | exact | CER | flagged | unflagged |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| amount | 1,804 | 1,447 | 236 | 8 | 113 | 80.21% | 2.57% | 99 | 137 |
| currency | 198 | 190 | 5 | 3 | 0 | 95.96% | 3.70% | 1 | 4 |
| date | 99 | 98 | 1 | 0 | 0 | 98.99% | 0.10% | 0 | 1 |
| identifier | 1,793 | 1,591 | 179 | 6 | 17 | 88.73% | 1.67% | 120 | 59 |
| quantity | 5,573 | 5,042 | 291 | 58 | 182 | 90.47% | 1.98% | 146 | 145 |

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
| Wrong value rejected for review | 165 | 219 |
| Correct value rejected (false alarm) | 649 | 0 |
| Missing / not visible | 70 / 312 | 75 / 312 |
| Accepted values that are wrong | 2.10% (174 / 8,271) | 1.55% (137 / 8,861) |
| Values sent to review | 8.96% (814 / 9,085) | 2.41% (219 / 9,080) |
| Wrong values neither flagged nor rejected | 12.86% (84 / 653) | 8.71% (62 / 712) |

## Critical value review decisions (accepted / needs review / rejected)

field_validation.review on each visible critical value as OCR read it at its printed position, with the covering line's confidence and flags and the page's flags. A format check alone never accepts a value.

Same value, other format: the transcription differs from the print but the extracted canonical value equals the printed value ('8911 46 92' for '8911.46.92'). Warning recall = wrong values not accepted / wrong values. Brackets: Wilson 95% interval (values on one page are not independent; see the bootstrap intervals for headline numbers). Details: docs/REVIEW_DECISIONS.md.

|  | convention known | no hints |
|---|---:|---:|
| Accepted, correct | 6,821 | 6,349 |
| Accepted, same value, other format | 46 | 46 |
| Accepted, WRONG VALUE (silent error) | 17 | 24 |
| Needs review, wrong (caught) | 365 | 424 |
| Needs review, correct (review burden) | 1,547 | 2,019 |
| Needs review, same value, other format | 65 | 49 |
| Rejected, wrong (caught) | 219 | 169 |
| Rejected, correct (false rejection) | 0 | 0 |
| Missing (no OCR line over the value) | 75 | 75 |
| Critical warning recall (wrong values) | 97.17% (584 / 601) [95.52%, 98.23%] | 96.11% (593 / 617) [94.28%, 97.37%] |
|   same, counting format differences as wrong | 91.15% (649 / 712) [88.84%, 93.02%] | 90.17% (642 / 712) [87.76%, 92.14%] |
| Critical warning precision | 26.59% (584 / 2,196) [24.79%, 28.48%] | 22.28% (593 / 2,661) [20.74%, 23.91%] |
| Accuracy of accepted values | 99.75% (6,867 / 6,884) [99.60%, 99.85%] | 99.63% (6,395 / 6,419) [99.44%, 99.75%] |
| Auto-accept rate | 75.19% (6,884 / 9,155) [74.30%, 76.07%] | 70.11% (6,419 / 9,155) [69.17%, 71.04%] |

| field | category | visible | accepted ok | accepted WRONG | caught | review burden | missing | warn recall | accepted acc. |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| amount | amount | 730 | 495 | 1 | 113 | 114 | 6 | 99.12% | 99.80% |
| bl_number | identifier | 99 | 73 | 0 | 9 | 14 | 3 | 100.00% | 100.00% |
| cbm | quantity | 1,081 | 812 | 15 | 61 | 174 | 19 | 80.26% | 98.19% |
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
| quantity | quantity | 1,307 | 991 | 1 | 47 | 237 | 15 | 97.92% | 99.90% |
| seal_number | identifier | 99 | 81 | 0 | 2 | 15 | 1 | 100.00% | 100.00% |
| shipped_on_board_date | date | 99 | 80 | 0 | 1 | 18 | 0 | 100.00% | 100.00% |
| supplier_tax_id | identifier | 77 | 63 | 0 | 0 | 14 | 0 | N/A | 100.00% |
| swift | identifier | 55 | 45 | 0 | 0 | 10 | 0 | N/A | 100.00% |
| total_value | amount | 197 | 144 | 0 | 21 | 32 | 0 | 100.00% | 100.00% |
| unit_price | amount | 764 | 527 | 0 | 100 | 135 | 2 | 100.00% | 100.00% |

## 95% intervals (document-level bootstrap)

Whole documents resampled with replacement, 1,000 times, fixed seed. Sampling variation inside this dataset only; says nothing about documents unlike these.

| metric | estimate | 95% interval | documents |
|---|---:|---:|---:|
| CER (line) | 1.00% | 0.82% – 1.18% | 396 |
| WER (normalized) | 4.57% | 3.95% – 5.25% | 396 |
| Exact line accuracy | 94.62% | 93.83% – 95.32% | 396 |
| Detection F1 | 91.69% | 90.55% – 92.80% | 396 |
| Critical exact transcription | 91.40% | 89.88% – 92.68% | 396 |
| Critical warning recall (review decisions) | 97.17% | 95.58% – 98.43% | 396 |
| Critical warning precision (review decisions) | 26.59% | 22.80% – 31.18% | 396 |
| Accuracy of accepted critical values | 99.75% | 99.63% – 99.87% | 396 |

## Layout quality

Reading order: pairs of consecutive printed strings (visual row order) held by different OCR blocks; correct when the blocks come in the same order. Table cells: line-item values (unit price, amount, HS code, item code, ...) whose covering block is exactly the cell's text.

| | Value | Detail |
|---|---:|---|
| Reading order (consecutive strings in order) | 99.97% | 18,241 / 18,246 |
| Table cells read as their own exact block | 73.75% | 7,313 / 9,916 |

## Confidence warning effectiveness (low_confidence)

Positive = the output is wrong. TP wrong+flagged, FP right+flagged, FN wrong+unflagged, TN right+unflagged.

| unit | TP | FP | FN | TN | precision | recall | F1 | miss rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| lines | 527 | 550 | 477 | 17,119 | 48.93% | 52.49% | 50.65% | 47.51% |
| critical values | 366 | 378 | 346 | 7,990 | 49.19% | 51.40% | 50.27% | 48.60% |

## Performance by document type

Types discovered from the dataset metadata. s/page = page-weighted mean of per-document times.

Best: commercial_invoice; worst: bill_of_lading (ranked by line CER, whitespace collapsed (lower is better)).

| type | docs | pages | CER | WER | exact lines | det P / R / F1 | critical | s/page | failed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bill_of_lading | 99 | 132 | 1.20% | 2.73% | 95.77% | 98.0 / 96.2 / 97.1 | 91.93% | 2.80 | 0 |
| commercial_invoice | 99 | 99 | 0.82% | 5.12% | 93.99% | 94.8 / 88.9 / 91.8 | 87.00% | 2.90 | 0 |
| packing_list | 99 | 99 | 0.88% | 4.60% | 95.29% | 94.2 / 85.4 / 89.5 | 89.61% | 2.99 | 0 |
| purchase_order | 99 | 99 | 1.03% | 7.26% | 93.17% | 94.6 / 83.1 / 88.5 | 84.52% | 2.86 | 0 |

## Image quality: damage applied by the generator

Each document is damaged once per condition, so every row covers the same documents.

| condition | docs | pages | CER | WER | exact lines | det P / R / F1 | critical | s/page | failed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| clean | 36 | 39 | 0.57% | 2.97% | 96.37% | 96.8 / 90.5 / 93.5 | 93.84% | 2.36 | 0 |
| blur | 36 | 39 | 4.22% | 13.36% | 79.18% | 88.1 / 70.2 / 78.1 | 72.24% | 4.69 | 0 |
| low_res | 36 | 39 | 0.57% | 2.28% | 97.05% | 96.8 / 90.2 / 93.4 | 95.82% | 2.04 | 0 |
| skew | 36 | 39 | 0.53% | 3.07% | 96.49% | 96.4 / 90.1 / 93.2 | 93.61% | 2.49 | 0 |
| rot90 | 36 | 39 | 0.57% | 2.97% | 96.37% | 96.8 / 90.5 / 93.5 | 93.84% | 2.89 | 0 |
| rot180 | 36 | 39 | 0.57% | 2.97% | 96.37% | 96.8 / 90.5 / 93.5 | 93.84% | 3.15 | 0 |
| noise_jpeg | 36 | 39 | 0.65% | 2.99% | 95.86% | 96.8 / 90.4 / 93.5 | 93.03% | 2.81 | 0 |
| shadow_low_contrast | 36 | 39 | 0.61% | 2.87% | 96.43% | 96.8 / 90.5 / 93.5 | 93.96% | 2.23 | 0 |
| stamp | 36 | 39 | 0.65% | 9.13% | 96.15% | 92.8 / 91.6 / 92.2 | 74.68% | 2.41 | 0 |
| crop_edge | 36 | 39 | 0.83% | 5.82% | 96.49% | 94.9 / 90.9 / 92.9 | 79.44% | 2.08 | 0 |
| photo | 36 | 39 | 1.05% | 4.68% | 92.00% | 95.2 / 86.2 / 90.5 | 87.92% | 4.53 | 0 |

## Image quality: flags raised by the OCR pipeline

Pages grouped by the quality flags the pipeline itself set (a page can carry several). 'none' = no page flag. Time per flag is not separable (N/A).

| page flag | docs | pages | CER | WER | exact lines | det P / R / F1 | critical | s/page | failed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| rotated | 72 | 78 | 0.57% | 2.97% | 96.37% | 96.8 / 90.5 / 93.5 | 93.84% | N/A | 0 |
| skewed | 73 | 79 | 0.78% | 3.85% | 94.31% | 95.9 / 88.3 / 91.9 | 90.80% | N/A | 0 |
| blurry | 72 | 78 | 2.64% | 9.02% | 86.04% | 91.9 / 78.2 / 84.5 | 80.08% | N/A | 0 |
| low_contrast | 44 | 47 | 0.71% | 3.78% | 94.86% | 94.9 / 85.9 / 90.2 | 92.84% | N/A | 0 |
| cropped_edge | 16 | 16 | 0.73% | 8.36% | 97.11% | 90.6 / 88.0 / 89.3 | 70.69% | N/A | 0 |
| occluded | 36 | 39 | 0.65% | 9.13% | 96.15% | 92.8 / 91.6 / 92.2 | 74.68% | N/A | 0 |
| none | 128 | 140 | 0.65% | 2.92% | 96.37% | 97.0 / 90.8 / 93.8 | 93.19% | N/A | 0 |

## Character confusion analysis

Character alignment of every line: 254,194 correct, 577 substitutions, 1,259 deletions, 701 insertions. ∅ = no character (deletion or insertion), ␠ = space.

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
| M -> ∅ | 46 | 1.8% | - |
| r -> ∅ | 45 | 1.8% | - |
| 5 -> ∅ | 41 | 1.6% | - |
| t -> ∅ | 41 | 1.6% | - |
| 2 -> ∅ | 40 | 1.6% | - |
| : -> ∅ | 36 | 1.4% | - |
| 8 -> ∅ | 35 | 1.4% | - |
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
| Average time per page | 2.88 s | page-weighted mean |
| Median time per page | 2.56 s | median of per-document means |
| Maximum time per page | 6.28 s | largest per-document mean |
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
