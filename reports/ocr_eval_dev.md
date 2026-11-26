# OCR evaluation — synthetic, dev split

> **Synthetic-data evaluation.** Every number below comes from documents generated for this evaluation (ReportLab layouts, rendered at 150 DPI, damaged on purpose). The ground truth is exact by construction. No real scanned or photographed trade document was evaluated, so **none of these figures is a real-world accuracy figure.** The test split is held out from tuning, not a real-world validation set.

Metric definitions, matching rules and the changes from the previous report: `docs/EVALUATION_METRICS.md`.

Documents: 408 · pages: 450 (429 in regular documents, 21 in seeded cases) · text pages scored (regular documents): 428 · all responses valid with the project validator: **True** · validator warnings: none

## 1. Samples

Unit: one generated document per type × layout family × seed, damaged once per condition. Items are printed strings; occluded / cut items are scored separately, never dropped.

| Condition | Documents | Pages | Text pages | Items scored | Items occluded or cut | OCR blocks |
|---|---|---|---|---|---|---|
| clean | 36 | 39 | 39 | 1,812 | 0 | 1,822 |
| blur | 36 | 39 | 39 | 1,812 | 0 | 1,623 |
| low_res | 36 | 39 | 39 | 1,812 | 0 | 1,809 |
| skew | 36 | 39 | 39 | 1,812 | 0 | 1,814 |
| rot90 | 36 | 39 | 39 | 1,812 | 0 | 1,822 |
| rot180 | 36 | 39 | 39 | 1,812 | 0 | 1,822 |
| noise_jpeg | 36 | 39 | 39 | 1,812 | 0 | 1,821 |
| shadow_low_contrast | 36 | 39 | 39 | 1,812 | 0 | 1,826 |
| stamp | 36 | 39 | 38 | 1,663 | 146 | 1,884 |
| crop_edge | 36 | 39 | 39 | 1,589 | 223 | 1,725 |
| photo | 36 | 39 | 39 | 1,812 | 0 | 1,805 |

## 2. Text recognition

| Metric | Unit | Value (numerator / denominator) |
|---|---|---|
| Line CER, whitespace collapsed (**primary**) | characters | 1.2% (3,130 / 258,588) |
| Line CER, whitespace removed | characters | 1.2% (2,819 / 235,700) |
| Line CER, legacy definition (previous reports; inconsistent: the denominator leaves out the spaces between strings that the numerator can count) | characters | 1.2% (3,130 / 258,473) |
| Reading-order CER (whole page) | characters | 1.8% (5,081 / 277,605) |
| Reading-order WER, raw (backward compatible) | words | 2.8% (1,185 / 42,333) |
| Reading-order WER, normalized | words | 2.8% (1,163 / 42,333) |
| Blocks read exactly right | blocks | 98.1% (18,954 / 19,313) |
| Printed strings attributed to a returned line (center rule) | items | 99.3% (19,428 / 19,560) |
| Lines with no printed text under them | blocks | 141 |

Normalized WER applies exactly these operations to both texts, and nothing else:

1. Unicode NFKC (full-width and compatibility forms to their plain equivalents)
2. split on whitespace
3. remove trailing ':' from a token (label colon: 'EXPORTER:' -> 'EXPORTER')
4. drop tokens made only of . : ; , | or the middle dot (punctuation debris such as a lone '.')

Digits, decimal and thousands separators, currency codes and symbols, case and spaces inside a value are never normalized: `608,422.56` vs `608, 422.56` and `GB09` vs `GBO9` stay errors.

