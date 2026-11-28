# Real-document evaluation — run `synthetic-responses` (dev)

> **SYNTHETIC DATASET: generated documents in the real-document format, used only to check the evaluation tooling. These numbers are not real-world evidence.**

Results on the documents listed in this dataset only. They describe this dataset, not documents unlike it.

## Run record

|  |  |
|---|---|
| run_id | synthetic-responses |
| split | dev |
| dataset_source | synthetic |
| git_commit | `84d9c4099d86e2f0d1dfb745644580a910dd636c` |
| language_hint_sent | False |
| git_dirty | False |
| dataset_name | SYNTHETIC-ocr-dev |
| dataset_version | 0.1 |
| manifest_sha256 | `94dbd041c4e4bf2743521406687965cc31e404a0ec2fe814180fbc99b92d1540` |
| ground_truth_sha256 | `48cef26a069735fd97e6ffed1d879ca49e63fffc71e5a93af27042f9d3f65c70` |
| evaluated_at | 2026-11-28T12:56:50+00:00 |
| bootstrap_seed | 20261128 |
| bootstrap_resamples | 1000 |
| tesseract | 5.3.4 |
| python | 3.13.18 |
| platform | Linux-6.18.44-fc-v880-x86_64-with-glibc2.39 |
| predictions_reused_from | import-synthetic |

Configuration: `{"accept_word_conf": 80.0, "text_shape_checks": true, "line_gap_split": 1.2, "sharpen_blurry": true, "fill_from_other_passes": true, "fill_min_confident_chars": 3, "fill_require_agreement": false, "sharpen_gate": false}`

## Data

|  |  |
|---|---|
| documents scored | 396 |
| documents skipped | 0 |
| visible critical values | 7016 |
| ambiguous values (not scored) | 0 |
| unreadable values | 279 |
| fields not present | 4213 |

## Text metrics

|  |  |
|---|---|
| pages with line annotations | 428 |
| CER | 1.21% (3,120/258,473) [1.2–1.2%] |
| WER (normalized) | 2.70% (1,145/42,333) [2.5–2.9%] |
| exact lines | 98.14% (18,953/19,312) [97.9–98.3%] |
| box precision | 98.05% (19,201/19,583) [97.9–98.2%] |
| box recall | 98.16% (19,201/19,560) [98.0–98.3%] |
| box F1 | 0.9811 |
| reading order | 99.99% (18,883/18,885) [100.0–100.0%] |

## Critical fields

|  |  |
|---|---|
| critical exact | 98.32% (6,898/7,016) [98.0–98.6%] — document bootstrap [97.9–98.7%] |
| missing (no OCR line over the value) | 26 |
| warning recall (wrong values not accepted) | 100.00% (78/78) [95.3–100.0%] |
| warning precision (wrong among values sent to review) | 5.71% (78/1,366) [4.6–7.1%] |
| **silent critical errors** (wrong value accepted) | **0** |
| correct values sent to review | 1288 |
| accuracy of accepted values | 100.00% (5,624/5,624) [99.9–100.0%] |
| unreadable values where OCR returned text / accepted | 155 / 35 |

## Per field

