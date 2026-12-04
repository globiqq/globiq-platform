# Real-document collection and annotation protocol (Track B, extended)

**Status: PROPOSAL (P).** It extends `README.md` in this folder; nothing here is approved or executed. **No real document exists in the repository,
and none has been collected.** Until it does, every classifier number in this project is a SYNTHETIC DATASET RESULT and production generalization is
unproven.

## 1. Why this is needed
The development dataset is template-generated: a *company* is bound to one layout, theme and language, there are two generator "source families"
for most classes, and the labels are the generator's own (the template name carries the type). Company-held-out cross-validation therefore
measures "unseen template of the same generator", not "unseen real-world document". Only independent, human-reviewed real documents can say
anything about real use.

## 2. What to collect (priorities)
Text-based PDFs only (selectable text layer); scanned files are out of scope here (OCR path, Asmaa).

| Priority | Type (registry id) | Trained class? | Why |
|---|---|---|---|
| 1 | `invoice` (Invoice = Commercial Invoice) | yes | the class with the weakest confidence in the first model |
| 1 | `purchase_order`, `credit_note`, `goods_received_note`, `packing_slip`, `shipping_order` | yes | the five comparison pairs |
| 1 | `packing_list`, `bill_of_lading`, `air_waybill`, `proforma_invoice`, `certificate_of_origin`, `letter_of_credit`, `customs_declarations_permits` | **no** | core trade documents the model cannot name: the correct answer is `unresolved` |
| 2 | non-trade or unrelated PDFs (letters, contracts, brochures) | no | must be `unresolved` |

**Taxonomy gaps are flagged, never mapped.** `packing_slip` is not automatically a `packing_list`, and a `shipping_order` is not automatically a bill of
lading. A real document whose type is not a trained class is recorded with its true registry id (or `unknown_type`) and is expected to be
`unresolved`. If a real document needs a type that is not in `config/document_types.json`, record it under `notes` and raise it for approval
(OI-04 / OI-11): do not pick the nearest id.

Suggested minimum (a proposal, not an agreed number): 10 documents per priority-1 type from at least 5 different issuing companies, and 20 unrelated
documents. Fewer companies than documents is the normal case: **the issuing company/template, not the document, is the unit of independence.**

## 3. Permission, privacy and storage
- Collect only documents the owner is authorised to use. Record the permission and source in the manifest (`source`). No scraping, no upload to an
  external service, no redistribution.
- Remove or avoid personal data. Payslips and employment certificates are out of the trade scope.
- PDFs live only in `pdfs/` next to the manifest on the evaluating machine and are never committed or packaged (the manifest stores SHA-256 hashes).
- Never put real documents in the training set: Track B is evaluation-only. If a document is ever used to fix a defect it stops being independent for
  that type and the manifest must say so (`notes`).

## 4. Annotation
1. The reviewer sets `true_type` from the registry ids (or `unknown_type`) **before** seeing any classifier output; reviewer and date are recorded.
2. Record `language`, `pages`, and an **issuer/template key** (a stable pseudonym such as `issuer_07`; never the real name in the manifest) so that results can be
   grouped per template and splits can be made leakage-safe.
3. Two reviewers for a sample (suggested 20%); disagreements are resolved and logged, and the disagreement rate is reported.
4. Lock the files: the runner refuses a file whose SHA-256 changed.

## 5. Running it
```powershell
python ragab_nlp/evaluation/real_pdf_eval/run_real_pdf_eval.py --check-only --manifest ragab_nlp/evaluation/real_pdf_eval/manifest.csv
python ragab_nlp/evaluation/real_pdf_eval/run_real_pdf_eval.py --manifest ragab_nlp/evaluation/real_pdf_eval/manifest.csv                       # ML (primary)
python ragab_nlp/evaluation/real_pdf_eval/run_real_pdf_eval.py --manifest ragab_nlp/evaluation/real_pdf_eval/manifest.csv --type-method rules_baseline
```
With an empty or incomplete manifest the runner prints why it did not run and exits with code 2. It reports, per type: correct / wrong /
unresolved; separately the documents whose type is outside the trained taxonomy (correctly unresolved versus forced into a known class); and the model
version and confidence of each answer. Report the number of issuing companies next to every percentage.

## 6. What can and cannot be claimed
- With fewer than ~5 issuing companies per type, report counts, not percentages.
- Track B results say how the classifier behaves on *those* documents. They are not a guarantee for other issuers, languages or document generators.
- Never describe generator-label accuracy as real-world accuracy.
