# OCR evaluation — synthetic, holdout split

> **Synthetic-data evaluation.** Every number below comes from documents generated for this evaluation (ReportLab layouts, rendered at 150 DPI, damaged on purpose). The ground truth is exact by construction. No real scanned or photographed trade document was evaluated, so **none of these figures is a real-world accuracy figure.** The test split is held out from tuning, not a real-world validation set.

Metric definitions, matching rules and the changes from the previous report: `docs/EVALUATION_METRICS.md`.

Documents: 396 · pages: 429 (429 in regular documents, 0 in seeded cases) · text pages scored (regular documents): 427 · all responses valid with the project validator: **True** · validator warnings: none

## 1. Samples

Unit: one generated document per type × layout family × seed, damaged once per condition. Items are printed strings; occluded / cut items are scored separately, never dropped.

| Condition | Documents | Pages | Text pages | Items scored | Items occluded or cut | OCR blocks |
|---|---|---|---|---|---|---|
| clean | 36 | 39 | 39 | 1,891 | 0 | 1,768 |
| blur | 36 | 39 | 39 | 1,891 | 0 | 1,506 |
| low_res | 36 | 39 | 39 | 1,891 | 0 | 1,763 |
| skew | 36 | 39 | 39 | 1,891 | 0 | 1,767 |
| rot90 | 36 | 39 | 39 | 1,891 | 0 | 1,768 |
| rot180 | 36 | 39 | 39 | 1,891 | 0 | 1,768 |
| noise_jpeg | 36 | 39 | 39 | 1,891 | 0 | 1,767 |
| shadow_low_contrast | 36 | 39 | 39 | 1,891 | 0 | 1,768 |
| stamp | 36 | 39 | 37 | 1,624 | 261 | 1,715 |
| crop_edge | 36 | 39 | 39 | 1,704 | 187 | 1,657 |
| photo | 36 | 39 | 39 | 1,891 | 0 | 1,713 |

## 2. Text recognition

| Metric | Unit | Value (numerator / denominator) |
|---|---|---|
| Line CER, whitespace collapsed (**primary**) | characters | 1.0% (2,537 / 256,030) |
| Line CER, whitespace removed | characters | 0.9% (2,056 / 232,485) |
| Line CER, legacy definition (previous reports; inconsistent: the denominator leaves out the spaces between strings that the numerator can count) | characters | 1.0% (2,537 / 254,508) |
| Reading-order CER (whole page) | characters | 1.5% (4,150 / 274,428) |
| Reading-order WER, raw (backward compatible) | words | 4.8% (2,027 / 42,370) |
| Reading-order WER, normalized | words | 4.6% (1,938 / 42,370) |
| Blocks read exactly right | blocks | 94.6% (17,669 / 18,673) |
| Printed strings attributed to a returned line (center rule) | items | 99.2% (20,195 / 20,347) |
| Lines with no printed text under them | blocks | 51 |

Normalized WER applies exactly these operations to both texts, and nothing else:

1. Unicode NFKC (full-width and compatibility forms to their plain equivalents)
2. split on whitespace
3. remove trailing ':' from a token (label colon: 'EXPORTER:' -> 'EXPORTER')
4. drop tokens made only of . : ; , | or the middle dot (punctuation debris such as a lone '.')

Digits, decimal and thousands separators, currency codes and symbols, case and spaces inside a value are never normalized: `608,422.56` vs `608, 422.56` and `GB09` vs `GBO9` stay errors.

