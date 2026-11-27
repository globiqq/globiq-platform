# OCR evaluation — synthetic, holdout split

> **Synthetic-data evaluation.** Every number below comes from documents generated for this evaluation (ReportLab layouts, rendered at 150 DPI, damaged on purpose). The ground truth is exact by construction. No real scanned or photographed trade document was evaluated, so **none of these figures is a real-world accuracy figure.** The test split is held out from tuning, not a real-world validation set.

Metric definitions, matching rules and the changes from the previous report: `docs/EVALUATION_METRICS.md`.

Documents: 396 · pages: 429 (429 in regular documents, 0 in seeded cases) · text pages scored (regular documents): 428 · all responses valid with the project validator: **True** · validator warnings: none

## 1. Samples

Unit: one generated document per type × layout family × seed, damaged once per condition. Items are printed strings; occluded / cut items are scored separately, never dropped.

| Condition | Documents | Pages | Text pages | Items scored | Items occluded or cut | OCR blocks |
|---|---|---|---|---|---|---|
| clean | 36 | 39 | 39 | 1,906 | 0 | 1,783 |
| blur | 36 | 39 | 39 | 1,906 | 0 | 1,485 |
| low_res | 36 | 39 | 39 | 1,906 | 0 | 1,775 |
| skew | 36 | 39 | 39 | 1,906 | 0 | 1,782 |
| rot90 | 36 | 39 | 39 | 1,906 | 0 | 1,783 |
| rot180 | 36 | 39 | 39 | 1,906 | 0 | 1,783 |
| noise_jpeg | 36 | 39 | 39 | 1,906 | 0 | 1,785 |
| shadow_low_contrast | 36 | 39 | 39 | 1,906 | 0 | 1,784 |
| stamp | 36 | 39 | 38 | 1,642 | 260 | 1,735 |
| crop_edge | 36 | 39 | 39 | 1,712 | 194 | 1,672 |
| photo | 36 | 39 | 39 | 1,906 | 0 | 1,722 |

## 2. Text recognition

| Metric | Unit | Value (numerator / denominator) |
|---|---|---|
| Line CER, whitespace collapsed (**primary**) | characters | 1.1% (2,886 / 255,134) |
| Line CER, whitespace removed | characters | 1.1% (2,459 / 231,829) |
| Line CER, legacy definition (previous reports; inconsistent: the denominator leaves out the spaces between strings that the numerator can count) | characters | 1.1% (2,886 / 253,675) |
| Reading-order CER (whole page) | characters | 1.8% (5,017 / 273,755) |
| Reading-order WER, raw (backward compatible) | words | 4.9% (2,075 / 42,354) |
| Reading-order WER, normalized | words | 4.7% (1,983 / 42,354) |
| Blocks read exactly right | blocks | 94.9% (17,847 / 18,808) |
| Printed strings attributed to a returned line (center rule) | items | 98.8% (20,267 / 20,508) |
| Lines with no printed text under them | blocks | 40 |

Normalized WER applies exactly these operations to both texts, and nothing else:

1. Unicode NFKC (full-width and compatibility forms to their plain equivalents)
2. split on whitespace
3. remove trailing ':' from a token (label colon: 'EXPORTER:' -> 'EXPORTER')
4. drop tokens made only of . : ; , | or the middle dot (punctuation debris such as a lone '.')

Digits, decimal and thousands separators, currency codes and symbols, case and spaces inside a value are never normalized: `608,422.56` vs `608, 422.56` and `GB09` vs `GBO9` stay errors.

