# OCR evaluation — synthetic, test split

> **Synthetic-data evaluation.** Every number below comes from documents generated for this evaluation (ReportLab layouts, rendered at 150 DPI, damaged on purpose). The ground truth is exact by construction. No real scanned or photographed trade document was evaluated, so **none of these figures is a real-world accuracy figure.** The test split is held out from tuning, not a real-world validation set.

Metric definitions, matching rules and the changes from the previous report: `docs/EVALUATION_METRICS.md`.

Documents: 408 · pages: 439 (418 in regular documents, 21 in seeded cases) · text pages scored (regular documents): 418 · all responses valid with the project validator: **True** · validator warnings: none

## 1. Samples

Unit: one generated document per type × layout family × seed, damaged once per condition. Items are printed strings; occluded / cut items are scored separately, never dropped.

| Condition | Documents | Pages | Text pages | Items scored | Items occluded or cut | OCR blocks |
|---|---|---|---|---|---|---|
| clean | 36 | 38 | 38 | 1,880 | 0 | 1,748 |
| blur | 36 | 38 | 38 | 1,880 | 0 | 1,477 |
| low_res | 36 | 38 | 38 | 1,880 | 0 | 1,738 |
| skew | 36 | 38 | 38 | 1,880 | 0 | 1,747 |
| rot90 | 36 | 38 | 38 | 1,880 | 0 | 1,748 |
| rot180 | 36 | 38 | 38 | 1,880 | 0 | 1,748 |
| noise_jpeg | 36 | 38 | 38 | 1,880 | 0 | 1,748 |
| shadow_low_contrast | 36 | 38 | 38 | 1,880 | 0 | 1,752 |
| stamp | 36 | 38 | 38 | 1,702 | 178 | 1,830 |
| crop_edge | 36 | 38 | 38 | 1,686 | 194 | 1,637 |
| photo | 36 | 38 | 38 | 1,880 | 0 | 1,701 |

## 2. Text recognition

| Metric | Unit | Value (numerator / denominator) |
|---|---|---|
| Line CER, whitespace collapsed (**primary**) | characters | 0.9% (2,401 / 251,973) |
| Line CER, whitespace removed | characters | 0.9% (2,003 / 228,568) |
| Line CER, legacy definition (previous reports; inconsistent: the denominator leaves out the spaces between strings that the numerator can count) | characters | 1.0% (2,401 / 250,410) |
| Reading-order CER (whole page) | characters | 2.1% (5,599 / 270,300) |
| Reading-order WER, raw (backward compatible) | words | 5.4% (2,276 / 42,150) |
| Reading-order WER, normalized | words | 5.2% (2,189 / 42,150) |
| Blocks read exactly right | blocks | 95.3% (17,659 / 18,534) |
| Printed strings attributed to a returned line (center rule) | items | 99.0% (20,097 / 20,308) |
| Lines with no printed text under them | blocks | 34 |

Normalized WER applies exactly these operations to both texts, and nothing else:

1. Unicode NFKC (full-width and compatibility forms to their plain equivalents)
2. split on whitespace
3. remove trailing ':' from a token (label colon: 'EXPORTER:' -> 'EXPORTER')
4. drop tokens made only of . : ; , | or the middle dot (punctuation debris such as a lone '.')

Digits, decimal and thousands separators, currency codes and symbols, case and spaces inside a value are never normalized: `608,422.56` vs `608, 422.56` and `GB09` vs `GBO9` stay errors.