| Condition | Line CER (collapsed) | WER raw | WER normalized | Exact blocks |
|---|---|---|---|---|
| clean | 0.6% (135 / 23,597) | 3.0% (116 / 3,908) | 2.9% (113 / 3,908) | 96.4% (1,700 / 1,764) |
| blur | 4.2% (1,004 / 23,785) | 13.4% (522 / 3,908) | 12.0% (469 / 3,908) | 79.2% (1,179 / 1,489) |
| low_res | 0.6% (135 / 23,598) | 2.3% (89 / 3,908) | 2.2% (86 / 3,908) | 97.0% (1,708 / 1,760) |
| skew | 0.5% (124 / 23,597) | 3.1% (120 / 3,908) | 2.9% (115 / 3,908) | 96.5% (1,702 / 1,764) |
| rot90 | 0.6% (135 / 23,597) | 3.0% (116 / 3,908) | 2.9% (113 / 3,908) | 96.4% (1,700 / 1,764) |
| rot180 | 0.6% (135 / 23,597) | 3.0% (116 / 3,908) | 2.9% (113 / 3,908) | 96.4% (1,700 / 1,764) |
| noise_jpeg | 0.7% (154 / 23,597) | 3.0% (117 / 3,908) | 2.9% (114 / 3,908) | 95.9% (1,690 / 1,763) |
| shadow_low_contrast | 0.6% (144 / 23,597) | 2.9% (112 / 3,908) | 2.8% (109 / 3,908) | 96.4% (1,701 / 1,764) |
| stamp | 0.7% (139 / 21,483) | 9.1% (323 / 3,539) | 9.0% (318 / 3,539) | 96.2% (1,472 / 1,531) |
| crop_edge | 0.8% (183 / 21,951) | 5.8% (213 / 3,659) | 5.7% (210 / 3,659) | 96.5% (1,541 / 1,597) |
| photo | 1.1% (249 / 23,631) | 4.7% (183 / 3,908) | 4.5% (178 / 3,908) | 92.0% (1,576 / 1,713) |

## 3. Bounding-box detection

Unit: boxes. Ground truth = printed strings (not occluded or cut); prediction = OCR line block with a bbox. One-to-one greedy matching by descending IoU, threshold IoU ≥ 0.5. A block that covers ≥ 50% of the area of two or more strings is a merged block; it is reported, not excluded.

| Metric | Value |
|---|---|
| Precision (matched blocks / blocks) | 95.4% (17,957 / 18,823) |
| Recall (matched strings / strings) | 88.2% (17,957 / 20,347) |
| F1 | 0.9169 |
| IoU of matched pairs: mean / median / p10 / min | 0.8177 / 0.7999 / 0.7059 / 0.5007 (n = 17,957) |
| Strings covered ≥ 50% by some block | 99.1% (20,173 / 20,347) |
| Unmatched strings: inside a merged block / partly overlapped / missed | 2,208 / 30 / 152 (total 2,390) |
| Unmatched blocks: merged / duplicate / partial / spurious | 686 / 0 / 81 / 99 (total 866) |
| Merged blocks · strings inside them | 1,045 · 2,569 |
| Blocks ignored (over occluded / cut strings only) · blocks without a bbox | 137 · 0 |
| Legacy 'IoU ≥ 0.5' figure (single-string blocks only — **not** detection accuracy) | 99.9% (17,598 / 17,622) |

| Condition | Precision | Recall | F1 | Merged blocks |
|---|---|---|---|---|
| clean | 96.8% (1,711 / 1,768) | 90.5% (1,711 / 1,891) | 0.9352 | 82 |
| blur | 88.1% (1,327 / 1,506) | 70.2% (1,327 / 1,891) | 0.7812 | 222 |
| low_res | 96.8% (1,706 / 1,763) | 90.2% (1,706 / 1,891) | 0.9338 | 83 |
| skew | 96.4% (1,704 / 1,767) | 90.1% (1,704 / 1,891) | 0.9316 | 82 |
| rot90 | 96.8% (1,711 / 1,768) | 90.5% (1,711 / 1,891) | 0.9352 | 82 |
| rot180 | 96.8% (1,711 / 1,768) | 90.5% (1,711 / 1,891) | 0.9352 | 82 |
| noise_jpeg | 96.8% (1,710 / 1,767) | 90.4% (1,710 / 1,891) | 0.9349 | 82 |
| shadow_low_contrast | 96.8% (1,711 / 1,768) | 90.5% (1,711 / 1,891) | 0.9352 | 82 |
| stamp | 92.8% (1,487 / 1,603) | 91.6% (1,487 / 1,624) | 0.9216 | 62 |
| crop_edge | 94.9% (1,549 / 1,632) | 90.9% (1,549 / 1,704) | 0.9286 | 74 |
| photo | 95.2% (1,630 / 1,713) | 86.2% (1,630 / 1,891) | 0.9045 | 112 |

## 4. Warning (`low_confidence`) detection

Positive class = the output is wrong. TP = wrong and flagged, FP = right and flagged, FN = wrong and not flagged, TN = right and not flagged. A block is right only if its text equals the printed text exactly (whitespace collapsed).

