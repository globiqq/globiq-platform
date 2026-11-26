# Trade-document reliability: results (v0.7 → v0.8)

All numbers are from **synthetic** documents made by this project's generator and damaged by its own functions.
They compare versions of the pipeline; they are **not** evidence of accuracy on real trade documents
(`docs/PRODUCTION_READINESS.md`).

## 1. Protocol

| split | documents / pages scored | role |
|---|---|---|
| Dev (layout families 1–3, seeds 1–3) | 396 / 428 | every v0.8 choice was made here |
| Old test* (families 4–6, seeds 1–3) | 396 / 418 | seen by earlier versions; the first v0.8 run here exposed the over-splitting of a widely spaced font, which was then fixed. **Not independent for v0.8.** |
| **Held-out** (families 4–6, seeds 11–13) | 396 / 427 | built for v0.8, scored once with the frozen configuration; nothing was chosen on it |

v0.7 numbers: dev from an exact replay of v0.7 (429/429 pages identical to the saved v0.7 responses); old test from the
saved v0.7 responses; held-out from a run of the `v0.7-low-confidence` tag. **Everything is scored with the v0.8
evaluation code and the same review policy**, so the columns are comparable. Brackets: document-level bootstrap 95%
intervals. Critical metrics use visible values only (values hidden under stamps or cut off are excluded).

## 2. Original vs improved

| Metric | Target | Dev v0.7 | Dev v0.8 | Old test* v0.7 | Old test* v0.8 | Held-out v0.7 | Held-out v0.8 |
|---|---|---:|---:|---:|---:|---:|---:|
| Line CER | ≤ 1.0% | 2.73% [2.1%–3.3%] | 1.21% [0.9%–1.5%] | 2.57% [2.0%–3.2%] | 0.96% [0.8%–1.2%] | 2.63% [2.1%–3.1%] | 1.00% [0.8%–1.2%] |
| Normalized WER | ≤ 3.0% | 6.19% [5.0%–7.4%] | 2.75% [2.3%–3.2%] | 8.62% [7.3%–10.0%] | 5.19% [4.4%–6.0%] | 8.37% [7.1%–9.7%] | 4.57% [4.0%–5.2%] |
| Exact block (line) accuracy | ≥ 97% | 92.66% [91.1%–94.1%] | 98.14% [97.8%–98.5%] | 89.83% [88.1%–91.5%] | 95.28% [94.6%–96.0%] | 88.81% [87.1%–90.5%] | 94.62% [93.8%–95.3%] |
| Box precision |  | 87.05% | 97.81% | 85.75% | 95.03% | 86.17% | 95.40% |
| Box recall |  | 69.58% | 98.17% | 66.77% | 87.87% | 67.36% | 88.25% |
| Box F1 | ≥ 0.90 | 0.773 [76.3%–78.4%] | 0.980 [97.6%–98.4%] | 0.751 [73.9%–76.3%] | 0.913 [90.2%–92.4%] | 0.756 [74.4%–76.8%] | 0.917 [90.5%–92.8%] |
| Critical exact transcription (visible values) | ≥ 99% | 91.48% [89.6%–93.6%] | 98.28% [97.8%–98.7%] | 86.13% [83.7%–88.5%] | 91.84% [90.3%–93.3%] | 85.13% [82.7%–87.4%] | 91.40% [89.9%–92.7%] |
| Critical values with no OCR line |  | 187 | 52 | 246 | 87 | 198 | 75 |
| Critical warning recall (review decisions, wrong values) | ≥ 99% | 99.81% [99.3%–100.0%] | 98.88% [96.0%–100.0%] | 99.54% [99.0%–99.9%] | 99.03% [98.0%–99.8%] | 98.57% [97.7%–99.2%] | 97.17% [95.6%–98.4%] |
|   same, format differences counted as wrong |  | 99.83% | 99.04% | 91.23% | 86.23% | 94.75% | 91.15% |
| Critical warning precision (review decisions) | ≥ 90% | 30.01% [24.1%–35.8%] | 5.09% [3.7%–6.7%] | 42.71% [38.3%–47.4%] | 24.47% [20.6%–28.9%] | 47.09% [42.6%–51.9%] | 26.59% [22.8%–31.2%] |
| Wrong critical values auto-accepted (silent errors) |  | 1 | 1 | 4 | 5 | 15 | 17 |
| Accuracy of auto-accepted critical values |  | 99.990% | 99.990% | 99.940% | 99.930% | 99.780% | 99.750% |
| Auto-accept rate (critical) |  | 79.0% | 80.3% | 75.3% | 76.4% | 73.8% | 75.2% |
| Line warning recall (low_confidence) |  | 72.94% | 47.35% | 71.69% | 53.26% | 71.34% | 52.49% |
| Line warning precision (low_confidence) |  | 60.09% | 30.36% | 66.49% | 50.49% | 68.06% | 48.93% |
| Wrong lines not flagged / correct lines flagged |  | 306 / 548 | 189 / 390 | 449 / 573 | 409 / 457 | 505 / 590 | 477 / 550 |
| Reading order (consecutive pairs in order) |  | 99.98% | 99.99% | 99.90% | 99.92% | 99.92% | 99.97% |
| Table cells as their own exact block |  | 49.42% | 96.49% | 37.59% | 74.65% | 36.57% | 73.75% |

