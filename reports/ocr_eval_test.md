# OCR evaluation — synthetic, test split

> **Synthetic-data evaluation.** Every number below comes from documents generated for this evaluation (ReportLab layouts, rendered at 150 DPI, damaged on purpose). The ground truth is exact by construction. No real scanned or photographed trade document was evaluated, so **none of these figures is a real-world accuracy figure.** The test split is held out from tuning, not a real-world validation set.

Metric definitions, matching rules and the changes from the previous report: `docs/EVALUATION_METRICS.md`.

Documents: 408 · pages: 439 (418 in regular documents, 21 in seeded cases) · text pages scored (regular documents): 418 · all responses valid with the project validator: **True** · validator warnings: none

## 1. Samples

Unit: one generated document per type × layout family × seed, damaged once per condition. Items are printed strings; occluded / cut items are scored separately, never dropped.

| Condition | Documents | Pages | Text pages | Items scored | Items occluded or cut | OCR blocks |
|---|---|---|---|---|---|---|
| clean | 36 | 38 | 38 | 1,880 | 0 | 1,477 |
| blur | 36 | 38 | 38 | 1,880 | 0 | 1,274 |
| low_res | 36 | 38 | 38 | 1,880 | 0 | 1,462 |
| skew | 36 | 38 | 38 | 1,880 | 0 | 1,473 |
| rot90 | 36 | 38 | 38 | 1,880 | 0 | 1,477 |
| rot180 | 36 | 38 | 38 | 1,880 | 0 | 1,477 |
| noise_jpeg | 36 | 38 | 38 | 1,880 | 0 | 1,476 |
| shadow_low_contrast | 36 | 38 | 38 | 1,880 | 0 | 1,478 |
| stamp | 36 | 38 | 38 | 1,702 | 178 | 1,524 |
| crop_edge | 36 | 38 | 38 | 1,686 | 194 | 1,416 |
| photo | 36 | 38 | 38 | 1,880 | 0 | 1,340 |

## 2. Text recognition

| Metric | Unit | Value (numerator / denominator) |
|---|---|---|
| Line CER, whitespace collapsed (**primary**) | characters | 2.5% (6,447 / 254,650) |
| Line CER, whitespace removed | characters | 2.6% (5,924 / 228,568) |
| Line CER, legacy definition (previous reports; inconsistent: the denominator leaves out the spaces between strings that the numerator can count) | characters | 2.6% (6,447 / 250,410) |
| Reading-order CER (whole page) | characters | 3.4% (9,283 / 270,300) |
| Reading-order WER, raw (backward compatible) | words | 9.2% (3,897 / 42,150) |
| Reading-order WER, normalized | words | 8.6% (3,632 / 42,150) |
| Blocks read exactly right | blocks | 89.8% (14,005 / 15,591) |
| Printed strings attributed to a returned line (center rule) | items | 97.7% (19,831 / 20,308) |
| Lines with no printed text under them | blocks | 50 |

Normalized WER applies exactly these operations to both texts, and nothing else:

1. Unicode NFKC (full-width and compatibility forms to their plain equivalents)
2. split on whitespace
3. remove trailing ':' from a token (label colon: 'EXPORTER:' -> 'EXPORTER')
4. drop tokens made only of . : ; , | or the middle dot (punctuation debris such as a lone '.')

Digits, decimal and thousands separators, currency codes and symbols, case and spaces inside a value are never normalized: `608,422.56` vs `608, 422.56` and `GB09` vs `GBO9` stay errors.

