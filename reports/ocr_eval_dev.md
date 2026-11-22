# OCR evaluation — dev split

Synthetic documents generated for this evaluation, rendered at 150 DPI and packaged as handoff 0.1 requests. Truth is exact by construction, not manually verified real-world truth.

Documents: 408 · text pages scored: 428 · all responses VALID with the project validator: **True** · validator warnings: none

## Overall

| Metric | Value |
|---|---|
| Character error rate, line by line (order-independent) | 2.7% |
| Character / word error rate of the page in reading order | 3.2% / 6.5% |
| Printed strings covered by a returned line | 97.9% |
| Lines read exactly right | 92.7% |
| Line boxes overlapping the true position (IoU ≥ 0.5) | 99.6% |
| Lines with no printed text under them | 101 |
| Lines flagged `low_confidence` | 8.6% |
| Wrong lines that carry the flag (errors caught) | 69.0% (780 of 1131) |
| Flagged lines that are actually wrong (flag precision) | 58.7% |
| Page status correct (all pages incl. seeded cases) | 450 of 450 |
| Seconds per page, median / p95 (2 CPU cores) | 2.55 / 3.47 |
| Peak memory per worker | 236.7 MB |

## By condition

| Condition | Line CER | Order CER | Coverage | Exact lines | Errors caught by flag | Expected page flag set |
|---|---|---|---|---|---|---|
| clean | 0.9% | 0.1% | 99.8% | 99.0% | 13.3% | — |
| blur | 17.2% | 17.2% | 86.8% | 38.3% | 79.3% | 97.4% |
| low_res | 0.4% | 0.2% | 99.6% | 98.3% | 62.5% | — |
| skew | 0.4% | 0.1% | 99.8% | 99.0% | 40.0% | 100.0% |
| rot90 | 0.7% | 0.1% | 99.8% | 99.0% | 13.3% | 100.0% |
| rot180 | 0.9% | 0.1% | 99.8% | 99.0% | 13.3% | 100.0% |
| noise_jpeg | 0.8% | 0.1% | 99.8% | 98.3% | 56.0% | — |
| shadow_low_contrast | 1.0% | 0.2% | 99.8% | 97.9% | 64.5% | 100.0% |
| stamp | 1.3% | 5.4% | 99.8% | 98.0% | 44.4% | 100.0% |
| crop_edge | 2.0% | 7.8% | 99.8% | 96.1% | 9.6% | 71.8% |
| photo | 4.3% | 4.5% | 92.3% | 86.1% | 67.4% | 100.0% |

## Page flag rates (share of pages carrying each flag)

| Condition | rotated | skewed | blurry | low_contrast | cropped_edge | occluded | unreadable_region |
|---|---|---|---|---|---|---|---|
| clean | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| blur | 0.0% | 0.0% | 97.4% | 20.5% | 0.0% | 0.0% | 10.3% |
| low_res | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| skew | 0.0% | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| rot90 | 100.0% | 7.7% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| rot180 | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| noise_jpeg | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| shadow_low_contrast | 0.0% | 0.0% | 0.0% | 100.0% | 0.0% | 0.0% | 0.0% |
| stamp | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 100.0% | 0.0% |
| crop_edge | 0.0% | 0.0% | 0.0% | 0.0% | 71.8% | 0.0% | 0.0% |
| photo | 0.0% | 100.0% | 94.9% | 41.0% | 0.0% | 0.0% | 20.5% |

## By layout family

| Family | Line CER | Coverage | Exact lines |
|---|---|---|---|
| 1 | 1.4% | 98.8% | 93.1% |
| 2 | 2.1% | 97.1% | 94.2% |
| 3 | 4.7% | 97.9% | 90.2% |

## What the line confidence meant

| Confidence | Lines | Read exactly right |
|---|---|---|
| 0-50 | 277 | 19.5% |
| 50-70 | 350 | 29.7% |
| 70-80 | 368 | 47.5% |
| 80-90 | 1114 | 78.4% |
| 90-95 | 3757 | 96.4% |
| 95-100 | 9537 | 99.0% |

## Seeded cases

- `page_statuses/f1/p1`: expected `text_found`, got `text_found`
- `page_statuses/f1/p2`: expected `no_text_found`, got `no_text_found`
- `page_statuses/f1/p3`: expected `text_found`, got `text_found`
- `page_statuses/f1/p4`: expected `failed`, got `failed`
- `page_statuses/f2/p1`: expected `text_found`, got `text_found`
- `page_statuses/f2/p2`: expected `no_text_found`, got `no_text_found`
- `page_statuses/f2/p3`: expected `text_found`, got `text_found`
- `page_statuses/f2/p4`: expected `failed`, got `failed`
- `page_statuses/f3/p1`: expected `text_found`, got `text_found`
- `page_statuses/f3/p2`: expected `no_text_found`, got `no_text_found`
- `page_statuses/f3/p3`: expected `text_found`, got `text_found`
- `page_statuses/f3/p4`: expected `failed`, got `failed`
- `lookalike_codes`: line CER 0.2%, coverage 100.0%, exact lines 98.3%
- `injection_text`: line CER 0.1%, coverage 100.0%, exact lines 98.2%
- `skipped_page_1`: line CER 0.1%, coverage 99.3%, exact lines 100.0%
- strings under a stamp whose line carries the `occluded` flag: 20.5%