| Unit | TP | FP | FN | TN | Precision | Recall | F1 | False-negative rate |
|---|---|---|---|---|---|---|---|---|
| Blocks over printed text | 527 | 550 | 477 | 17,119 | 48.9% (527 / 1,077) | 52.5% (527 / 1,004) | 0.5065 | 47.5% (477 / 1,004) |
| … plus blocks with no printed text under them (counted as wrong) | 544 | 550 | 511 | 17,119 | 49.7% (544 / 1,094) | 51.6% (544 / 1,055) | 0.5063 | 48.4% (511 / 1,055) |
| Critical field values (see section 5) | 366 | 378 | 346 | 7,990 | 49.2% (366 / 744) | 51.4% (366 / 712) | 0.5027 | 48.6% (346 / 712) |

Per condition. Two different units, kept apart: the **page flag** is the page-level flag the damage should raise (unit: pages); the **block warning recall** is the share of wrong blocks that carry `low_confidence` (unit: wrong blocks).

| Condition | Expected page flag | Page flag set (pages) | Block warning recall (wrong blocks) | Block warning precision (flagged blocks) |
|---|---|---|---|---|
| clean | — | — | 43.8% (28 / 64) | 65.1% (28 / 43) |
| blur | blurry | 100.0% (39 / 39) | 67.7% (210 / 310) | 58.3% (210 / 360) |
| low_res | — | — | 59.6% (31 / 52) | 36.0% (31 / 86) |
| skew | skewed | 100.0% (39 / 39) | 22.6% (14 / 62) | 35.9% (14 / 39) |
| rot90 | rotated | 100.0% (39 / 39) | 43.8% (28 / 64) | 65.1% (28 / 43) |
| rot180 | rotated | 100.0% (39 / 39) | 43.8% (28 / 64) | 65.1% (28 / 43) |
| noise_jpeg | — | — | 56.2% (41 / 73) | 56.2% (41 / 73) |
| shadow_low_contrast | low_contrast | 100.0% (39 / 39) | 55.6% (35 / 63) | 22.4% (35 / 156) |
| stamp | occluded | 100.0% (39 / 39) | 54.2% (32 / 59) | 60.4% (32 / 53) |
| crop_edge | cropped_edge | 41.0% (16 / 39) | 37.5% (21 / 56) | 58.3% (21 / 36) |
| photo | skewed | 100.0% (39 / 39) | 43.1% (59 / 137) | 40.7% (59 / 145) |

## 5. Field-level transcription (critical values)

Unit: printed field values from the generator truth (regular documents). Under handoff 0.1 the OCR returns lines, not fields, so this measures whether each printed value was **transcribed exactly** in the line covering it — not field extraction (that is the NLP stage). A value is correct only if it is identical; a missing or hidden value stays in the denominator.

- *Exact match* = correct / all reference values. *Visible* excludes values under a stamp or cut by the edge. *Precision* = correct / values that have a covering line. *Recall* = correct / all values.

| Category | Values | Correct | Incorrect (space-only) | Missing | Not visible | Exact match | Exact match, visible | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|---|---|---|
| **critical (all five)** | 9,467 | 8,368 | 712 (297) | 75 | 312 | 88.4% (8,368 / 9,467) | 91.4% (8,368 / 9,155) | 92.2% (8,368 / 9,080) | 88.4% (8,368 / 9,467) | 0.9024 |
| amount | 1,804 | 1,447 | 236 (140) | 8 | 113 | 80.2% (1,447 / 1,804) | 85.6% (1,447 / 1,691) | 86.0% (1,447 / 1,683) | 80.2% (1,447 / 1,804) | 0.8299 |
| currency | 198 | 190 | 5 (0) | 3 | 0 | 96.0% (190 / 198) | 96.0% (190 / 198) | 97.4% (190 / 195) | 96.0% (190 / 198) | 0.9669 |
| date | 99 | 98 | 1 (0) | 0 | 0 | 99.0% (98 / 99) | 99.0% (98 / 99) | 99.0% (98 / 99) | 99.0% (98 / 99) | 0.9899 |
| identifier | 1,793 | 1,591 | 179 (63) | 6 | 17 | 88.7% (1,591 / 1,793) | 89.6% (1,591 / 1,776) | 89.9% (1,591 / 1,770) | 88.7% (1,591 / 1,793) | 0.8931 |
| other | 5,091 | 4,791 | 179 (0) | 50 | 71 | 94.1% (4,791 / 5,091) | 95.4% (4,791 / 5,020) | 96.4% (4,791 / 4,970) | 94.1% (4,791 / 5,091) | 0.9524 |
| quantity | 5,573 | 5,042 | 291 (94) | 58 | 182 | 90.5% (5,042 / 5,573) | 93.5% (5,042 / 5,391) | 94.5% (5,042 / 5,333) | 90.5% (5,042 / 5,573) | 0.9246 |
| all fields | 14,558 | 13,159 | 891 (297) | 125 | 383 | 90.4% (13,159 / 14,558) | 92.8% (13,159 / 14,175) | 93.7% (13,159 / 14,050) | 90.4% (13,159 / 14,558) | 0.92 |