| Condition | Line CER (collapsed) | WER raw | WER normalized | Exact blocks |
|---|---|---|---|---|
| clean | 0.4% (92 / 23,615) | 3.0% (118 / 3,904) | 2.9% (115 / 3,904) | 96.3% (1,421 / 1,476) |
| blur | 16.0% (3,767 / 23,583) | 43.9% (1,713 / 3,904) | 39.6% (1,548 / 3,904) | 39.9% (502 / 1,258) |
| low_res | 0.5% (129 / 23,620) | 2.7% (106 / 3,904) | 2.6% (103 / 3,904) | 96.3% (1,407 / 1,461) |
| skew | 0.3% (77 / 23,617) | 3.0% (119 / 3,904) | 3.0% (116 / 3,904) | 96.3% (1,418 / 1,473) |
| rot90 | 0.4% (92 / 23,615) | 3.0% (118 / 3,904) | 2.9% (115 / 3,904) | 96.3% (1,421 / 1,476) |
| rot180 | 0.4% (92 / 23,615) | 3.0% (118 / 3,904) | 2.9% (115 / 3,904) | 96.3% (1,421 / 1,476) |
| noise_jpeg | 0.4% (92 / 23,615) | 2.0% (78 / 3,904) | 1.9% (73 / 3,904) | 97.2% (1,434 / 1,475) |
| shadow_low_contrast | 0.4% (105 / 23,615) | 3.0% (116 / 3,904) | 2.9% (112 / 3,904) | 96.5% (1,425 / 1,476) |
| stamp | 0.9% (193 / 20,381) | 12.0% (408 / 3,385) | 11.8% (400 / 3,385) | 95.7% (1,274 / 1,331) |
| crop_edge | 1.2% (267 / 21,756) | 6.5% (235 / 3,629) | 6.4% (232 / 3,629) | 95.0% (1,303 / 1,371) |
| photo | 6.5% (1,541 / 23,618) | 19.7% (768 / 3,904) | 18.0% (703 / 3,904) | 74.3% (979 / 1,318) |

## 3. Bounding-box detection

Unit: boxes. Ground truth = printed strings (not occluded or cut); prediction = OCR line block with a bbox. One-to-one greedy matching by descending IoU, threshold IoU ≥ 0.5. A block that covers ≥ 50% of the area of two or more strings is a merged block; it is reported, not excluded.

| Metric | Value |
|---|---|
| Precision (matched blocks / blocks) | 85.8% (13,560 / 15,814) |
| Recall (matched strings / strings) | 66.8% (13,560 / 20,308) |
| F1 | 0.7508 |
| IoU of matched pairs: mean / median / p10 / min | 0.8092 / 0.7885 / 0.6934 / 0.5001 (n = 13,560) |
| Strings covered ≥ 50% by some block | 97.6% (19,829 / 20,308) |
| Unmatched strings: inside a merged block / partly overlapped / missed | 6,256 / 17 / 475 (total 6,748) |
| Unmatched blocks: merged / duplicate / partial / spurious | 2,016 / 0 / 66 / 172 (total 2,254) |
| Merged blocks · strings inside them | 2,903 · 7,147 |
| Blocks ignored (over occluded / cut strings only) · blocks without a bbox | 60 · 0 |
| Legacy 'IoU ≥ 0.5' figure (single-string blocks only — **not** detection accuracy) | 100.0% (12,670 / 12,673) |

| Condition | Precision | Recall | F1 | Merged blocks |
|---|---|---|---|---|
| clean | 87.3% (1,290 / 1,477) | 68.6% (1,290 / 1,880) | 0.7686 | 276 |
| blur | 84.7% (1,079 / 1,274) | 57.4% (1,079 / 1,880) | 0.6842 | 227 |
| low_res | 87.6% (1,281 / 1,462) | 68.1% (1,281 / 1,880) | 0.7666 | 274 |
| skew | 85.5% (1,259 / 1,473) | 67.0% (1,259 / 1,880) | 0.751 | 277 |
| rot90 | 87.3% (1,290 / 1,477) | 68.6% (1,290 / 1,880) | 0.7686 | 276 |
| rot180 | 87.3% (1,290 / 1,477) | 68.6% (1,290 / 1,880) | 0.7686 | 276 |
| noise_jpeg | 87.5% (1,291 / 1,476) | 68.7% (1,291 / 1,880) | 0.7694 | 276 |
| shadow_low_contrast | 87.3% (1,290 / 1,478) | 68.6% (1,290 / 1,880) | 0.7683 | 276 |
| stamp | 77.4% (1,155 / 1,492) | 67.9% (1,155 / 1,702) | 0.7232 | 251 |
| crop_edge | 87.3% (1,212 / 1,388) | 71.9% (1,212 / 1,686) | 0.7886 | 242 |
| photo | 83.8% (1,123 / 1,340) | 59.7% (1,123 / 1,880) | 0.6975 | 252 |

