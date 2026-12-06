# OCR evaluation report: synthetic-holdout

## Dataset

> SYNTHETIC documents generated for this evaluation. Ground truth is exact by construction. These are not real-world accuracy figures.

> holdout = held-out 3 (layout families 4-6, seeds 31-33); built for v0.9, scored once with the frozen configuration, never used to choose anything [note corrected by hand: the generator prints the held-out 1 text for every held-out set]

| | Value | Detail |
|---|---:|---|
| Dataset | synthetic-holdout |  |
| Documents scored | 396 | 396 regular, 0 seeded test cases; 396 selected |
| Skipped documents | 0 |  |
| Pages processed | 429 | 428 scored for accuracy (regular documents); 0 without ground truth |
| Failed pages | 0 | 0 expected (seeded corrupt files), 0 unexpected |
| Document types | 4 | bill_of_lading, commercial_invoice, packing_list, purchase_order |

## Overall OCR metrics

Unit and denominator are shown for every rate. Definitions: docs/EVALUATION_METRICS.md, section 9.

| metric | value | numerator / denominator | unit |
|---|---:|---:|---|
| CER (line, whitespace collapsed) | 1.13% | 2,886 / 255,134 | characters |
| Character accuracy | 99.16% | 252,992 / 255,134 | characters |
| WER (raw) | 4.90% | 2,075 / 42,354 | words |
| WER (normalized) | 4.68% | 1,983 / 42,354 | words |
| Exact line accuracy | 94.89% | 17,847 / 18,808 | lines |
| Exact page accuracy | 29.67% | 127 / 428 | pages |
| Detection precision | 95.81% | 18,126 / 18,918 | boxes |
| Detection recall | 88.39% | 18,126 / 20,508 | boxes |
| Detection F1 | 91.95% |  | boxes |
| Critical field accuracy | 88.85% | 8,559 / 9,633 | field values |
| Critical CER | 2.19% | 1,450 / 66,293 | characters |
| Critical accuracy after field validation | 92.39% | 8,900 / 9,633 | field values |

## Text detection

One-to-one matching of OCR line boxes to printed strings at IoU >= 0.5.

| | Value | Detail |
|---|---:|---|
| Printed strings (ground truth) | 20,508 |  |
| OCR line boxes | 18,918 | 171 more ignored (over stamped/cut text only) |
| Matched | 18,126 |  |
| Missing text (not detected at all) | 240 |  |
| Strings inside a merged line box | 2,121 | in 995 merged boxes |
| Strings only partly boxed | 21 |  |
| Fragmented strings (split over 2+ boxes) | 36 | 76 boxes |
| Extra boxes over no printed text | 68 |  |
| Duplicate / partial boxes | 0 / 62 |  |
| Mean IoU of matched boxes | 0.816 | n = 18,126 |

## Critical field analysis

Critical values: identifiers (invoice, PO, B/L, container, seal, IBAN, SWIFT, tax ID, HS code, item code), amounts, quantities, dates, currency. Correct = copied exactly; a high confidence never makes a value correct.

Under handoff 0.1 the OCR returns lines, not fields: this measures transcription of printed values, not field extraction.

| | Value | Detail |
|---|---:|---|
| Critical fields tested | 9,633 |  |
| Exact matches | 8,559 | 88.85% |
| Incorrect values | 636 | 234 differ only by spaces |
| Missing (no OCR line over the value) | 121 |  |
| Not visible (stamped or cut) | 317 |  |
| Incorrect values flagged low_confidence | 321 | 50.47% |
| Incorrect values NOT flagged | 315 | 193 differ by more than spaces |

| category | n | correct | wrong | missing | hidden | exact | CER | flagged | unflagged |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| amount | 2,002 | 1,638 | 228 | 10 | 126 | 81.82% | 2.51% | 91 | 137 |
| currency | 198 | 191 | 2 | 5 | 0 | 96.46% | 3.54% | 0 | 2 |
| date | 99 | 98 | 1 | 0 | 0 | 98.99% | 0.10% | 1 | 0 |
| identifier | 1,947 | 1,745 | 176 | 8 | 18 | 89.63% | 1.76% | 101 | 75 |
| quantity | 5,387 | 4,887 | 229 | 98 | 173 | 90.72% | 2.38% | 128 | 101 |

