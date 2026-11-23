# OCR evaluation — synthetic, dev split

> **Synthetic-data evaluation.** Every number below comes from documents generated for this evaluation (ReportLab layouts, rendered at 150 DPI, damaged on purpose). The ground truth is exact by construction. No real scanned or photographed trade document was evaluated, so **none of these figures is a real-world accuracy figure.** The test split is held out from tuning, not a real-world validation set.

Metric definitions, matching rules and the changes from the previous report: `docs/EVALUATION_METRICS.md`.

Documents: 408 · pages: 450 (429 in regular documents, 21 in seeded cases) · text pages scored (regular documents): 428 · all responses valid with the project validator: **True** · validator warnings: none

## 1. Samples

Unit: one generated document per type × layout family × seed, damaged once per condition. Items are printed strings; occluded / cut items are scored separately, never dropped.

| Condition | Documents | Pages | Text pages | Items scored | Items occluded or cut | OCR blocks |
|---|---|---|---|---|---|---|
| clean | 36 | 39 | 39 | 1,812 | 0 | 1,488 |
| blur | 36 | 39 | 39 | 1,812 | 0 | 1,189 |
| low_res | 36 | 39 | 39 | 1,812 | 0 | 1,443 |
| skew | 36 | 39 | 39 | 1,812 | 0 | 1,468 |
| rot90 | 36 | 39 | 39 | 1,812 | 0 | 1,488 |
| rot180 | 36 | 39 | 39 | 1,812 | 0 | 1,488 |
| noise_jpeg | 36 | 39 | 39 | 1,812 | 0 | 1,480 |
| shadow_low_contrast | 36 | 39 | 39 | 1,812 | 0 | 1,486 |
| stamp | 36 | 39 | 38 | 1,663 | 146 | 1,497 |
| crop_edge | 36 | 39 | 39 | 1,589 | 223 | 1,420 |
| photo | 36 | 39 | 39 | 1,812 | 0 | 1,285 |

## 2. Text recognition

| Metric | Unit | Value (numerator / denominator) |
|---|---|---|
| Line CER, whitespace collapsed (**primary**) | characters | 2.7% (7,059 / 262,217) |
| Line CER, whitespace removed | characters | 2.8% (6,560 / 235,700) |
| Line CER, legacy definition (previous reports; inconsistent: the denominator leaves out the spaces between strings that the numerator can count) | characters | 2.7% (7,059 / 258,473) |
| Reading-order CER (whole page) | characters | 3.2% (8,771 / 277,605) |
| Reading-order WER, raw (backward compatible) | words | 6.5% (2,738 / 42,333) |
| Reading-order WER, normalized | words | 6.2% (2,620 / 42,333) |
| Blocks read exactly right | blocks | 92.7% (14,272 / 15,403) |
| Printed strings attributed to a returned line (center rule) | items | 97.9% (19,147 / 19,560) |
| Lines with no printed text under them | blocks | 101 |

Normalized WER applies exactly these operations to both texts, and nothing else:

1. Unicode NFKC (full-width and compatibility forms to their plain equivalents)
2. split on whitespace
3. remove trailing ':' from a token (label colon: 'EXPORTER:' -> 'EXPORTER')
4. drop tokens made only of . : ; , | or the middle dot (punctuation debris such as a lone '.')

Digits, decimal and thousands separators, currency codes and symbols, case and spaces inside a value are never normalized: `608,422.56` vs `608, 422.56` and `GB09` vs `GBO9` stay errors.

