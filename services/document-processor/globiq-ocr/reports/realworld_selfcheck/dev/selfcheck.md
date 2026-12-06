### ocr / dev: 396 documents

> SYNTHETIC documents in the real-document format: a check of the evaluation tooling, not real-world evidence.

- Visible values compared: 9,066 (values only one evaluator scores: real-document 0, synthetic 0)
- Same OCR reading at the value's place: 100.00% (9,066/9,066)
- Same correct / wrong verdict: 100.00% (9,066/9,066)
- Same review decision: 99.86% (9,053/9,066)

| Text metric | real-document evaluator | synthetic evaluator |
|---|---:|---:|
| pages | 428 | 428 |
| CER | 1.21% | 1.21% |
| WER (normalized) | 2.70% | 2.70% |
| exact lines | 98.14% | 98.14% |
| box precision | 98.05% | 97.89% |
| box recall | 98.16% | 98.16% |
| box F1 | 98.11% | 98.02% |
| reading order | 99.99% | 99.99% |

Values where the evaluators differ:

| doc | condition | value | printed | OCR (real-doc) | OCR (synthetic) | decision (real-doc) | decision (synthetic) |
|---|---|---|---|---|---|---|---|
| `syn_22c93683b854` | shadow_low_contrast | unit_price#4 | `72.52` | `2252` | `2252` | needs_review | rejected |
| `syn_3a9d060679dc` | shadow_low_contrast | unit_price#2 | `15.83` | `15785` | `15785` | needs_review | rejected |
| `syn_741ec87d07cf` | blur | unit_price#0 | `28.92` | `2892` | `2892` | needs_review | rejected |
| `syn_93adfe595ae3` | shadow_low_contrast | unit_price#1 | `31.95` | `3105` | `3105` | needs_review | rejected |
| `syn_942e29a5df60` | stamp | amount#1 | `97,687.20` | `97,687.20` | `97,687.20` | needs_review | accepted |
| `syn_942e29a5df60` | stamp | unit_price#1 | `60.45` | `60.45` | `60.45` | needs_review | accepted |
| `syn_9b3fe645414c` | crop_edge | amount#5 | `4,975.20` | `4,975.20` | `4,975.20` | needs_review | accepted |
| `syn_be9f301f0ffa` | shadow_low_contrast | unit_price#0 | `52.71` | `52571` | `52571` | needs_review | rejected |
| `syn_c76efae5c982` | blur | unit_price#2 | `83.41` | `8341` | `8341` | needs_review | rejected |
| `syn_e27ffe744bf3` | blur | unit_price#0 | `40.25` | `43` | `43` | needs_review | rejected |
| `syn_e27ffe744bf3` | blur | unit_price#5 | `39.63` | `3963` | `3963` | needs_review | rejected |
| `syn_efd2697aa16e` | blur | unit_price#1 | `64.32` | `643` | `643` | needs_review | rejected |
| `syn_f88c5cb686ea` | blur | unit_price#2 | `26.08` | `2608` | `2608` | needs_review | rejected |