| field | category | n | exact | wrong | unflagged |
|---|---|---:|---:|---:|---:|
| bl_number | identifier | 99 | 92.93% | 6 | 1 |
| container_number | identifier | 99 | 83.84% | 14 | 5 |
| currency | currency | 198 | 96.46% | 2 | 2 |
| hs_code | identifier | 429 | 83.22% | 64 | 42 |
| iban | identifier | 66 | 80.30% | 13 | 3 |
| invoice_number | identifier | 231 | 93.07% | 15 | 2 |
| po_number | identifier | 352 | 96.88% | 10 | 0 |
| shipped_on_board_date | date | 99 | 98.99% | 1 | 0 |
| total_value | amount | 198 | 86.87% | 26 | 9 |

| condition | field | printed | OCR |
|---|---|---|---|
| clean | gross_weight#2 | `1,727.11` | `1727.11` |
| blur | amount#0 | `1,462.50` | `146250` |
| low_res | cbm#2 | `11.36` | `1136` |
| skew | container_number | `TGHU1409238` | `T@HU1409238` |
| rot90 | gross_weight#2 | `1,727.11` | `1727.11` |
| rot180 | gross_weight#2 | `1,727.11` | `1727.11` |
| noise_jpeg | amount#0 | `1,462.50` | `1462.50` |
| shadow_low_contrast | gross_weight#2 | `1,727.11` | `1727.11` |
| stamp | hs_code#0 | `1397.85.62` | `1397.85 62` |
| crop_edge | hs_code#0 | `1397.85.62` | `1397.85 62` |
| photo | amount#1 | `68,931.44` | `68,93L44` |
| clean | hs_code#0 | `1397.85.62` | `1397.85 62` |

## Critical field validation (post-OCR, by field type)

globiq_ocr.field_validation run on each critical value with its field type and the line's low_confidence flag, as the NLP side would after extracting the field. The OCR response is unchanged.

Look-alike characters are corrected only when a checksum confirms it (IBAN, container number); separator repairs only on lines not flagged low_confidence; everything else is a suggestion.

no hints = field type only. convention = the document uses '.' as decimal point and 2 decimals for money (inferable from its other amounts). Details: docs/FIELD_VALIDATION.md.

|  | no hints | convention known |
|---|---:|---:|
| Correct after validation | 86.48% (8,331 / 9,633) | 92.39% (8,900 / 9,633) |
|   accepted as read (OCR exact) | 8,017 | 8,559 |
|   same value, different format | 115 | 124 |
|   corrected to the right value | 199 | 217 |
| Wrong corrections | 1 | 1 |
| Wrong value accepted unchanged | 159 | 107 |
| Wrong value rejected for review | 125 | 187 |
| Correct value rejected (false alarm) | 584 | 0 |
| Missing / not visible | 116 / 317 | 121 / 317 |
| Accepted values that are wrong | 1.88% (160 / 8,491) | 1.20% (108 / 9,008) |
| Values sent to review | 7.71% (709 / 9,200) | 2.03% (187 / 9,195) |
| Wrong values neither flagged nor rejected | 10.68% (64 / 599) | 6.29% (40 / 636) |

## Critical value review decisions (accepted / needs review / rejected)

field_validation.review on each visible critical value as OCR read it at its printed position, with the covering line's confidence and flags and the page's flags. A format check alone never accepts a value.

Same value, other format: the transcription differs from the print but the extracted canonical value equals the printed value ('8911 46 92' for '8911.46.92'). Warning recall = wrong values not accepted / wrong values. Brackets: Wilson 95% interval (values on one page are not independent; see the bootstrap intervals for headline numbers). Details: docs/REVIEW_DECISIONS.md.

|  | convention known | no hints |
|---|---:|---:|
| Accepted, correct | 7,045 | 6,606 |
| Accepted, same value, other format | 55 | 55 |
| Accepted, WRONG VALUE (silent error) | 1 | 1 |
| Needs review, wrong (caught) | 324 | 394 |
| Needs review, correct (review burden) | 1,514 | 1,953 |
| Needs review, same value, other format | 69 | 60 |
| Rejected, wrong (caught) | 187 | 126 |
| Rejected, correct (false rejection) | 0 | 0 |
| Missing (no OCR line over the value) | 121 | 121 |
| Critical warning recall (wrong values) | 99.80% (511 / 512) [98.90%, 99.97%] | 99.81% (520 / 521) [98.92%, 99.97%] |
|   same, counting format differences as wrong | 91.19% (580 / 636) [88.74%, 93.16%] | 91.19% (580 / 636) [88.74%, 93.16%] |
| Critical warning precision | 24.40% (511 / 2,094) [22.61%, 26.29%] | 20.53% (520 / 2,533) [19.00%, 22.15%] |
| Accuracy of accepted values | 99.99% (7,100 / 7,101) [99.92%, 100.00%] | 99.98% (6,661 / 6,662) [99.92%, 100.00%] |
| Auto-accept rate | 76.22% (7,101 / 9,316) [75.35%, 77.08%] | 71.51% (6,662 / 9,316) [70.59%, 72.42%] |

