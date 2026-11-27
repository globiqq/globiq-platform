# OCR evaluation report: synthetic-holdout

## Dataset

> SYNTHETIC documents generated for this evaluation. Ground truth is exact by construction. These are not real-world accuracy figures.

> holdout = held-out split (layout families 4-6, seeds 11-13); built for v0.8, scored once with the frozen configuration, never used to choose anything

| | Value | Detail |
|---|---:|---|
| Dataset | synthetic-holdout |  |
| Documents scored | 396 | 396 regular, 0 seeded test cases; 396 selected |
| Skipped documents | 0 |  |
| Pages processed | 429 | 426 scored for accuracy (regular documents); 0 without ground truth |
| Failed pages | 0 | 0 expected (seeded corrupt files), 0 unexpected |
| Document types | 4 | bill_of_lading, commercial_invoice, packing_list, purchase_order |

## Overall OCR metrics

Unit and denominator are shown for every rate. Definitions: docs/EVALUATION_METRICS.md, section 9.

| metric | value | numerator / denominator | unit |
|---|---:|---:|---|
| CER (line, whitespace collapsed) | 1.19% | 3,011 / 252,225 | characters |
| Character accuracy | 99.07% | 249,887 / 252,225 | characters |
| WER (raw) | 4.98% | 2,072 / 41,600 | words |
| WER (normalized) | 4.76% | 1,979 / 41,600 | words |
| Exact line accuracy | 94.91% | 17,472 / 18,409 | lines |
| Exact page accuracy | 31.69% | 135 / 426 | pages |
| Detection precision | 95.39% | 17,730 / 18,586 | boxes |
| Detection recall | 87.75% | 17,730 / 20,204 | boxes |
| Detection F1 | 91.41% |  | boxes |
| Critical field accuracy | 89.54% | 8,385 / 9,365 | field values |
| Critical CER | 2.27% | 1,475 / 64,902 | characters |
| Critical accuracy after field validation | 93.42% | 8,749 / 9,365 | field values |

## Text detection

One-to-one matching of OCR line boxes to printed strings at IoU >= 0.5.

| | Value | Detail |
|---|---:|---|
| Printed strings (ground truth) | 20,204 |  |
| OCR line boxes | 18,586 | 98 more ignored (over stamped/cut text only) |
| Matched | 17,730 |  |
| Missing text (not detected at all) | 247 |  |
| Strings inside a merged line box | 2,218 | in 1,036 merged boxes |
| Strings only partly boxed | 9 |  |
| Fragmented strings (split over 2+ boxes) | 49 | 103 boxes |
| Extra boxes over no printed text | 123 |  |
| Duplicate / partial boxes | 1 / 62 |  |
| Mean IoU of matched boxes | 0.816 | n = 17,730 |

## Critical field analysis

Critical values: identifiers (invoice, PO, B/L, container, seal, IBAN, SWIFT, tax ID, HS code, item code), amounts, quantities, dates, currency. Correct = copied exactly; a high confidence never makes a value correct.

Under handoff 0.1 the OCR returns lines, not fields: this measures transcription of printed values, not field extraction.

| | Value | Detail |
|---|---:|---|
| Critical fields tested | 9,365 |  |
| Exact matches | 8,385 | 89.54% |
| Incorrect values | 649 | 217 differ only by spaces |
| Missing (no OCR line over the value) | 100 |  |
| Not visible (stamped or cut) | 231 |  |
| Incorrect values flagged low_confidence | 282 | 43.45% |
| Incorrect values NOT flagged | 367 | 221 differ by more than spaces |

| category | n | correct | wrong | missing | hidden | exact | CER | flagged | unflagged |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| amount | 2,024 | 1,636 | 280 | 23 | 85 | 80.83% | 3.50% | 67 | 213 |
| currency | 198 | 192 | 1 | 5 | 0 | 96.97% | 3.03% | 0 | 1 |
| date | 99 | 98 | 1 | 0 | 0 | 98.99% | 0.10% | 1 | 0 |
| identifier | 1,859 | 1,660 | 162 | 11 | 26 | 89.30% | 1.98% | 96 | 66 |
| quantity | 5,185 | 4,799 | 205 | 61 | 120 | 92.56% | 1.90% | 118 | 87 |

