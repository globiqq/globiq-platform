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
| CER (line, whitespace collapsed) | 1.21% | 3,120 / 258,588 | characters |
| Character accuracy | 99.11% | 256,285 / 258,588 | characters |
| WER (raw) | 2.74% | 1,162 / 42,333 | words |
| WER (normalized) | 2.70% | 1,145 / 42,333 | words |
| Exact line accuracy | 98.14% | 18,953 / 19,312 | lines |
| Exact page accuracy | 48.36% | 207 / 428 | pages |
| Detection precision | 97.89% | 19,201 / 19,614 | boxes |
| Detection recall | 98.16% | 19,201 / 19,560 | boxes |
| Detection F1 | 98.02% |  | boxes |
| Critical field accuracy | 96.11% | 8,910 / 9,271 | field values |
| Critical CER | 0.47% | 304 / 64,475 | characters |
| Critical accuracy after field validation | 96.54% | 8,950 / 9,271 | field values |

## Text detection

One-to-one matching of OCR line boxes to printed strings at IoU >= 0.5.

| | Value | Detail |
|---|---:|---|
| Printed strings (ground truth) | 19,560 |  |
| OCR line boxes | 19,614 | 137 more ignored (over stamped/cut text only) |
| Matched | 19,201 |  |
| Missing text (not detected at all) | 133 |  |
| Strings inside a merged line box | 178 | in 92 merged boxes |
| Strings only partly boxed | 48 |  |
| Fragmented strings (split over 2+ boxes) | 71 | 178 boxes |
| Extra boxes over no printed text | 193 |  |
| Duplicate / partial boxes | 0 / 157 |  |
| Mean IoU of matched boxes | 0.804 | n = 19,201 |

## Critical field analysis

Critical values: identifiers (invoice, PO, B/L, container, seal, IBAN, SWIFT, tax ID, HS code, item code), amounts, quantities, dates, currency. Correct = copied exactly; a high confidence never makes a value correct.

Under handoff 0.1 the OCR returns lines, not fields: this measures transcription of printed values, not field extraction.

| | Value | Detail |
|---|---:|---|
| Critical fields tested | 9,271 |  |
| Exact matches | 8,910 | 96.11% |
| Incorrect values | 104 | 3 differ only by spaces |
| Missing (no OCR line over the value) | 52 |  |
| Not visible (stamped or cut) | 205 |  |
| Incorrect values flagged low_confidence | 70 | 67.31% |
| Incorrect values NOT flagged | 34 | 34 differ by more than spaces |

| category | n | correct | wrong | missing | hidden | exact | CER | flagged | unflagged |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| amount | 2,134 | 2,027 | 19 | 3 | 85 | 94.99% | 0.27% | 16 | 3 |
| currency | 198 | 198 | 0 | 0 | 0 | 100.00% | 0.00% | 0 | 0 |
| date | 99 | 93 | 0 | 0 | 6 | 93.94% | 0.00% | 0 | 0 |
| identifier | 1,826 | 1,783 | 35 | 0 | 8 | 97.65% | 0.27% | 20 | 15 |
| quantity | 5,014 | 4,809 | 50 | 49 | 106 | 95.91% | 0.76% | 34 | 16 |

| field | category | n | exact | wrong | unflagged |
|---|---|---:|---:|---:|---:|
| bl_number | identifier | 99 | 98.99% | 1 | 0 |
| container_number | identifier | 99 | 96.97% | 3 | 2 |
| currency | currency | 198 | 100.00% | 0 | 0 |
| hs_code | identifier | 440 | 97.50% | 4 | 3 |
| iban | identifier | 44 | 50.00% | 22 | 10 |
| invoice_number | identifier | 209 | 99.04% | 1 | 0 |
| po_number | identifier | 286 | 100.00% | 0 | 0 |
| shipped_on_board_date | date | 99 | 93.94% | 0 | 0 |
| total_value | amount | 198 | 98.48% | 1 | 1 |

| condition | field | printed | OCR |
|---|---|---|---|
| clean | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` |
| blur | cbm#2 | `21.21` | `2121` |
| low_res | iban | `GB58OFXI03603665258293` | `GB580FX103603665258293` |
| skew | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` |
| rot90 | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` |
| rot180 | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` |
| noise_jpeg | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` |
| shadow_low_contrast | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` |
| stamp | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` |
| crop_edge | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` |
| photo | container_number | `OOLU5934553` | `OOLUS934553` |
| blur | container_number | `OOLU5934553` | `OOLUS934553` |