## 3. Targets (held-out, v0.8)

| target | result | met? |
|---|---|---|
| Line CER ≤ 1.0% | 1.00% (0.8–1.2%); the report's whitespace-collapsed CER is 0.99% | on the limit; the interval crosses it |
| Normalized WER ≤ 3.0% | 4.57% | **no** |
| Exact block ≥ 97% | 94.62% | **no** |
| Box F1 ≥ 0.90 | 0.917 (0.905–0.928) | yes |
| Critical exact ≥ 99% | 91.40% | **no** |
| Critical warning recall ≥ 99% | 97.17% (95.6–98.4%); 17 wrong values auto-accepted | **no** |
| Critical warning precision ≥ 90% | 26.6% | **no** |

What changed most: box F1 +0.16, line CER −62%, normalized WER −45%, exact blocks +5.8 points, critical exact +6.3
points, critical values with no OCR line 198 → 75, table cells read as their own exact block 37% → 74%.
What did not improve: wrong critical values auto-accepted. With the same review policy, v0.7 output gives 15 on
held-out and v0.8 gives 17, from far fewer errors overall. The remaining silent errors are mostly one kind (§6).

## 4. Critical fields (held-out, v0.8; review decisions with the number convention known)

| Field | Visible | Exact v0.7 | Exact v0.8 | Auto-accepted | Accepted, wrong value | Same value, other format | Caught (review/rejected) | Review burden | Missing | Warning recall | Accepted accuracy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| amount | 730 | 74.0% | 83.4% | 496 | 1 | 1 | 113 | 114 | 6 | 99.1% | 99.80% |
| bl_number | 99 | 79.8% | 87.9% | 73 | 0 | 0 | 9 | 14 | 3 | 100.0% | 100.00% |
| cbm | 1,081 | 86.5% | 91.2% | 827 | 15 | 0 | 61 | 174 | 19 | 80.3% | 98.19% |
| container_number | 99 | 86.9% | 93.9% | 78 | 0 | 1 | 3 | 15 | 2 | 100.0% | 100.00% |
| currency | 198 | 89.9% | 96.0% | 162 | 0 | 0 | 5 | 28 | 3 | 100.0% | 100.00% |
| gross_weight | 1,154 | 86.7% | 93.4% | 879 | 0 | 6 | 64 | 200 | 6 | 100.0% | 100.00% |
| hs_code | 377 | 75.9% | 82.0% | 291 | 0 | 63 | 5 | 56 | 0 | 100.0% | 100.00% |
| iban | 88 | 53.4% | 56.8% | 42 | 0 | 3 | 35 | 8 | 0 | 100.0% | 100.00% |
| invoice_number | 220 | 85.5% | 95.9% | 177 | 0 | 0 | 9 | 34 | 0 | 100.0% | 100.00% |
| item_code | 376 | 80.0% | 89.6% | 269 | 0 | 0 | 39 | 68 | 0 | 100.0% | 100.00% |
| net_weight | 704 | 85.2% | 92.5% | 527 | 0 | 5 | 48 | 124 | 0 | 100.0% | 100.00% |
| package_count | 1,145 | 92.0% | 96.0% | 906 | 0 | 16 | 12 | 200 | 18 | 100.0% | 100.00% |
| po_number | 286 | 86.4% | 96.5% | 225 | 0 | 0 | 10 | 51 | 0 | 100.0% | 100.00% |
| quantity | 1,307 | 88.9% | 94.0% | 992 | 1 | 16 | 47 | 237 | 15 | 97.9% | 99.90% |
| seal_number | 99 | 90.9% | 97.0% | 81 | 0 | 0 | 2 | 15 | 1 | 100.0% | 100.00% |
| shipped_on_board_date | 99 | 95.0% | 99.0% | 80 | 0 | 0 | 1 | 18 | 0 | 100.0% | 100.00% |
| supplier_tax_id | 77 | 92.2% | 100.0% | 63 | 0 | 0 | 0 | 14 | 0 | n/a | 100.00% |
| swift | 55 | 96.4% | 100.0% | 45 | 0 | 0 | 0 | 10 | 0 | n/a | 100.00% |
| total_value | 197 | 85.8% | 89.3% | 144 | 0 | 0 | 21 | 32 | 0 | 100.0% | 100.00% |
| unit_price | 764 | 80.5% | 86.7% | 527 | 0 | 0 | 100 | 135 | 2 | 100.0% | 100.00% |