| Condition | Line CER (collapsed) | WER raw | WER normalized | Exact blocks |
|---|---|---|---|---|
| clean | 0.4% (88 / 23,534) | 2.9% (112 / 3,909) | 2.8% (109 / 3,909) | 96.5% (1,720 / 1,782) |
| blur | 6.2% (1,469 / 23,698) | 15.2% (593 / 3,909) | 13.8% (538 / 3,909) | 79.5% (1,160 / 1,460) |
| low_res | 0.6% (146 / 23,534) | 2.5% (99 / 3,909) | 2.5% (96 / 3,909) | 96.8% (1,715 / 1,772) |
| skew | 0.3% (62 / 23,534) | 2.2% (88 / 3,909) | 2.2% (85 / 3,909) | 97.1% (1,730 / 1,782) |
| rot90 | 0.4% (88 / 23,534) | 2.9% (112 / 3,909) | 2.8% (109 / 3,909) | 96.5% (1,720 / 1,782) |
| rot180 | 0.4% (88 / 23,534) | 2.9% (112 / 3,909) | 2.8% (109 / 3,909) | 96.5% (1,720 / 1,782) |
| noise_jpeg | 0.4% (97 / 23,534) | 2.0% (79 / 3,909) | 1.9% (76 / 3,909) | 96.8% (1,725 / 1,782) |
| shadow_low_contrast | 0.4% (103 / 23,534) | 2.7% (107 / 3,909) | 2.6% (103 / 3,909) | 96.7% (1,723 / 1,782) |
| stamp | 1.3% (275 / 21,265) | 10.6% (372 / 3,521) | 10.5% (369 / 3,521) | 95.7% (1,491 / 1,558) |
| crop_edge | 0.5% (121 / 21,878) | 6.0% (220 / 3,652) | 5.9% (217 / 3,652) | 96.3% (1,547 / 1,606) |
| photo | 1.5% (349 / 23,555) | 4.6% (181 / 3,909) | 4.4% (172 / 3,909) | 92.8% (1,596 / 1,720) |

## 3. Bounding-box detection

Unit: boxes. Ground truth = printed strings (not occluded or cut); prediction = OCR line block with a bbox. One-to-one greedy matching by descending IoU, threshold IoU ≥ 0.5. A block that covers ≥ 50% of the area of two or more strings is a merged block; it is reported, not excluded.

| Metric | Value |
|---|---|
| Precision (matched blocks / blocks) | 95.8% (18,126 / 18,918) |
| Recall (matched strings / strings) | 88.4% (18,126 / 20,508) |
| F1 | 0.9195 |
| IoU of matched pairs: mean / median / p10 / min | 0.8155 / 0.7918 / 0.7062 / 0.5007 (n = 18,126) |
| Strings covered ≥ 50% by some block | 98.8% (20,264 / 20,508) |
| Unmatched strings: inside a merged block / partly overlapped / missed | 2,121 / 21 / 240 (total 2,382) |
| Unmatched blocks: merged / duplicate / partial / spurious | 662 / 0 / 62 / 68 (total 792) |
| Merged blocks · strings inside them | 995 · 2,454 |
| Blocks ignored (over occluded / cut strings only) · blocks without a bbox | 171 · 0 |
| Legacy 'IoU ≥ 0.5' figure (single-string blocks only — **not** detection accuracy) | 100.0% (17,793 / 17,798) |

| Condition | Precision | Recall | F1 | Merged blocks |
|---|---|---|---|---|
| clean | 97.1% (1,731 / 1,783) | 90.8% (1,731 / 1,906) | 0.9385 | 80 |
| blur | 88.3% (1,311 / 1,485) | 68.8% (1,311 / 1,906) | 0.7732 | 211 |
| low_res | 96.9% (1,719 / 1,775) | 90.2% (1,719 / 1,906) | 0.934 | 80 |
| skew | 96.8% (1,725 / 1,782) | 90.5% (1,725 / 1,906) | 0.9354 | 80 |
| rot90 | 97.1% (1,731 / 1,783) | 90.8% (1,731 / 1,906) | 0.9385 | 80 |
| rot180 | 97.1% (1,731 / 1,783) | 90.8% (1,731 / 1,906) | 0.9385 | 80 |
| noise_jpeg | 96.9% (1,730 / 1,785) | 90.8% (1,730 / 1,906) | 0.9374 | 80 |
| shadow_low_contrast | 97.0% (1,731 / 1,784) | 90.8% (1,731 / 1,906) | 0.9382 | 80 |
| stamp | 93.3% (1,508 / 1,617) | 91.8% (1,508 / 1,642) | 0.9254 | 52 |
| crop_edge | 96.4% (1,560 / 1,619) | 91.1% (1,560 / 1,712) | 0.9367 | 72 |
| photo | 95.8% (1,649 / 1,722) | 86.5% (1,649 / 1,906) | 0.9091 | 100 |

