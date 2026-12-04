# ML models in `ragab_nlp`: what exists today (2026-11-24)

**Documentation only.** Written after reading the repository, the saved model files and the result files. Nothing was changed, trained or downloaded to write it. Where something was not run, this file says so.

Plain words used below: **classifier** = a program that gives a document one type (invoice, purchase order, ...). **Training** = letting a program learn from labelled examples. **TF-IDF** = a way to turn text into numbers by counting words, giving less weight to words that appear in every document. **Logistic Regression (LR)** = a simple, fast classifier that gives a score for every type. **Confidence** = the score of the top type. **Threshold** = the minimum confidence needed to give an answer. **Unresolved** = the system refuses to answer. **Cross-validation (CV)** = test on documents the model did not learn from, repeated in turns. **Company-grouped** = all documents of one company stay on the same side, so the test company is truly unseen. **Embedding** = a vector of numbers that a pretrained neural network makes from text.

All data in this project is **synthetic** (template-generated, labels come from the generator, no human check). Nothing here shows accuracy on real documents or on scanned documents.

---

## 1. Executive summary

- **One model runs in the pipeline:** TF-IDF (words) + Logistic Regression, trained on 390 training documents, with a confidence threshold of 0.26. Files are in `understanding/classification/ml/artifacts/primary/`.
- **The rule-based classifier** (title matching) is **not machine learning**. It is kept only as an experimental baseline and is never a fallback.
- **Only one model family was ever saved as a trained file:** TF-IDF + LR (two saved copies: the active one and an older archived one).
- **Many other models were tried only inside experiments** (different TF-IDF settings, a linear SVM, models over page regions, frozen multilingual embeddings + LR). They were trained in cross-validation, measured, and thrown away. **No file of them exists.** They do **not** affect the pipeline.
- **SetFit: code exists, it was never trained successfully, there is no result.** See section 5.
- **LayoutLM: never implemented.** Only investigated on paper (licence blocker).
- **Milestone 6 (confidence calibration and abstention) was run on 2026-11-24** and produced a recommendation only (propose C=10 with a raw-score, cost-chosen threshold; do not use temperature/sigmoid calibration; do not migrate yet). See `evaluation/results/classifier_research/milestone6/MILESTONE_6_SUMMARY.md`. **No new model was put into the pipeline and the active model and its 0.26 threshold are unchanged.**
- **Biggest known problem of the active model:** it always ranks the right type first, but its confidence is too low, so it refuses 17 of 20 invoices on the historical test set.

---

## 2. Every model, one by one

### Status overview