| field | category | visible | accepted ok | accepted WRONG | caught | review burden | missing | warn recall | accepted acc. |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| amount | amount | 824 | 601 | 0 | 77 | 139 | 3 | 100.00% | 100.00% |
| bl_number | identifier | 99 | 80 | 0 | 6 | 12 | 1 | 100.00% | 100.00% |
| cbm | quantity | 1,038 | 807 | 0 | 51 | 156 | 24 | 100.00% | 100.00% |
| container_number | identifier | 99 | 71 | 0 | 12 | 12 | 2 | 100.00% | 100.00% |
| currency | currency | 198 | 162 | 0 | 2 | 29 | 5 | 100.00% | 100.00% |
| gross_weight | quantity | 1,145 | 864 | 0 | 48 | 202 | 8 | 100.00% | 100.00% |
| hs_code | identifier | 425 | 301 | 0 | 9 | 56 | 4 | 100.00% | 100.00% |
| iban | identifier | 66 | 43 | 0 | 4 | 10 | 0 | 100.00% | 100.00% |
| invoice_number | identifier | 230 | 183 | 0 | 15 | 32 | 0 | 100.00% | 100.00% |
| item_code | identifier | 417 | 283 | 0 | 52 | 82 | 0 | 100.00% | 100.00% |
| net_weight | quantity | 592 | 448 | 1 | 24 | 102 | 0 | 96.00% | 99.78% |
| package_count | quantity | 1,112 | 886 | 0 | 20 | 182 | 19 | 100.00% | 100.00% |
| po_number | identifier | 351 | 284 | 0 | 10 | 57 | 0 | 100.00% | 100.00% |
| quantity | quantity | 1,327 | 1,022 | 0 | 31 | 218 | 47 | 100.00% | 100.00% |
| seal_number | identifier | 99 | 81 | 0 | 0 | 17 | 1 | N/A | 100.00% |
| shipped_on_board_date | date | 99 | 81 | 0 | 1 | 17 | 0 | 100.00% | 100.00% |
| supplier_tax_id | identifier | 77 | 63 | 0 | 2 | 12 | 0 | 100.00% | 100.00% |
| swift | identifier | 66 | 54 | 0 | 0 | 12 | 0 | N/A | 100.00% |
| total_value | amount | 198 | 136 | 0 | 26 | 36 | 0 | 100.00% | 100.00% |
| unit_price | amount | 854 | 595 | 0 | 121 | 131 | 7 | 100.00% | 100.00% |

## Why critical values went to review (convention known)

Per reason: wrong and correct values it sent to review or rejected; 'only' = values it alone sent. A rule whose 'only correct' count is large and 'only wrong' small is where the review burden comes from; removing it would let its 'only wrong' values through unreviewed.

| reason | wrong values | correct values | only reason: wrong | only reason: correct |
|---|---:|---:|---:|---:|
| page_blurry | 218 | 1,416 | 6 | 1,148 |
| line_low_confidence | 272 | 397 | 3 | 100 |
| confidence_below_threshold | 228 | 209 | 0 | 0 |
| separator_repaired | 135 | 0 | 129 | 0 |
| repair_needs_review | 69 | 0 | 0 | 0 |
| whitespace_around_separator | 69 | 0 | 21 | 0 |
| line_arithmetic_mismatch | 20 | 40 | 0 | 3 |
| wrong_decimals | 49 | 0 | 1 | 0 |
| decimals_differ_from_column | 35 | 4 | 3 | 0 |
| bad_characters | 37 | 0 | 0 | 0 |
| decimal_convention_unknown | 27 | 0 | 0 | 0 |
| bad_format | 19 | 0 | 3 | 0 |
| line_occluded | 6 | 9 | 0 | 1 |
| lookalike_checksum_confirmed | 14 | 0 | 1 | 0 |
| unexpected_whitespace | 10 | 0 | 0 | 0 |
| total_mismatch | 0 | 4 | 0 | 0 |
| unknown_currency | 2 | 0 | 0 | 0 |
| wrong_length | 1 | 0 | 0 | 0 |