| Condition | Line CER (collapsed) | WER raw | WER normalized | Exact blocks |
|---|---|---|---|---|
| clean | 0.4% (92 / 23,344) | 3.0% (118 / 3,904) | 2.9% (115 / 3,904) | 96.9% (1,692 / 1,747) |
| blur | 4.7% (1,098 / 23,526) | 14.7% (575 / 3,904) | 13.5% (525 / 3,904) | 79.5% (1,162 / 1,461) |
| low_res | 0.5% (125 / 23,346) | 2.7% (105 / 3,904) | 2.6% (102 / 3,904) | 96.8% (1,682 / 1,737) |
| skew | 0.3% (77 / 23,343) | 3.0% (119 / 3,904) | 3.0% (116 / 3,904) | 96.9% (1,692 / 1,747) |
| rot90 | 0.4% (92 / 23,344) | 3.0% (118 / 3,904) | 2.9% (115 / 3,904) | 96.9% (1,692 / 1,747) |
| rot180 | 0.4% (92 / 23,344) | 3.0% (118 / 3,904) | 2.9% (115 / 3,904) | 96.9% (1,692 / 1,747) |
| noise_jpeg | 0.4% (92 / 23,343) | 2.0% (78 / 3,904) | 1.9% (73 / 3,904) | 97.7% (1,706 / 1,747) |
| shadow_low_contrast | 0.5% (107 / 23,343) | 3.0% (118 / 3,904) | 2.9% (114 / 3,904) | 97.1% (1,697 / 1,748) |
| stamp | 0.7% (143 / 20,136) | 14.3% (485 / 3,385) | 14.1% (476 / 3,385) | 96.9% (1,531 / 1,580) |
| crop_edge | 0.6% (133 / 21,551) | 6.5% (235 / 3,629) | 6.4% (232 / 3,629) | 96.7% (1,524 / 1,576) |
| photo | 1.5% (350 / 23,353) | 5.3% (207 / 3,904) | 5.3% (206 / 3,904) | 93.6% (1,589 / 1,697) |

## 3. Bounding-box detection

Unit: boxes. Ground truth = printed strings (not occluded or cut); prediction = OCR line block with a bbox. One-to-one greedy matching by descending IoU, threshold IoU ≥ 0.5. A block that covers ≥ 50% of the area of two or more strings is a merged block; it is reported, not excluded.

| Metric | Value |
|---|---|
| Precision (matched blocks / blocks) | 95.0% (17,845 / 18,779) |
| Recall (matched strings / strings) | 87.9% (17,845 / 20,308) |
| F1 | 0.9131 |
| IoU of matched pairs: mean / median / p10 / min | 0.8149 / 0.7914 / 0.7062 / 0.5002 (n = 17,845) |
| Strings covered ≥ 50% by some block | 98.9% (20,076 / 20,308) |
| Unmatched strings: inside a merged block / partly overlapped / missed | 2,226 / 26 / 211 (total 2,463) |
| Unmatched blocks: merged / duplicate / partial / spurious | 663 / 0 / 60 / 211 (total 934) |
| Merged blocks · strings inside them | 1,083 · 2,648 |
| Blocks ignored (over occluded / cut strings only) · blocks without a bbox | 95 · 0 |
| Legacy 'IoU ≥ 0.5' figure (single-string blocks only — **not** detection accuracy) | 99.9% (17,425 / 17,448) |

| Condition | Precision | Recall | F1 | Merged blocks |
|---|---|---|---|---|
| clean | 97.0% (1,695 / 1,748) | 90.2% (1,695 / 1,880) | 0.9344 | 85 |
| blur | 88.3% (1,305 / 1,477) | 69.4% (1,305 / 1,880) | 0.7774 | 232 |
| low_res | 96.8% (1,683 / 1,738) | 89.5% (1,683 / 1,880) | 0.9304 | 87 |
| skew | 96.6% (1,688 / 1,747) | 89.8% (1,688 / 1,880) | 0.9308 | 84 |
| rot90 | 97.0% (1,695 / 1,748) | 90.2% (1,695 / 1,880) | 0.9344 | 85 |
| rot180 | 97.0% (1,695 / 1,748) | 90.2% (1,695 / 1,880) | 0.9344 | 85 |
| noise_jpeg | 97.0% (1,696 / 1,748) | 90.2% (1,696 / 1,880) | 0.935 | 84 |
| shadow_low_contrast | 96.9% (1,697 / 1,752) | 90.3% (1,697 / 1,880) | 0.9345 | 84 |
| stamp | 86.2% (1,529 / 1,773) | 89.8% (1,529 / 1,702) | 0.88 | 78 |
| crop_edge | 95.7% (1,530 / 1,599) | 90.8% (1,530 / 1,686) | 0.9315 | 76 |
| photo | 95.9% (1,632 / 1,701) | 86.8% (1,632 / 1,880) | 0.9115 | 103 |

