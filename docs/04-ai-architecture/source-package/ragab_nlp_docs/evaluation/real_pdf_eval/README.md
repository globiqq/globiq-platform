# Track B: human-reviewed evaluation set of REAL text-based trade PDFs

**Status: protocol and runner exist; the set is EMPTY.** No real PDF has been collected or reviewed, so there are no Track B results. The dataset documents are template-generated and cannot stand in for it.

## Purpose
Give the rule-based document-type classifier its first genuinely independent test: real text-based trade PDFs, labelled by a human **before** anyone looks at the classifier's answer, and never used to write or tune rules, vocabulary or thresholds.

## Rules of the set
1. **Text-based PDFs only** (a selectable text layer). Scanned or image-only files are out of scope here (OCR path); the runner excludes and reports them.
2. **Real documents with permission to use them.** Record where each one came from. Remove or avoid documents with personal data; payslips and employment certificates are out of the trade scope (`dataset_only_out_of_scope`).
3. **Label first, run second.** A human reviewer assigns `true_type` from the registry ids in `config/document_types.json`, or `unknown_type` for a real document whose type is not in the registry. For `unknown_type` the correct classifier behaviour is `unresolved`. The reviewer does not see the classifier output when labelling. The reviewer and the review date are recorded.
4. **Never tune on this set.** If it exposes a missing title wording or rule, that is recorded as a finding; changing the rules afterwards means the set is no longer independent for that type and must be stated.
5. **Lock the files.** The manifest stores each file's SHA-256; the runner refuses to run if a file changed after review.
6. **Coverage is reported, not hidden.** Report documents per type. A type with no real document is "not tested". Suggested starting size (a proposal, not an agreed number): a few documents per type, at least for Invoice, Packing List, Purchase Order, Bill of Lading and Certificate of Origin, which the dataset does not or barely covers.
7. **PDFs are not stored in the repository.** Put them in `pdfs/` (next to the manifest) on the evaluating machine only.

## Files
- `manifest_template.csv`: header only. Copy it to `manifest.csv` and add one row per reviewed document.
- `run_real_pdf_eval.py`: validates the manifest strictly and, only if it passes, runs Reading + the frozen rules and reports correct / wrong / unresolved per type.

Columns: `file_name, sha256, true_type, reviewer, review_date, source, language, pages, notes`.

## Commands (from the project root)
```
python ragab_nlp/evaluation/real_pdf_eval/run_real_pdf_eval.py --check-only --manifest ragab_nlp/evaluation/real_pdf_eval/manifest.csv
python ragab_nlp/evaluation/real_pdf_eval/run_real_pdf_eval.py --manifest ragab_nlp/evaluation/real_pdf_eval/manifest.csv
```
With an empty or incomplete manifest the runner prints why it did not run and exits with code 2. It never invents numbers.

## Open decisions (owner)
- Who reviews, and whether two reviewers are needed for disagreements.
- Where the real PDFs come from and under what permission.
- The target size per type.