| Condition | Line CER (collapsed) | WER raw | WER normalized | Exact blocks |
|---|---|---|---|---|
| clean | 0.9% (206 / 23,980) | 0.2% (10 / 3,924) | 0.2% (10 / 3,924) | 99.2% (1,794 / 1,809) |
| blur | 4.9% (1,175 / 24,081) | 8.7% (340 / 3,924) | 8.6% (336 / 3,924) | 91.9% (1,492 / 1,623) |
| low_res | 0.4% (87 / 23,980) | 0.7% (29 / 3,924) | 0.7% (29 / 3,924) | 98.7% (1,782 / 1,806) |
| skew | 0.4% (104 / 23,980) | 0.4% (15 / 3,924) | 0.4% (15 / 3,924) | 99.1% (1,792 / 1,808) |
| rot90 | 0.7% (178 / 23,980) | 0.2% (10 / 3,924) | 0.2% (10 / 3,924) | 99.2% (1,794 / 1,809) |
| rot180 | 0.9% (206 / 23,980) | 0.2% (10 / 3,924) | 0.2% (10 / 3,924) | 99.2% (1,794 / 1,809) |
| noise_jpeg | 0.8% (188 / 23,980) | 0.6% (22 / 3,924) | 0.6% (22 / 3,924) | 98.6% (1,783 / 1,809) |
| shadow_low_contrast | 1.0% (244 / 23,980) | 0.8% (31 / 3,924) | 0.8% (31 / 3,924) | 98.3% (1,778 / 1,809) |
| stamp | 1.4% (297 / 21,329) | 9.1% (319 / 3,510) | 8.7% (305 / 3,510) | 98.7% (1,641 / 1,662) |
| crop_edge | 1.0% (206 / 21,324) | 8.6% (300 / 3,507) | 8.5% (297 / 3,507) | 99.1% (1,571 / 1,586) |
| photo | 1.0% (239 / 23,994) | 2.5% (99 / 3,924) | 2.5% (98 / 3,924) | 97.2% (1,733 / 1,783) |

## 3. Bounding-box detection

Unit: boxes. Ground truth = printed strings (not occluded or cut); prediction = OCR line block with a bbox. One-to-one greedy matching by descending IoU, threshold IoU ≥ 0.5. A block that covers ≥ 50% of the area of two or more strings is a merged block; it is reported, not excluded.

| Metric | Value |
|---|---|
| Precision (matched blocks / blocks) | 97.8% (19,202 / 19,632) |
| Recall (matched strings / strings) | 98.2% (19,202 / 19,560) |
| F1 | 0.9799 |
| IoU of matched pairs: mean / median / p10 / min | 0.8044 / 0.7964 / 0.69 / 0.501 (n = 19,202) |
| Strings covered ≥ 50% by some block | 99.1% (19,381 / 19,560) |
| Unmatched strings: inside a merged block / partly overlapped / missed | 178 / 48 / 132 (total 358) |
| Unmatched blocks: merged / duplicate / partial / spurious | 63 / 0 / 157 / 210 (total 430) |
| Merged blocks · strings inside them | 92 · 207 |
| Blocks ignored (over occluded / cut strings only) · blocks without a bbox | 141 · 0 |
| Legacy 'IoU ≥ 0.5' figure (single-string blocks only — **not** detection accuracy) | 99.8% (19,173 / 19,221) |

| Condition | Precision | Recall | F1 | Merged blocks |
|---|---|---|---|---|
| clean | 99.0% (1,803 / 1,822) | 99.5% (1,803 / 1,812) | 0.9923 | 0 |
| blur | 96.9% (1,572 / 1,623) | 86.8% (1,572 / 1,812) | 0.9153 | 80 |
| low_res | 99.8% (1,805 / 1,809) | 99.6% (1,805 / 1,812) | 0.9969 | 0 |
| skew | 99.5% (1,805 / 1,814) | 99.6% (1,805 / 1,812) | 0.9955 | 0 |
| rot90 | 99.0% (1,803 / 1,822) | 99.5% (1,803 / 1,812) | 0.9923 | 0 |
| rot180 | 99.0% (1,803 / 1,822) | 99.5% (1,803 / 1,812) | 0.9923 | 0 |
| noise_jpeg | 99.0% (1,803 / 1,821) | 99.5% (1,803 / 1,812) | 0.9925 | 0 |
| shadow_low_contrast | 98.7% (1,803 / 1,826) | 99.5% (1,803 / 1,812) | 0.9912 | 0 |
| stamp | 90.1% (1,654 / 1,836) | 99.5% (1,654 / 1,663) | 0.9454 | 0 |
| crop_edge | 96.8% (1,580 / 1,632) | 99.4% (1,580 / 1,589) | 0.981 | 0 |
| photo | 98.1% (1,771 / 1,805) | 97.7% (1,771 / 1,812) | 0.9793 | 12 |