|  | visible values | exact | missing | wrong & accepted | wrong & caught | correct sent to review | warning recall |
|---|---|---|---|---|---|---|---|
| amount | 906 | 99.89% (905/906) [99.4–100.0%] | 0 | 0 | 1 | 182 | 100.00% (1/1) [20.6–100.0%] |
| bl_number | 99 | 98.99% (98/99) [94.5–99.8%] | 0 | 0 | 1 | 17 | 100.00% (1/1) [20.6–100.0%] |
| buyer_name | 252 | 96.03% (242/252) [92.8–97.8%] | 4 | 0 | 0 | 0 | n/a |
| carrier | 98 | 100.00% (98/98) [96.2–100.0%] | 0 | 0 | 0 | 0 | n/a |
| cbm | 931 | 98.50% (917/931) [97.5–99.1%] | 0 | 0 | 14 | 182 | 100.00% (14/14) [78.5–100.0%] |
| consignee | 96 | 98.96% (95/96) [94.3–99.8%] | 0 | 0 | 0 | 0 | n/a |
| container_number | 99 | 96.97% (96/99) [91.5–99.0%] | 0 | 0 | 3 | 15 | 100.00% (3/3) [43.9–100.0%] |
| currency | 198 | 100.00% (198/198) [98.1–100.0%] | 0 | 0 | 0 | 36 | n/a |
| destination | 222 | 99.55% (221/222) [97.5–99.9%] | 0 | 0 | 0 | 0 | n/a |
| gross_weight | 1,071 | 98.60% (1,056/1,071) [97.7–99.2%] | 2 | 0 | 11 | 190 | 100.00% (11/11) [74.1–100.0%] |
| hs_code | 433 | 99.08% (429/433) [97.7–99.6%] | 0 | 0 | 0 | 81 | n/a |
| iban | 44 | 50.00% (22/44) [35.8–64.2%] | 0 | 0 | 22 | 4 | 100.00% (22/22) [85.1–100.0%] |
| incoterms | 263 | 99.62% (262/263) [97.9–99.9%] | 0 | 0 | 0 | 0 | n/a |
| invoice_number | 208 | 99.52% (207/208) [97.3–99.9%] | 0 | 0 | 1 | 37 | 100.00% (1/1) [20.6–100.0%] |
| item_code | 440 | 100.00% (440/440) [99.1–100.0%] | 0 | 0 | 0 | 80 | n/a |
| item_description | 1,783 | 95.51% (1,703/1,783) [94.5–96.4%] | 0 | 0 | 0 | 0 | n/a |
| net_weight | 522 | 99.62% (520/522) [98.6–99.9%] | 1 | 0 | 1 | 96 | 100.00% (1/1) [20.6–100.0%] |
| package_count | 1,016 | 96.75% (983/1,016) [95.5–97.7%] | 26 | 1 | 5 | 179 | 83.33% (5/6) [43.6–97.0%] |
| package_type | 197 | 100.00% (197/197) [98.1–100.0%] | 0 | 0 | 0 | 0 | n/a |
| payment_terms | 147 | 100.00% (147/147) [97.5–100.0%] | 0 | 0 | 0 | 0 | n/a |
| po_number | 286 | 100.00% (286/286) [98.7–100.0%] | 0 | 0 | 0 | 54 | n/a |
| port_of_discharge | 93 | 98.92% (92/93) [94.2–99.8%] | 0 | 0 | 0 | 0 | n/a |
| port_of_loading | 235 | 100.00% (235/235) [98.4–100.0%] | 0 | 0 | 0 | 0 | n/a |
| quantity | 1,368 | 97.44% (1,333/1,368) [96.5–98.2%] | 20 | 0 | 7 | 248 | 100.00% (7/7) [64.6–100.0%] |
| seal_number | 99 | 95.96% (95/99) [90.1–98.4%] | 0 | 0 | 4 | 16 | 100.00% (4/4) [51.0–100.0%] |
| shipped_on_board_date | 93 | 100.00% (93/93) [96.0–100.0%] | 0 | 0 | 0 | 18 | n/a |
| supplier_name | 240 | 96.67% (232/240) [93.6–98.3%] | 3 | 0 | 0 | 0 | n/a |
| supplier_tax_id | 55 | 100.00% (55/55) [93.5–100.0%] | 0 | 0 | 0 | 10 | n/a |
| swift | 55 | 100.00% (55/55) [93.5–100.0%] | 0 | 0 | 0 | 10 | n/a |
| total_value | 196 | 99.49% (195/196) [97.2–99.9%] | 0 | 0 | 1 | 35 | 100.00% (1/1) [20.6–100.0%] |
| unit_price | 947 | 97.89% (927/947) [96.8–98.6%] | 3 | 0 | 17 | 164 | 100.00% (17/17) [81.6–100.0%] |
| uom | 1,375 | 94.11% (1,294/1,375) [92.7–95.2%] | 49 | 0 | 0 | 0 | n/a |
| vessel | 97 | 100.00% (97/97) [96.2–100.0%] | 0 | 0 | 0 | 0 | n/a |

## By document type

|  | visible critical values | critical exact | silent errors | warning recall | CER | box F1 |
|---|---|---|---|---|---|---|
| bill_of_lading | 1222 | 98.53% (1,204/1,222) [97.7–99.1%] | 0 | 100.00% (14/14) [78.5–100.0%] | 2.58% (1,922/74,575) [2.5–2.7%] | 0.9676 |
| commercial_invoice | 2001 | 97.90% (1,959/2,001) [97.2–98.4%] | 0 | 100.00% (34/34) [89.8–100.0%] | 0.90% (557/61,951) [0.8–1.0%] | 0.986 |
| packing_list | 1911 | 98.43% (1,881/1,911) [97.8–98.9%] | 0 | 100.00% (19/19) [83.2–100.0%] | 0.65% (373/57,049) [0.6–0.7%] | 0.9886 |
| purchase_order | 1882 | 98.51% (1,854/1,882) [97.9–99.0%] | 0 | 100.00% (11/11) [74.1–100.0%] | 0.41% (268/64,898) [0.4–0.5%] | 0.9818 |

## By image quality

