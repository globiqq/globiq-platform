# Development split (layout families 1-3) — used for tuning

**Data:** synthetic documents generated for this evaluation (truth exact by construction, not manually verified real-world truth). Results describe behaviour under controlled damage, not performance on real scans.

Documents: 396 · pages: 429 · fields scored: 22022 (readable values: 14250) · engine: Tesseract 5.3.4 `eng` (fast model), psm 11, acceptance threshold 80.0

## Overall

| Metric | Value |
|---|---|
| Field accuracy (raw text exact) | 97.1% |
| Precision of extracted values | 100.0% |
| Recall | 97.1% |
| F1 | 98.5% |
| **Silent errors** (wrong value reported as extracted) | 7 of 13844 (0.1%) |
| Field-state accuracy | 97.6% |
| Abstention (readable value held back as ambiguous/unreadable) | 2.4% (justified 97, unnecessary 251) |
| Missed readable values | 139 |
| Evidence box IoU ≥ 0.5 (correct values) | 100.0% |
| Page CER / WER (reading order) | 3.0% / 3.5% |
| Table item rows (truth / predicted) | 1793 / 1800 |
| Seconds per page (median / p95), 2 CPU cores | 2.84 / 3.32 |
| Peak memory per worker | 356.8 MB |

## By condition

| Condition | Field acc. | Silent errors | State acc. | Abstention | CER |
|---|---|---|---|---|---|
| blur | 96.1% | 0 / 1262 | 97.5% | 1.8% | 1.5% |
| clean | 97.4% | 1 / 1280 | 98.4% | 2.4% | 2.3% |
| crop_edge | 97.0% | 1 / 1196 | 94.4% | 2.4% | 3.6% |
| low_res | 97.6% | 0 / 1281 | 98.4% | 2.2% | 2.5% |
| noise_jpeg | 96.0% | 1 / 1262 | 97.5% | 3.4% | 2.1% |
| pdf_text | 99.5% | 0 / 1307 | 99.7% | 0.5% | 4.6% |
| rot180 | 97.5% | 1 / 1281 | 98.4% | 2.3% | 2.2% |
| rot90 | 97.4% | 1 / 1280 | 98.4% | 2.4% | 2.3% |
| shadow_low_contrast | 96.0% | 1 / 1262 | 97.5% | 3.7% | 2.6% |
| skew | 97.0% | 0 / 1274 | 98.0% | 2.7% | 2.3% |
| stamp | 96.4% | 1 / 1159 | 96.1% | 3.2% | 6.6% |

## By document type

| Type | Field acc. | Silent errors | State acc. | Abstention |
|---|---|---|---|---|
| bill_of_lading | 96.8% | 1 / 2935 | 97.7% | 2.5% |
| commercial_invoice | 95.8% | 6 / 3454 | 97.3% | 3.4% |
| packing_list | 97.8% | 0 / 3632 | 97.8% | 2.0% |
| purchase_order | 97.8% | 0 / 3823 | 97.8% | 1.9% |

## By field