## 4. Warning (`low_confidence`) detection

Positive class = the output is wrong. TP = wrong and flagged, FP = right and flagged, FN = wrong and not flagged, TN = right and not flagged. A block is right only if its text equals the printed text exactly (whitespace collapsed).

| Unit | TP | FP | FN | TN | Precision | Recall | F1 | False-negative rate |
|---|---|---|---|---|---|---|---|---|
| Blocks over printed text | 170 | 390 | 189 | 18,564 | 30.4% (170 / 560) | 47.3% (170 / 359) | 0.37 | 52.6% (189 / 359) |
| … plus blocks with no printed text under them (counted as wrong) | 191 | 390 | 309 | 18,564 | 32.9% (191 / 581) | 38.2% (191 / 500) | 0.3534 | 61.8% (309 / 500) |
| Critical field values (see section 5) | 70 | 150 | 34 | 8,760 | 31.8% (70 / 220) | 67.3% (70 / 104) | 0.4321 | 32.7% (34 / 104) |

Per condition. Two different units, kept apart: the **page flag** is the page-level flag the damage should raise (unit: pages); the **block warning recall** is the share of wrong blocks that carry `low_confidence` (unit: wrong blocks).

| Condition | Expected page flag | Page flag set (pages) | Block warning recall (wrong blocks) | Block warning precision (flagged blocks) |
|---|---|---|---|---|
| clean | — | — | 13.3% (2 / 15) | 28.6% (2 / 7) |
| blur | blurry | 97.4% (38 / 39) | 65.6% (86 / 131) | 36.0% (86 / 239) |
| low_res | — | — | 62.5% (15 / 24) | 57.7% (15 / 26) |
| skew | skewed | 100.0% (39 / 39) | 37.5% (6 / 16) | 31.6% (6 / 19) |
| rot90 | rotated | 100.0% (39 / 39) | 13.3% (2 / 15) | 28.6% (2 / 7) |
| rot180 | rotated | 100.0% (39 / 39) | 13.3% (2 / 15) | 28.6% (2 / 7) |
| noise_jpeg | — | — | 53.8% (14 / 26) | 45.2% (14 / 31) |
| shadow_low_contrast | low_contrast | 100.0% (39 / 39) | 61.3% (19 / 31) | 15.3% (19 / 124) |
| stamp | occluded | 100.0% (39 / 39) | 19.1% (4 / 21) | 30.8% (4 / 13) |
| crop_edge | cropped_edge | 71.8% (28 / 39) | 13.3% (2 / 15) | 28.6% (2 / 7) |
| photo | skewed | 100.0% (39 / 39) | 36.0% (18 / 50) | 22.5% (18 / 80) |

## 5. Field-level transcription (critical values)

Unit: printed field values from the generator truth (regular documents). Under handoff 0.1 the OCR returns lines, not fields, so this measures whether each printed value was **transcribed exactly** in the line covering it — not field extraction (that is the NLP stage). A value is correct only if it is identical; a missing or hidden value stays in the denominator.

- *Exact match* = correct / all reference values. *Visible* excludes values under a stamp or cut by the edge. *Precision* = correct / values that have a covering line. *Recall* = correct / all values.