## Critical field validation (post-OCR, by field type)

globiq_ocr.field_validation run on each critical value with its field type and the line's low_confidence flag, as the NLP side would after extracting the field. The OCR response is unchanged.

Look-alike characters are corrected only when a checksum confirms it (IBAN, container number); separator repairs only on lines not flagged low_confidence; everything else is a suggestion.

no hints = field type only. convention = the document uses '.' as decimal point and 2 decimals for money (inferable from its other amounts). Details: docs/FIELD_VALIDATION.md.

|  | no hints | convention known |
|---|---:|---:|
| Correct after validation | 88.87% (8,239 / 9,271) | 96.54% (8,950 / 9,271) |
|   accepted as read (OCR exact) | 8,205 | 8,910 |
|   same value, different format | 9 | 15 |
|   corrected to the right value | 25 | 25 |
| Wrong corrections | 0 | 0 |
| Wrong value accepted unchanged | 41 | 35 |
| Wrong value rejected for review | 17 | 29 |
| Correct value rejected (false alarm) | 724 | 0 |
| Missing / not visible | 45 / 205 | 52 / 205 |
| Accepted values that are wrong | 0.50% (41 / 8,280) | 0.39% (35 / 8,985) |
| Values sent to review | 8.21% (741 / 9,021) | 0.32% (29 / 9,014) |
| Wrong values neither flagged nor rejected | 9.78% (9 / 92) | 7.69% (8 / 104) |

## Critical value review decisions (accepted / needs review / rejected)

field_validation.review on each visible critical value as OCR read it at its printed position, with the covering line's confidence and flags and the page's flags. A format check alone never accepts a value.

Same value, other format: the transcription differs from the print but the extracted canonical value equals the printed value ('8911 46 92' for '8911.46.92'). Warning recall = wrong values not accepted / wrong values. Brackets: Wilson 95% interval (values on one page are not independent; see the bootstrap intervals for headline numbers). Details: docs/REVIEW_DECISIONS.md.

|  | convention known | no hints |
|---|---:|---:|
| Accepted, correct | 7,274 | 6,697 |
| Accepted, same value, other format | 0 | 0 |
| Accepted, WRONG VALUE (silent error) | 1 | 1 |
| Needs review, wrong (caught) | 59 | 77 |
| Needs review, correct (review burden) | 1,636 | 2,213 |
| Needs review, same value, other format | 15 | 9 |
| Rejected, wrong (caught) | 29 | 17 |
| Rejected, correct (false rejection) | 0 | 0 |
| Missing (no OCR line over the value) | 52 | 52 |
| Critical warning recall (wrong values) | 98.88% (88 / 89) [93.91%, 99.80%] | 98.95% (94 / 95) [94.28%, 99.81%] |
|   same, counting format differences as wrong | 99.04% (103 / 104) [94.75%, 99.83%] | 99.04% (103 / 104) [94.75%, 99.83%] |
| Critical warning precision | 5.06% (88 / 1,739) [4.13%, 6.19%] | 4.06% (94 / 2,316) [3.33%, 4.94%] |
| Accuracy of accepted values | 99.99% (7,274 / 7,275) [99.92%, 100.00%] | 99.99% (6,697 / 6,698) [99.92%, 100.00%] |
| Auto-accept rate | 80.24% (7,275 / 9,066) [79.41%, 81.05%] | 73.88% (6,698 / 9,066) [72.97%, 74.77%] |

