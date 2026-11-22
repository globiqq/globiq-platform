# OCR evaluation — test split

Synthetic documents generated for this evaluation, rendered at 150 DPI and packaged as handoff 0.1 requests. Truth is exact by construction, not manually verified real-world truth.

Documents: 408 · text pages scored: 418 · all responses VALID with the project validator: **True** · validator warnings: none

## Overall

| Metric | Value |
|---|---|
| Character error rate, line by line (order-independent) | 2.6% |
| Character / word error rate of the page in reading order | 3.4% / 9.2% |
| Printed strings covered by a returned line | 97.7% |
| Lines read exactly right | 89.8% |
| Line boxes overlapping the true position (IoU ≥ 0.5) | 100.0% |
| Lines with no printed text under them | 50 |
| Lines flagged `low_confidence` | 10.8% |
| Wrong lines that carry the flag (errors caught) | 69.7% (1105 of 1586) |
| Flagged lines that are actually wrong (flag precision) | 65.8% |
| Page status correct (all pages incl. seeded cases) | 439 of 439 |
| Seconds per page, median / p95 (2 CPU cores) | 2.52 / 3.51 |
| Peak memory per worker | 237.2 MB |

## By condition

| Condition | Line CER | Order CER | Coverage | Exact lines | Errors caught by flag | Expected page flag set |
|---|---|---|---|---|---|---|
| clean | 0.4% | 0.3% | 99.7% | 96.3% | 41.8% | — |
| blur | 16.2% | 16.4% | 86.4% | 39.9% | 87.3% | 100.0% |
| low_res | 0.6% | 0.5% | 99.2% | 96.3% | 53.7% | — |
| skew | 0.3% | 0.3% | 99.7% | 96.3% | 40.0% | 100.0% |
| rot90 | 0.4% | 0.3% | 99.7% | 96.3% | 41.8% | 100.0% |
| rot180 | 0.4% | 0.3% | 99.7% | 96.3% | 41.8% | 100.0% |
| noise_jpeg | 0.4% | 0.3% | 99.7% | 97.2% | 36.6% | — |
| shadow_low_contrast | 0.4% | 0.4% | 99.7% | 96.5% | 76.5% | 100.0% |
| stamp | 1.0% | 7.9% | 99.4% | 95.7% | 42.1% | 100.0% |
| crop_edge | 1.2% | 3.8% | 99.7% | 95.0% | 27.9% | 39.5% |
| photo | 6.6% | 7.8% | 91.5% | 74.3% | 67.3% | 100.0% |

## Page flag rates (share of pages carrying each flag)

| Condition | rotated | skewed | blurry | low_contrast | cropped_edge | occluded | unreadable_region |
|---|---|---|---|---|---|---|---|
| clean | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| blur | 0.0% | 0.0% | 100.0% | 5.3% | 0.0% | 0.0% | 2.6% |
| low_res | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 5.3% |
| skew | 0.0% | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| rot90 | 100.0% | 2.6% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| rot180 | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| noise_jpeg | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| shadow_low_contrast | 0.0% | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% | 0.0% |
| stamp | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 100.0% | 0.0% |
| crop_edge | 0.0% | 0.0% | 0.0% | 0.0% | 39.5% | 0.0% | 0.0% |
| photo | 0.0% | 100.0% | 100.0% | 10.5% | 0.0% | 0.0% | 18.4% |

## By layout family

| Family | Line CER | Coverage | Exact lines |
|---|---|---|---|
| 4 | 2.0% | 98.4% | 90.2% |
| 5 | 1.7% | 99.2% | 88.0% |
| 6 | 4.1% | 95.3% | 91.5% |

## What the line confidence meant

| Confidence | Lines | Read exactly right |
|---|---|---|
| 0-50 | 459 | 11.3% |
| 50-70 | 469 | 29.0% |
| 70-80 | 412 | 43.2% |
| 80-90 | 1359 | 81.3% |
| 90-95 | 4207 | 94.2% |
| 95-100 | 8685 | 98.7% |

## Seeded cases

- `page_statuses/f4/p1`: expected `text_found`, got `text_found`
- `page_statuses/f4/p2`: expected `no_text_found`, got `no_text_found`
- `page_statuses/f4/p3`: expected `text_found`, got `text_found`
- `page_statuses/f4/p4`: expected `failed`, got `failed`
- `page_statuses/f5/p1`: expected `text_found`, got `text_found`
- `page_statuses/f5/p2`: expected `no_text_found`, got `no_text_found`
- `page_statuses/f5/p3`: expected `text_found`, got `text_found`
- `page_statuses/f5/p4`: expected `failed`, got `failed`
- `page_statuses/f6/p1`: expected `text_found`, got `text_found`
- `page_statuses/f6/p2`: expected `no_text_found`, got `no_text_found`
- `page_statuses/f6/p3`: expected `text_found`, got `text_found`
- `page_statuses/f6/p4`: expected `failed`, got `failed`
- `lookalike_codes`: line CER 0.6%, coverage 99.3%, exact lines 93.5%
- `injection_text`: line CER 0.7%, coverage 100.0%, exact lines 95.7%
- `skipped_page_1`: line CER 1.3%, coverage 99.2%, exact lines 84.0%
- strings under a stamp whose line carries the `occluded` flag: 24.7%