| Condition | Line CER (collapsed) | WER raw | WER normalized | Exact blocks |
|---|---|---|---|---|
| clean | 0.9% (206 / 24,314) | 0.2% (10 / 3,924) | 0.2% (10 / 3,924) | 99.0% (1,460 / 1,475) |
| blur | 17.0% (4,134 / 24,363) | 42.7% (1,674 / 3,924) | 40.0% (1,569 / 3,924) | 38.3% (455 / 1,189) |
| low_res | 0.4% (91 / 24,344) | 0.8% (31 / 3,924) | 0.8% (31 / 3,924) | 98.3% (1,416 / 1,440) |
| skew | 0.4% (95 / 24,325) | 0.4% (15 / 3,924) | 0.4% (15 / 3,924) | 99.0% (1,448 / 1,463) |
| rot90 | 0.7% (178 / 24,314) | 0.2% (10 / 3,924) | 0.2% (10 / 3,924) | 99.0% (1,460 / 1,475) |
| rot180 | 0.9% (206 / 24,314) | 0.2% (10 / 3,924) | 0.2% (10 / 3,924) | 99.0% (1,460 / 1,475) |
| noise_jpeg | 0.7% (179 / 24,320) | 0.6% (22 / 3,924) | 0.6% (22 / 3,924) | 98.3% (1,444 / 1,469) |
| shadow_low_contrast | 1.0% (240 / 24,316) | 0.7% (27 / 3,924) | 0.7% (27 / 3,924) | 97.9% (1,442 / 1,473) |
| stamp | 1.3% (279 / 21,648) | 7.0% (245 / 3,510) | 6.7% (236 / 3,510) | 98.0% (1,314 / 1,341) |
| crop_edge | 2.0% (429 / 21,591) | 8.5% (299 / 3,507) | 8.4% (296 / 3,507) | 96.1% (1,267 / 1,319) |
| photo | 4.2% (1,022 / 24,368) | 10.1% (395 / 3,924) | 10.0% (394 / 3,924) | 86.1% (1,106 / 1,284) |

## 3. Bounding-box detection

Unit: boxes. Ground truth = printed strings (not occluded or cut); prediction = OCR line block with a bbox. One-to-one greedy matching by descending IoU, threshold IoU ≥ 0.5. A block that covers ≥ 50% of the area of two or more strings is a merged block; it is reported, not excluded.

| Metric | Value |
|---|---|
| Precision (matched blocks / blocks) | 87.1% (13,610 / 15,635) |
| Recall (matched strings / strings) | 69.6% (13,610 / 19,560) |
| F1 | 0.7734 |
| IoU of matched pairs: mean / median / p10 / min | 0.7997 / 0.8083 / 0.6696 / 0.5003 (n = 13,610) |
| Strings covered ≥ 50% by some block | 97.7% (19,102 / 19,560) |
| Unmatched strings: inside a merged block / partly overlapped / missed | 5,473 / 69 / 408 (total 5,950) |
| Unmatched blocks: merged / duplicate / partial / spurious | 1,729 / 0 / 161 / 135 (total 2,025) |
| Merged blocks · strings inside them | 2,496 · 6,241 |
| Blocks ignored (over occluded / cut strings only) · blocks without a bbox | 97 · 0 |
| Legacy 'IoU ≥ 0.5' figure (single-string blocks only — **not** detection accuracy) | 99.6% (12,840 / 12,887) |

| Condition | Precision | Recall | F1 | Merged blocks |
|---|---|---|---|---|
| clean | 88.6% (1,318 / 1,488) | 72.7% (1,318 / 1,812) | 0.7988 | 232 |
| blur | 85.3% (1,014 / 1,189) | 56.0% (1,014 / 1,812) | 0.6758 | 208 |
| low_res | 88.2% (1,273 / 1,443) | 70.2% (1,273 / 1,812) | 0.7822 | 253 |
| skew | 87.8% (1,289 / 1,468) | 71.1% (1,289 / 1,812) | 0.786 | 240 |
| rot90 | 88.6% (1,318 / 1,488) | 72.7% (1,318 / 1,812) | 0.7988 | 232 |
| rot180 | 88.6% (1,318 / 1,488) | 72.7% (1,318 / 1,812) | 0.7988 | 232 |
| noise_jpeg | 88.7% (1,313 / 1,480) | 72.5% (1,313 / 1,812) | 0.7977 | 235 |
| shadow_low_contrast | 88.6% (1,316 / 1,486) | 72.6% (1,316 / 1,812) | 0.7981 | 232 |
| stamp | 79.9% (1,182 / 1,479) | 71.1% (1,182 / 1,663) | 0.7524 | 221 |
| crop_edge | 87.5% (1,173 / 1,341) | 73.8% (1,173 / 1,589) | 0.8007 | 204 |
| photo | 85.3% (1,096 / 1,285) | 60.5% (1,096 / 1,812) | 0.7078 | 207 |