| field | category | visible | accepted ok | accepted WRONG | caught | review burden | missing | warn recall | accepted acc. |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| amount | amount | 906 | 725 | 0 | 1 | 180 | 0 | 100.00% | 100.00% |
| bl_number | identifier | 99 | 81 | 0 | 1 | 17 | 0 | 100.00% | 100.00% |
| cbm | quantity | 931 | 735 | 0 | 14 | 182 | 0 | 100.00% | 100.00% |
| container_number | identifier | 99 | 81 | 0 | 3 | 15 | 0 | 100.00% | 100.00% |
| currency | currency | 198 | 162 | 0 | 0 | 36 | 0 | N/A | 100.00% |
| gross_weight | quantity | 1,071 | 868 | 0 | 11 | 188 | 2 | 100.00% | 100.00% |
| hs_code | identifier | 433 | 352 | 0 | 0 | 77 | 0 | N/A | 100.00% |
| iban | identifier | 44 | 18 | 0 | 22 | 4 | 0 | 100.00% | 100.00% |
| invoice_number | identifier | 208 | 170 | 0 | 1 | 37 | 0 | 100.00% | 100.00% |
| item_code | identifier | 440 | 360 | 0 | 0 | 80 | 0 | N/A | 100.00% |
| net_weight | quantity | 522 | 424 | 0 | 1 | 96 | 1 | 100.00% | 100.00% |
| package_count | quantity | 1,016 | 805 | 1 | 5 | 178 | 26 | 83.33% | 99.88% |
| po_number | identifier | 286 | 232 | 0 | 0 | 54 | 0 | N/A | 100.00% |
| quantity | quantity | 1,368 | 1,093 | 0 | 7 | 240 | 20 | 100.00% | 100.00% |
| seal_number | identifier | 99 | 79 | 0 | 4 | 16 | 0 | 100.00% | 100.00% |
| shipped_on_board_date | date | 93 | 75 | 0 | 0 | 18 | 0 | N/A | 100.00% |
| supplier_tax_id | identifier | 55 | 45 | 0 | 0 | 10 | 0 | N/A | 100.00% |
| swift | identifier | 55 | 45 | 0 | 0 | 10 | 0 | N/A | 100.00% |
| total_value | amount | 196 | 160 | 0 | 1 | 35 | 0 | 100.00% | 100.00% |
| unit_price | amount | 947 | 764 | 0 | 17 | 163 | 3 | 100.00% | 100.00% |

## Why critical values went to review (convention known)

Per reason: wrong and correct values it sent to review or rejected; 'only' = values it alone sent. A rule whose 'only correct' count is large and 'only wrong' small is where the review burden comes from; removing it would let its 'only wrong' values through unreviewed.

| reason | wrong values | correct values | only reason: wrong | only reason: correct |
|---|---:|---:|---:|---:|
| page_blurry | 44 | 1,598 | 2 | 1,471 |
| line_low_confidence | 67 | 153 | 5 | 36 |
| confidence_below_threshold | 50 | 70 | 0 | 0 |
| line_arithmetic_mismatch | 16 | 29 | 0 | 9 |
| lookalike_checksum_confirmed | 24 | 0 | 10 | 0 |
| decimals_differ_from_column | 12 | 0 | 0 | 0 |
| wrong_decimals | 10 | 0 | 0 | 0 |
| bad_characters | 9 | 0 | 0 | 0 |
| bad_format | 5 | 0 | 0 | 0 |
| repair_needs_review | 3 | 0 | 0 | 0 |
| line_occluded | 0 | 2 | 0 | 1 |
| whitespace_around_separator | 1 | 0 | 0 | 0 |
| unexpected_whitespace | 1 | 0 | 0 | 0 |
| total_mismatch | 0 | 1 | 0 | 0 |
| checksum_failed | 1 | 0 | 0 | 0 |

## 95% intervals (document-level bootstrap)

Whole documents resampled with replacement, 1,000 times, fixed seed. Sampling variation inside this dataset only; says nothing about documents unlike these.

| metric | estimate | 95% interval | documents |
|---|---:|---:|---:|
| CER (line) | 1.21% | 0.91% – 1.49% | 396 |
| WER (normalized) | 2.70% | 2.24% – 3.16% | 396 |
| Exact line accuracy | 98.14% | 97.83% – 98.45% | 396 |
| Detection F1 | 98.03% | 97.63% – 98.42% | 396 |
| Critical exact transcription | 98.28% | 97.84% – 98.69% | 396 |
| Critical warning recall (review decisions) | 98.88% | 96.00% – 100.00% | 396 |
| Critical warning precision (review decisions) | 5.06% | 3.63% – 6.66% | 396 |
| Accuracy of accepted critical values | 99.99% | 99.96% – 100.00% | 396 |

## Layout quality