## 4. Warning (`low_confidence`) detection

Positive class = the output is wrong. TP = wrong and flagged, FP = right and flagged, FN = wrong and not flagged, TN = right and not flagged. A block is right only if its text equals the printed text exactly (whitespace collapsed).

| Unit | TP | FP | FN | TN | Precision | Recall | F1 | False-negative rate |
|---|---|---|---|---|---|---|---|---|
| Blocks over printed text | 531 | 527 | 430 | 17,320 | 50.2% (531 / 1,058) | 55.2% (531 / 961) | 0.526 | 44.8% (430 / 961) |
| … plus blocks with no printed text under them (counted as wrong) | 550 | 527 | 451 | 17,320 | 51.1% (550 / 1,077) | 54.9% (550 / 1,001) | 0.5294 | 45.1% (451 / 1,001) |
| Critical field values (see section 5) | 321 | 348 | 315 | 8,211 | 48.0% (321 / 669) | 50.5% (321 / 636) | 0.4919 | 49.5% (315 / 636) |

Per condition. Two different units, kept apart: the **page flag** is the page-level flag the damage should raise (unit: pages); the **block warning recall** is the share of wrong blocks that carry `low_confidence` (unit: wrong blocks).

| Condition | Expected page flag | Page flag set (pages) | Block warning recall (wrong blocks) | Block warning precision (flagged blocks) |
|---|---|---|---|---|
| clean | — | — | 46.8% (29 / 62) | 67.4% (29 / 43) |
| blur | blurry | 100.0% (39 / 39) | 66.0% (198 / 300) | 57.6% (198 / 344) |
| low_res | — | — | 42.1% (24 / 57) | 32.9% (24 / 73) |
| skew | skewed | 100.0% (39 / 39) | 48.1% (25 / 52) | 52.1% (25 / 48) |
| rot90 | rotated | 100.0% (39 / 39) | 46.8% (29 / 62) | 67.4% (29 / 43) |
| rot180 | rotated | 100.0% (39 / 39) | 46.8% (29 / 62) | 67.4% (29 / 43) |
| noise_jpeg | — | — | 52.6% (30 / 57) | 54.5% (30 / 55) |
| shadow_low_contrast | low_contrast | 100.0% (39 / 39) | 66.1% (39 / 59) | 25.2% (39 / 155) |
| stamp | occluded | 100.0% (39 / 39) | 59.7% (40 / 67) | 59.7% (40 / 67) |
| crop_edge | cropped_edge | 53.8% (21 / 39) | 45.8% (27 / 59) | 71.0% (27 / 38) |
| photo | skewed | 100.0% (39 / 39) | 49.2% (61 / 124) | 40.9% (61 / 149) |

## 5. Field-level transcription (critical values)

Unit: printed field values from the generator truth (regular documents). Under handoff 0.1 the OCR returns lines, not fields, so this measures whether each printed value was **transcribed exactly** in the line covering it — not field extraction (that is the NLP stage). A value is correct only if it is identical; a missing or hidden value stays in the denominator.

- *Exact match* = correct / all reference values. *Visible* excludes values under a stamp or cut by the edge. *Precision* = correct / values that have a covering line. *Recall* = correct / all values.