| Critical field | Category | Values | Exact match | Incorrect | Missing | Not visible | Wrong and not flagged (FN) |
|---|---|---|---|---|---|---|---|
| amount | amount | 803 | 75.8% (609 / 803) | 115 | 6 | 73 | 64 |
| bl_number | identifier | 99 | 87.9% (87 / 99) | 9 | 3 | 0 | 0 |
| cbm | quantity | 1,144 | 86.2% (986 / 1,144) | 76 | 19 | 63 | 47 |
| container_number | identifier | 99 | 93.9% (93 / 99) | 4 | 2 | 0 | 1 |
| currency | currency | 198 | 96.0% (190 / 198) | 5 | 3 | 0 | 4 |
| gross_weight | quantity | 1,197 | 90.1% (1,078 / 1,197) | 70 | 6 | 43 | 27 |
| hs_code | identifier | 385 | 80.3% (309 / 385) | 68 | 0 | 8 | 45 |
| iban | identifier | 88 | 56.8% (50 / 88) | 38 | 0 | 0 | 11 |
| invoice_number | identifier | 220 | 95.9% (211 / 220) | 9 | 0 | 0 | 1 |
| item_code | identifier | 385 | 87.5% (337 / 385) | 39 | 0 | 9 | 1 |
| net_weight | quantity | 726 | 89.7% (651 / 726) | 53 | 0 | 22 | 21 |
| package_count | quantity | 1,175 | 93.5% (1,099 / 1,175) | 28 | 18 | 30 | 15 |
| po_number | identifier | 286 | 96.5% (276 / 286) | 10 | 0 | 0 | 0 |
| quantity | quantity | 1,331 | 92.3% (1,228 / 1,331) | 64 | 15 | 24 | 35 |
| seal_number | identifier | 99 | 97.0% (96 / 99) | 2 | 1 | 0 | 0 |
| shipped_on_board_date | date | 99 | 99.0% (98 / 99) | 1 | 0 | 0 | 1 |
| supplier_tax_id | identifier | 77 | 100.0% (77 / 77) | 0 | 0 | 0 | 0 |
| swift | identifier | 55 | 100.0% (55 / 55) | 0 | 0 | 0 | 0 |
| total_value | amount | 198 | 88.9% (176 / 198) | 21 | 0 | 1 | 4 |
| unit_price | amount | 803 | 82.4% (662 / 803) | 100 | 2 | 39 | 69 |

**Critical values transcribed wrongly without a `low_confidence` warning: 346 of 712 wrong values** (187 of them differ by more than spaces). Missing critical values: 75.

Unflagged by condition: clean 31, blur 53, low_res 14, skew 45, rot90 31, rot180 31, noise_jpeg 25, shadow_low_contrast 22, stamp 19, crop_edge 24, photo 51

