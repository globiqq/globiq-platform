# Document-type classification: rule-based vs TF-IDF + Logistic Regression

Generated 2026-11-21T15:22:44+00:00 by `python ragab_nlp/evaluation/compare_classifiers.py`.

## Training (NOT an evaluation)

- ML training sample: split `train`, 390 documents in 13 classes ({"account_statement": 30, "credit_note": 30, "employment_certificate": 30, "goods_received_note": 30, "inventory_report": 30, "invoice": 30, "packing_slip": 30, "payslip": 30, "purchase_order": 30, "quote": 30, "receipt": 30, "shipping_order": 30, "work_order": 30}).
- Chosen by training-only cross-validation: features `word`, C=10.0 (CV accuracy 1.0, CV macro-F1 1.0; optimistic, see caveat in the training report).
- Resubstitution accuracy on the training documents themselves: 1.0 (not a generalization measure).
- Classes the ML model cannot predict (no training data): air_waybill, bill_of_lading, certificate_of_origin, collection_documents, customs_declarations_permits, health_agricultural_certificates, inspection_conformity_documents, letter_of_credit, packing_list, proforma_invoice.
- Rule-based: not trained; vocabulary written from train documents and later adjusted using validation/test errors.

## Evaluation set `validation` (split=validation) — NOT training data

Documents attempted: 126; evaluated: 126; not obtained (download/read failure): 0.

### Comparison

| approach | evaluated | correct | wrong | unresolved | accuracy | macro precision | macro recall | macro F1 | weighted F1 |
|---|---|---|---|---|---|---|---|---|---|
| Rule-based (title matching) | 126 | 126 | 0 | 0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| TF-IDF + Logistic Regression | 126 | 126 | 0 | 0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |

Macro/weighted scores average over the classes present in this set; an `unresolved` or `no_text` answer counts as a miss for recall and is not a prediction of any class.

### Rule-based (title matching): per document type

| type | n | right | wrong | unres. | no_text | recall | precision |
|---|---|---|---|---|---|---|---|
| account_statement | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| credit_note | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| employment_certificate | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| goods_received_note | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| inventory_report | 6 | 6 | 0 | 0 | 0 | 6/6 | 6/6 |
| invoice | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| packing_slip | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| payslip | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| purchase_order | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| quote | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| receipt | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| shipping_order | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| work_order | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |

### TF-IDF + Logistic Regression: per document type

| type | n | right | wrong | unres. | no_text | recall | precision |
|---|---|---|---|---|---|---|---|
| account_statement | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| credit_note | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| employment_certificate | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| goods_received_note | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| inventory_report | 6 | 6 | 0 | 0 | 0 | 6/6 | 6/6 |
| invoice | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| packing_slip | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| payslip | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| purchase_order | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| quote | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| receipt | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| shipping_order | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| work_order | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |

### Confusion matrix: Rule-based (rows = true type, columns = answer)

| true \ answer | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| account_statement | 10 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| credit_note |  | 10 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| employment_certificate |  |  | 10 |  |  |  |  |  |  |  |  |  |  |  |  |
| goods_received_note |  |  |  | 10 |  |  |  |  |  |  |  |  |  |  |  |
| inventory_report |  |  |  |  | 6 |  |  |  |  |  |  |  |  |  |  |
| invoice |  |  |  |  |  | 10 |  |  |  |  |  |  |  |  |  |
| packing_slip |  |  |  |  |  |  | 10 |  |  |  |  |  |  |  |  |
| payslip |  |  |  |  |  |  |  | 10 |  |  |  |  |  |  |  |
| purchase_order |  |  |  |  |  |  |  |  | 10 |  |  |  |  |  |  |
| quote |  |  |  |  |  |  |  |  |  | 10 |  |  |  |  |  |
| receipt |  |  |  |  |  |  |  |  |  |  | 10 |  |  |  |  |
| shipping_order |  |  |  |  |  |  |  |  |  |  |  | 10 |  |  |  |
| work_order |  |  |  |  |  |  |  |  |  |  |  |  | 10 |  |  |
| unresolved |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| no_text |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |

Columns: 1=account_statement, 2=credit_note, 3=employment_certificate, 4=goods_received_note, 5=inventory_report, 6=invoice, 7=packing_slip, 8=payslip, 9=purchase_order, 10=quote, 11=receipt, 12=shipping_order, 13=work_order, 14=unresolved, 15=no_text

### Confusion matrix: TF-IDF + Logistic Regression (rows = true type, columns = answer)

| true \ answer | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| account_statement | 10 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| credit_note |  | 10 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| employment_certificate |  |  | 10 |  |  |  |  |  |  |  |  |  |  |  |  |
| goods_received_note |  |  |  | 10 |  |  |  |  |  |  |  |  |  |  |  |
| inventory_report |  |  |  |  | 6 |  |  |  |  |  |  |  |  |  |  |
| invoice |  |  |  |  |  | 10 |  |  |  |  |  |  |  |  |  |
| packing_slip |  |  |  |  |  |  | 10 |  |  |  |  |  |  |  |  |
| payslip |  |  |  |  |  |  |  | 10 |  |  |  |  |  |  |  |
| purchase_order |  |  |  |  |  |  |  |  | 10 |  |  |  |  |  |  |
| quote |  |  |  |  |  |  |  |  |  | 10 |  |  |  |  |  |
| receipt |  |  |  |  |  |  |  |  |  |  | 10 |  |  |  |  |
| shipping_order |  |  |  |  |  |  |  |  |  |  |  | 10 |  |  |  |
| work_order |  |  |  |  |  |  |  |  |  |  |  |  | 10 |  |  |
| unresolved |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| no_text |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |

Columns: 1=account_statement, 2=credit_note, 3=employment_certificate, 4=goods_received_note, 5=inventory_report, 6=invoice, 7=packing_slip, 8=payslip, 9=purchase_order, 10=quote, 11=receipt, 12=shipping_order, 13=work_order, 14=unresolved, 15=no_text

### Overlap of these documents with the ML training sample

```
{
  "train_documents_compared": 390,
  "evaluation_documents_compared": 126,
  "identical_raw_text_in_train": 0,
  "identical_after_masking_digits_in_train": 0,
  "nearest_train_cosine_similarity": {
    "median": 0.512,
    "min": 0.289,
    "share_ge_0.95": 0.0,
    "share_ge_0.90": 0.0,
    "share_ge_0.80": 0.0
  },
  "note": "similarity uses the TF-IDF vectorizer fitted on training text only; it is an analysis, not an input to any model"
}
```

## Evaluation set `test_fresh37` (split=test) — NOT training data

Documents attempted: 103; evaluated: 103; not obtained (download/read failure): 0.

### Comparison

| approach | evaluated | correct | wrong | unresolved | accuracy | macro precision | macro recall | macro F1 | weighted F1 |
|---|---|---|---|---|---|---|---|---|---|
| Rule-based (title matching) | 103 | 103 | 0 | 0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| TF-IDF + Logistic Regression | 103 | 103 | 0 | 0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |

Macro/weighted scores average over the classes present in this set; an `unresolved` or `no_text` answer counts as a miss for recall and is not a prediction of any class.

### Rule-based (title matching): per document type

| type | n | right | wrong | unres. | no_text | recall | precision |
|---|---|---|---|---|---|---|---|
| account_statement | 8 | 8 | 0 | 0 | 0 | 8/8 | 8/8 |
| credit_note | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| employment_certificate | 3 | 3 | 0 | 0 | 0 | 3/3 | 3/3 |
| goods_received_note | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| inventory_report | 1 | 1 | 0 | 0 | 0 | 1/1 | 1/1 |
| invoice | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| packing_slip | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| payslip | 1 | 1 | 0 | 0 | 0 | 1/1 | 1/1 |
| purchase_order | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| quote | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| receipt | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| shipping_order | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| work_order | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |

### TF-IDF + Logistic Regression: per document type

| type | n | right | wrong | unres. | no_text | recall | precision |
|---|---|---|---|---|---|---|---|
| account_statement | 8 | 8 | 0 | 0 | 0 | 8/8 | 8/8 |
| credit_note | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| employment_certificate | 3 | 3 | 0 | 0 | 0 | 3/3 | 3/3 |
| goods_received_note | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| inventory_report | 1 | 1 | 0 | 0 | 0 | 1/1 | 1/1 |
| invoice | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| packing_slip | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| payslip | 1 | 1 | 0 | 0 | 0 | 1/1 | 1/1 |
| purchase_order | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| quote | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| receipt | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| shipping_order | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |
| work_order | 10 | 10 | 0 | 0 | 0 | 10/10 | 10/10 |