## 4. Warning (`low_confidence`) detection

Positive class = the output is wrong. TP = wrong and flagged, FP = right and flagged, FN = wrong and not flagged, TN = right and not flagged. A block is right only if its text equals the printed text exactly (whitespace collapsed).

| Unit | TP | FP | FN | TN | Precision | Recall | F1 | False-negative rate |
|---|---|---|---|---|---|---|---|---|
| Blocks over printed text | 466 | 457 | 409 | 17,202 | 50.5% (466 / 923) | 53.3% (466 / 875) | 0.5184 | 46.7% (409 / 875) |
| … plus blocks with no printed text under them (counted as wrong) | 482 | 457 | 427 | 17,202 | 51.3% (482 / 939) | 53.0% (482 / 909) | 0.5217 | 47.0% (427 / 909) |
| Critical field values (see section 5) | 329 | 360 | 332 | 8,064 | 47.8% (329 / 689) | 49.8% (329 / 661) | 0.4874 | 50.2% (332 / 661) |

Per condition. Two different units, kept apart: the **page flag** is the page-level flag the damage should raise (unit: pages); the **block warning recall** is the share of wrong blocks that carry `low_confidence` (unit: wrong blocks).

| Condition | Expected page flag | Page flag set (pages) | Block warning recall (wrong blocks) | Block warning precision (flagged blocks) |
|---|---|---|---|---|
| clean | — | — | 41.8% (23 / 55) | 63.9% (23 / 36) |
| blur | blurry | 100.0% (38 / 38) | 69.6% (208 / 299) | 61.5% (208 / 338) |
| low_res | — | — | 50.9% (28 / 55) | 48.3% (28 / 58) |
| skew | skewed | 100.0% (38 / 38) | 40.0% (22 / 55) | 48.9% (22 / 45) |
| rot90 | rotated | 100.0% (38 / 38) | 41.8% (23 / 55) | 63.9% (23 / 36) |
| rot180 | rotated | 100.0% (38 / 38) | 41.8% (23 / 55) | 63.9% (23 / 36) |
| noise_jpeg | — | — | 34.2% (14 / 41) | 40.0% (14 / 35) |
| shadow_low_contrast | low_contrast | 100.0% (38 / 38) | 76.5% (39 / 51) | 26.9% (39 / 145) |
| stamp | occluded | 100.0% (38 / 38) | 40.8% (20 / 49) | 50.0% (20 / 40) |
| crop_edge | cropped_edge | 39.5% (15 / 38) | 26.9% (14 / 52) | 53.8% (14 / 26) |
| photo | skewed | 100.0% (38 / 38) | 48.1% (52 / 108) | 40.6% (52 / 128) |

## 5. Field-level transcription (critical values)

Unit: printed field values from the generator truth (regular documents). Under handoff 0.1 the OCR returns lines, not fields, so this measures whether each printed value was **transcribed exactly** in the line covering it — not field extraction (that is the NLP stage). A value is correct only if it is identical; a missing or hidden value stays in the denominator.

- *Exact match* = correct / all reference values. *Visible* excludes values under a stamp or cut by the edge. *Precision* = correct / values that have a covering line. *Recall* = correct / all values.