| Category | Values | Correct | Incorrect (space-only) | Missing | Not visible | Exact match | Exact match, visible | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|---|---|---|
| **critical (all five)** | 9,633 | 8,559 | 636 (234) | 121 | 317 | 88.8% (8,559 / 9,633) | 91.9% (8,559 / 9,316) | 93.1% (8,559 / 9,195) | 88.8% (8,559 / 9,633) | 0.9092 |
| amount | 2,002 | 1,638 | 228 (106) | 10 | 126 | 81.8% (1,638 / 2,002) | 87.3% (1,638 / 1,876) | 87.8% (1,638 / 1,866) | 81.8% (1,638 / 2,002) | 0.847 |
| currency | 198 | 191 | 2 (0) | 5 | 0 | 96.5% (191 / 198) | 96.5% (191 / 198) | 99.0% (191 / 193) | 96.5% (191 / 198) | 0.9769 |
| date | 99 | 98 | 1 (0) | 0 | 0 | 99.0% (98 / 99) | 99.0% (98 / 99) | 99.0% (98 / 99) | 99.0% (98 / 99) | 0.9899 |
| identifier | 1,947 | 1,745 | 176 (83) | 8 | 18 | 89.6% (1,745 / 1,947) | 90.5% (1,745 / 1,929) | 90.8% (1,745 / 1,921) | 89.6% (1,745 / 1,947) | 0.9023 |
| other | 5,092 | 4,727 | 213 (0) | 79 | 73 | 92.8% (4,727 / 5,092) | 94.2% (4,727 / 5,019) | 95.7% (4,727 / 4,940) | 92.8% (4,727 / 5,092) | 0.9424 |
| quantity | 5,387 | 4,887 | 229 (45) | 98 | 173 | 90.7% (4,887 / 5,387) | 93.7% (4,887 / 5,214) | 95.5% (4,887 / 5,116) | 90.7% (4,887 / 5,387) | 0.9306 |
| all fields | 14,725 | 13,286 | 849 (234) | 200 | 390 | 90.2% (13,286 / 14,725) | 92.7% (13,286 / 14,335) | 94.0% (13,286 / 14,135) | 90.2% (13,286 / 14,725) | 0.9207 |

| Critical field | Category | Values | Exact match | Incorrect | Missing | Not visible | Wrong and not flagged (FN) |
|---|---|---|---|---|---|---|---|
| amount | amount | 902 | 82.0% (740 / 902) | 81 | 3 | 78 | 36 |
| bl_number | identifier | 99 | 92.9% (92 / 99) | 6 | 1 | 0 | 1 |
| cbm | quantity | 1,099 | 87.6% (963 / 1,099) | 51 | 24 | 61 | 26 |
| container_number | identifier | 99 | 83.8% (83 / 99) | 14 | 2 | 0 | 5 |
| currency | currency | 198 | 96.5% (191 / 198) | 2 | 5 | 0 | 2 |
| gross_weight | quantity | 1,198 | 89.0% (1,066 / 1,198) | 71 | 8 | 53 | 18 |
| hs_code | identifier | 429 | 83.2% (357 / 429) | 64 | 4 | 4 | 42 |
| iban | identifier | 66 | 80.3% (53 / 66) | 13 | 0 | 0 | 3 |
| invoice_number | identifier | 231 | 93.1% (215 / 231) | 15 | 0 | 1 | 2 |
| item_code | identifier | 429 | 85.1% (365 / 429) | 52 | 0 | 12 | 22 |
| net_weight | quantity | 605 | 90.9% (550 / 605) | 42 | 0 | 13 | 22 |
| package_count | quantity | 1,132 | 94.3% (1,068 / 1,132) | 25 | 19 | 20 | 10 |
| po_number | identifier | 352 | 96.9% (341 / 352) | 10 | 0 | 1 | 0 |
| quantity | quantity | 1,353 | 91.6% (1,240 / 1,353) | 40 | 47 | 26 | 25 |
| seal_number | identifier | 99 | 99.0% (98 / 99) | 0 | 1 | 0 | 0 |
| shipped_on_board_date | date | 99 | 99.0% (98 / 99) | 1 | 0 | 0 | 0 |
| supplier_tax_id | identifier | 77 | 97.4% (75 / 77) | 2 | 0 | 0 | 0 |
| swift | identifier | 66 | 100.0% (66 / 66) | 0 | 0 | 0 | 0 |
| total_value | amount | 198 | 86.9% (172 / 198) | 26 | 0 | 0 | 9 |
| unit_price | amount | 902 | 80.5% (726 / 902) | 121 | 7 | 48 | 92 |

**Critical values transcribed wrongly without a `low_confidence` warning: 315 of 636 wrong values** (193 of them differ by more than spaces). Missing critical values: 121.

