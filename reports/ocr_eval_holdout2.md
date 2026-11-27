# OCR evaluation — synthetic, holdout split

> **Synthetic-data evaluation.** Every number below comes from documents generated for this evaluation (ReportLab layouts, rendered at 150 DPI, damaged on purpose). The ground truth is exact by construction. No real scanned or photographed trade document was evaluated, so **none of these figures is a real-world accuracy figure.** The test split is held out from tuning, not a real-world validation set.

Metric definitions, matching rules and the changes from the previous report: `docs/EVALUATION_METRICS.md`.

Documents: 396 · pages: 429 (429 in regular documents, 0 in seeded cases) · text pages scored (regular documents): 426 · all responses valid with the project validator: **True** · validator warnings: none

## 1. Samples

Unit: one generated document per type × layout family × seed, damaged once per condition. Items are printed strings; occluded / cut items are scored separately, never dropped.

| Condition | Documents | Pages | Text pages | Items scored | Items occluded or cut | OCR blocks |
|---|---|---|---|---|---|---|
| clean | 36 | 39 | 39 | 1,870 | 0 | 1,738 |
| blur | 36 | 39 | 39 | 1,870 | 0 | 1,444 |
| low_res | 36 | 39 | 39 | 1,870 | 0 | 1,733 |
| skew | 36 | 39 | 39 | 1,870 | 0 | 1,741 |
| rot90 | 36 | 39 | 39 | 1,870 | 0 | 1,738 |
| rot180 | 36 | 39 | 39 | 1,870 | 0 | 1,738 |
| noise_jpeg | 36 | 39 | 39 | 1,870 | 0 | 1,737 |
| shadow_low_contrast | 36 | 39 | 39 | 1,870 | 0 | 1,738 |
| stamp | 36 | 39 | 36 | 1,697 | 163 | 1,752 |
| crop_edge | 36 | 39 | 39 | 1,677 | 193 | 1,626 |
| photo | 36 | 39 | 39 | 1,870 | 0 | 1,699 |

## 2. Text recognition

| Metric | Unit | Value (numerator / denominator) |
|---|---|---|
| Line CER, whitespace collapsed (**primary**) | characters | 1.2% (3,011 / 252,225) |
| Line CER, whitespace removed | characters | 1.1% (2,607 / 229,281) |
| Line CER, legacy definition (previous reports; inconsistent: the denominator leaves out the spaces between strings that the numerator can count) | characters | 1.2% (3,011 / 250,677) |
| Reading-order CER (whole page) | characters | 1.8% (4,947 / 270,455) |
| Reading-order WER, raw (backward compatible) | words | 5.0% (2,072 / 41,600) |
| Reading-order WER, normalized | words | 4.8% (1,979 / 41,600) |
| Blocks read exactly right | blocks | 94.9% (17,472 / 18,409) |
| Printed strings attributed to a returned line (center rule) | items | 98.8% (19,957 / 20,204) |
| Lines with no printed text under them | blocks | 53 |

Normalized WER applies exactly these operations to both texts, and nothing else:

1. Unicode NFKC (full-width and compatibility forms to their plain equivalents)
2. split on whitespace
3. remove trailing ':' from a token (label colon: 'EXPORTER:' -> 'EXPORTER')
4. drop tokens made only of . : ; , | or the middle dot (punctuation debris such as a lone '.')

Digits, decimal and thousands separators, currency codes and symbols, case and spaces inside a value are never normalized: `608,422.56` vs `608, 422.56` and `GB09` vs `GBO9` stay errors.