|  | visible critical values | critical exact | silent errors | warning recall | CER | box F1 |
|---|---|---|---|---|---|---|
| blurry | 656 | 90.09% (591/656) [87.6–92.2%] | 0 | 100.00% (32/32) [89.3–100.0%] | 4.91% (1,177/23,980) [4.6–5.2%] | 0.915 |
| clean_scan | 656 | 99.54% (653/656) [98.7–99.8%] | 0 | 100.00% (3/3) [43.9–100.0%] | 0.86% (206/23,980) [0.8–1.0%] | 0.9923 |
| cropped | 504 | 99.40% (501/504) [98.3–99.8%] | 0 | 100.00% (3/3) [43.9–100.0%] | 0.97% (206/21,324) [0.8–1.1%] | 0.9909 |
| low_contrast | 656 | 97.56% (640/656) [96.1–98.5%] | 0 | 100.00% (16/16) [80.6–100.0%] | 1.01% (243/23,980) [0.9–1.1%] | 0.9915 |
| low_res_scan | 656 | 99.54% (653/656) [98.7–99.8%] | 0 | 100.00% (2/2) [34.2–100.0%] | 0.36% (87/23,980) [0.3–0.4%] | 0.997 |
| noise | 656 | 98.93% (649/656) [97.8–99.5%] | 0 | 100.00% (7/7) [64.6–100.0%] | 0.78% (188/23,980) [0.7–0.9%] | 0.9926 |
| photo | 656 | 98.48% (646/656) [97.2–99.2%] | 0 | 100.00% (4/4) [51.0–100.0%] | 0.99% (237/23,980) [0.9–1.1%] | 0.9798 |
| rotated | 1312 | 99.54% (1,306/1,312) [99.0–99.8%] | 0 | 100.00% (6/6) [61.0–100.0%] | 0.80% (384/47,960) [0.7–0.9%] | 0.9923 |
| shadow | 656 | 97.56% (640/656) [96.1–98.5%] | 0 | 100.00% (16/16) [80.6–100.0%] | 1.01% (243/23,980) [0.9–1.1%] | 0.9915 |
| skewed | 656 | 99.70% (654/656) [98.9–99.9%] | 0 | 100.00% (2/2) [34.2–100.0%] | 0.43% (104/23,980) [0.4–0.5%] | 0.9956 |
| stamp | 608 | 99.51% (605/608) [98.6–99.8%] | 0 | 100.00% (3/3) [43.9–100.0%] | 1.35% (288/21,329) [1.2–1.5%] | 0.9489 |

## By language

|  | visible critical values | critical exact | silent errors | warning recall | CER | box F1 |
|---|---|---|---|---|---|---|
| en | 7016 | 98.32% (6,898/7,016) [98.0–98.6%] | 0 | 100.00% (78/78) [95.3–100.0%] | 1.21% (3,120/258,473) [1.2–1.2%] | 0.9811 |

## By preprocessing

|  | visible critical values | critical exact | silent errors | warning recall | CER | box F1 |
|---|---|---|---|---|---|---|
| unknown | 7016 | 98.32% (6,898/7,016) [98.0–98.6%] | 0 | 100.00% (78/78) [95.3–100.0%] | 1.21% (3,120/258,473) [1.2–1.2%] | 0.9811 |

## Review workflow

|  |  |
|---|---|
| documents needing review (any critical value not accepted or missing) | 40.40% (160/396) [35.7–45.3%] |
| critical fields needing review | 19.47% (1,366/7,016) [18.6–20.4%] |
| false-positive review rate (correct among values sent to review) | 94.29% (1,288/1,366) [92.9–95.4%] |
| incorrect values not sent to review | 0 |
| accepted readings of values marked unreadable (a person could not read them; nothing to verify against) | 35 |
| correct values sent to review | 1288 |

## Why values went to review

| reason | wrong values | correct values | only reason: wrong | only reason: correct |
|---|---|---|---|---|
| page_blurry | 36 | 1245 | 1 | 1135 |
| line_low_confidence | 58 | 124 | 4 | 25 |
| confidence_below_threshold | 43 | 57 | 0 | 0 |
| line_arithmetic_mismatch | 16 | 31 | 0 | 11 |
| lookalike_checksum_confirmed | 24 | 0 | 10 | 0 |
| decimals_differ_from_column | 22 | 1 | 0 | 1 |
| bad_characters | 7 | 0 | 0 | 0 |
| bad_format | 5 | 0 | 0 | 0 |
| repair_needs_review | 3 | 0 | 0 | 0 |
| line_occluded | 0 | 1 | 0 | 1 |
| whitespace_around_separator | 1 | 0 | 0 | 0 |
| checksum_failed | 1 | 0 | 0 | 0 |