## 4. Warning (`low_confidence`) detection

Positive class = the output is wrong. TP = wrong and flagged, FP = right and flagged, FN = wrong and not flagged, TN = right and not flagged. A block is right only if its text equals the printed text exactly (whitespace collapsed).

| Unit | TP | FP | FN | TN | Precision | Recall | F1 | False-negative rate |
|---|---|---|---|---|---|---|---|---|
| Blocks over printed text | 1,105 | 573 | 481 | 13,432 | 65.8% (1,105 / 1,678) | 69.7% (1,105 / 1,586) | 0.6771 | 30.3% (481 / 1,586) |
| … plus blocks with no printed text under them (counted as wrong) | 1,142 | 573 | 494 | 13,432 | 66.6% (1,142 / 1,715) | 69.8% (1,142 / 1,636) | 0.6816 | 30.2% (494 / 1,636) |
| Critical field values (see section 5) | 635 | 600 | 391 | 7,300 | 51.4% (635 / 1,235) | 61.9% (635 / 1,026) | 0.5617 | 38.1% (391 / 1,026) |

Per condition. Two different units, kept apart: the **page flag** is the page-level flag the damage should raise (unit: pages); the **block warning recall** is the share of wrong blocks that carry `low_confidence` (unit: wrong blocks).

| Condition | Expected page flag | Page flag set (pages) | Block warning recall (wrong blocks) | Block warning precision (flagged blocks) |
|---|---|---|---|---|
| clean | — | — | 41.8% (23 / 55) | 69.7% (23 / 33) |
| blur | blurry | 100.0% (38 / 38) | 87.3% (660 / 756) | 80.2% (660 / 823) |
| low_res | — | — | 53.7% (29 / 54) | 56.9% (29 / 51) |
| skew | skewed | 100.0% (38 / 38) | 40.0% (22 / 55) | 52.4% (22 / 42) |
| rot90 | rotated | 100.0% (38 / 38) | 41.8% (23 / 55) | 69.7% (23 / 33) |
| rot180 | rotated | 100.0% (38 / 38) | 41.8% (23 / 55) | 69.7% (23 / 33) |
| noise_jpeg | — | — | 36.6% (15 / 41) | 44.1% (15 / 34) |
| shadow_low_contrast | low_contrast | 100.0% (38 / 38) | 76.5% (39 / 51) | 25.8% (39 / 151) |
| stamp | occluded | 100.0% (38 / 38) | 42.1% (24 / 57) | 60.0% (24 / 40) |
| crop_edge | cropped_edge | 39.5% (15 / 38) | 27.9% (19 / 68) | 70.4% (19 / 27) |
| photo | skewed | 100.0% (38 / 38) | 67.3% (228 / 339) | 55.5% (228 / 411) |

## 5. Field-level transcription (critical values)

Unit: printed field values from the generator truth (regular documents). Under handoff 0.1 the OCR returns lines, not fields, so this measures whether each printed value was **transcribed exactly** in the line covering it — not field extraction (that is the NLP stage). A value is correct only if it is identical; a missing or hidden value stays in the denominator.

- *Exact match* = correct / all reference values. *Visible* excludes values under a stamp or cut by the edge. *Precision* = correct / values that have a covering line. *Recall* = correct / all values.