| Condition | Line CER (collapsed) | WER raw | WER normalized | Exact blocks |
|---|---|---|---|---|
| clean | 0.4% (98 / 23,292) | 2.7% (103 / 3,841) | 2.6% (100 / 3,841) | 96.9% (1,682 / 1,736) |
| blur | 6.1% (1,437 / 23,468) | 15.0% (577 / 3,841) | 13.5% (519 / 3,841) | 79.1% (1,124 / 1,420) |
| low_res | 0.5% (125 / 23,292) | 2.4% (91 / 3,841) | 2.3% (88 / 3,841) | 96.8% (1,675 / 1,731) |
| skew | 0.7% (156 / 23,292) | 3.0% (117 / 3,841) | 2.9% (112 / 3,841) | 96.5% (1,675 / 1,736) |
| rot90 | 0.4% (98 / 23,292) | 2.7% (103 / 3,841) | 2.6% (100 / 3,841) | 96.9% (1,682 / 1,736) |
| rot180 | 0.4% (98 / 23,292) | 2.7% (103 / 3,841) | 2.6% (100 / 3,841) | 96.9% (1,682 / 1,736) |
| noise_jpeg | 0.5% (125 / 23,292) | 2.7% (103 / 3,841) | 2.5% (98 / 3,841) | 96.4% (1,672 / 1,734) |
| shadow_low_contrast | 0.5% (117 / 23,292) | 2.8% (108 / 3,841) | 2.7% (105 / 3,841) | 96.5% (1,676 / 1,736) |
| stamp | 0.9% (180 / 20,808) | 10.5% (360 / 3,443) | 10.4% (357 / 3,443) | 96.1% (1,520 / 1,581) |
| crop_edge | 0.6% (138 / 21,618) | 5.5% (196 / 3,588) | 5.4% (193 / 3,588) | 96.7% (1,516 / 1,568) |
| photo | 1.9% (439 / 23,287) | 5.5% (211 / 3,841) | 5.4% (207 / 3,841) | 92.5% (1,568 / 1,695) |

## 3. Bounding-box detection

Unit: boxes. Ground truth = printed strings (not occluded or cut); prediction = OCR line block with a bbox. One-to-one greedy matching by descending IoU, threshold IoU ≥ 0.5. A block that covers ≥ 50% of the area of two or more strings is a merged block; it is reported, not excluded.

| Metric | Value |
|---|---|
| Precision (matched blocks / blocks) | 95.4% (17,730 / 18,586) |
| Recall (matched strings / strings) | 87.8% (17,730 / 20,204) |
| F1 | 0.9141 |
| IoU of matched pairs: mean / median / p10 / min | 0.816 / 0.7982 / 0.7059 / 0.5005 (n = 17,730) |
| Strings covered ≥ 50% by some block | 98.8% (19,952 / 20,204) |
| Unmatched strings: inside a merged block / partly overlapped / missed | 2,218 / 9 / 247 (total 2,474) |
| Unmatched blocks: merged / duplicate / partial / spurious | 670 / 1 / 62 / 123 (total 856) |
| Merged blocks · strings inside them | 1,036 · 2,585 |
| Blocks ignored (over occluded / cut strings only) · blocks without a bbox | 98 · 0 |
| Legacy 'IoU ≥ 0.5' figure (single-string blocks only — **not** detection accuracy) | 100.0% (17,365 / 17,370) |

| Condition | Precision | Recall | F1 | Merged blocks |
|---|---|---|---|---|
| clean | 96.9% (1,684 / 1,738) | 90.0% (1,684 / 1,870) | 0.9334 | 83 |
| blur | 88.4% (1,276 / 1,444) | 68.2% (1,276 / 1,870) | 0.7701 | 212 |
| low_res | 96.9% (1,679 / 1,733) | 89.8% (1,679 / 1,870) | 0.932 | 83 |
| skew | 96.0% (1,672 / 1,741) | 89.4% (1,672 / 1,870) | 0.9261 | 84 |
| rot90 | 96.9% (1,684 / 1,738) | 90.0% (1,684 / 1,870) | 0.9334 | 83 |
| rot180 | 96.9% (1,684 / 1,738) | 90.0% (1,684 / 1,870) | 0.9334 | 83 |
| noise_jpeg | 96.8% (1,682 / 1,737) | 90.0% (1,682 / 1,870) | 0.9326 | 83 |
| shadow_low_contrast | 96.9% (1,684 / 1,738) | 90.0% (1,684 / 1,870) | 0.9334 | 83 |
| stamp | 90.5% (1,530 / 1,690) | 90.2% (1,530 / 1,697) | 0.9034 | 74 |
| crop_edge | 95.8% (1,523 / 1,590) | 90.8% (1,523 / 1,677) | 0.9324 | 74 |
| photo | 96.1% (1,632 / 1,699) | 87.3% (1,632 / 1,870) | 0.9145 | 94 |