| Field | Scored | Field acc. | Precision | Recall | Silent errors | State acc. |
|---|---|---|---|---|---|---|
| amount | 968 | 98.8% | 99.4% | 98.8% | 6 | 95.3% |
| bl_number | 396 | 93.9% | 100.0% | 93.9% | 0 | 98.5% |
| buyer_name | 396 | 100.0% | 100.0% | 100.0% | 0 | 100.0% |
| buyer_tax_id | 396 | — | — | — | 0 | 100.0% |
| carrier | 396 | 100.0% | 100.0% | 100.0% | 0 | 100.0% |
| cbm | 1221 | 98.6% | 99.9% | 98.6% | 1 | 95.8% |
| consignee | 396 | 100.0% | 100.0% | 100.0% | 0 | 100.0% |
| container_number | 396 | 96.0% | 100.0% | 96.0% | 0 | 99.0% |
| currency | 396 | 100.0% | 100.0% | 100.0% | 0 | 100.0% |
| destination | 396 | 100.0% | 100.0% | 100.0% | 0 | 100.0% |
| discount | 396 | — | — | — | 0 | 100.0% |
| gross_weight | 1221 | 99.0% | 100.0% | 99.0% | 0 | 98.0% |
| hs_code | 737 | 99.8% | 100.0% | 99.8% | 0 | 99.9% |
| iban | 396 | 47.5% | 100.0% | 47.5% | 0 | 94.7% |
| incoterms | 396 | 99.6% | 100.0% | 99.6% | 0 | 99.8% |
| invoice_number | 396 | 100.0% | 100.0% | 100.0% | 0 | 100.0% |
| item_code | 440 | 98.0% | 100.0% | 98.0% | 0 | 98.0% |
| item_description | 1793 | 91.2% | 100.0% | 91.2% | 0 | 91.1% |
| net_weight | 803 | 100.0% | 100.0% | 100.0% | 0 | 99.8% |
| package_count | 1221 | 96.9% | 100.0% | 96.9% | 0 | 97.1% |
| package_type | 396 | 97.8% | 100.0% | 97.8% | 0 | 97.7% |
| payment_terms | 396 | 100.0% | 100.0% | 100.0% | 0 | 100.0% |
| po_number | 396 | 100.0% | 100.0% | 100.0% | 0 | 100.0% |
| port_of_discharge | 396 | 100.0% | 100.0% | 100.0% | 0 | 100.0% |
| port_of_loading | 396 | 99.6% | 100.0% | 99.6% | 0 | 99.8% |
| quantity | 1474 | 97.3% | 100.0% | 97.3% | 0 | 97.5% |
| seal_number | 396 | 73.7% | 100.0% | 73.7% | 0 | 93.4% |
| shipped_on_board_date | 396 | 100.0% | 100.0% | 100.0% | 0 | 100.0% |
| supplier_name | 396 | 100.0% | 100.0% | 100.0% | 0 | 100.0% |
| supplier_tax_id | 396 | 100.0% | 100.0% | 100.0% | 0 | 100.0% |
| swift | 396 | 98.0% | 100.0% | 98.0% | 0 | 99.8% |
| total_value | 396 | 100.0% | 100.0% | 100.0% | 0 | 98.5% |
| unit_price | 1166 | 99.4% | 100.0% | 99.4% | 0 | 99.5% |
| uom | 1474 | 94.7% | 100.0% | 94.7% | 0 | 95.0% |
| vessel | 396 | 99.0% | 100.0% | 99.0% | 0 | 99.8% |

## Field-state confusion (rows: truth, columns: reported)

| truth \ reported | extracted | ambiguous | unreadable | not_present | not_applicable | not_processed | missing |
|---|---|---|---|---|---|---|---|
| extracted | 13844 | 273 | 155 | 0 | 0 | 32 | 139 |
| not_present | 0 | 0 | 0 | 3001 | 0 | 1212 | 0 |
| not_applicable | 0 | 0 | 0 | 0 | 3366 | 0 | 0 |

Truth `extracted` includes values deliberately damaged (stamp, crop) whose acceptable states are `unreadable`/`ambiguous`; state accuracy counts those as correct.

## What the engine score meant

| Score band | Values | Value correct |
|---|---|---|
| 0-50 | 62 | 32.3% |
| 50-70 | 87 | 82.8% |
| 70-80 | 132 | 85.6% |
| 80-90 | 405 | 98.5% |
| 90-95 | 2491 | 99.1% |
| 95-100 | 9702 | 100.0% |

## Threshold trade-off (replayed)