| Category | Values | Correct | Incorrect (space-only) | Missing | Not visible | Exact match | Exact match, visible | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|---|---|---|
| **critical (all five)** | 9,372 | 8,424 | 661 (256) | 87 | 200 | 89.9% (8,424 / 9,372) | 91.8% (8,424 / 9,172) | 92.7% (8,424 / 9,085) | 89.9% (8,424 / 9,372) | 0.9128 |
| amount | 2,002 | 1,697 | 195 (117) | 19 | 91 | 84.8% (1,697 / 2,002) | 88.8% (1,697 / 1,911) | 89.7% (1,697 / 1,892) | 84.8% (1,697 / 2,002) | 0.8716 |
| currency | 198 | 194 | 1 (0) | 3 | 0 | 98.0% (194 / 198) | 98.0% (194 / 198) | 99.5% (194 / 195) | 98.0% (194 / 198) | 0.9873 |
| date | 99 | 99 | 0 (0) | 0 | 0 | 100.0% (99 / 99) | 100.0% (99 / 99) | 100.0% (99 / 99) | 100.0% (99 / 99) | 1 |
| identifier | 1,870 | 1,612 | 239 (79) | 8 | 11 | 86.2% (1,612 / 1,870) | 86.7% (1,612 / 1,859) | 87.1% (1,612 / 1,851) | 86.2% (1,612 / 1,870) | 0.8664 |
| other | 5,104 | 4,777 | 156 (1) | 97 | 74 | 93.6% (4,777 / 5,104) | 95.0% (4,777 / 5,030) | 96.8% (4,777 / 4,933) | 93.6% (4,777 / 5,104) | 0.9519 |
| quantity | 5,203 | 4,822 | 226 (60) | 57 | 98 | 92.7% (4,822 / 5,203) | 94.5% (4,822 / 5,105) | 95.5% (4,822 / 5,048) | 92.7% (4,822 / 5,203) | 0.9408 |
| all fields | 14,476 | 13,201 | 817 (257) | 184 | 274 | 91.2% (13,201 / 14,476) | 93.0% (13,201 / 14,202) | 94.2% (13,201 / 14,018) | 91.2% (13,201 / 14,476) | 0.9266 |

| Critical field | Category | Values | Exact match | Incorrect | Missing | Not visible | Wrong and not flagged (FN) |
|---|---|---|---|---|---|---|---|
| amount | amount | 902 | 83.7% (755 / 902) | 78 | 10 | 59 | 34 |
| bl_number | identifier | 99 | 96.0% (95 / 99) | 3 | 1 | 0 | 1 |
| cbm | quantity | 1,056 | 90.2% (953 / 1,056) | 53 | 5 | 45 | 30 |
| container_number | identifier | 99 | 93.9% (93 / 99) | 3 | 3 | 0 | 2 |
| currency | currency | 198 | 98.0% (194 / 198) | 1 | 3 | 0 | 1 |
| gross_weight | quantity | 1,122 | 92.1% (1,033 / 1,122) | 59 | 3 | 27 | 24 |
| hs_code | identifier | 473 | 71.9% (340 / 473) | 127 | 2 | 4 | 82 |
| iban | identifier | 66 | 72.7% (48 / 66) | 18 | 0 | 0 | 12 |
| invoice_number | identifier | 220 | 94.5% (208 / 220) | 11 | 0 | 1 | 0 |
| item_code | identifier | 473 | 87.5% (414 / 473) | 53 | 0 | 6 | 9 |
| net_weight | quantity | 605 | 90.4% (547 / 605) | 52 | 1 | 5 | 28 |
| package_count | quantity | 1,067 | 95.4% (1,018 / 1,067) | 20 | 12 | 17 | 0 |
| po_number | identifier | 264 | 91.3% (241 / 264) | 23 | 0 | 0 | 7 |
| quantity | quantity | 1,353 | 93.9% (1,271 / 1,353) | 42 | 36 | 4 | 22 |
| seal_number | identifier | 99 | 98.0% (97 / 99) | 0 | 2 | 0 | 0 |
| shipped_on_board_date | date | 99 | 100.0% (99 / 99) | 0 | 0 | 0 | 0 |
| supplier_tax_id | identifier | 66 | 98.5% (65 / 66) | 1 | 0 | 0 | 0 |
| swift | identifier | 11 | 100.0% (11 / 11) | 0 | 0 | 0 | 0 |
| total_value | amount | 198 | 81.3% (161 / 198) | 33 | 0 | 4 | 25 |
| unit_price | amount | 902 | 86.6% (781 / 902) | 84 | 9 | 28 | 55 |

**Critical values transcribed wrongly without a `low_confidence` warning: 332 of 661 wrong values** (189 of them differ by more than spaces). Missing critical values: 87.