| # | Model | Status | In the pipeline? | Saved trained files |
|---|---|---|---|---|
| A | **TF-IDF words + Logistic Regression, C=1, threshold 0.26** ("primary", bundle format `primary-1`) | Implemented and trained | **YES, the active model** | yes (`artifacts/primary/`) |
| B | TF-IDF words + Logistic Regression, C=10, no threshold ("legacy experiment") | Implemented and trained | No (archived; only read by one analysis script and one test) | yes (`artifacts/legacy_experiment/`) |
| C | Rule-based title matching | Implemented (not ML) | No (explicit opt-in baseline only) | none (uses config files) |
| D | Other TF-IDF candidates: C=10/100, characters, words+characters, linear SVM, page-region models, ablations (14 settings, including a copy of A's settings) | Experiment only; trained inside cross-validation | No | **none** |
| E | Frozen multilingual embeddings (MiniLM, e5-small) + Logistic Regression (6 settings) | Experiment only; only the small LR part is trained by us | No | **none** (cached embeddings only) |
| F | SetFit | Code written; **run failed/was interrupted; never trained** | No | none |
| G | `primary-2` bundle format (pipeline + temperature calibration + margin) | Loader code written; **no bundle exists, no test covers it** | No | none |
| H | LayoutLM / LayoutLMv3 | **Proposed only**, not implemented | No | none |

**Counts:** implemented ML approaches in code = 4 (TF-IDF + LR, TF-IDF + linear SVM, embeddings + LR, SetFit). Successfully trained = 3 (the first three). Saved as files and usable = 1 family (TF-IDF + LR), in 2 copies. Active in the pipeline = 1 (model A).

### A. Active model: TF-IDF + Logistic Regression (primary)
1. **What:** counts words and word pairs in the whole text of the document, and a linear classifier turns them into a score for each of 13 types.
2. **Why:** the owner asked (2026-11-24) for ML to be the main way to find the document type instead of title rules.
3. **How:** text of all readable pages -> TF-IDF (words, pairs) -> LR gives 13 scores that add to 1 -> the top score is the answer only if it is at least 0.26.
4. **Trained on:** 390 documents of the `train` split (30 per type, 33 companies). The threshold 0.26 was chosen on 246 `validation` documents (English 192, French 54). The `test` split was not read.
5. **Input:** page text only. No file name, no dataset name, no declared type, no label.
6. **Results that exist:** on the 250 historical test documents: 232 correct, 0 wrong, 18 unresolved (17 invoices, 1 purchase order); coverage 92.8%; invoice recall 15%. Those test documents were already looked at in earlier work, so this is not a fresh test.
7. **Strengths:** simple, fast (about 1.4 ms per document), never ranked a wrong type first in any test we ran, does not depend on the title (removing the title moved the top score by 0.013 on average).
8. **Weaknesses:** confidence is too low and badly calibrated (mean confidence about 0.46-0.50 while accuracy is 100%); weak on unseen French invoices; only knows 13 types.
9. **Used by Understanding:** yes.
10. **Files:** `understanding/classification/ml/artifacts/primary/*`, `primary_model.py`, `ml_type_resolver.py`, `ml_classifier.py`, `train_primary.py`. **Keep as: active.**

### B. Legacy experiment: TF-IDF + Logistic Regression, C=10
Same idea as A, trained on 2026-11-21, 390 documents, no threshold (it always answers). Results from its time: 126/126 on validation, 103/103 on a fresh test sample, 126/126 with titles removed. These were development numbers, not independent. **Keep as: legacy** (history; do not use for decisions).

### C. Rule-based classifier (not machine learning)
Looks for known title words in the top part of the page. Written first; it was the original production method. On the 250 historical test documents it got 250/250, but its word list was adjusted using validation and test errors, so that number is not independent. With titles removed it answers nothing (0/126 correct, all unresolved). **Keep as: experimental baseline only.** Files: `understanding/classification/rule_based/*`, config `type_anchors.json`, `label_vocabulary.json`.

### D. Research candidates (TF-IDF family, never saved)
- **What / why:** the same idea as A with different settings, to find out why A is under-confident: stronger fitting (C=10, C=100), character pieces, words+characters, a linear SVM, separate text per page region (top / upper / body / bottom), and "ablations" (title masked, top region only, body only).
- **Trained on:** development corpus built for this research, **2,108 synthetic documents from 52 companies** (train + validation splits only). Tested with company-grouped 5-fold CV and three harder protocols.
- **Results:** section 3. In short: with unseen companies all full-text versions reach about 100% accuracy, so accuracy cannot choose between them; they differ in confidence quality, robustness and French transfer.
- **Strengths/weaknesses:** see section 3. **Used by Understanding:** no. **Files:** `evaluation/classifier_research/framework.py` (the settings are in `CANDIDATES`), `milestone3_classical.py`. **Keep as: experimental** (one of them may become the next primary model; that decision was not made).

### E. Frozen embeddings + Logistic Regression
- **What:** a pretrained neural network (`paraphrase-multilingual-MiniLM-L12-v2`, Apache-2.0; `multilingual-e5-small`, MIT) turns each document into numbers; only a small LR on top is trained by us. The network itself is **not** trained or fine-tuned.
- **Why:** to test whether meaning-based text works better on unseen templates and French.
- **Results (section 3):** worse than TF-IDF on this data (accuracy 0.96 / 0.99 vs 1.00; slower: about 60 ms vs 1.5 ms per document on CPU).
- **Resources:** two checkpoints of about 470 MB each were downloaded to `D:\caches\huggingface`. CPU only: the machine reports an NVIDIA driver, but the installed PyTorch is a CPU-only build and cannot use it.
- **Used by Understanding:** no. **Files:** `milestone4_embeddings.py`, `learners.py`; cached vectors in `evaluation/results/classifier_research/embeddings/`. **Keep as: experimental, probably not pursued.**

### F. SetFit
See section 5. **Not trained, no result. Keep as: experimental code, unfinished.**

### G. `primary-2` bundle format
Code that can load a saved scikit-learn pipeline with temperature calibration and a margin rule, and list evidence terms. **No bundle in this format exists, and no automated test covers it.** It is only reached if a `primary-2` bundle is placed in the models folder. **Keep as: inactive, untested.**

### H. LayoutLM / LayoutLMv3
Not implemented. Reasons found: the LayoutLMv3 checkpoint has a **non-commercial licence** (CC-BY-NC-SA 4.0); PyTorch here is CPU-only; our Reading gives block-level boxes, not word-level; and the text-only models already handle unseen page layouts at about 100% on this dataset, so there is no evidence it is needed.

---

## 3. Results that actually exist

### 3.1 Pipeline-level results (the 250 historical test documents)

| Method | Correct | Wrong | Unresolved | Coverage | Note |
|---|---|---|---|---|---|
| A. Active ML (C=1, threshold 0.26) | 232 | 0 | 18 | 92.8% | invoice: 3 of 20 answered; macro precision 1.00, macro recall 0.93, macro F1 0.94 |
| C. Rule-based baseline | 250 | 0 | 0 | 100% | **not independent**: rules were adjusted using validation/test errors |

### 3.2 Research results (development corpus, company-grouped, synthetic)
"Source" = train on one generator family, test on the other (only classes that exist in both). "French" = train on English only, test on French. Log loss and ECE measure confidence quality: **lower is better**.

| Model | Accuracy (unseen company) | Log loss | ECE | Source | French | ms / doc |
|---|---|---|---|---|---|---|
| D: word LR C=1 (same settings as A) | 1.000 | 0.297 | 0.245 | 0.997 | 0.420 | 1.4 |
| D: word LR C=10 | 1.000 | 0.055 | 0.051 | 0.998 | 0.476 | 1.5 |
| D: word LR C=100 | 1.000 | 0.011 | 0.011 | 0.998 | 0.580 | 1.5 |
| D: characters LR C=10 | 1.000 | 0.106 | 0.097 | 0.975 | **0.847** | 2.9 |
| D: words+characters LR C=10 | 1.000 | 0.043 | 0.041 | 0.992 | 0.638 | 3.8 |
| D: word linear SVM | 1.000 | 1.058 | 0.648 | 0.998 | 0.678 | 1.3 |
| D: page-region words LR C=10 | 1.000 | 0.024 | 0.023 | 1.000 | 0.699 | 3.1 |
| D: body only (no top band) | 0.954 | 0.184 | 0.044 | 0.897 | 0.410 | 1.0 |
| D: top band only | 0.708 | 0.949 | 0.114 | 0.649 | 0.095 | 0.8 |
| E: MiniLM embeddings + LR C=100 | 0.959 | 0.141 | 0.033 | 0.716 | 0.627 | 66 |
| E: e5-small embeddings + LR C=100 | 0.992 | 0.090 | 0.066 | 0.777 | 0.697 | 57 |

Other facts from the same runs: removing the title block leaves accuracy at 1.00 for the full-text models; keeping only the first 40% of blocks lowers it to about 0.96 (page-region models: 0.73); the generator puts some classes in only one source family, so those classes cannot be tested across families.

### 3.3 How many training companies are needed (accuracy on unseen companies)

| Training companies per class | 1 | 2 | 3 | 5 | 8 |
|---|---|---|---|---|---|
| word LR C=1 | 0.56 | 0.76 | 0.87 | 0.94 | 0.99 |
| word LR C=100 | 0.56 | 0.76 | 0.88 | 0.96 | 0.99 |
| page-region words LR | **0.61** | 0.78 | 0.89 | 0.97 | 1.00 |
| e5-small + LR | 0.47 | 0.65 | 0.76 | 0.87 | 0.94 |
| MiniLM + LR | 0.44 | 0.59 | 0.71 | 0.81 | 0.88 |

### 3.4 Few-shot (8 labelled documents per class, 29 companies, 448 test documents of 10 unseen companies)
TF-IDF + LR: 99.6% and 100% (two seeds). Frozen MiniLM + LR: 83.7%. **SetFit: no result** (section 5).

### 3.5 Why the active model refuses invoices (diagnosis, `phase_a_diagnosis.md`)
- All 18 refused documents had the **correct** top type. The scores were 0.18-0.25, just under 0.26.
- 15 of the 17 invoices are French (three companies), 2 are English. Only 3 of 20 test invoices were answered.
- The same low invoice confidence appears when we test unseen companies inside the training data (median 0.24, 57% below the threshold), so it is a property of the model, not of the test set.
- Confidence is not calibrated: accuracy 100% but average confidence about 0.5 (ECE 0.50-0.54).
- The model does not rely on the title.

---

## 4. Current active model and decision

- **Active:** model A. `pipeline.load_config()` defaults to `type_method="ml"` and loads `understanding/classification/ml/artifacts/primary/` (word TF-IDF, LR C=1, threshold 0.26, trained 2026-11-24 01:25 UTC, model id `tfidf-logreg-378bf20cb5e6`).
- **Not active but present:** everything else in section 2.
- **Rule-based:** used only if someone asks for `type_method="rules_baseline"`. It is **never a fallback**.

## 5. SetFit status (verified from the code and result files)

- **Is it implemented?** A script exists: `evaluation/classifier_research/milestone5b_setfit.py`. It is a small few-shot experiment, **not connected to Understanding** and not a pipeline model.
- **Was it trained?** **No.** The only saved result file (`evaluation/results/classifier_research/m4b_setfit.json`) shows `setfit_minilm: TypeError: Pickler._batch_setitems() ...` for both seeds. That is a Python 3.14 incompatibility inside the `datasets` library. I then added a small in-script workaround and started a second run; **that run was stopped by you before it finished, so its outcome is unknown**, and no SetFit model or number was saved.
- **Side effect to know:** the `setfit` and `evaluate` Python packages were installed into your Python environment for this experiment.
- **Is it in the pipeline?** No.

## 6. ML-related file tree

```
ragab_nlp/
├─ understanding/                         STAGE 3 (document understanding)
│  ├─ pipeline.py                         entry point: load_config(), understand()
│  ├─ type_names.py                       type names + "declared type" lookup (no classification)
│  ├─ (label_matcher, zone_detector, table_regions, party_roles, regions, matching_view .py)   labels/zones/parties, unchanged
│  └─ classification/
│     ├─ ml/                              ACTIVE model family
│     │  ├─ ml_classifier.py              word/char TF-IDF + LR builders, "text of readable pages"
│     │  ├─ primary_model.py              loads a saved bundle, applies threshold, selects threshold
│     │  ├─ ml_type_resolver.py           glue: pipeline calls this to get the type
│     │  ├─ train_primary.py              trains model A (train fits, validation picks threshold)
│     │  ├─ dataset_access.py             fetches/samples documents, company metadata, leakage audit
│     │  ├─ features.py                   page-region text + layout numbers (used only by research / primary-2)
│     │  ├─ pipeline_bundle.py            `primary-2` loader (no bundle exists, untested)
│     │  ├─ PRIMARY_CLASSIFIER_RUNBOOK.md PowerShell commands for model A
│     │  └─ artifacts/
│     │     ├─ primary/                   MODEL A files (active)
│     │     └─ legacy_experiment/         MODEL B files (archived)
│     └─ rule_based/                      EXPERIMENTAL BASELINE (model C)
│        ├─ type_classifier.py            the title-matching rules
│        └─ rule_baseline.py              wrapper used only on request
├─ evaluation/
│  ├─ evaluate_classifier.py              evaluate ONE method (ml or rules_baseline) on a split
│  ├─ compare_primary_vs_baseline.py      side-by-side table of the two runs
│  ├─ classification_eval.py              older rule-based evaluation + shared fetch/cache helpers
│  ├─ title_masked_check.py, robustness_check.py, dataset_overlap_check.py, title_census.py, template_holdout.py, supporting_weights_check.py   older analyses
│  ├─ real_pdf_eval/                      Track B (real PDFs): runner now works with ML; set is EMPTY
│  ├─ classifier_research/                RESEARCH ONLY (never imported by the pipeline)
│  │  ├─ common.py, framework.py, learners.py        shared tools and the list of candidate models
│  │  ├─ build_corpus.py, fetch_cached_metadata.py, milestone2_dataset.py, corpus_manifest.json   data + audit
│  │  ├─ phase_a_diagnosis.py             the invoice diagnosis
│  │  ├─ milestone3_classical.py, milestone3b_learning_curve.py   TF-IDF candidates
│  │  ├─ milestone4_embeddings.py, milestone5b_setfit.py          embeddings, SetFit
│  │  ├─ milestone6_confidence.py, milestone6_report.py   calibration/abstention experiment and its report (RUN 2026-11-24)
│  │  ├─ unknown_docs.py                  author-written unknown-type test documents (used in Milestone 6 as an independent check only)
│  │  └─ classify_pdf.py                  manual tool: classify one PDF and explain
│  └─ results/
│     ├─ primary_classifier/              results of model A and rules on the 250 test documents
│     └─ classifier_research/             research outputs (registry/, oof/, embeddings/, reports)
└─ tests/understanding/
   ├─ test_ml_classifier.py, test_primary_model.py, test_ml_primary_pipeline.py, test_evaluate_classifier.py, test_ml_features.py
   └─ test_real_pdf_runner.py             Track B runner
```
There is **no** top-level `ml/` folder any more, and **no ML configuration file** in `config/` (the only ML text there is prose in `manifest.json`).

## 7. File-by-file (the important ones)

| File | Responsibility | Used for | Active? |
|---|---|---|---|
| `understanding/pipeline.py` | builds the config, calls the type resolver for every document | inference | yes |
| `.../ml/ml_type_resolver.py` | reads page text, asks the model, applies the threshold, builds `type_resolution` (type, status, top 3, reason) | inference | yes |
| `.../ml/primary_model.py` | loads vectorizer + model + `decision_policy.json`; error if missing; the threshold rule | inference + training | yes |
| `.../ml/ml_classifier.py` | builds TF-IDF and LR; reads the text of readable pages | training + inference | yes |
| `.../ml/train_primary.py` | trains model A; chooses the threshold on validation; writes the bundle and a report | training | run once (2026-11-24) |
| `.../ml/dataset_access.py` | fetch and sample dataset documents, company metadata, split checks | training + evaluation | used by training/evaluation only |
| `.../ml/artifacts/primary/` | the 4 files of model A | inference | yes |
| `.../ml/artifacts/legacy_experiment/` | the 3 files of model B | history | no |
| `.../ml/features.py`, `pipeline_bundle.py` | `primary-2` support and page-region features | research / future | **no** (no bundle) |
| `.../rule_based/*` | rule baseline | comparison | only on request |
| `evaluation/evaluate_classifier.py` | scores one method on one split, writes JSON/Markdown/CSV | evaluation | yes |
| `evaluation/compare_primary_vs_baseline.py` | joins the two runs into one table | evaluation | yes |
| `evaluation/classifier_research/*` | all experiments of this research phase | research | no (not part of the pipeline) |
| `tests/understanding/test_ml_*.py`, `test_primary_model.py`, `test_evaluate_classifier.py` | automated tests with tiny synthetic models | testing | yes |

**Similar names, explained**
- `train_primary.py` (current trainer of model A) replaced the old `ml/train.py` (trainer of model B; deleted after migration). `legacy_experiment/` holds the files that old trainer made.
- `evaluate_classifier.py` + `compare_primary_vs_baseline.py` replaced the old `compare_classifiers.py` (deleted). `classification_eval.py` is a still-older rule-based evaluation whose fetch helpers are reused.
- `ml_classifier.py` = building blocks (TF-IDF, LR). `primary_model.py` = saving/loading and the threshold. `ml_type_resolver.py` = the link to the pipeline. `pipeline_bundle.py` = loader for a future bundle format.
- `milestone*.py` and `phase_a_diagnosis.py` are research scripts, not pipeline code.

## 8. Runtime flow (what happens to one document)

```
PDF
 |
 v
[Stage 1 Intake]  ->  [Stage 2 Reading]   page text, blocks, boxes
                              |
                              v
                    [Stage 3 Understanding]  pipeline.understand()
                              |
        labels, zones, item tables (rule vocabulary; no document type needed)
                              |
                              v
        ml_type_resolver: join text of readable pages
                              |
                              v
        MODEL A: TF-IDF (words) -> Logistic Regression -> 13 scores
                              |
                              v
        DECISION POLICY: top score >= 0.26 ?
             |yes                                   |no
             v                                      v
   type = top type                      status = "unresolved" (type = none)
   (compared with a declared type:      (the rule-based classifier is NOT asked)
    agree / conflict, never overwritten)
             |                                      |
             +------------------+-------------------+
                                v
                    [Party roles]  use the type (none if unresolved)
                                |
                                v
                    [Stage 4 Extraction]
                       supported type  -> fields extracted
                       unresolved      -> "type_unresolved": no field is claimed
                       other known type (e.g. receipt) -> "unsupported_type"
```
- **Loading:** `load_config()` reads `artifacts/primary/` (`tfidf_vectorizer.joblib`, `logreg_model.joblib`, `decision_policy.json`). If a file is missing or broken it stops with a clear message and the training command. It does not switch to the rules.
- **Where the threshold is applied:** in `ml_type_resolver.py` through `primary_model.decide()` (`min_probability` from `decision_policy.json`).
- **When `unresolved` is returned:** score below 0.26 (reason `ml_probability_below_threshold`), or the document has no readable text.
- **Rule-based:** not used in this flow. **SetFit:** not connected.

## 9. Known issues and limits

1. **Invoice coverage:** 17 of 20 historical test invoices are refused although the top type is right. The threshold and the confidence scale, not the ranking, are the problem.
2. **No real documents:** every number is synthetic. Track B (real PDFs) is empty, so real-world accuracy is unknown.
3. **Test set already seen:** the 250 test documents were examined in diagnosis; they are not a fresh test.
4. **Accuracy cannot rank candidates:** unseen-company accuracy is about 100% for almost all TF-IDF models on this dataset.
5. **Dataset shortcuts:** each company has one fixed layout and language; some types exist in only one generator family; two title wordings per type. Generalisation to other issuers is unproven.
6. **French is thin:** French documents are a minority of the training data; English-only training fails on French (0.42-0.85).
7. **Limited taxonomy:** 13 types. Packing list, bill of lading, proforma invoice, etc. are not classes. The system must answer `unresolved` for them, but that was **not** tested on real documents; the author-written unknown-type test documents exist but were never run.
8. **Unfinished research:** SetFit not trained; no research candidate is saved or approved. Milestone 6 (calibration/abstention) is done; its recommendation is waiting for your review (the main caveat: the abstention threshold is specific to a model and a training set and must be re-derived on out-of-fold predictions whenever the model is retrained).
9. **Untested code:** `pipeline_bundle.py` / `primary-2`, `features.py` partly (6 tests), the research scripts, and `classify_pdf.py` have no or little automated testing.
10. **Documentation lag:** `README.md`, `config/manifest.json` and `HANDOFF_CONTEXT.md` do **not** mention the research phase. Test counts there (425) date from before it.
11. **Clutter:** `debug_summary.json`, four `debug__*.json` registry files and about 90 `oof/*.npz` files are by-products, not deliverables.
12. **Environment changes:** `setfit` and `evaluate` packages installed; two embedding checkpoints (about 940 MB) and a copy of the dataset caches are on disk; temporary caches (about 40 MB) in the OS temp folder.
13. **Tests:** the last full-suite run (425 passed) was before the research phase. Afterwards only `tests/understanding` was re-run (170 passed) and the Track B runner tests (5 passed). The other folders were not re-run.

## 10. Recommended next step (not implemented, waiting for your approval)

1. **Decide the scope first.** Suggested: keep **TF-IDF + Logistic Regression as the only model family**; mark embeddings, SetFit and LayoutLM as "investigated, not pursued" (the data above shows no gain and each has a cost: speed, a Python 3.14 bug, a non-commercial licence).
2. ~~Run the calibration and abstention experiment~~ **Done (Milestone 6, 2026-11-24).** Result: a raw-score threshold chosen by cost, with C=10, recovers the invoices (19 of 20 in the reference check) with 0 wrong answers and 0 of 58 author-written unknown documents accepted; temperature/sigmoid calibration fitted on this data is not safe for rejecting unknown types.
3. **Write a migration proposal** for you to approve. Do not change the active model before that.
4. **In parallel, start collecting real PDFs** with the protocol in `evaluation/real_pdf_eval/REAL_DATA_COLLECTION_PROTOCOL.md`; without them nothing can be claimed about real use.
5. **Clean-up** (after approval): remove debug leftovers, bring `README.md`/`manifest.json`/`HANDOFF_CONTEXT.md` up to date.