| field | category | n | exact | wrong | unflagged |
|---|---|---:|---:|---:|---:|
| bl_number | identifier | 99 | 94.95% | 2 | 2 |
| container_number | identifier | 99 | 93.94% | 5 | 0 |
| currency | currency | 198 | 96.97% | 1 | 1 |
| hs_code | identifier | 429 | 75.52% | 91 | 54 |
| iban | identifier | 66 | 69.70% | 18 | 8 |
| invoice_number | identifier | 242 | 94.63% | 11 | 1 |
| po_number | identifier | 231 | 96.54% | 8 | 0 |
| shipped_on_board_date | date | 99 | 98.99% | 1 | 0 |
| total_value | amount | 198 | 89.39% | 14 | 8 |

| condition | field | printed | OCR |
|---|---|---|---|
| clean | hs_code#0 | `5461.49.68` | `5461 49 68` |
| blur | amount#0 | `2,456.19` | `2456.19` |
| low_res | amount#1 | `25,469.76` | `25,469 -76` |
| skew | hs_code#0 | `5461.49.68` | `5461 49 68` |
| rot90 | hs_code#0 | `5461.49.68` | `5461 49 68` |
| rot180 | hs_code#0 | `5461.49.68` | `5461 49 68` |
| noise_jpeg | cbm#2 | `5.51` | `5:51` |
| shadow_low_contrast | quantity#2 | `1,070` | `1070` |
| stamp | hs_code#0 | `5461.49.68` | `5461 49 68` |
| crop_edge | hs_code#0 | `5461.49.68` | `5461 49 68` |
| photo | amount#0 | `4,801.31` | `480131` |
| clean | quantity#2 | `1,070` | `1070` |

## Critical field validation (post-OCR, by field type)

globiq_ocr.field_validation run on each critical value with its field type and the line's low_confidence flag, as the NLP side would after extracting the field. The OCR response is unchanged.

Look-alike characters are corrected only when a checksum confirms it (IBAN, container number); separator repairs only on lines not flagged low_confidence; everything else is a suggestion.

no hints = field type only. convention = the document uses '.' as decimal point and 2 decimals for money (inferable from its other amounts). Details: docs/FIELD_VALIDATION.md.

|  | no hints | convention known |
|---|---:|---:|
| Correct after validation | 86.48% (8,099 / 9,365) | 93.42% (8,749 / 9,365) |
|   accepted as read (OCR exact) | 7,765 | 8,385 |
|   same value, different format | 104 | 133 |
|   corrected to the right value | 230 | 231 |
| Wrong corrections | 0 | 0 |
| Wrong value accepted unchanged | 155 | 91 |
| Wrong value rejected for review | 117 | 194 |
| Correct value rejected (false alarm) | 671 | 0 |
| Missing / not visible | 92 / 231 | 100 / 231 |
| Accepted values that are wrong | 1.88% (155 / 8,254) | 1.03% (91 / 8,840) |
| Values sent to review | 8.71% (788 / 9,042) | 2.15% (194 / 9,034) |
| Wrong values neither flagged nor rejected | 13.04% (79 / 606) | 5.86% (38 / 649) |

## Critical value review decisions (accepted / needs review / rejected)

field_validation.review on each visible critical value as OCR read it at its printed position, with the covering line's confidence and flags and the page's flags. A format check alone never accepts a value.

Same value, other format: the transcription differs from the print but the extracted canonical value equals the printed value ('8911 46 92' for '8911.46.92'). Warning recall = wrong values not accepted / wrong values. Brackets: Wilson 95% interval (values on one page are not independent; see the bootstrap intervals for headline numbers). Details: docs/REVIEW_DECISIONS.md.

|  | convention known | no hints |
|---|---:|---:|
| Accepted, correct | 6,924 | 6,416 |
| Accepted, same value, other format | 64 | 56 |
| Accepted, WRONG VALUE (silent error) | 0 | 8 |
| Needs review, wrong (caught) | 322 | 419 |
| Needs review, correct (review burden) | 1,461 | 1,969 |
| Needs review, same value, other format | 69 | 48 |
| Rejected, wrong (caught) | 194 | 118 |
| Rejected, correct (false rejection) | 0 | 0 |
| Missing (no OCR line over the value) | 100 | 100 |
| Critical warning recall (wrong values) | 100.00% (516 / 516) [99.26%, 100.00%] | 98.53% (537 / 545) [97.13%, 99.25%] |
|   same, counting format differences as wrong | 90.14% (585 / 649) [87.60%, 92.20%] | 90.14% (585 / 649) [87.60%, 92.20%] |
| Critical warning precision | 25.22% (516 / 2,046) [23.39%, 27.15%] | 21.03% (537 / 2,554) [19.49%, 22.65%] |
| Accuracy of accepted values | 100.00% (6,988 / 6,988) [99.95%, 100.00%] | 99.88% (6,472 / 6,480) [99.76%, 99.94%] |
| Auto-accept rate | 76.51% (6,988 / 9,134) [75.62%, 77.36%] | 70.94% (6,480 / 9,134) [70.00%, 71.87%] |