## 4. Warning (`low_confidence`) detection

Positive class = the output is wrong. TP = wrong and flagged, FP = right and flagged, FN = wrong and not flagged, TN = right and not flagged. A block is right only if its text equals the printed text exactly (whitespace collapsed).

| Unit | TP | FP | FN | TN | Precision | Recall | F1 | False-negative rate |
|---|---|---|---|---|---|---|---|---|
| Blocks over printed text | 460 | 509 | 477 | 16,963 | 47.5% (460 / 969) | 49.1% (460 / 937) | 0.4827 | 50.9% (477 / 937) |
| … plus blocks with no printed text under them (counted as wrong) | 482 | 509 | 508 | 16,963 | 48.6% (482 / 991) | 48.7% (482 / 990) | 0.4866 | 51.3% (508 / 990) |
| Critical field values (see section 5) | 282 | 319 | 367 | 8,066 | 46.9% (282 / 601) | 43.5% (282 / 649) | 0.4512 | 56.5% (367 / 649) |

Per condition. Two different units, kept apart: the **page flag** is the page-level flag the damage should raise (unit: pages); the **block warning recall** is the share of wrong blocks that carry `low_confidence` (unit: wrong blocks).

| Condition | Expected page flag | Page flag set (pages) | Block warning recall (wrong blocks) | Block warning precision (flagged blocks) |
|---|---|---|---|---|
| clean | — | — | 31.5% (17 / 54) | 48.6% (17 / 35) |
| blur | blurry | 100.0% (39 / 39) | 65.5% (194 / 296) | 57.9% (194 / 335) |
| low_res | — | — | 53.6% (30 / 56) | 44.1% (30 / 68) |
| skew | skewed | 100.0% (39 / 39) | 41.0% (25 / 61) | 55.6% (25 / 45) |
| rot90 | rotated | 100.0% (39 / 39) | 31.5% (17 / 54) | 48.6% (17 / 35) |
| rot180 | rotated | 100.0% (39 / 39) | 31.5% (17 / 54) | 48.6% (17 / 35) |
| noise_jpeg | — | — | 38.7% (24 / 62) | 45.3% (24 / 53) |
| shadow_low_contrast | low_contrast | 100.0% (39 / 39) | 50.0% (30 / 60) | 21.7% (30 / 138) |
| stamp | occluded | 100.0% (39 / 39) | 42.6% (26 / 61) | 57.8% (26 / 45) |
| crop_edge | cropped_edge | 41.0% (16 / 39) | 30.8% (16 / 52) | 44.4% (16 / 36) |
| photo | skewed | 100.0% (39 / 39) | 50.4% (64 / 127) | 44.4% (64 / 144) |

## 5. Field-level transcription (critical values)

Unit: printed field values from the generator truth (regular documents). Under handoff 0.1 the OCR returns lines, not fields, so this measures whether each printed value was **transcribed exactly** in the line covering it — not field extraction (that is the NLP stage). A value is correct only if it is identical; a missing or hidden value stays in the denominator.

- *Exact match* = correct / all reference values. *Visible* excludes values under a stamp or cut by the edge. *Precision* = correct / values that have a covering line. *Recall* = correct / all values.

