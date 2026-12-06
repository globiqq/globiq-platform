# Comparison: v0.9 (saved responses) vs v1.0 (fresh OCR)

> **SYNTHETIC DATASET: at least one run used generated documents. This comparison checks the tooling; it is not real-world evidence.**

- v0.9 (saved responses): commit `84d9c4099d86e2f0d1dfb745644580a910dd636c`, run `v0.9-saved-responses`, 2026-11-28T12:59:00+00:00
- v1.0 (fresh OCR): commit `84d9c4099d86e2f0d1dfb745644580a910dd636c`, run `v1.0-fresh-ocr`, 2026-11-28T12:59:22+00:00

## OCR transcription (what was read)

| Metric | v0.9 (saved responses) | v1.0 (fresh OCR) | Difference |
|---|---:|---:|---:|
| CER | 1.20% | 1.20% | 0 |
| WER (normalized) | 2.49% | 2.49% | 0 |
| Exact lines | 98.23% | 98.23% | 0 |
| Box precision | 98.13% | 98.13% | 0 |
| Box recall | 97.98% | 97.98% | 0 |
| Box F1 | 0.981 | 0.981 | 0 |
| Reading order | 99.98% | 99.98% | 0 |
| Critical exact | 98.61% | 98.61% | 0 |
| Critical values missing | 9 | 9 | 0 |
| Exact: amount | 100.00% | 100.00% | 0 |
| Exact: bl_number | 100.00% | 100.00% | 0 |
| Exact: buyer_name | 96.97% | 96.97% | 0 |
| Exact: carrier | 100.00% | 100.00% | 0 |
| Exact: cbm | 98.74% | 98.74% | 0 |
| Exact: consignee | 96.97% | 96.97% | 0 |
| Exact: container_number | 100.00% | 100.00% | 0 |
| Exact: currency | 100.00% | 100.00% | 0 |
| Exact: destination | 100.00% | 100.00% | 0 |
| Exact: gross_weight | 97.56% | 97.56% | 0 |
| Exact: hs_code | 98.40% | 98.40% | 0 |
| Exact: iban | 100.00% | 100.00% | 0 |
| Exact: incoterms | 100.00% | 100.00% | 0 |
| Exact: invoice_number | 100.00% | 100.00% | 0 |
| Exact: item_code | 100.00% | 100.00% | 0 |
| Exact: item_description | 94.86% | 94.86% | 0 |
| Exact: net_weight | 100.00% | 100.00% | 0 |
| Exact: package_count | 94.56% | 94.56% | 0 |
| Exact: package_type | 100.00% | 100.00% | 0 |
| Exact: payment_terms | 100.00% | 100.00% | 0 |
| Exact: po_number | 100.00% | 100.00% | 0 |
| Exact: port_of_discharge | 100.00% | 100.00% | 0 |
| Exact: port_of_loading | 100.00% | 100.00% | 0 |
| Exact: quantity | 97.87% | 97.87% | 0 |
| Exact: seal_number | 93.94% | 93.94% | 0 |
| Exact: shipped_on_board_date | 100.00% | 100.00% | 0 |
| Exact: supplier_name | 97.73% | 97.73% | 0 |
| Exact: supplier_tax_id | 100.00% | 100.00% | 0 |
| Exact: swift | 100.00% | 100.00% | 0 |
| Exact: total_value | 100.00% | 100.00% | 0 |
| Exact: unit_price | 97.69% | 97.69% | 0 |
| Exact: uom | 94.41% | 94.41% | 0 |
| Exact: vessel | 100.00% | 100.00% | 0 |

## Validation and review (what was done with it)

| Metric | v0.9 (saved responses) | v1.0 (fresh OCR) | Difference |
|---|---:|---:|---:|
| Warning recall | 100.00% | 100.00% | 0 |
| Warning precision | 3.88% | 3.88% | 0 |
| Silent critical errors | 0 | 0 | 0 |
| Correct values sent to review | 421 | 421 | 0 |
| Documents needing review | 43.18% | 43.18% | 0 |
| Critical fields needing review | 19.57% | 19.57% | 0 |
| Unreadable values accepted | 12 | 12 | 0 |

Values whose OCR reading changed: 0