| field | category | visible | accepted ok | accepted WRONG | caught | review burden | missing | warn recall | accepted acc. |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| amount | amount | 861 | 603 | 0 | 113 | 131 | 12 | 100.00% | 100.00% |
| bl_number | identifier | 99 | 78 | 0 | 2 | 16 | 3 | 100.00% | 100.00% |
| cbm | quantity | 971 | 766 | 0 | 44 | 151 | 10 | 100.00% | 100.00% |
| container_number | identifier | 99 | 76 | 0 | 5 | 17 | 1 | 100.00% | 100.00% |
| currency | currency | 198 | 162 | 0 | 1 | 30 | 5 | 100.00% | 100.00% |
| gross_weight | quantity | 1,088 | 855 | 0 | 42 | 183 | 6 | 100.00% | 100.00% |
| hs_code | identifier | 420 | 271 | 0 | 8 | 53 | 5 | 100.00% | 100.00% |
| iban | identifier | 64 | 34 | 0 | 10 | 12 | 0 | 100.00% | 100.00% |
| invoice_number | identifier | 240 | 194 | 0 | 11 | 35 | 0 | 100.00% | 100.00% |
| item_code | identifier | 420 | 317 | 0 | 26 | 77 | 0 | 100.00% | 100.00% |
| net_weight | quantity | 597 | 465 | 0 | 30 | 100 | 2 | 100.00% | 100.00% |
| package_count | quantity | 1,062 | 832 | 0 | 31 | 180 | 11 | 100.00% | 100.00% |
| po_number | identifier | 231 | 184 | 0 | 8 | 39 | 0 | 100.00% | 100.00% |
| quantity | quantity | 1,347 | 1,051 | 0 | 18 | 216 | 32 | 100.00% | 100.00% |
| seal_number | identifier | 98 | 80 | 0 | 0 | 16 | 2 | N/A | 100.00% |
| shipped_on_board_date | date | 99 | 81 | 0 | 1 | 17 | 0 | 100.00% | 100.00% |
| supplier_tax_id | identifier | 88 | 72 | 0 | 1 | 15 | 0 | 100.00% | 100.00% |
| swift | identifier | 74 | 60 | 0 | 0 | 14 | 0 | N/A | 100.00% |
| total_value | amount | 191 | 141 | 0 | 14 | 36 | 0 | 100.00% | 100.00% |
| unit_price | amount | 887 | 602 | 0 | 151 | 123 | 11 | 100.00% | 100.00% |

## Why critical values went to review (convention known)

Per reason: wrong and correct values it sent to review or rejected; 'only' = values it alone sent. A rule whose 'only correct' count is large and 'only wrong' small is where the review burden comes from; removing it would let its 'only wrong' values through unreviewed.

| reason | wrong values | correct values | only reason: wrong | only reason: correct |
|---|---:|---:|---:|---:|
| page_blurry | 228 | 1,372 | 6 | 1,127 |
| line_low_confidence | 236 | 365 | 0 | 94 |
| confidence_below_threshold | 193 | 185 | 0 | 0 |
| separator_repaired | 189 | 0 | 183 | 0 |
| wrong_decimals | 64 | 0 | 0 | 0 |
| line_arithmetic_mismatch | 20 | 40 | 0 | 12 |
| repair_needs_review | 55 | 0 | 0 | 0 |
| bad_characters | 43 | 0 | 4 | 0 |
| whitespace_around_separator | 35 | 0 | 1 | 0 |
| decimal_convention_unknown | 33 | 0 | 0 | 0 |
| decimals_differ_from_column | 19 | 5 | 1 | 0 |
| bad_format | 14 | 0 | 2 | 0 |
| unexpected_whitespace | 10 | 0 | 0 | 0 |
| lookalike_checksum_confirmed | 7 | 0 | 0 | 0 |
| wrong_length | 6 | 0 | 0 | 0 |
| line_occluded | 0 | 4 | 0 | 1 |
| total_mismatch | 2 | 0 | 0 | 0 |
| unknown_currency | 1 | 0 | 0 | 0 |
| checksum_failed | 1 | 0 | 0 | 0 |