Unflagged by condition: clean 29, blur 60, low_res 27, skew 23, rot90 29, rot180 29, noise_jpeg 19, shadow_low_contrast 16, stamp 20, crop_edge 23, photo 40

| Condition | Field | Printed | OCR | Space-only |
|---|---|---|---|---|
| clean | gross_weight#2 | `1,727.11` | `1727.11` | no |
| blur | amount#0 | `1,462.50` | `146250` | no |
| low_res | cbm#2 | `11.36` | `1136` | no |
| skew | container_number | `TGHU1409238` | `T@HU1409238` | no |
| rot90 | gross_weight#2 | `1,727.11` | `1727.11` | no |
| rot180 | gross_weight#2 | `1,727.11` | `1727.11` | no |
| noise_jpeg | amount#0 | `1,462.50` | `1462.50` | no |
| shadow_low_contrast | gross_weight#2 | `1,727.11` | `1727.11` | no |
| stamp | hs_code#0 | `1397.85.62` | `1397.85 62` | no |
| crop_edge | hs_code#0 | `1397.85.62` | `1397.85 62` | no |
| photo | amount#1 | `68,931.44` | `68,93L44` | no |
| clean | hs_code#0 | `1397.85.62` | `1397.85 62` | no |
| blur | cbm#0 | `22.50` | `2250` | no |
| low_res | container_number | `OOLU7135181` | `00LU7135181` | no |
| skew | hs_code#0 | `1397.85.62` | `1397.85 62` | no |
| rot90 | hs_code#0 | `1397.85.62` | `1397.85 62` | no |
| rot180 | hs_code#0 | `1397.85.62` | `1397.85 62` | no |
| noise_jpeg | cbm#0 | `11.93` | `1193` | no |
| shadow_low_contrast | net_weight#0 | `1,387.45` | `1387.45` | no |
| stamp | unit_price#0 | `38.18` | `38 18` | no |
| crop_edge | net_weight#1 | `136,932.81` | `136,932.81 147` | no |
| photo | cbm#1 | `4.91` | `491` | no |
| clean | net_weight#2 | `1,599.18` | `1599.18` | no |
| blur | container_number | `OOLU7135181` | `00LU7135181` | no |
| low_res | hs_code#0 | `1397.85.62` | `1397.85 62` | no |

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
| blur | 0 / 39 | 0 / 39 | 39 / 39 | 1 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| low_res | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 2 / 39 |
| skew | 0 / 39 | 39 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| rot90 | 39 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| rot180 | 39 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| noise_jpeg | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| shadow_low_contrast | 0 / 39 | 0 / 39 | 0 / 39 | 39 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| stamp | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 39 / 39 | 0 / 39 |
| crop_edge | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 21 / 39 | 0 / 39 | 0 / 39 |
| photo | 0 / 39 | 39 / 39 | 39 / 39 | 4 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |

## 7. Performance

- Unit: document: mean seconds per page of one document (its process_request time / its page count). **Per-page latency was not measured**; a slow page inside a multi-page document is averaged with its other pages.
- Timed section: process_request: request validation, PNG decoding, preprocessing, OCR, quality checks, response validation. Not timed: PDF rendering and damage (build step), writing JSON.
- Documents: 396 (429 pages). Median 2.79 s · p95 (nearest rank) 5.403 s · max 6.767 s · page-weighted mean 3.096 s.
- Parallelism: 2 worker processes, OMP_THREAD_LIMIT=1. Render resolution 150 DPI (low_res pages: 100 DPI).
- Source of the timings: this run. Hardware: Linux-6.18.44-fc-v880-x86_64-with-glibc2.39, 2 logical CPUs, processor 'x86_64', Python 3.13.18.
- Peak memory per worker: 271.6 MB.

## 8. Dataset limitations and dev/test independence

- Synthetic only: 4 document types, 6 layout families, 3 seeds, English, one renderer, fonts bundled with the project. Real scans (paper texture, handwriting, stamps that are not circles, multi-column tables, non-Latin text, low-quality phone photos) are not represented.
- Damage is applied one condition at a time; real documents combine them.