| Category | Values | Correct | Incorrect (space-only) | Missing | Not visible | Exact match | Exact match, visible | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|---|---|---|
| **critical (all five)** | 9,271 | 8,910 | 104 (3) | 52 | 205 | 96.1% (8,910 / 9,271) | 98.3% (8,910 / 9,066) | 98.9% (8,910 / 9,014) | 96.1% (8,910 / 9,271) | 0.9746 |
| amount | 2,134 | 2,027 | 19 (0) | 3 | 85 | 95.0% (2,027 / 2,134) | 98.9% (2,027 / 2,049) | 99.1% (2,027 / 2,046) | 95.0% (2,027 / 2,134) | 0.9699 |
| currency | 198 | 198 | 0 (0) | 0 | 0 | 100.0% (198 / 198) | 100.0% (198 / 198) | 100.0% (198 / 198) | 100.0% (198 / 198) | 1 |
| date | 99 | 93 | 0 (0) | 0 | 6 | 93.9% (93 / 99) | 100.0% (93 / 93) | 100.0% (93 / 93) | 93.9% (93 / 99) | 0.9688 |
| identifier | 1,826 | 1,783 | 35 (2) | 0 | 8 | 97.7% (1,783 / 1,826) | 98.1% (1,783 / 1,818) | 98.1% (1,783 / 1,818) | 97.7% (1,783 / 1,826) | 0.9786 |
| other | 5,169 | 4,916 | 127 (0) | 55 | 71 | 95.1% (4,916 / 5,169) | 96.4% (4,916 / 5,098) | 97.5% (4,916 / 5,043) | 95.1% (4,916 / 5,169) | 0.9628 |
| quantity | 5,014 | 4,809 | 50 (1) | 49 | 106 | 95.9% (4,809 / 5,014) | 98.0% (4,809 / 4,908) | 99.0% (4,809 / 4,859) | 95.9% (4,809 / 5,014) | 0.9742 |
| all fields | 14,440 | 13,826 | 231 (3) | 107 | 276 | 95.8% (13,826 / 14,440) | 97.6% (13,826 / 14,164) | 98.4% (13,826 / 14,057) | 95.8% (13,826 / 14,440) | 0.9704 |

| Critical field | Category | Values | Exact match | Incorrect | Missing | Not visible | Wrong and not flagged (FN) |
|---|---|---|---|---|---|---|---|
| amount | amount | 968 | 93.5% (905 / 968) | 1 | 0 | 62 | 0 |
| bl_number | identifier | 99 | 99.0% (98 / 99) | 1 | 0 | 0 | 0 |
| cbm | quantity | 990 | 92.6% (917 / 990) | 14 | 0 | 59 | 2 |
| container_number | identifier | 99 | 97.0% (96 / 99) | 3 | 0 | 0 | 2 |
| currency | currency | 198 | 100.0% (198 / 198) | 0 | 0 | 0 | 0 |
| gross_weight | quantity | 1,099 | 96.1% (1,056 / 1,099) | 13 | 2 | 28 | 4 |
| hs_code | identifier | 440 | 97.5% (429 / 440) | 4 | 0 | 7 | 3 |
| iban | identifier | 44 | 50.0% (22 / 44) | 22 | 0 | 0 | 10 |
| invoice_number | identifier | 209 | 99.0% (207 / 209) | 1 | 0 | 1 | 0 |
| item_code | identifier | 440 | 100.0% (440 / 440) | 0 | 0 | 0 | 0 |
| net_weight | quantity | 528 | 98.5% (520 / 528) | 1 | 1 | 6 | 0 |
| package_count | quantity | 1,022 | 96.2% (983 / 1,022) | 7 | 26 | 6 | 3 |
| po_number | identifier | 286 | 100.0% (286 / 286) | 0 | 0 | 0 | 0 |
| quantity | quantity | 1,375 | 97.0% (1,333 / 1,375) | 15 | 20 | 7 | 7 |
| seal_number | identifier | 99 | 96.0% (95 / 99) | 4 | 0 | 0 | 0 |
| shipped_on_board_date | date | 99 | 93.9% (93 / 99) | 0 | 0 | 6 | 0 |
| supplier_tax_id | identifier | 55 | 100.0% (55 / 55) | 0 | 0 | 0 | 0 |
| swift | identifier | 55 | 100.0% (55 / 55) | 0 | 0 | 0 | 0 |
| total_value | amount | 198 | 98.5% (195 / 198) | 1 | 0 | 2 | 1 |
| unit_price | amount | 968 | 95.8% (927 / 968) | 17 | 3 | 21 | 2 |

**Critical values transcribed wrongly without a `low_confidence` warning: 34 of 104 wrong values** (34 of them differ by more than spaces). Missing critical values: 52.