## 95% intervals (document-level bootstrap)

Whole documents resampled with replacement, 1,000 times, fixed seed. Sampling variation inside this dataset only; says nothing about documents unlike these.

| metric | estimate | 95% interval | documents |
|---|---:|---:|---:|
| CER (line) | 1.20% | 0.95% – 1.50% | 396 |
| WER (normalized) | 4.76% | 4.03% – 5.59% | 396 |
| Exact line accuracy | 94.91% | 94.10% – 95.66% | 396 |
| Detection F1 | 91.42% | 90.24% – 92.56% | 396 |
| Critical exact transcription | 91.80% | 90.09% – 93.41% | 396 |
| Critical warning recall (review decisions) | 100.00% | 100.00% – 100.00% | 396 |
| Critical warning precision (review decisions) | 25.22% | 20.93% – 29.84% | 396 |
| Accuracy of accepted critical values | 100.00% | 100.00% – 100.00% | 396 |

## Layout quality

Reading order: pairs of consecutive printed strings (visual row order) held by different OCR blocks; correct when the blocks come in the same order. Table cells: line-item values (unit price, amount, HS code, item code, ...) whose covering block is exactly the cell's text.

| | Value | Detail |
|---|---:|---|
| Reading order (consecutive strings in order) | 99.92% | 17,970 / 17,984 |
| Table cells read as their own exact block | 73.38% | 7,354 / 10,022 |

## Confidence warning effectiveness (low_confidence)

Positive = the output is wrong. TP wrong+flagged, FP right+flagged, FN wrong+unflagged, TN right+unflagged.

| unit | TP | FP | FN | TN | precision | recall | F1 | miss rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| lines | 460 | 509 | 477 | 16,963 | 47.47% | 49.09% | 48.27% | 50.91% |
| critical values | 282 | 319 | 367 | 8,066 | 46.92% | 43.45% | 45.12% | 56.55% |

## Performance by document type

Types discovered from the dataset metadata. s/page = page-weighted mean of per-document times.

Best: packing_list; worst: purchase_order (ranked by line CER, whitespace collapsed (lower is better)).

| type | docs | pages | CER | WER | exact lines | det P / R / F1 | critical | s/page | failed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bill_of_lading | 99 | 132 | 1.02% | 2.46% | 96.54% | 98.5 / 96.4 / 97.4 | 94.55% | 2.94 | 0 |
| commercial_invoice | 99 | 99 | 1.15% | 5.48% | 94.18% | 94.0 / 87.3 / 90.6 | 89.21% | 3.62 | 0 |
| packing_list | 99 | 99 | 0.88% | 3.78% | 96.77% | 93.6 / 84.3 / 88.7 | 91.77% | 3.05 | 0 |
| purchase_order | 99 | 99 | 1.75% | 8.79% | 91.97% | 95.4 / 83.6 / 89.1 | 83.13% | 3.12 | 0 |

## Image quality: damage applied by the generator

Each document is damaged once per condition, so every row covers the same documents.

| condition | docs | pages | CER | WER | exact lines | det P / R / F1 | critical | s/page | failed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| clean | 36 | 39 | 0.42% | 2.68% | 96.89% | 96.9 / 90.0 / 93.3 | 94.84% | 2.66 | 0 |
| blur | 36 | 39 | 6.12% | 15.02% | 79.15% | 88.4 / 68.2 / 77.0 | 68.78% | 5.18 | 0 |
| low_res | 36 | 39 | 0.54% | 2.37% | 96.76% | 96.9 / 89.8 / 93.2 | 96.13% | 2.22 | 0 |
| skew | 36 | 39 | 0.67% | 3.05% | 96.49% | 96.0 / 89.4 / 92.6 | 94.72% | 2.74 | 0 |
| rot90 | 36 | 39 | 0.42% | 2.68% | 96.89% | 96.9 / 90.0 / 93.3 | 94.84% | 3.17 | 0 |
| rot180 | 36 | 39 | 0.42% | 2.68% | 96.89% | 96.9 / 90.0 / 93.3 | 94.84% | 3.47 | 0 |
| noise_jpeg | 36 | 39 | 0.54% | 2.68% | 96.42% | 96.8 / 90.0 / 93.3 | 94.95% | 2.96 | 0 |
| shadow_low_contrast | 36 | 39 | 0.50% | 2.81% | 96.54% | 96.9 / 90.0 / 93.3 | 94.13% | 2.47 | 0 |
| stamp | 36 | 39 | 0.87% | 10.46% | 96.14% | 90.5 / 90.2 / 90.3 | 84.85% | 2.69 | 0 |
| crop_edge | 36 | 39 | 0.64% | 5.46% | 96.68% | 95.8 / 90.8 / 93.2 | 78.99% | 2.32 | 0 |
| photo | 36 | 39 | 1.89% | 5.49% | 92.51% | 96.1 / 87.3 / 91.5 | 87.79% | 4.93 | 0 |