| Category | Values | Correct | Incorrect (space-only) | Missing | Not visible | Exact match | Exact match, visible | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|---|---|---|
| **critical (all five)** | 9,372 | 7,900 | 1,026 (271) | 246 | 200 | 84.3% (7,900 / 9,372) | 86.1% (7,900 / 9,172) | 88.5% (7,900 / 8,926) | 84.3% (7,900 / 9,372) | 0.8635 |
| amount | 2,002 | 1,576 | 263 (122) | 72 | 91 | 78.7% (1,576 / 2,002) | 82.5% (1,576 / 1,911) | 85.7% (1,576 / 1,839) | 78.7% (1,576 / 2,002) | 0.8206 |
| currency | 198 | 185 | 3 (0) | 10 | 0 | 93.4% (185 / 198) | 93.4% (185 / 198) | 98.4% (185 / 188) | 93.4% (185 / 198) | 0.9585 |
| date | 99 | 98 | 1 (0) | 0 | 0 | 99.0% (98 / 99) | 99.0% (98 / 99) | 99.0% (98 / 99) | 99.0% (98 / 99) | 0.9899 |
| identifier | 1,870 | 1,472 | 356 (91) | 31 | 11 | 78.7% (1,472 / 1,870) | 79.2% (1,472 / 1,859) | 80.5% (1,472 / 1,828) | 78.7% (1,472 / 1,870) | 0.7961 |
| other | 5,104 | 4,520 | 369 (2) | 141 | 74 | 88.6% (4,520 / 5,104) | 89.9% (4,520 / 5,030) | 92.5% (4,520 / 4,889) | 88.6% (4,520 / 5,104) | 0.9046 |
| quantity | 5,203 | 4,569 | 403 (58) | 133 | 98 | 87.8% (4,569 / 5,203) | 89.5% (4,569 / 5,105) | 91.9% (4,569 / 4,972) | 87.8% (4,569 / 5,203) | 0.898 |
| all fields | 14,476 | 12,420 | 1,395 (273) | 387 | 274 | 85.8% (12,420 / 14,476) | 87.5% (12,420 / 14,202) | 89.9% (12,420 / 13,815) | 85.8% (12,420 / 14,476) | 0.878 |

| Critical field | Category | Values | Exact match | Incorrect | Missing | Not visible | Wrong and not flagged (FN) |
|---|---|---|---|---|---|---|---|
| amount | amount | 902 | 76.8% (693 / 902) | 112 | 38 | 59 | 41 |
| bl_number | identifier | 99 | 89.9% (89 / 99) | 5 | 5 | 0 | 0 |
| cbm | quantity | 1,056 | 86.2% (910 / 1,056) | 82 | 19 | 45 | 39 |
| container_number | identifier | 99 | 87.9% (87 / 99) | 6 | 6 | 0 | 2 |
| currency | currency | 198 | 93.4% (185 / 198) | 3 | 10 | 0 | 1 |
| gross_weight | quantity | 1,122 | 87.1% (977 / 1,122) | 103 | 15 | 27 | 35 |
| hs_code | identifier | 473 | 65.3% (309 / 473) | 153 | 7 | 4 | 91 |
| iban | identifier | 66 | 68.2% (45 / 66) | 21 | 0 | 0 | 11 |
| invoice_number | identifier | 220 | 85.0% (187 / 220) | 32 | 0 | 1 | 5 |
| item_code | identifier | 473 | 79.3% (375 / 473) | 85 | 7 | 6 | 12 |
| net_weight | quantity | 605 | 83.3% (504 / 605) | 88 | 8 | 5 | 38 |
| package_count | quantity | 1,067 | 92.2% (984 / 1,067) | 46 | 20 | 17 | 5 |
| po_number | identifier | 264 | 82.6% (218 / 264) | 46 | 0 | 0 | 12 |
| quantity | quantity | 1,353 | 88.2% (1,194 / 1,353) | 84 | 71 | 4 | 28 |
| seal_number | identifier | 99 | 89.9% (89 / 99) | 4 | 6 | 0 | 0 |
| shipped_on_board_date | date | 99 | 99.0% (98 / 99) | 1 | 0 | 0 | 0 |
| supplier_tax_id | identifier | 66 | 95.5% (63 / 66) | 3 | 0 | 0 | 0 |
| swift | identifier | 11 | 90.9% (10 / 11) | 1 | 0 | 0 | 0 |
| total_value | amount | 198 | 73.7% (146 / 198) | 48 | 0 | 4 | 24 |
| unit_price | amount | 902 | 81.7% (737 / 902) | 103 | 34 | 28 | 47 |