`Same value, other format`: the transcription differs from the print but the extracted canonical value is the printed
value (mostly HS codes printed `8911.46.92` and read `8911 46 92`). `Review burden`: correct values sent to review.

## 5. By document type and by image condition (held-out)

| doc type | pages | CER v0.7 | CER v0.8 | Box F1 v0.7 | Box F1 v0.8 | Critical exact v0.7 | Critical exact v0.8 | Silent errors v0.8 | Warning recall v0.8 | Auto-accept v0.8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bill_of_lading | 130 | 2.52% | 1.20% | 0.889 | 0.971 | 88.8% | 93.9% | 10 | 89.2% | 78.8% |
| commercial_invoice | 99 | 2.43% | 0.82% | 0.750 | 0.917 | 82.7% | 89.1% | 2 | 98.9% | 73.0% |
| packing_list | 99 | 2.84% | 0.89% | 0.698 | 0.895 | 86.8% | 93.0% | 5 | 96.9% | 75.4% |
| purchase_order | 99 | 2.73% | 1.04% | 0.683 | 0.885 | 81.3% | 88.7% | 0 | 100.0% | 73.4% |

| condition | pages | CER v0.7 | CER v0.8 | Box F1 v0.7 | Box F1 v0.8 | Critical exact v0.7 | Critical exact v0.8 | Silent errors v0.8 | Warning recall v0.8 | Auto-accept v0.8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| blur | 39 | 15.69% | 4.28% | 0.678 | 0.781 | 31.2% | 72.2% | 0 | 100.0% | 0.0% |
| clean | 39 | 0.58% | 0.58% | 0.766 | 0.935 | 93.8% | 93.8% | 1 | 97.8% | 94.2% |
| crop_edge | 39 | 1.41% | 0.84% | 0.785 | 0.929 | 94.2% | 94.6% | 1 | 96.8% | 95.6% |
| low_res | 39 | 0.58% | 0.58% | 0.765 | 0.934 | 95.8% | 95.8% | 4 | 85.2% | 92.7% |
| noise_jpeg | 39 | 0.66% | 0.66% | 0.767 | 0.935 | 93.0% | 93.0% | 2 | 95.7% | 91.4% |
| photo | 39 | 6.33% | 1.06% | 0.701 | 0.904 | 62.9% | 87.9% | 0 | 100.0% | 0.0% |
| rot180 | 39 | 0.58% | 0.58% | 0.766 | 0.935 | 93.8% | 93.8% | 1 | 97.8% | 94.2% |
| rot90 | 39 | 0.58% | 0.58% | 0.766 | 0.935 | 93.8% | 93.8% | 1 | 97.8% | 94.2% |
| shadow_low_contrast | 39 | 0.61% | 0.61% | 0.767 | 0.935 | 94.0% | 94.0% | 2 | 95.5% | 87.2% |
| skew | 39 | 0.53% | 0.53% | 0.761 | 0.932 | 93.6% | 93.6% | 3 | 93.3% | 93.6% |
| stamp | 37 | 1.15% | 0.65% | 0.792 | 0.922 | 93.3% | 93.7% | 2 | 95.0% | 90.5% |

## 6. Error analysis (held-out, v0.8)

### Remaining critical-value errors by kind and image condition

| condition | total | separator lost or changed | digits or letters misread | look-alike only (O/0, I/1, ...) | space added or removed | truncated | no OCR line covers the value |
|---|---:|---:|---:|---:|---:|---:|---:|
| blur | 239 | 87 | 59 | 4 | 29 | 6 | 54 |
| photo | 104 | 47 | 31 | 3 | 10 | 2 | 11 |
| noise_jpeg | 60 | 19 | 10 | 1 | 29 | 0 | 1 |
| skew | 55 | 24 | 2 | 1 | 27 | 0 | 1 |
| clean | 53 | 12 | 0 | 3 | 37 | 0 | 1 |
| rot90 | 53 | 12 | 0 | 3 | 37 | 0 | 1 |
| rot180 | 53 | 12 | 0 | 3 | 37 | 0 | 1 |
| shadow_low_contrast | 52 | 13 | 4 | 3 | 31 | 0 | 1 |
| stamp | 43 | 11 | 2 | 3 | 26 | 0 | 1 |
| crop_edge | 39 | 10 | 2 | 3 | 23 | 0 | 1 |
| low_res | 36 | 18 | 2 | 2 | 11 | 1 | 2 |
| **all** | **787** | **265** | **112** | **29** | **297** | **9** | **75** |

