# Fresh held-out split (layout family 6) — never used for tuning

**Data:** synthetic documents generated for this evaluation (truth exact by construction, not manually verified real-world truth). Results describe behaviour under controlled damage, not performance on real scans.

Documents: 132 · pages: 132 · fields scored: 6985 (readable values: 4432) · engine: Tesseract 5.3.4 `eng` (fast model), psm 11, acceptance threshold 80.0

## Overall

| Metric | Value |
|---|---|
| Field accuracy (raw text exact) | 92.6% |
| Precision of extracted values | 99.5% |
| Recall | 92.6% |
| F1 | 96.0% |
| **Silent errors** (wrong value reported as extracted) | 19 of 4125 (0.5%) |
| Field-state accuracy | 95.0% |
| Abstention (readable value held back as ambiguous/unreadable) | 4.8% (justified 93, unnecessary 119) |
| Missed readable values | 108 |
| Evidence box IoU ≥ 0.5 (correct values) | 100.0% |
| Page CER / WER (reading order) | 2.5% / 3.7% |
| Table item rows (truth / predicted) | 528 / 531 |
| Seconds per page (median / p95), 2 CPU cores | 2.73 / 3.13 |
| Peak memory per worker | 378.8 MB |

## By condition

| Condition | Field acc. | Silent errors | State acc. | Abstention | CER |
|---|---|---|---|---|---|
| blur | 92.7% | 1 / 379 | 95.4% | 4.7% | 2.4% |
| clean | 91.4% | 2 / 375 | 94.8% | 5.1% | 1.6% |
| crop_edge | 91.2% | 2 / 365 | 93.2% | 5.3% | 1.9% |
| low_res | 97.1% | 2 / 398 | 98.4% | 2.5% | 1.5% |
| noise_jpeg | 90.9% | 1 / 372 | 94.3% | 5.9% | 1.7% |
| pdf_text | 98.0% | 0 / 400 | 98.7% | 2.0% | 4.5% |
| rot180 | 91.4% | 2 / 375 | 94.8% | 5.1% | 1.6% |
| rot90 | 91.4% | 2 / 375 | 94.8% | 5.1% | 1.6% |
| shadow_low_contrast | 90.9% | 2 / 373 | 94.5% | 5.6% | 1.5% |
| skew | 94.6% | 3 / 389 | 97.0% | 4.7% | 0.9% |
| stamp | 88.9% | 2 / 324 | 89.3% | 6.9% | 7.9% |

## By document type

| Type | Field acc. | Silent errors | State acc. | Abstention |
|---|---|---|---|---|
| bill_of_lading | 92.0% | 9 / 838 | 95.1% | 7.0% |
| commercial_invoice | 88.2% | 0 / 979 | 92.1% | 3.9% |
| packing_list | 93.2% | 0 / 1085 | 95.2% | 6.7% |
| purchase_order | 96.5% | 10 / 1223 | 97.5% | 2.2% |

## By field

| Field | Scored | Field acc. | Precision | Recall | Silent errors | State acc. |
|---|---|---|---|---|---|---|
| amount | 297 | 96.5% | 97.2% | 96.5% | 8 | 96.0% |
| bl_number | 132 | 69.7% | 95.8% | 69.7% | 1 | 93.2% |
| buyer_name | 132 | 100.0% | 100.0% | 100.0% | 0 | 100.0% |
| buyer_tax_id | 132 | — | — | — | 0 | 100.0% |
| carrier | 132 | 100.0% | 100.0% | 100.0% | 0 | 100.0% |
| cbm | 363 | 96.9% | 100.0% | 96.9% | 0 | 95.9% |
| consignee | 132 | 100.0% | 100.0% | 100.0% | 0 | 100.0% |
| container_number | 132 | 69.7% | 100.0% | 69.7% | 0 | 92.4% |
| currency | 132 | 97.0% | 100.0% | 97.0% | 0 | 98.5% |
| destination | 132 | 98.2% | 100.0% | 98.2% | 0 | 99.2% |
| discount | 132 | — | — | — | 0 | 100.0% |
| gross_weight | 363 | 97.8% | 100.0% | 97.8% | 0 | 96.1% |
| hs_code | 242 | 100.0% | 100.0% | 100.0% | 0 | 100.0% |
| iban | 132 | 100.0% | 100.0% | 100.0% | 0 | 100.0% |
| incoterms | 132 | 100.0% | 100.0% | 100.0% | 0 | 100.0% |
| invoice_number | 132 | 100.0% | 100.0% | 100.0% | 0 | 100.0% |
| item_code | 143 | 98.6% | 100.0% | 98.6% | 0 | 98.6% |
| item_description | 528 | 96.9% | 100.0% | 96.9% | 0 | 96.4% |
| net_weight | 253 | 92.4% | 100.0% | 92.4% | 0 | 94.1% |
| package_count | 363 | 86.7% | 100.0% | 86.7% | 0 | 89.0% |
| package_type | 132 | 100.0% | 100.0% | 100.0% | 0 | 95.5% |
| payment_terms | 132 | 98.2% | 100.0% | 98.2% | 0 | 99.2% |
| po_number | 132 | 100.0% | 100.0% | 100.0% | 0 | 100.0% |
| port_of_discharge | 132 | 100.0% | 100.0% | 100.0% | 0 | 100.0% |
| port_of_loading | 132 | 100.0% | 100.0% | 100.0% | 0 | 100.0% |
| quantity | 451 | 93.1% | 99.5% | 93.1% | 2 | 94.0% |
| seal_number | 132 | 21.2% | 100.0% | 21.2% | 0 | 80.3% |
| shipped_on_board_date | 132 | 100.0% | 100.0% | 100.0% | 0 | 100.0% |
| supplier_name | 132 | 94.3% | 100.0% | 94.3% | 0 | 96.2% |
| supplier_tax_id | 132 | 95.5% | 100.0% | 95.5% | 0 | 99.2% |
| swift | 132 | 100.0% | 100.0% | 100.0% | 0 | 100.0% |
| total_value | 132 | 100.0% | 100.0% | 100.0% | 0 | 96.2% |
| unit_price | 363 | 80.8% | 100.0% | 80.8% | 0 | 84.3% |
| uom | 451 | 81.6% | 100.0% | 81.6% | 0 | 82.9% |
| vessel | 132 | 66.7% | 73.3% | 66.7% | 8 | 97.7% |