Reading order: pairs of consecutive printed strings (visual row order) held by different OCR blocks; correct when the blocks come in the same order. Table cells: line-item values (unit price, amount, HS code, item code, ...) whose covering block is exactly the cell's text.

| | Value | Detail |
|---|---:|---|
| Reading order (consecutive strings in order) | 99.99% | 18,883 / 18,885 |
| Table cells read as their own exact block | 96.48% | 9,682 / 10,035 |

## Confidence warning effectiveness (low_confidence)

Positive = the output is wrong. TP wrong+flagged, FP right+flagged, FN wrong+unflagged, TN right+unflagged.

| unit | TP | FP | FN | TN | precision | recall | F1 | miss rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| lines | 170 | 390 | 189 | 18,563 | 30.36% | 47.35% | 37.00% | 52.65% |
| critical values | 70 | 150 | 34 | 8,760 | 31.82% | 67.31% | 43.21% | 32.69% |

## Performance by document type

Types discovered from the dataset metadata. s/page = page-weighted mean of per-document times.

Best: purchase_order; worst: bill_of_lading (ranked by line CER, whitespace collapsed (lower is better)).

| type | docs | pages | CER | WER | exact lines | det P / R / F1 | critical | s/page | failed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bill_of_lading | 99 | 132 | 2.58% | 2.82% | 97.15% | 95.7 / 97.8 / 96.7 | 96.43% | 3.46 | 0 |
| commercial_invoice | 99 | 99 | 0.90% | 2.86% | 98.00% | 98.8 / 98.4 / 98.6 | 97.02% | 3.40 | 0 |
| packing_list | 99 | 99 | 0.65% | 2.17% | 98.57% | 98.8 / 98.5 / 98.6 | 95.34% | 4.02 | 0 |
| purchase_order | 99 | 99 | 0.41% | 3.08% | 98.76% | 98.3 / 98.0 / 98.1 | 95.84% | 3.62 | 0 |

## Image quality: damage applied by the generator

Each document is damaged once per condition, so every row covers the same documents.

| condition | docs | pages | CER | WER | exact lines | det P / R / F1 | critical | s/page | failed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| clean | 36 | 39 | 0.86% | 0.25% | 99.17% | 99.0 / 99.5 / 99.2 | 99.41% | 3.04 | 0 |
| blur | 36 | 39 | 4.89% | 8.69% | 91.92% | 96.9 / 86.7 / 91.5 | 90.75% | 5.90 | 0 |
| low_res | 36 | 39 | 0.36% | 0.74% | 98.67% | 99.8 / 99.6 / 99.7 | 99.41% | 2.37 | 0 |
| skew | 36 | 39 | 0.43% | 0.38% | 99.12% | 99.5 / 99.6 / 99.6 | 99.29% | 3.25 | 0 |
| rot90 | 36 | 39 | 0.74% | 0.25% | 99.17% | 99.0 / 99.5 / 99.2 | 99.41% | 3.62 | 0 |
| rot180 | 36 | 39 | 0.86% | 0.25% | 99.17% | 99.0 / 99.5 / 99.2 | 99.41% | 3.83 | 0 |
| noise_jpeg | 36 | 39 | 0.78% | 0.56% | 98.56% | 99.0 / 99.5 / 99.2 | 98.93% | 3.33 | 0 |
| shadow_low_contrast | 36 | 39 | 1.01% | 0.76% | 98.29% | 98.8 / 99.5 / 99.1 | 97.63% | 2.87 | 0 |
| stamp | 36 | 39 | 1.35% | 8.52% | 98.74% | 90.7 / 99.5 / 94.9 | 93.34% | 3.09 | 0 |
| crop_edge | 36 | 39 | 0.97% | 8.53% | 99.05% | 96.9 / 99.4 / 98.1 | 81.38% | 2.63 | 0 |
| photo | 36 | 39 | 0.99% | 2.47% | 97.20% | 98.2 / 97.7 / 98.0 | 98.22% | 5.83 | 0 |

## Image quality: flags raised by the OCR pipeline

Pages grouped by the quality flags the pipeline itself set (a page can carry several). 'none' = no page flag. Time per flag is not separable (N/A).