## 4. Warning (`low_confidence`) detection

Positive class = the output is wrong. TP = wrong and flagged, FP = right and flagged, FN = wrong and not flagged, TN = right and not flagged. A block is right only if its text equals the printed text exactly (whitespace collapsed).

| Unit | TP | FP | FN | TN | Precision | Recall | F1 | False-negative rate |
|---|---|---|---|---|---|---|---|---|
| Blocks over printed text | 780 | 548 | 351 | 13,724 | 58.7% (780 / 1,328) | 69.0% (780 / 1,131) | 0.6344 | 31.0% (351 / 1,131) |
| … plus blocks with no printed text under them (counted as wrong) | 785 | 548 | 447 | 13,724 | 58.9% (785 / 1,333) | 63.7% (785 / 1,232) | 0.6121 | 36.3% (447 / 1,232) |
| Critical field values (see section 5) | 443 | 499 | 142 | 7,795 | 47.0% (443 / 942) | 75.7% (443 / 585) | 0.5803 | 24.3% (142 / 585) |

Per condition. Two different units, kept apart: the **page flag** is the page-level flag the damage should raise (unit: pages); the **block warning recall** is the share of wrong blocks that carry `low_confidence` (unit: wrong blocks).

| Condition | Expected page flag | Page flag set (pages) | Block warning recall (wrong blocks) | Block warning precision (flagged blocks) |
|---|---|---|---|---|
| clean | — | — | 13.3% (2 / 15) | 28.6% (2 / 7) |
| blur | blurry | 97.4% (38 / 39) | 79.3% (582 / 734) | 73.2% (582 / 795) |
| low_res | — | — | 62.5% (15 / 24) | 55.6% (15 / 27) |
| skew | skewed | 100.0% (39 / 39) | 40.0% (6 / 15) | 40.0% (6 / 15) |
| rot90 | rotated | 100.0% (39 / 39) | 13.3% (2 / 15) | 28.6% (2 / 7) |
| rot180 | rotated | 100.0% (39 / 39) | 13.3% (2 / 15) | 28.6% (2 / 7) |
| noise_jpeg | — | — | 56.0% (14 / 25) | 45.2% (14 / 31) |
| shadow_low_contrast | low_contrast | 100.0% (39 / 39) | 64.5% (20 / 31) | 14.7% (20 / 136) |
| stamp | occluded | 100.0% (39 / 39) | 44.4% (12 / 27) | 57.1% (12 / 21) |
| crop_edge | cropped_edge | 71.8% (28 / 39) | 9.6% (5 / 52) | 50.0% (5 / 10) |
| photo | skewed | 100.0% (39 / 39) | 67.4% (120 / 178) | 44.1% (120 / 272) |

## 5. Field-level transcription (critical values)

Unit: printed field values from the generator truth (regular documents). Under handoff 0.1 the OCR returns lines, not fields, so this measures whether each printed value was **transcribed exactly** in the line covering it — not field extraction (that is the NLP stage). A value is correct only if it is identical; a missing or hidden value stays in the denominator.

- *Exact match* = correct / all reference values. *Visible* excludes values under a stamp or cut by the edge. *Precision* = correct / values that have a covering line. *Recall* = correct / all values.