| Condition | Field | Printed | OCR | Space-only |
|---|---|---|---|---|
| clean | cbm#0 | `1.68` | `168` | no |
| blur | amount#1 | `471,790.62` | `47179062` | no |
| low_res | cbm#0 | `1.54` | `154` | no |
| skew | amount#5 | `6,569.84` | `6,969.84` | no |
| rot90 | cbm#0 | `1.68` | `168` | no |
| rot180 | cbm#0 | `1.68` | `168` | no |
| noise_jpeg | cbm#0 | `1.68` | `168` | no |
| shadow_low_contrast | cbm#0 | `1.68` | `168` | no |
| stamp | cbm#0 | `1.68` | `168` | no |
| crop_edge | cbm#0 | `1.68` | `168` | no |
| photo | cbm | `51.75` | `5175` | no |
| clean | hs_code#0 | `8208.67.33` | `8208 67 33` | no |
| blur | cbm | `51.75` | `5175` | no |
| low_res | hs_code#2 | `5863.61.84` | `5863 61 84` | no |
| skew | cbm#0 | `1.54` | `154` | no |
| rot90 | hs_code#0 | `8208.67.33` | `8208 67 33` | no |
| rot180 | hs_code#0 | `8208.67.33` | `8208 67 33` | no |
| noise_jpeg | hs_code#0 | `8208.67.33` | `8208 67 33` | no |
| shadow_low_contrast | iban | `GB65HDXQ21333399361873` | `GB6SHDXQ21333399361873` | no |
| stamp | iban | `GB21OQBD39807632362538` | `GB210QBD39807632362538` | no |
| crop_edge | hs_code#0 | `8208.67.33` | `8208 67 33` | no |
| photo | gross_weight#0 | `1,829.26` | `1829.26` | no |
| clean | iban | `GB21OQBD39807632362538` | `GB210QBD39807632362538` | no |
| blur | container_number | `CMAU1013141` | `CHAU1013141` | no |
| low_res | amount#0 | `286,250.30` | `286, 250.30` | yes |

Field values that could not be mapped to a printed string: 0. Dates: the only date recorded as a field in the ground truth is `shipped_on_board_date` (bills of lading); the document date line is printed but not labelled as a field, so it is not scored here.

## 6. Page status

Unit: pages (all documents, including the seeded status cases). Correct: 429 of 429.

| Expected \ returned | text_found | no_text_found | failed | Recall |
|---|---|---|---|---|
| text_found | 429 | 0 | 0 | 100.0% (429 / 429) |
| no_text_found | 0 | 0 | 0 | — (0 / 0) |
| failed | 0 | 0 | 0 | — (0 / 0) |

Only 6 pages per split exercise `no_text_found` and `failed` (seeded cases); the rest are expected `text_found`, so overall status accuracy says little about those two classes.

Page flags (unit: pages of each condition; count / pages):

| Condition | rotated | skewed | blurry | low_contrast | cropped_edge | occluded | unreadable_region |
|---|---|---|---|---|---|---|---|
| clean | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| blur | 0 / 39 | 0 / 39 | 39 / 39 | 2 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| low_res | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| skew | 0 / 39 | 39 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| rot90 | 39 / 39 | 1 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| rot180 | 39 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| noise_jpeg | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| shadow_low_contrast | 0 / 39 | 0 / 39 | 0 / 39 | 39 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| stamp | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 39 / 39 | 0 / 39 |
| crop_edge | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 16 / 39 | 0 / 39 | 0 / 39 |
| photo | 0 / 39 | 39 / 39 | 39 / 39 | 6 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |

## 7. Performance

- Unit: document: mean seconds per page of one document (its process_request time / its page count). **Per-page latency was not measured**; a slow page inside a multi-page document is averaged with its other pages.
- Timed section: process_request: request validation, PNG decoding, preprocessing, OCR, quality checks, response validation. Not timed: PDF rendering and damage (build step), writing JSON.
- Documents: 396 (429 pages). Median 2.565 s · p95 (nearest rank) 5.111 s · max 6.278 s · page-weighted mean 2.88 s.
- Parallelism: 2 worker processes, OMP_THREAD_LIMIT=1. Render resolution 150 DPI (low_res pages: 100 DPI).
- Source of the timings: this run. Hardware: Linux-6.18.44-fc-v880-x86_64-with-glibc2.39, 2 logical CPUs, processor 'x86_64', Python 3.13.18.
- Peak memory per worker: 258.0 MB.

## 8. Dataset limitations and dev/test independence

- Synthetic only: 4 document types, 6 layout families, 3 seeds, English, one renderer, fonts bundled with the project. Real scans (paper texture, handwriting, stamps that are not circles, multi-column tables, non-Latin text, low-quality phone photos) are not represented.
- Damage is applied one condition at a time; real documents combine them.