### Confusion matrix: Rule-based (rows = true type, columns = answer)

| true \ answer | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| account_statement | 8 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| credit_note |  | 10 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| employment_certificate |  |  | 3 |  |  |  |  |  |  |  |  |  |  |  |  |
| goods_received_note |  |  |  | 10 |  |  |  |  |  |  |  |  |  |  |  |
| inventory_report |  |  |  |  | 1 |  |  |  |  |  |  |  |  |  |  |
| invoice |  |  |  |  |  | 10 |  |  |  |  |  |  |  |  |  |
| packing_slip |  |  |  |  |  |  | 10 |  |  |  |  |  |  |  |  |
| payslip |  |  |  |  |  |  |  | 1 |  |  |  |  |  |  |  |
| purchase_order |  |  |  |  |  |  |  |  | 10 |  |  |  |  |  |  |
| quote |  |  |  |  |  |  |  |  |  | 10 |  |  |  |  |  |
| receipt |  |  |  |  |  |  |  |  |  |  | 10 |  |  |  |  |
| shipping_order |  |  |  |  |  |  |  |  |  |  |  | 10 |  |  |  |
| work_order |  |  |  |  |  |  |  |  |  |  |  |  | 10 |  |  |
| unresolved |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| no_text |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |

Columns: 1=account_statement, 2=credit_note, 3=employment_certificate, 4=goods_received_note, 5=inventory_report, 6=invoice, 7=packing_slip, 8=payslip, 9=purchase_order, 10=quote, 11=receipt, 12=shipping_order, 13=work_order, 14=unresolved, 15=no_text

### Confusion matrix: TF-IDF + Logistic Regression (rows = true type, columns = answer)

| true \ answer | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| account_statement | 8 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| credit_note |  | 10 |  |  |  |  |  |  |  |  |  |  |  |  |  |
| employment_certificate |  |  | 3 |  |  |  |  |  |  |  |  |  |  |  |  |
| goods_received_note |  |  |  | 10 |  |  |  |  |  |  |  |  |  |  |  |
| inventory_report |  |  |  |  | 1 |  |  |  |  |  |  |  |  |  |  |
| invoice |  |  |  |  |  | 10 |  |  |  |  |  |  |  |  |  |
| packing_slip |  |  |  |  |  |  | 10 |  |  |  |  |  |  |  |  |
| payslip |  |  |  |  |  |  |  | 1 |  |  |  |  |  |  |  |
| purchase_order |  |  |  |  |  |  |  |  | 10 |  |  |  |  |  |  |
| quote |  |  |  |  |  |  |  |  |  | 10 |  |  |  |  |  |
| receipt |  |  |  |  |  |  |  |  |  |  | 10 |  |  |  |  |
| shipping_order |  |  |  |  |  |  |  |  |  |  |  | 10 |  |  |  |
| work_order |  |  |  |  |  |  |  |  |  |  |  |  | 10 |  |  |
| unresolved |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| no_text |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |

Columns: 1=account_statement, 2=credit_note, 3=employment_certificate, 4=goods_received_note, 5=inventory_report, 6=invoice, 7=packing_slip, 8=payslip, 9=purchase_order, 10=quote, 11=receipt, 12=shipping_order, 13=work_order, 14=unresolved, 15=no_text

### Overlap of these documents with the ML training sample

```
{
  "train_documents_compared": 390,
  "evaluation_documents_compared": 103,
  "identical_raw_text_in_train": 0,
  "identical_after_masking_digits_in_train": 0,
  "nearest_train_cosine_similarity": {
    "median": 0.538,
    "min": 0.266,
    "share_ge_0.95": 0.0,
    "share_ge_0.90": 0.0,
    "share_ge_0.80": 0.0
  },
  "note": "similarity uses the TF-IDF vectorizer fitted on training text only; it is an analysis, not an input to any model"
}
```