Unflagged by condition: clean 33, blur 49, low_res 23, skew 33, rot90 33, rot180 33, noise_jpeg 22, shadow_low_contrast 10, stamp 25, crop_edge 33, photo 38

| Condition | Field | Printed | OCR | Space-only |
|---|---|---|---|---|
| clean | hs_code#0 | `8911.46.92` | `8911 46 92` | no |
| blur | amount#2 | `418,416.48` | `41841648` | no |
| low_res | cbm#2 | `11.61` | `1161` | no |
| skew | cbm#2 | `21.80` | `2180` | no |
| rot90 | hs_code#0 | `8911.46.92` | `8911 46 92` | no |
| rot180 | hs_code#0 | `8911.46.92` | `8911 46 92` | no |
| noise_jpeg | cbm#2 | `11.61` | `1161` | no |
| shadow_low_contrast | iban | `GB09QLPP21218148541625` | `GBO9QLPP21218148541625` | no |
| stamp | hs_code#0 | `3096.22.64` | `3096.22 64` | no |
| crop_edge | hs_code#0 | `8911.46.92` | `8911 46 92` | no |
| photo | amount#2 | `4,820.92` | `4820.92` | no |
| clean | iban | `GB09QLPP21218148541625` | `GBO9QLPP21218148541625` | no |
| blur | cbm#0 | `5.40` | `540` | no |
| low_res | gross_weight#0 | `3,021.48` | `3,02148` | no |
| skew | container_number | `OOLU4978156` | `O0LU4978156` | no |
| rot90 | iban | `GB09QLPP21218148541625` | `GBO9QLPP21218148541625` | no |
| rot180 | iban | `GB09QLPP21218148541625` | `GBO9QLPP21218148541625` | no |
| noise_jpeg | hs_code#0 | `3096.22.64` | `3096.22 64` | no |
| shadow_low_contrast | net_weight#1 | `1,150.20` | `1150.20` | no |
| stamp | iban | `GB09QLPP21218148541625` | `GBO9QLPP21218148541625` | no |
| crop_edge | iban | `GB09QLPP21218148541625` | `GBO9QLPP21218148541625` | no |
| photo | bl_number | `MAEU51916808` | `MAEUS1916808` | no |
| clean | net_weight#1 | `1,150.20` | `1150.20` | no |
| blur | container_number | `HLXU5713222` | `HLXUS713222` | no |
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
| blur | 0 / 38 | 0 / 38 | 38 / 38 | 2 / 38 | 0 / 38 | 0 / 38 | 0 / 38 |
| low_res | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 2 / 38 |
| skew | 0 / 38 | 38 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 |
| rot90 | 38 / 38 | 1 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 |
| rot180 | 38 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 |
| noise_jpeg | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 |
| shadow_low_contrast | 0 / 38 | 0 / 38 | 0 / 38 | 38 / 38 | 0 / 38 | 0 / 38 | 0 / 38 |
| stamp | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 38 / 38 | 0 / 38 |
| crop_edge | 0 / 38 | 0 / 38 | 0 / 38 | 0 / 38 | 15 / 38 | 0 / 38 | 0 / 38 |
| photo | 0 / 38 | 38 / 38 | 38 / 38 | 4 / 38 | 0 / 38 | 0 / 38 | 0 / 38 |

## 7. Performance

- Unit: document: mean seconds per page of one document (its process_request time / its page count). **Per-page latency was not measured**; a slow page inside a multi-page document is averaged with its other pages.
- Timed section: process_request: request validation, PNG decoding, preprocessing, OCR, quality checks, response validation. Not timed: PDF rendering and damage (build step), writing JSON.
- Documents: 396 (418 pages). Median 2.563 s · p95 (nearest rank) 4.887 s · max 5.965 s · page-weighted mean 2.849 s.
- Parallelism: 2 worker processes, OMP_THREAD_LIMIT=1. Render resolution 150 DPI (low_res pages: 100 DPI).
- Source of the timings: saved run (rescore: timings copied from the run that produced the responses). Hardware: not recorded for the run that produced these responses (sandbox: 2-core Intel Xeon 2.1 GHz).
- Peak memory per worker: 262.1 MB.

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