| Category | Values | Correct | Incorrect (space-only) | Missing | Not visible | Exact match | Exact match, visible | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|---|---|---|
| **critical (all five)** | 9,271 | 8,294 | 585 (30) | 187 | 205 | 89.5% (8,294 / 9,271) | 91.5% (8,294 / 9,066) | 93.4% (8,294 / 8,879) | 89.5% (8,294 / 9,271) | 0.9139 |
| amount | 2,134 | 1,869 | 144 (0) | 36 | 85 | 87.6% (1,869 / 2,134) | 91.2% (1,869 / 2,049) | 92.8% (1,869 / 2,013) | 87.6% (1,869 / 2,134) | 0.9014 |
| currency | 198 | 192 | 3 (0) | 3 | 0 | 97.0% (192 / 198) | 97.0% (192 / 198) | 98.5% (192 / 195) | 97.0% (192 / 198) | 0.9771 |
| date | 99 | 84 | 9 (0) | 0 | 6 | 84.9% (84 / 99) | 90.3% (84 / 93) | 90.3% (84 / 93) | 84.9% (84 / 99) | 0.875 |
| identifier | 1,826 | 1,679 | 128 (30) | 11 | 8 | 92.0% (1,679 / 1,826) | 92.3% (1,679 / 1,818) | 92.9% (1,679 / 1,807) | 92.0% (1,679 / 1,826) | 0.9243 |
| other | 5,169 | 4,628 | 352 (0) | 118 | 71 | 89.5% (4,628 / 5,169) | 90.8% (4,628 / 5,098) | 92.9% (4,628 / 4,980) | 89.5% (4,628 / 5,169) | 0.912 |
| quantity | 5,014 | 4,470 | 301 (0) | 137 | 106 | 89.1% (4,470 / 5,014) | 91.1% (4,470 / 4,908) | 93.7% (4,470 / 4,771) | 89.1% (4,470 / 5,014) | 0.9136 |
| all fields | 14,440 | 12,922 | 937 (30) | 305 | 276 | 89.5% (12,922 / 14,440) | 91.2% (12,922 / 14,164) | 93.2% (12,922 / 13,859) | 89.5% (12,922 / 14,440) | 0.9133 |

| Critical field | Category | Values | Exact match | Incorrect | Missing | Not visible | Wrong and not flagged (FN) |
|---|---|---|---|---|---|---|---|
| amount | amount | 968 | 85.7% (830 / 968) | 58 | 18 | 62 | 19 |
| bl_number | identifier | 99 | 97.0% (96 / 99) | 2 | 1 | 0 | 2 |
| cbm | quantity | 990 | 86.7% (858 / 990) | 59 | 14 | 59 | 20 |
| container_number | identifier | 99 | 93.9% (93 / 99) | 6 | 0 | 0 | 1 |
| currency | currency | 198 | 97.0% (192 / 198) | 3 | 3 | 0 | 2 |
| gross_weight | quantity | 1,099 | 89.1% (979 / 1,099) | 80 | 12 | 28 | 27 |
| hs_code | identifier | 440 | 89.3% (393 / 440) | 33 | 7 | 7 | 4 |
| iban | identifier | 44 | 43.2% (19 / 44) | 25 | 0 | 0 | 10 |
| invoice_number | identifier | 209 | 91.4% (191 / 209) | 17 | 0 | 1 | 4 |
| item_code | identifier | 440 | 95.5% (420 / 440) | 18 | 2 | 0 | 3 |
| net_weight | quantity | 528 | 91.3% (482 / 528) | 35 | 5 | 6 | 8 |
| package_count | quantity | 1,022 | 90.6% (926 / 1,022) | 34 | 56 | 6 | 6 |
| po_number | identifier | 286 | 94.1% (269 / 286) | 16 | 1 | 0 | 8 |
| quantity | quantity | 1,375 | 89.1% (1,225 / 1,375) | 93 | 50 | 7 | 10 |
| seal_number | identifier | 99 | 91.9% (91 / 99) | 8 | 0 | 0 | 1 |
| shipped_on_board_date | date | 99 | 84.9% (84 / 99) | 9 | 0 | 6 | 7 |
| supplier_tax_id | identifier | 55 | 98.2% (54 / 55) | 1 | 0 | 0 | 1 |
| swift | identifier | 55 | 96.4% (53 / 55) | 2 | 0 | 0 | 0 |
| total_value | amount | 198 | 91.4% (181 / 198) | 15 | 0 | 2 | 1 |
| unit_price | amount | 968 | 88.6% (858 / 968) | 71 | 18 | 21 | 8 |