## 95% intervals (document-level bootstrap)

Whole documents resampled with replacement, 1,000 times, fixed seed. Sampling variation inside this dataset only; says nothing about documents unlike these.

| metric | estimate | 95% interval | documents |
|---|---:|---:|---:|
| CER (line) | 1.14% | 0.88% – 1.42% | 396 |
| WER (normalized) | 4.68% | 4.04% – 5.32% | 396 |
| Exact line accuracy | 94.89% | 94.21% – 95.52% | 396 |
| Detection F1 | 91.95% | 90.83% – 93.03% | 396 |
| Critical exact transcription | 91.87% | 90.24% – 93.23% | 396 |
| Critical warning recall (review decisions) | 99.80% | 99.31% – 100.00% | 396 |
| Critical warning precision (review decisions) | 24.40% | 20.51% – 29.12% | 396 |
| Accuracy of accepted critical values | 99.99% | 99.96% – 100.00% | 396 |

## Layout quality

Reading order: pairs of consecutive printed strings (visual row order) held by different OCR blocks; correct when the blocks come in the same order. Table cells: line-item values (unit price, amount, HS code, item code, ...) whose covering block is exactly the cell's text.

| | Value | Detail |
|---|---:|---|
| Reading order (consecutive strings in order) | 99.97% | 18,378 / 18,383 |
| Table cells read as their own exact block | 74.34% | 7,499 / 10,088 |

## Confidence warning effectiveness (low_confidence)

Positive = the output is wrong. TP wrong+flagged, FP right+flagged, FN wrong+unflagged, TN right+unflagged.

| unit | TP | FP | FN | TN | precision | recall | F1 | miss rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| lines | 531 | 527 | 430 | 17,320 | 50.19% | 55.25% | 52.60% | 44.75% |
| critical values | 321 | 348 | 315 | 8,211 | 47.98% | 50.47% | 49.19% | 49.53% |

## Performance by document type

Types discovered from the dataset metadata. s/page = page-weighted mean of per-document times.

Best: bill_of_lading; worst: purchase_order (ranked by line CER, whitespace collapsed (lower is better)).

| type | docs | pages | CER | WER | exact lines | det P / R / F1 | critical | s/page | failed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bill_of_lading | 99 | 132 | 0.86% | 2.75% | 95.97% | 98.8 / 96.6 / 97.7 | 92.45% | 3.07 | 0 |
| commercial_invoice | 99 | 99 | 0.95% | 6.07% | 93.97% | 95.1 / 87.8 / 91.3 | 86.81% | 3.14 | 0 |
| packing_list | 99 | 99 | 1.16% | 4.55% | 95.35% | 94.3 / 85.9 / 90.0 | 89.23% | 3.08 | 0 |
| purchase_order | 99 | 99 | 1.61% | 6.84% | 94.09% | 94.7 / 83.2 / 88.6 | 86.90% | 3.10 | 0 |

## Image quality: damage applied by the generator

Each document is damaged once per condition, so every row covers the same documents.

| condition | docs | pages | CER | WER | exact lines | det P / R / F1 | critical | s/page | failed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| clean | 36 | 39 | 0.37% | 2.87% | 96.52% | 97.1 / 90.8 / 93.8 | 94.63% | 2.56 | 0 |
| blur | 36 | 39 | 6.20% | 15.17% | 79.45% | 88.3 / 68.8 / 77.3 | 69.18% | 5.13 | 0 |
| low_res | 36 | 39 | 0.62% | 2.53% | 96.78% | 96.9 / 90.2 / 93.4 | 95.43% | 2.27 | 0 |
| skew | 36 | 39 | 0.26% | 2.25% | 97.08% | 96.8 / 90.5 / 93.5 | 95.55% | 2.72 | 0 |
| rot90 | 36 | 39 | 0.37% | 2.87% | 96.52% | 97.1 / 90.8 / 93.8 | 94.63% | 3.12 | 0 |
| rot180 | 36 | 39 | 0.37% | 2.87% | 96.52% | 97.1 / 90.8 / 93.8 | 94.63% | 3.29 | 0 |
| noise_jpeg | 36 | 39 | 0.41% | 2.02% | 96.80% | 96.9 / 90.8 / 93.7 | 96.12% | 2.85 | 0 |
| shadow_low_contrast | 36 | 39 | 0.44% | 2.74% | 96.69% | 97.0 / 90.8 / 93.8 | 94.52% | 2.40 | 0 |
| stamp | 36 | 39 | 1.29% | 10.57% | 95.70% | 93.3 / 91.8 / 92.5 | 76.17% | 2.64 | 0 |
| crop_edge | 36 | 39 | 0.55% | 6.02% | 96.33% | 96.4 / 91.1 / 93.7 | 78.77% | 2.24 | 0 |
| photo | 36 | 39 | 1.48% | 4.63% | 92.79% | 95.8 / 86.5 / 90.9 | 87.67% | 4.84 | 0 |