| Threshold | Extracted | Silent errors | Silent-error rate | Held back | Recall |
|---|---|---|---|---|---|
| 50 | 14028 | 13 | 0.1% | 231 | 98.4% |
| 60 | 14017 | 12 | 0.1% | 242 | 98.3% |
| 70 | 13957 | 10 | 0.1% | 302 | 97.9% |
| 75 | 13900 | 8 | 0.1% | 359 | 97.5% |
| 80 | 13844 | 7 | 0.1% | 415 | 97.1% |
| 85 | 13733 | 6 | 0.0% | 526 | 96.3% |
| 90 | 13447 | 6 | 0.0% | 812 | 94.3% |
| 95 | 10990 | 0 | 0.0% | 3269 | 77.1% |

## Seeded special cases (non-correct outcomes only)

- `commercial_invoice_f1_s1_long_table|clean`: item_description#2=abstain_unnecessary, uom#3=missed, quantity#5=abstain_unnecessary, item_description#9=abstain_unnecessary, quantity#12=abstain_justified, unit_price#16=abstain_justified, amount#17=abstain_justified, amount#20=abstain_justified, uom#22=missed, uom#28=missed, item_description#29=abstain_unnecessary, quantity#30=abstain_justified, quantity#34=abstain_justified, quantity#36=abstain_unnecessary, iban=abstain_unnecessary
- `commercial_invoice_f1_s1_long_table|mixed_pdf`: uom#28=missed, item_description#29=abstain_unnecessary, quantity#30=abstain_justified, quantity#34=abstain_justified, quantity#36=abstain_unnecessary, iban=abstain_unnecessary
- `commercial_invoice_f1_s1_lookalike_codes|clean`: invoice_number=abstain_unnecessary, item_description#0=abstain_unnecessary
- `packing_list_f1_s1_between_labels|clean`: uom#0=missed
- `purchase_order_f1_s1_blank_value|clean`: all correct
- `commercial_invoice_f1_s1_injection_text|clean`: all correct
- `commercial_invoice_f2_s1_long_table|clean`: quantity#12=abstain_unnecessary, uom#13=abstain_unnecessary, uom#15=abstain_justified, uom#20=missed, uom#24=abstain_justified, quantity#31=abstain_justified, uom#31=abstain_unnecessary
- `commercial_invoice_f2_s1_long_table|mixed_pdf`: amount#8=abstain_unnecessary, quantity#12=abstain_unnecessary, uom#13=abstain_unnecessary, uom#15=abstain_justified, uom#20=missed, uom#24=abstain_justified, quantity#31=abstain_justified, uom#31=abstain_unnecessary
- `commercial_invoice_f2_s1_lookalike_codes|clean`: swift=abstain_unnecessary
- `packing_list_f2_s1_between_labels|clean`: net_weight#0=abstain_justified
- `purchase_order_f2_s1_blank_value|clean`: uom#1=abstain_unnecessary, uom#2=abstain_unnecessary, quantity#3=abstain_justified
- `commercial_invoice_f2_s1_injection_text|clean`: all correct
- `commercial_invoice_f3_s1_long_table|clean`: unit_price#3=abstain_unnecessary, item_description#7=abstain_unnecessary, uom#9=missed, quantity#10=abstain_unnecessary, item_description#15=abstain_unnecessary, unit_price#28=abstain_justified, item_description#33=abstain_unnecessary, quantity#34=abstain_unnecessary, item_description#35=abstain_unnecessary
- `commercial_invoice_f3_s1_long_table|mixed_pdf`: unit_price#28=abstain_justified, item_description#33=abstain_unnecessary, quantity#34=abstain_unnecessary, item_description#35=abstain_unnecessary
- `commercial_invoice_f3_s1_lookalike_codes|clean`: invoice_number=abstain_unnecessary, item_description#1=abstain_unnecessary, item_description#2=abstain_justified
- `packing_list_f3_s1_between_labels|clean`: item_description#0=abstain_unnecessary, item_description#2=abstain_justified, package_count#2=missed, package_count#3=missed
- `purchase_order_f3_s1_blank_value|clean`: all correct
- `commercial_invoice_f3_s1_injection_text|clean`: all correct
