# Primary document-type classifier: commands (Windows PowerShell)

The classifier lives inside Understanding: `ragab_nlp\understanding\classification\ml\` (primary, TF-IDF + Logistic Regression) and
`ragab_nlp\understanding\classification\rule_based\` (experimental baseline, explicit opt-in only).
Everything runs from the **project root**: `D:\منهج\year 4\graduation project`. Steps depend on the ones before them.
All results are **SYNTHETIC DATASET RESULTS** (template-generated dataset, generator labels, text-layer PDFs only).

```powershell
cd "D:\منهج\year 4\graduation project"
$env:PYTHONDONTWRITEBYTECODE = "1"
```

## A/B. Environment and dependencies
No virtual environment or dependency file exists; use the same `python` that runs the tests (3.14.6 here).
```powershell
python -c "import sklearn, joblib, numpy, pymupdf, requests, pytest; print('scikit-learn', sklearn.__version__)"
# only if that raised ModuleNotFoundError:
python -m pip install scikit-learn joblib numpy pymupdf requests pytest
```

## C. Train  (network; writes `ragab_nlp\understanding\classification\ml\artifacts\primary\`)
TRAIN split fits TF-IDF and the model (company-grouped CV picks features/C); VALIDATION only chooses the confidence threshold; TEST is never read.
```powershell
python ragab_nlp/understanding/classification/ml/train_primary.py
```
Options: `--per-type-train 30 --per-type-validation 20 --coverage-floor 0.95 --offline --no-metadata --models-dir <folder>`.

## D. Evaluate the ML classifier on the held-out TEST split  (needs C)
```powershell
python ragab_nlp/evaluation/evaluate_classifier.py --method ml --split test --per-type 20
```

## E. Evaluate the rule-based baseline on exactly the same documents  (same flags as D)
```powershell
python ragab_nlp/evaluation/evaluate_classifier.py --method rules_baseline --split test --per-type 20
```

## F. Side-by-side comparison  (needs D and E; refuses runs over different documents)
```powershell
python ragab_nlp/evaluation/compare_primary_vs_baseline.py --split test
```

## G. One document through the integrated pipeline  (needs C)
```powershell
python ragab_nlp/understanding/pipeline.py --pdf pdfs_for_testing/pdf2.pdf --summary
python ragab_nlp/extraction/extraction_stage.py --from-dataset --config invoice --split test --offset 0 --summary
python ragab_nlp/extraction/extraction_stage.py --from-dataset --config invoice --split test --offset 0 --declared-type "packing slip" --summary
python ragab_nlp/understanding/pipeline.py --pdf pdfs_for_testing/pdf2.pdf --summary --type-method rules_baseline   # experimental baseline, only on request
```
Without a trained model the first command exits with code 2 and prints the training command; it never falls back to the rules.

## H. Tests of the classifier work  (no network, no trained model needed)
```powershell
python -m pytest ragab_nlp/tests/understanding/test_ml_primary_pipeline.py ragab_nlp/tests/understanding/test_primary_model.py ragab_nlp/tests/understanding/test_evaluate_classifier.py ragab_nlp/tests/understanding/test_ml_classifier.py -q -p no:cacheprovider
```

## I. Full regression suite  (425 passed on 2026-11-24)
```powershell
python -m pytest ragab_nlp/tests -q -p no:cacheprovider
```

## J. Inspect results
```powershell
Get-Content ragab_nlp\evaluation\results\primary_classifier\comparison_test.md
Get-Content ragab_nlp\evaluation\results\primary_classifier\ml_test.md
Get-Content ragab_nlp\understanding\classification\ml\artifacts\primary\decision_policy.json
```

| Step | Files written |
|---|---|
| C | `ragab_nlp\understanding\classification\ml\artifacts\primary\` : `tfidf_vectorizer.joblib`, `logreg_model.joblib`, `decision_policy.json`, `training_report.json` |
| D / E | `ragab_nlp\evaluation\results\primary_classifier\` : `ml_test.*`, `rules_baseline_test.*` (json, md, `_confusion.csv`) |
| F | same folder: `comparison_test.md`, `comparison_test.json` |

`artifacts\legacy_experiment\` holds the archived first experiment (history only); earlier results in `ragab_nlp\evaluation\results\` are not touched.