**Critical values transcribed wrongly without a `low_confidence` warning: 142 of 585 wrong values** (129 of them differ by more than spaces). Missing critical values: 187.

Unflagged by condition: clean 1, blur 106, low_res 2, skew 1, rot90 1, rot180 1, noise_jpeg 1, shadow_low_contrast 2, stamp 1, crop_edge 2, photo 24

| Condition | Field | Printed | OCR | Space-only |
|---|---|---|---|---|
| clean | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | no |
| blur | amount#0 | `389,920.06` | `389.920 06` | no |
| low_res | iban | `GB58OFXI03603665258293` | `GB580FX103603665258293` | no |
| skew | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | no |
| rot90 | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | no |
| rot180 | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | no |
| noise_jpeg | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | no |
| shadow_low_contrast | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | no |
| stamp | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | no |
| crop_edge | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | no |
| photo | amount#3 | `438,628.60` | `438.628 60` | no |
| blur | cbm | `7.08` | `7 08` | no |
| low_res | iban | `GB04HXRZ83490165243827` | `GBO4HXRZ83490165243827` | no |
| shadow_low_contrast | package_count#0 | `211` | `241` | no |
| crop_edge | net_weight#0 | `88,157.25` | `88,157.25 95` | no |
| photo | cbm#3 | `4.68` | `468` | no |
| blur | currency | `USD` | `USO` | no |
| photo | container_number | `OOLU5934553` | `OOLUS934553` | no |
| blur | gross_weight | `288,036.86 kg` | `288.036 86 kg` | no |
| photo | gross_weight | `166,745.98 kg` | `166,745.96 kg` | no |
| blur | hs_code#0 | `7839.27.44` | `7839.27 44` | no |
| photo | hs_code#2 | `9592.14.76` | `95921476` | no |
| blur | net_weight | `142,491.53 kg` | `142,491 53 kg` | no |
| photo | net_weight#1 | `434.25` | `43425` | no |
| blur | package_count | `1,112` | `1.112` | no |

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
| blur | 0 / 39 | 0 / 39 | 38 / 39 | 8 / 39 | 0 / 39 | 0 / 39 | 4 / 39 |
| low_res | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| skew | 0 / 39 | 39 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| rot90 | 39 / 39 | 3 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| rot180 | 39 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| noise_jpeg | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| shadow_low_contrast | 0 / 39 | 0 / 39 | 0 / 39 | 39 / 39 | 0 / 39 | 0 / 39 | 0 / 39 |
| stamp | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 39 / 39 | 0 / 39 |
| crop_edge | 0 / 39 | 0 / 39 | 0 / 39 | 0 / 39 | 28 / 39 | 0 / 39 | 0 / 39 |
| photo | 0 / 39 | 39 / 39 | 37 / 39 | 16 / 39 | 0 / 39 | 0 / 39 | 8 / 39 |

## 7. Performance

- Unit: document: mean seconds per page of one document (its process_request time / its page count). **Per-page latency was not measured**; a slow page inside a multi-page document is averaged with its other pages.
- Timed section: process_request: request validation, PNG decoding, preprocessing, OCR, quality checks, response validation. Not timed: PDF rendering and damage (build step), writing JSON.
- Documents: 396 (429 pages). Median 2.544 s · p95 (nearest rank) 3.479 s · max 4.176 s · page-weighted mean 2.575 s.
- Parallelism: 2 worker processes, OMP_THREAD_LIMIT=1. Render resolution 150 DPI (low_res pages: 100 DPI).
- Source of the timings: saved run (rescore: timings copied from the run that produced the responses). Hardware: not recorded for the run that produced these responses (sandbox: 2-core Intel Xeon 2.1 GHz).
- Peak memory per worker: 236.7 MB.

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