**Critical values transcribed wrongly without a `low_confidence` warning: 391 of 1,026 wrong values** (248 of them differ by more than spaces). Missing critical values: 246.

Unflagged by condition: clean 33, blur 60, low_res 22, skew 33, rot90 33, rot180 33, noise_jpeg 21, shadow_low_contrast 10, stamp 25, crop_edge 34, photo 87

| Condition | Field | Printed | OCR | Space-only |
|---|---|---|---|---|
| clean | hs_code#0 | `8911.46.92` | `8911 46 92` | no |
| blur | amount#0 | `301,794.58` | `301, 704.58` | no |
| low_res | cbm#2 | `11.61` | `1161` | no |
| skew | cbm#2 | `21.80` | `2180` | no |
| rot90 | hs_code#0 | `8911.46.92` | `8911 46 92` | no |
| rot180 | hs_code#0 | `8911.46.92` | `8911 46 92` | no |
| noise_jpeg | cbm#2 | `11.61` | `1161` | no |
| shadow_low_contrast | iban | `GB09QLPP21218148541625` | `GBO9QLPP21218148541625` | no |
| stamp | hs_code#0 | `3096.22.64` | `3096.22 64` | no |
| crop_edge | hs_code#0 | `8911.46.92` | `8911 46 92` | no |
| photo | amount#1 | `2,924.86` | `29248` | no |
| clean | iban | `GB09QLPP21218148541625` | `GBO9QLPP21218148541625` | no |
| blur | cbm | `37.12` | `37 12` | no |
| low_res | gross_weight#0 | `3,021.48` | `3,02148` | no |
| skew | container_number | `OOLU4978156` | `O0LU4978156` | no |
| rot90 | iban | `GB09QLPP21218148541625` | `GBO9QLPP21218148541625` | no |
| rot180 | iban | `GB09QLPP21218148541625` | `GBO9QLPP21218148541625` | no |
| noise_jpeg | hs_code#0 | `3096.22.64` | `3096.22 64` | no |
| shadow_low_contrast | net_weight#1 | `1,150.20` | `1150.20` | no |
| stamp | iban | `GB09QLPP21218148541625` | `GBO9QLPP21218148541625` | no |
| crop_edge | iban | `GB09QLPP21218148541625` | `GBO9QLPP21218148541625` | no |
| photo | cbm#0 | `13.49` | `1349` | no |
| clean | net_weight#1 | `1,150.20` | `1150.20` | no |
| blur | currency | `USD` | `uso` | no |
| low_res | hs_code#0 | `8911.46.92` | `8911 46 92` | no |

Field values that could not be mapped to a printed string: 0. Dates: the only date recorded as a field in the ground truth is `shipped_on_board_date` (bills of lading); the document date line is printed but not labelled as a field, so it is not scored here.

## 6. Page status

Unit: pages (all documents, including the seeded status cases). Correct: 439 of 439.

| Expected \ returned | text_found | no_text_found | failed | Recall |
|---|---|---|---|---|
| text_found | 433 | 0 | 0 | 100.0% (433 / 433) |
| no_text_found | 0 | 3 | 0 | 100.0% (3 / 3) |
| failed | 0 | 0 | 3 | 100.0% (3 / 3) |

Only 6 pages per split exercise `no_text_found` and `failed` (seeded cases); the rest are expected `text_found`, so overall status accuracy says little about those two classes.

Page flags (unit: pages of each condition; count / pages):