## Image quality: flags raised by the OCR pipeline

Pages grouped by the quality flags the pipeline itself set (a page can carry several). 'none' = no page flag. Time per flag is not separable (N/A).

| page flag | docs | pages | CER | WER | exact lines | det P / R / F1 | critical | s/page | failed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| rotated | 72 | 78 | 0.42% | 2.68% | 96.89% | 96.9 / 90.0 / 93.3 | 94.84% | N/A | 0 |
| skewed | 73 | 79 | 1.27% | 4.23% | 94.58% | 96.1 / 88.5 / 92.1 | 91.36% | N/A | 0 |
| blurry | 72 | 76 | 4.03% | 10.29% | 86.39% | 92.5 / 77.7 / 84.5 | 78.22% | N/A | 0 |
| low_contrast | 44 | 47 | 0.71% | 3.87% | 95.40% | 95.4 / 86.3 / 90.6 | 93.62% | N/A | 0 |
| cropped_edge | 16 | 16 | 0.44% | 6.95% | 97.35% | 93.1 / 89.5 / 91.3 | 71.06% | N/A | 0 |
| occluded | 36 | 39 | 0.87% | 10.46% | 96.14% | 90.5 / 90.2 / 90.3 | 84.85% | N/A | 0 |
| none | 128 | 140 | 0.54% | 2.84% | 96.62% | 97.0 / 90.2 / 93.5 | 94.10% | N/A | 0 |

## Character confusion analysis

Character alignment of every line: 249,887 correct, 603 substitutions, 1,735 deletions, 673 insertions. ∅ = no character (deletion or insertion), ␠ = space.

| actual -> predicted | count | % of errors | % of substitutions |
|---|---:|---:|---:|
| ∅ -> ␠ | 321 | 10.7% | - |
| . -> ∅ | 224 | 7.4% | - |
| . -> ␠ | 175 | 5.8% | 29.0% |
| , -> ∅ | 121 | 4.0% | - |
| ␠ -> ∅ | 80 | 2.7% | - |
| M -> ∅ | 78 | 2.6% | - |
| 1 -> ∅ | 74 | 2.5% | - |
| 2 -> ∅ | 69 | 2.3% | - |
| 8 -> ∅ | 66 | 2.2% | - |
| o -> ∅ | 66 | 2.2% | - |
| 3 -> ∅ | 61 | 2.0% | - |
| r -> ∅ | 61 | 2.0% | - |
| t -> ∅ | 50 | 1.7% | - |
| ∅ -> o | 49 | 1.6% | - |
| 5 -> ∅ | 47 | 1.6% | - |
| 9 -> ∅ | 45 | 1.5% | - |
| P -> ∅ | 44 | 1.5% | - |
| e -> ∅ | 43 | 1.4% | - |
| : -> ∅ | 42 | 1.4% | - |
| C -> ∅ | 42 | 1.4% | - |

| look-alike pair | one way | other way |
|---|---:|---:|
| O/0 | O->0 0 | 0->O 13 |
| I/1 | I->1 17 | 1->I 21 |
| l/1 | l->1 0 | 1->l 14 |
| S/5 | S->5 0 | 5->S 20 |
| B/8 | B->8 0 | 8->B 1 |
| Z/2 | Z->2 0 | 2->Z 1 |
| ,/. | ,->. 1 | .->, 1 |

## Reliability

Times are per document (process_request time / its pages); per-page latency is not measured (see N/A).

Timed: request validation, PNG decoding, preprocessing, OCR, quality checks, response validation.

| | Value | Detail |
|---|---:|---|
| Average time per page | 3.17 s | page-weighted mean |
| Median time per page | 2.80 s | median of per-document means |
| Maximum time per page | 9.02 s | largest per-document mean |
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
