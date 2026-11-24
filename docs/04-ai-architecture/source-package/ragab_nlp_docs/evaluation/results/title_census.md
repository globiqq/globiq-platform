# Title census

Generated 2026-11-21T16:59:51+00:00. Target 100 distinct documents per class, spread over train/validation/test. Every class got what the data and the time budget allowed.
No rule, vocabulary or threshold was changed by the census; findings only.

| type | docs | train/val/test | title wordings found (documents) | title y/h range | answers | not agreeing |
|---|---|---|---|---|---|---|
| account_statement | 100 | 52/20/28 | `statement of account` (en, block_exact): 58; `releve de compte` (fr, block_exact): 41 | 0.05–0.24 | {"account_statement": 99, "unresolved": 1} | 1 |
| credit_note | 100 | 50/20/30 | `credit note` (en, block_exact): 54; `avoir` (fr, block_exact): 46 | 0.04–0.24 | {"credit_note": 100} | 0 |
| employment_certificate | 100 | 55/21/24 | `certificate of employment` (en, block_exact): 57; `attestation d emploi` (fr, block_exact): 43 | 0.05–0.22 | {"employment_certificate": 100} | 0 |
| goods_received_note | 100 | 50/20/30 | `bon de reception` (fr, block_exact): 55; `goods received note` (en, block_exact): 45 | 0.05–0.26 | {"goods_received_note": 100} | 0 |
| inventory_report | 51 | 35/6/10 | `inventory report` (en, block_exact): 33; `etat des stocks` (fr, block_exact): 18 | 0.05–0.23 | {"inventory_report": 51} | 0 |
| invoice | 100 | 54/18/28 | `invoice` (en, block_exact): 59; `facture` (fr, block_exact): 40 | 0.06–0.32 | {"invoice": 99, "unresolved": 1} | 1 |
| packing_slip | 100 | 56/17/27 | `bordereau de livraison` (fr, block_exact): 53; `packing slip` (en, block_exact): 47 | 0.05–0.29 | {"packing_slip": 100} | 0 |
| payslip | 100 | 59/20/21 | `payslip` (en, block_exact): 60; `bulletin de paie` (fr, block_exact): 40 | 0.05–0.23 | {"payslip": 100} | 0 |
| purchase_order | 97 | 56/17/24 | `purchase order` (en, block_exact): 58; `bon de commande` (fr, block_exact): 39 | 0.05–0.28 | {"purchase_order": 97} | 0 |
| quote | 98 | 56/15/27 | `devis` (fr, block_exact): 49; `quotation` (en, block_exact): 49 | 0.06–0.28 | {"quote": 98} | 0 |
| receipt | 100 | 56/17/27 | `receipt` (en, block_exact): 53; `recu` (fr, block_exact): 47 | 0.05–0.39 | {"receipt": 100} | 0 |
| shipping_order | 100 | 50/20/30 | `shipping order` (en, block_exact): 52; `ordre d expedition` (fr, block_exact): 48 | 0.04–0.26 | {"shipping_order": 100} | 0 |
| work_order | 100 | 50/20/30 | `work order` (en, block_exact): 51; `ordre de fabrication` (fr, block_exact): 49 | 0.04–0.24 | {"work_order": 100} | 0 |

## Documents whose answer did not agree with the dataset label

- **account_statement** train/487: answer `unresolved`, candidates [('account_statement', 0.35)]; title-region short blocks: [{'order': 0, 'y_ratio': 0.066, 'text': 'ID /'}, {'order': 1, 'y_ratio': 0.056, 'text': 'STATEMENT OF /'}, {'order': 2, 'y_ratio': 0.092, 'text': 'ACCOUNT /'}, {'order': 3, 'y_ratio': 0.127, 'text': 'Number / STM778611 /'}, {'order': 5, 'y_ratio': 0.145, 'text': 'Statement date / 10 Feb 2019 /'}, {'order': 6, 'y_ratio': 0.163, 'text': 'Account no. / FRANK /'}, {'order': 9, 'y_ratio': 0.27, 'text': 'CUSTOMER /'}]; title split across blocks: {'label_id': 'title_account_statement', 'blocks': [1, 2], 'texts': ['STATEMENT OF', 'ACCOUNT']}
- **invoice** train/23573: answer `unresolved`, candidates [('work_order', 0.2), ('invoice', 0.15)]; title-region short blocks: [{'order': 0, 'y_ratio': 0.087, 'text': 'BW /'}, {'order': 1, 'y_ratio': 0.12, 'text': 'Boreal Wholesale Ltd /'}, {'order': 4, 'y_ratio': 0.233, 'text': 'Number / BW-19020463 /'}, {'order': 5, 'y_ratio': 0.252, 'text': 'Date / 2019-12-24 /'}, {'order': 6, 'y_ratio': 0.27, 'text': 'Due date / 2020-01-23 /'}, {'order': 7, 'y_ratio': 0.289, 'text': 'Order date / 2019-12-23 /'}, {'order': 8, 'y_ratio': 0.307, 'text': 'Order no. / 20463 /'}, {'order': 9, 'y_ratio': 0.326, 'text': 'Customer ID / LACOR /'}, {'order': 11, 'y_ratio': 0.344, 'text': 'Salesperson / Anne Dodsworth /'}, {'order': 12, 'y_ratio': 0.394, 'text': 'BILL TO /'}]; title split across blocks: None