Unflagged by condition: clean 1, blur 21, low_res 2, skew 1, rot90 1, rot180 1, noise_jpeg 1, shadow_low_contrast 2, stamp 1, crop_edge 1, photo 2

| Condition | Field | Printed | OCR | Space-only |
|---|---|---|---|---|
| clean | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | no |
| blur | cbm#2 | `21.21` | `2121` | no |
| low_res | iban | `GB58OFXI03603665258293` | `GB580FX103603665258293` | no |
| skew | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | no |
| rot90 | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | no |
| rot180 | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | no |
| noise_jpeg | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | no |
| shadow_low_contrast | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | no |
| stamp | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | no |
| crop_edge | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | no |
| photo | container_number | `OOLU5934553` | `OOLUS934553` | no |
| blur | container_number | `OOLU5934553` | `OOLUS934553` | no |
| low_res | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | no |
| shadow_low_contrast | package_count#0 | `211` | `241` | no |
| photo | quantity#4 | `1,617` | `1617` | no |
| blur | gross_weight | `166,745.98 kg` | `166,745.96 kg` | no |
| blur | hs_code#0 | `2851.24.58` | `28512458` | no |
| blur | package_count#0 | `1,415` | `1415` | no |
| blur | quantity#0 | `9,615` | `9615` | no |
| blur | total_value | `USD 226,844.37` | `USO 226,844.37` | no |
| blur | unit_price#1 | `59.10` | `$9.10` | no |
| blur | cbm#4 | `4.03` | `403` | no |
| blur | gross_weight#1 | `4,011.91` | `401191` | no |
| blur | gross_weight#2 | `4,873.15` | `4873.15` | no |
| blur | gross_weight#5 | `76,627.63` | `7662763` | no |

Field values that could not be mapped to a printed string: 0. Dates: the only date recorded as a field in the ground truth is `shipped_on_board_date` (bills of lading); the document date line is printed but not labelled as a field, so it is not scored here.

## 6. Page status

Unit: pages (all documents, including the seeded status cases). Correct: 450 of 450.

| Expected \ returned | text_found | no_text_found | failed | Recall |
|---|---|---|---|---|
| text_found | 444 | 0 | 0 | 100.0% (444 / 444) |
| no_text_found | 0 | 3 | 0 | 100.0% (3 / 3) |
| failed | 0 | 0 | 3 | 100.0% (3 / 3) |

Only 6 pages per split exercise `no_text_found` and `failed` (seeded cases); the rest are expected `text_found`, so overall status accuracy says little about those two classes.

Page flags (unit: pages of each condition; count / pages):

| Condition | rotated | skewed | blurry | low_contrast | cropped_edge | occluded | unreadable_region |
|---|---|---|---|---|---|---|---|
| clean | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| blur | 0 / 39 | 0 / 39 | 38 / 39 | 8 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| low_res | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| skew | 0 / 39 | 39 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| rot90 | 39 / 39 | 3 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| rot180 | 39 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| noise_jpeg | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| shadow_low_contrast | 0 / 39 | 0 / 39 | 0 / 39 | 39 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| stamp | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 39 / 39 | 0 / 39 |
| crop_edge | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 28 / 39 | 0 / 39 | 0 / 39 |
| photo | 0 / 39 | 39 / 39 | 37 / 39 | 16 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |

## 7. Performance

- Unit: document: mean seconds per page of one document (its process_request time / its page count). **Per-page latency was not measured**; a slow page inside a multi-page document is averaged with its other pages.
- Timed section: process_request: request validation, PNG decoding, preprocessing, OCR, quality checks, response validation. Not timed: PDF rendering and damage (build step), writing JSON.
- Documents: 396 (429 pages). Median 2.506 s · p95 (nearest rank) 4.866 s · max 5.495 s · page-weighted mean 2.752 s.
- Parallelism: 2 worker processes, OMP_THREAD_LIMIT=1. Render resolution 150 DPI (low_res pages: 100 DPI).
- Source of the timings: saved run (rescore: timings copied from the run that produced the responses). Hardware: not recorded for the run that produced these responses (sandbox: 2-core Intel Xeon 2.1 GHz).
- Peak memory per worker: 256.6 MB.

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