| Category | Values | Correct | Incorrect (space-only) | Missing | Not visible | Exact match | Exact match, visible | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|---|---|---|
| **critical (all five)** | 9,365 | 8,385 | 649 (217) | 100 | 231 | 89.5% (8,385 / 9,365) | 91.8% (8,385 / 9,134) | 92.8% (8,385 / 9,034) | 89.5% (8,385 / 9,365) | 0.9115 |
| amount | 2,024 | 1,636 | 280 (129) | 23 | 85 | 80.8% (1,636 / 2,024) | 84.4% (1,636 / 1,939) | 85.4% (1,636 / 1,916) | 80.8% (1,636 / 2,024) | 0.8305 |
| currency | 198 | 192 | 1 (0) | 5 | 0 | 97.0% (192 / 198) | 97.0% (192 / 198) | 99.5% (192 / 193) | 97.0% (192 / 198) | 0.9821 |
| date | 99 | 98 | 1 (0) | 0 | 0 | 99.0% (98 / 99) | 99.0% (98 / 99) | 99.0% (98 / 99) | 99.0% (98 / 99) | 0.9899 |
| identifier | 1,859 | 1,660 | 162 (43) | 11 | 26 | 89.3% (1,660 / 1,859) | 90.6% (1,660 / 1,833) | 91.1% (1,660 / 1,822) | 89.3% (1,660 / 1,859) | 0.902 |
| other | 5,035 | 4,706 | 174 (0) | 106 | 49 | 93.5% (4,706 / 5,035) | 94.4% (4,706 / 4,986) | 96.4% (4,706 / 4,880) | 93.5% (4,706 / 5,035) | 0.9493 |
| quantity | 5,185 | 4,799 | 205 (45) | 61 | 120 | 92.6% (4,799 / 5,185) | 94.8% (4,799 / 5,065) | 95.9% (4,799 / 5,004) | 92.6% (4,799 / 5,185) | 0.942 |
| all fields | 14,400 | 13,091 | 823 (217) | 206 | 280 | 90.9% (13,091 / 14,400) | 92.7% (13,091 / 14,120) | 94.1% (13,091 / 13,914) | 90.9% (13,091 / 14,400) | 0.9247 |

| Critical field | Category | Values | Exact match | Incorrect | Missing | Not visible | Wrong and not flagged (FN) |
|---|---|---|---|---|---|---|---|
| amount | amount | 913 | 80.4% (734 / 913) | 115 | 12 | 52 | 75 |
| bl_number | identifier | 99 | 95.0% (94 / 99) | 2 | 3 | 0 | 2 |
| cbm | quantity | 1,022 | 89.7% (917 / 1,022) | 44 | 10 | 51 | 29 |
| container_number | identifier | 99 | 93.9% (93 / 99) | 5 | 1 | 0 | 0 |
| currency | currency | 198 | 97.0% (192 / 198) | 1 | 5 | 0 | 1 |
| gross_weight | quantity | 1,130 | 91.9% (1,038 / 1,130) | 44 | 6 | 42 | 12 |
| hs_code | identifier | 429 | 75.5% (324 / 429) | 91 | 5 | 9 | 54 |
| iban | identifier | 66 | 69.7% (46 / 66) | 18 | 0 | 2 | 8 |
| invoice_number | identifier | 242 | 94.6% (229 / 242) | 11 | 0 | 2 | 1 |
| item_code | identifier | 429 | 91.8% (394 / 429) | 26 | 0 | 9 | 0 |
| net_weight | quantity | 605 | 93.4% (565 / 605) | 30 | 2 | 8 | 14 |
| package_count | quantity | 1,064 | 95.1% (1,012 / 1,064) | 39 | 11 | 2 | 9 |
| po_number | identifier | 231 | 96.5% (223 / 231) | 8 | 0 | 0 | 0 |
| quantity | quantity | 1,364 | 92.9% (1,267 / 1,364) | 48 | 32 | 17 | 23 |
| seal_number | identifier | 99 | 97.0% (96 / 99) | 0 | 2 | 1 | 0 |
| shipped_on_board_date | date | 99 | 99.0% (98 / 99) | 1 | 0 | 0 | 0 |
| supplier_tax_id | identifier | 88 | 98.9% (87 / 88) | 1 | 0 | 0 | 1 |
| swift | identifier | 77 | 96.1% (74 / 77) | 0 | 0 | 3 | 0 |
| total_value | amount | 198 | 89.4% (177 / 198) | 14 | 0 | 7 | 8 |
| unit_price | amount | 913 | 79.4% (725 / 913) | 151 | 11 | 26 | 130 |