| Condition | rotated | skewed | blurry | low_contrast | cropped_edge | occluded | unreadable_region |
|---|---|---|---|---|---|---|---|
| clean | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 |
| blur | 0 / 38 | 0 / 38 | 38 / 38 | 2 / 38 | 0 / 38 | 0 / 38 | 1 / 38 |
| low_res | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 2 / 38 |
| skew | 0 / 38 | 38 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 |
| rot90 | 38 / 38 | 1 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 |
| rot180 | 38 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 |
| noise_jpeg | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 |
| shadow_low_contrast | 0 / 38 | 0 / 38 | 0 / 38 | 38 / 38 | 0 / 38 | 0 / 38 | 0 / 38 |
| stamp | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 38 / 38 | 0 / 38 |
| crop_edge | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 15 / 38 | 0 / 38 | 0 / 38 |
| photo | 0 / 38 | 38 / 38 | 38 / 38 | 4 / 38 | 0 / 38 | 0 / 38 | 7 / 38 |

## 7. Performance

- Unit: document: mean seconds per page of one document (its process_request time / its page count). **Per-page latency was not measured**; a slow page inside a multi-page document is averaged with its other pages.
- Timed section: process_request: request validation, PNG decoding, preprocessing, OCR, quality checks, response validation. Not timed: PDF rendering and damage (build step), writing JSON.
- Documents: 396 (418 pages). Median 2.524 s · p95 (nearest rank) 3.511 s · max 4.172 s · page-weighted mean 2.595 s.
- Parallelism: 2 worker processes, OMP_THREAD_LIMIT=1. Render resolution 150 DPI (low_res pages: 100 DPI).
- Source of the timings: saved run (rescore: timings copied from the run that produced the responses). Hardware: not recorded for the run that produced these responses (sandbox: 2-core Intel Xeon 2.1 GHz).
- Peak memory per worker: 237.2 MB.

## 8. Dataset limitations and dev/test independence

- Synthetic only: 4 document types, 6 layout families, 3 seeds, English, one renderer, fonts bundled with the project. Real scans (paper texture, handwriting, stamps that are not circles, multi-column tables, non-Latin text, low-quality phone photos) are not represented.
- Damage is applied one condition at a time; real documents combine them.
- Split: layout families [1, 2, 3] (dev) vs [4, 5, 6] (test); shared families: none. Document types are the same in both splits. Unit below: generated documents (one per type/family/seed; damage conditions not counted twice); 36 dev and 36 test documents.

| Category | Test distinct | Also in dev | Test occurrences also in dev | Example |
|---|---|---|---|---|
| party_names | 16 | 15 | 96.0% (71 / 74) | `Gulf Star General Trading LLC` |
| addresses (heuristic) | 49 | 25 | 54.0% (40 / 74) | `88 Logistics Park, Rotterdam, Netherlands` |
| payment_terms | 5 | 5 | 100.0% (16 / 16) | `Letter of Credit at sight` |
| item_descriptions | 15 | 15 | 100.0% (161 / 161) | `Ceramic Floor Tiles 60x60` |
| identifiers | 170 | 1 | 0.6% (1 / 170) | `ABNANL2A` |
| amounts | 182 | 1 | 0.5% (1 / 182) | `61.79` |
| labels (strings ending in ':') | 10 | 3 | 18.4% (9 / 49) | `Notify Party:` |
| all printed strings | 1,113 | 157 | 35.3% (664 / 1,880) | `88 Logistics Park, Rotterdam, Netherlands` |

Risk: the generator draws party names, addresses, payment terms and goods descriptions from one pool for both splits, so the test split repeats much of the dev vocabulary. The OCR engine is not trained on this data, but its thresholds were tuned on dev, and any later component tuned on these strings (or a language-model step) would look better on test than on new documents.

Recommended for a more independent test set (not applied; the dataset was not changed):
1. Separate value pools per split: party names, addresses, payment terms, goods descriptions, SWIFT codes.
2. Separate label vocabularies per split (label wording per layout family is partly shared).
3. Add layout families that only appear in test, plus a different renderer or font set.
4. Most important: a small set of real documents (with consent and redaction) as the only basis for any real-world claim.