## Field-state confusion (rows: truth, columns: reported)

| truth \ reported | extracted | ambiguous | unreadable | not_present | not_applicable | not_processed | missing |
|---|---|---|---|---|---|---|---|
| extracted | 4125 | 82 | 146 | 0 | 0 | 27 | 108 |
| not_present | 0 | 0 | 0 | 990 | 0 | 385 | 0 |
| not_applicable | 0 | 0 | 0 | 0 | 1122 | 0 | 0 |

Truth `extracted` includes values deliberately damaged (stamp, crop) whose acceptable states are `unreadable`/`ambiguous`; state accuracy counts those as correct.

## What the engine score meant

| Score band | Values | Value correct |
|---|---|---|
| 0-50 | 58 | 37.9% |
| 50-70 | 53 | 54.7% |
| 70-80 | 52 | 84.6% |
| 80-90 | 206 | 83.5% |
| 90-95 | 910 | 99.2% |
| 95-100 | 2650 | 99.9% |

## Threshold trade-off (replayed)

| Threshold | Extracted | Silent errors | Silent-error rate | Held back | Recall |
|---|---|---|---|---|---|
| 50 | 4197 | 24 | 0.6% | 151 | 94.2% |
| 60 | 4193 | 22 | 0.5% | 155 | 94.1% |
| 70 | 4170 | 21 | 0.5% | 178 | 93.6% |
| 75 | 4149 | 21 | 0.5% | 199 | 93.1% |
| 80 | 4125 | 19 | 0.5% | 223 | 92.6% |
| 85 | 4069 | 19 | 0.5% | 279 | 91.4% |
| 90 | 3943 | 7 | 0.2% | 405 | 88.8% |
| 95 | 3037 | 1 | 0.0% | 1311 | 68.5% |

## Seeded special cases (non-correct outcomes only)

- `commercial_invoice_f6_s1_long_table|clean`: item_description#0=abstain_unnecessary, quantity#0=wrong_extracted, quantity#4=abstain_justified, unit_price#4=abstain_unnecessary, amount#7=abstain_justified, quantity#8=abstain_justified, uom#12=abstain_unnecessary, item_description#15=abstain_unnecessary, quantity#18=abstain_justified, uom#19=abstain_justified, item_description#20=abstain_justified, quantity#23=abstain_unnecessary, quantity#25=wrong_extracted, quantity#28=abstain_justified, uom#28=missed, amount#28=abstain_unnecessary, item_description#32=abstain_unnecessary, uom#36=missed, iban=abstain_justified
- `commercial_invoice_f6_s1_long_table|mixed_pdf`: quantity#0=abstain_unnecessary, quantity#4=abstain_unnecessary, quantity#8=abstain_unnecessary, quantity#18=abstain_unnecessary, uom#19=abstain_unnecessary, quantity#23=abstain_unnecessary, quantity#25=wrong_extracted, quantity#28=abstain_justified, uom#28=missed, amount#28=abstain_unnecessary, item_description#32=abstain_unnecessary, uom#36=missed, iban=abstain_justified
- `commercial_invoice_f6_s1_lookalike_codes|clean`: invoice_number=wrong_extracted, item_description#1=abstain_unnecessary, quantity#2=abstain_justified
- `packing_list_f6_s1_between_labels|clean`: item_description#0=abstain_unnecessary, quantity#2=wrong_extracted
- `purchase_order_f6_s1_blank_value|clean`: supplier_name=abstain_unnecessary
- `commercial_invoice_f6_s1_injection_text|clean`: amount#2=abstain_justified