| page flag | docs | pages | CER | WER | exact lines | det P / R / F1 | critical | s/page | failed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| rotated | 72 | 78 | 0.80% | 0.25% | 99.17% | 99.0 / 99.5 / 99.2 | 99.41% | N/A | 0 |
| skewed | 75 | 81 | 0.70% | 1.40% | 98.19% | 98.9 / 98.7 / 98.8 | 98.78% | N/A | 0 |
| blurry | 72 | 75 | 2.95% | 5.58% | 94.75% | 97.6 / 92.3 / 94.9 | 94.51% | N/A | 0 |
| low_contrast | 60 | 63 | 1.67% | 2.34% | 97.13% | 98.5 / 98.6 / 98.6 | 97.72% | N/A | 0 |
| cropped_edge | 28 | 28 | 1.27% | 11.15% | 98.98% | 95.9 / 99.3 / 97.6 | 77.58% | N/A | 0 |
| occluded | 36 | 39 | 1.35% | 8.52% | 98.74% | 90.7 / 99.5 / 94.9 | 93.34% | N/A | 0 |
| none | 117 | 129 | 0.63% | 0.57% | 98.80% | 99.3 / 99.6 / 99.4 | 98.97% | N/A | 0 |

## Character confusion analysis

Character alignment of every line: 256,285 correct, 270 substitutions, 2,033 deletions, 817 insertions. ∅ = no character (deletion or insertion), ␠ = space.

| actual -> predicted | count | % of errors | % of substitutions |
|---|---:|---:|---:|
| ␠ -> ∅ | 264 | 8.5% | - |
| a -> ∅ | 122 | 3.9% | - |
| I -> 1 | 80 | 2.6% | 29.6% |
| t -> ∅ | 76 | 2.4% | - |
| r -> ∅ | 75 | 2.4% | - |
| ∅ -> a | 69 | 2.2% | - |
| T -> ∅ | 67 | 2.1% | - |
| P -> ∅ | 65 | 2.1% | - |
| e -> ∅ | 65 | 2.1% | - |
| : -> ∅ | 64 | 2.1% | - |
| C -> ∅ | 56 | 1.8% | - |
| l -> ∅ | 56 | 1.8% | - |
| , -> ∅ | 52 | 1.7% | - |
| n -> ∅ | 52 | 1.7% | - |
| S -> ∅ | 50 | 1.6% | - |
| Y -> ∅ | 50 | 1.6% | - |
| A -> ∅ | 49 | 1.6% | - |
| i -> ∅ | 48 | 1.5% | - |
| ∅ -> ␠ | 46 | 1.5% | - |
| N -> ∅ | 46 | 1.5% | - |

| look-alike pair | one way | other way |
|---|---:|---:|
| O/0 | O->0 12 | 0->O 11 |
| I/1 | I->1 80 | 1->I 0 |
| l/1 | l->1 0 | 1->l 1 |
| S/5 | S->5 0 | 5->S 7 |
| B/8 | B->8 0 | 8->B 3 |
| ,/. | ,->. 15 | .->, 2 |
| $/5 | $->5 0 | 5->$ 4 |

## Reliability

Times are per document (process_request time / its pages); per-page latency is not measured (see N/A).

Timed: request validation, PNG decoding, preprocessing, OCR, quality checks, response validation.

| | Value | Detail |
|---|---:|---|
| Average time per page | 3.61 s | page-weighted mean |
| Median time per page | 3.02 s | median of per-document means |
| Maximum time per page | 12.10 s | largest per-document mean |
| Successful page rate | 99.33% | 447 / 450 |
| Failed page rate | 0.67% | 3 / 450 |
| Skipped documents | 0 |  |
| Timing source |  | this run |
| Hardware |  | Linux-6.18.44-fc-v880-x86_64-with-glibc2.39, 2 logical CPUs, Python 3.13.18 |

## Not available

Per-page processing time (max, p95 per page): process_request handles a whole document; only its total time is measured. Times are reported per document (mean seconds per page); for one-page documents this equals the page time.

OCR accuracy before vs after preprocessing: the pipeline has no switch to run OCR without its preprocessing; adding one would change the OCR logic, which is out of scope. A valid comparison needs that switch and a fresh OCR run.

Real-document accuracy: this run evaluates synthetic documents only; no figure here is a real-world accuracy.

Document date as a critical field: only shipped_on_board_date is labelled as a date field in the generator truth.