**Critical values transcribed wrongly without a `low_confidence` warning: 367 of 649 wrong values** (221 of them differ by more than spaces). Missing critical values: 100.

Unflagged by condition: clean 34, blur 63, low_res 20, skew 29, rot90 34, rot180 34, noise_jpeg 31, shadow_low_contrast 25, stamp 27, crop_edge 24, photo 46

| Condition | Field | Printed | OCR | Space-only |
|---|---|---|---|---|
| clean | hs_code#0 | `5461.49.68` | `5461 49 68` | no |
| blur | amount#0 | `2,456.19` | `2456.19` | no |
| low_res | amount#1 | `25,469.76` | `25,469 -76` | no |
| skew | hs_code#0 | `5461.49.68` | `5461 49 68` | no |
| rot90 | hs_code#0 | `5461.49.68` | `5461 49 68` | no |
| rot180 | hs_code#0 | `5461.49.68` | `5461 49 68` | no |
| noise_jpeg | cbm#2 | `5.51` | `5:51` | no |
| shadow_low_contrast | quantity#2 | `1,070` | `1070` | no |
| stamp | hs_code#0 | `5461.49.68` | `5461 49 68` | no |
| crop_edge | hs_code#0 | `5461.49.68` | `5461 49 68` | no |
| photo | amount#0 | `4,801.31` | `480131` | no |
| clean | quantity#2 | `1,070` | `1070` | no |
| blur | bl_number | `CMDU88050323` | `CHOU88050323` | no |
| low_res | cbm#2 | `21.52` | `2152` | no |
| skew | unit_price#0 | `43.29` | `43 29` | no |
| rot90 | quantity#2 | `1,070` | `1070` | no |
| rot180 | quantity#2 | `1,070` | `1070` | no |
| noise_jpeg | hs_code#0 | `5461.49.68` | `5461 49 68` | no |
| shadow_low_contrast | total_value | `GBP 1,042,972.38` | `GBP 1042,972.38` | no |
| stamp | quantity#2 | `1,070` | `1070` | no |
| crop_edge | net_weight#3 | `13,878.11` | `13,878.11 14` | no |
| photo | bl_number | `MEDU57019737` | `MEDUS7019737` | no |
| clean | unit_price#0 | `43.29` | `43 29` | no |
| blur | cbm#0 | `1.49` | `149` | no |
| low_res | hs_code#0 | `5461.49.68` | `5461. 49 68` | no |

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
| photo | 0 / 39 | 39 / 39 | 37 / 39 | 6 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |

## 7. Performance

- Unit: document: mean seconds per page of one document (its process_request time / its page count). **Per-page latency was not measured**; a slow page inside a multi-page document is averaged with its other pages.
- Timed section: process_request: request validation, PNG decoding, preprocessing, OCR, quality checks, response validation. Not timed: PDF rendering and damage (build step), writing JSON.
- Documents: 396 (429 pages). Median 2.801 s · p95 (nearest rank) 5.492 s · max 9.024 s · page-weighted mean 3.165 s.
- Parallelism: 2 worker processes, OMP_THREAD_LIMIT=1. Render resolution 150 DPI (low_res pages: 100 DPI).
- Source of the timings: this run. Hardware: Linux-6.18.44-fc-v880-x86_64-with-glibc2.39, 2 logical CPUs, processor 'x86_64', Python 3.13.18.
- Peak memory per worker: 257.8 MB.

## 8. Dataset limitations and dev/test independence

- Synthetic only: 4 document types, 6 layout families, 3 seeds, English, one renderer, fonts bundled with the project. Real scans (paper texture, handwriting, stamps that are not circles, multi-column tables, non-Latin text, low-quality phone photos) are not represented.
- Damage is applied one condition at a time; real documents combine them.