What happened to them (review decision, convention known):

| kind | accepted | accepted (same value) | missing | needs_review | needs_review (same value) | rejected |
|---|---:|---:|---:|---:|---:|---:|
| separator lost or changed | 15 | 46 | 0 | 83 | 60 | 61 |
| digits or letters misread | 2 | 0 | 0 | 47 | 1 | 62 |
| look-alike only (O/0, I/1, ...) | 0 | 0 | 0 | 28 | 0 | 1 |
| space added or removed | 0 | 0 | 0 | 205 | 4 | 88 |
| truncated | 0 | 0 | 0 | 2 | 0 | 7 |
| no OCR line covers the value | 0 | 0 | 75 | 0 | 0 | 0 |

### Wrong critical values that were auto-accepted (17)

| condition | document type | field | printed | OCR |
|---|---|---|---|---|
| shadow_low_contrast | commercial_invoice | quantity#2 | `7,520` | `7,920` |
| skew | commercial_invoice | amount#5 | `6,569.84` | `6,969.84` |
| low_res | packing_list | cbm#0 | `1.54` | `154` |
| low_res | packing_list | cbm#2 | `1.61` | `161` |
| skew | packing_list | cbm#0 | `1.54` | `154` |
| noise_jpeg | packing_list | cbm#2 | `1.61` | `161` |
| stamp | packing_list | cbm#5 | `4.11` | `411` |
| low_res | bill_of_lading | cbm#1 | `11.62` | `1162` |
| clean | bill_of_lading | cbm#0 | `1.68` | `168` |
| low_res | bill_of_lading | cbm#0 | `1.68` | `168` |
| skew | bill_of_lading | cbm#0 | `1.68` | `168` |
| rot90 | bill_of_lading | cbm#0 | `1.68` | `168` |
| rot180 | bill_of_lading | cbm#0 | `1.68` | `168` |
| noise_jpeg | bill_of_lading | cbm#0 | `1.68` | `168` |
| shadow_low_contrast | bill_of_lading | cbm#0 | `1.68` | `168` |
| stamp | bill_of_lading | cbm#0 | `1.68` | `168` |
| crop_edge | bill_of_lading | cbm#0 | `1.68` | `168` |

### Wrong lines without a low_confidence flag, by condition

| condition | wrong lines | not flagged |
|---|---:|---:|
| blur | 310 | 100 |
| photo | 137 | 78 |
| skew | 62 | 48 |
| clean | 64 | 36 |
| rot90 | 64 | 36 |
| rot180 | 64 | 36 |
| crop_edge | 56 | 35 |
| noise_jpeg | 73 | 32 |
| shadow_low_contrast | 63 | 28 |
| stamp | 59 | 27 |
| low_res | 52 | 21 |

### Processing time

```
{
 "seconds_per_page": {
  "median": 2.56,
  "p95": 5.11
 },
 "peak_rss_mb": 258.0
}
```

**Reading the error tables.**
- **Lost decimal point in a volume (`1.54` → `154`).** This is 15 of the 17 silent errors. A volume without decimals
  is a well-formed number, so neither the format check nor the line confidence objects. The fix needs
  document-level context that the OCR line does not have. Two options: the NLP side passes `decimals=2` for
  measures when the document's other volumes have two decimals, or a new text-shape check flags a number without
  decimals in a column whose other numbers have them. Neither has been built or tested. The 15 cases come from 5
  printed values; `1.68` on one bill of lading fails in 9 of its 11 image conditions (the other two are blurry
  pages, sent to review). That is a systematic failure for that print, not random noise, which is why the intervals
  resample whole documents.
- **Space errors** (297) are the most common error on the held-out set. 282 of them come from layout family 5, whose
  print spacing Tesseract reads as an extra or a missing space. Most are caught, either as `needs_review` or as the
  same value.
- **Blur and photo** still hold 44% of the remaining critical errors. None of them is auto-accepted: every critical
  value on a blurry page goes to review (page flag `blurry`). 65 of them have no OCR line at all and reach the
  consumer as missing.

## 7. Other measurements (held-out, v0.8)

- Page status: 429/429 pages returned the expected status. No page failed. The unsupported-document rate was 0% on
  this set, which contains no unsupported documents; corrupt and blank pages are tested in the dev seeded cases.
- Time per page: median 2.56 s, p95 5.11 s (blurry pages get two extra passes). Peak memory 258 MB. Measured on a
  loaded 2-core container.
- Reading order: 99.97% of consecutive string pairs come in order.