## Image quality: flags raised by the OCR pipeline

Pages grouped by the quality flags the pipeline itself set (a page can carry several). 'none' = no page flag. Time per flag is not separable (N/A).

| page flag | docs | pages | CER | WER | exact lines | det P / R / F1 | critical | s/page | failed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| rotated | 72 | 78 | 0.37% | 2.87% | 96.52% | 97.1 / 90.8 / 93.8 | 94.63% | N/A | 0 |
| skewed | 72 | 78 | 0.87% | 3.44% | 94.97% | 96.3 / 88.5 / 92.2 | 91.61% | N/A | 0 |
| blurry | 72 | 78 | 3.85% | 9.90% | 86.67% | 92.3 / 77.6 / 84.3 | 78.42% | N/A | 0 |
| low_contrast | 41 | 44 | 0.49% | 3.09% | 96.03% | 95.8 / 88.1 / 91.8 | 94.41% | N/A | 0 |
| cropped_edge | 21 | 21 | 0.39% | 8.26% | 96.64% | 95.2 / 90.8 / 93.0 | 71.97% | N/A | 0 |
| occluded | 36 | 39 | 1.29% | 10.57% | 95.70% | 93.3 / 91.8 / 92.5 | 76.17% | N/A | 0 |
| unreadable_region | 2 | 2 | 1.99% | 5.43% | 97.50% | 100.0 / 93.0 / 96.4 | 91.80% | N/A | 0 |
| none | 121 | 133 | 0.48% | 2.52% | 96.59% | 97.0 / 90.6 / 93.7 | 94.91% | N/A | 0 |

## Character confusion analysis

Character alignment of every line: 252,992 correct, 589 substitutions, 1,553 deletions, 744 insertions. ∅ = no character (deletion or insertion), ␠ = space.

| actual -> predicted | count | % of errors | % of substitutions |
|---|---:|---:|---:|
| ∅ -> ␠ | 368 | 12.8% | - |
| . -> ∅ | 190 | 6.6% | - |
| , -> ∅ | 111 | 3.9% | - |
| . -> ␠ | 106 | 3.7% | 18.0% |
| 1 -> ∅ | 90 | 3.1% | - |
| 3 -> ∅ | 88 | 3.0% | - |
| ␠ -> ∅ | 57 | 2.0% | - |
| 2 -> ∅ | 54 | 1.9% | - |
| 5 -> ∅ | 49 | 1.7% | - |
| C -> ∅ | 49 | 1.7% | - |
| 8 -> ∅ | 48 | 1.7% | - |
| : -> ∅ | 47 | 1.6% | - |
| M -> ∅ | 47 | 1.6% | - |
| o -> ∅ | 46 | 1.6% | - |
| r -> ∅ | 46 | 1.6% | - |
| P -> ∅ | 41 | 1.4% | - |
| e -> ∅ | 41 | 1.4% | - |
| 6 -> ∅ | 39 | 1.4% | - |
| 0 -> ∅ | 37 | 1.3% | - |
| 4 -> ∅ | 37 | 1.3% | - |

| look-alike pair | one way | other way |
|---|---:|---:|
| O/0 | O->0 14 | 0->O 24 |
| I/1 | I->1 28 | 1->I 13 |
| l/1 | l->1 0 | 1->l 14 |
| S/5 | S->5 0 | 5->S 10 |
| B/8 | B->8 0 | 8->B 2 |
| ,/. | ,->. 2 | .->, 0 |

## Reliability

Times are per document (process_request time / its pages); per-page latency is not measured (see N/A).

Timed: request validation, PNG decoding, preprocessing, OCR, quality checks, response validation.

| | Value | Detail |
|---|---:|---|
| Average time per page | 3.10 s | page-weighted mean |
| Median time per page | 2.79 s | median of per-document means |
| Maximum time per page | 6.77 s | largest per-document mean |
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
