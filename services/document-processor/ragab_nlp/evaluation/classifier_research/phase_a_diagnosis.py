"""Phase A - root-cause diagnosis of the 18 unresolved test documents of the primary ML classifier. DIAGNOSIS ONLY.

Nothing here changes the model, the threshold or the test set. The historical test documents are read (they are already
'seen': earlier work used the test split) to explain the unresolved cases; any hypothesis is then checked on DEVELOPMENT data
(training documents with company-grouped cross-validation, and validation documents), never tuned on test.

Observed facts are separated from hypotheses in the report.

Run (from the project root, needs the temp caches filled by the earlier runs):
    python ragab_nlp/evaluation/classifier_research/phase_a_diagnosis.py
Writes evaluation/results/classifier_research/phase_a_diagnosis.{md,json} and PNG plots.
"""
import sys

sys.dont_write_bytecode = True

import collections
import json
from pathlib import Path

import numpy as np
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
import ml_classifier as M  # noqa: E402
import primary_model as P  # noqa: E402

INTERPRETATION = """**Observed**
1. Every one of the 18 unresolved documents has the CORRECT top-1 class (the model never ranks a wrong class first on validation, test or in
   company-grouped cross-validation). The abstentions are caused by LOW CONFIDENCE, not by wrong answers.
2. 17 of 18 are Invoices: 15 French documents of three companies (ember-bikes-sarl 9 of 9, union-sports-sas 4 of 5, vantage-imports-sas 2 of 2)
   and 2 English ones of cobalt-wholesale-ltd (2 of 4). Only 3 of the 20 test Invoices are resolved. The 18th is a French Purchase Order (union-sports-sas).
   Unresolved probabilities are 0.18-0.25, just under the 0.26 threshold; margins over the runner-up are 0.07-0.16.
3. The same under-confidence appears on DEVELOPMENT data: for unseen companies in company-grouped cross-validation on the training documents the
   median top-1 probability of Invoice is 0.24 (below the threshold) and 57% of Invoices fall under it; packing_slip 30%, purchase_order 23%.
   So the low Invoice confidence is a class-wide property of this model, not a peculiarity of the test split.
4. Invoice confidence falls with distance from the training data: training resubstitution median 0.37, validation 0.30 (45% below the threshold),
   test 0.23 (85% below). The out-of-vocabulary token share rises from 8.5% (training) to 25.6% (validation) and 30.4% (test); unresolved test
   documents have a higher share (36.9%) than resolved ones (29.9%).
5. Probabilities are not calibrated: argmax accuracy is 100% but mean top-1 confidence is 0.50 (validation) and 0.46 (test); ECE (10 equal-width
   bins) 0.50 and 0.54; log loss 0.74 and 0.82. The probability is a ranking score, not a confidence in the usual sense.
6. The model does not depend on the title: removing the title block moves the top-1 probability by 0.013 on average (max 0.038, 60 test documents)
   and leaves argmax accuracy at 100%. The strongest Invoice features are generic (invoice, paid, credit card, payment terms) and occur in many
   training companies (no top-40 feature of any class is confined to two or fewer companies). Some strong bigrams ('terms subtotal', 'card freight',
   'paid tax') mirror the ORDER of the generator's field labels: a possible layout-order artifact (hypothesis; see the ablations).
7. For the French invoices only 5 of the class's 30 strongest features are present (the strongest Invoice features are English), while the
   runner-up classes score near 0: the evidence is thin but one-sided.

**Hypotheses (tested on development data in the next phases, never on the test set)**
- H1: strong L2 regularisation (C=1) on sublinear, L2-normalised tf-idf over 13 classes that share much vocabulary (bill-to, subtotal, payment terms,
  totals) yields flat softmax probabilities; Invoice, Quote, Receipt, Credit note and Packing slip overlap most.
- H2: French documents of unseen companies are under-represented in training (137 French training documents, 9 French invoices), so French evidence
  is thin; a threshold chosen on a validation set that is 76% English then over-rejects French documents.
- H3: a global threshold on an uncalibrated probability produces systematic class-level under-coverage; a calibrated probability and/or a margin
  rule may separate 'correct but flat' from 'genuinely uncertain'.
- H4: character n-grams, weaker regularisation or a discriminative linear SVM may give peakier scores and better French robustness; multilingual
  embeddings may carry French/English terminology across languages.
"""



def doc_row(d, bundle, probs_row, classes, thr):
    order = np.argsort(probs_row)[::-1]
    top3 = [(classes[i], round(float(probs_row[i]), 4)) for i in order[:3]]
    vec = bundle["vectorizer"]
    toks = vec.build_analyzer()(d["text"])
    in_vocab = sum(t in vec.vocabulary_ for t in toks)
    lines = [l.strip() for l in d["text"].splitlines() if l.strip()]
    return {"document_id": d["document_id"], "truth": d["type"], "locale": d["locale"], "company": d["company"], "template": d["template"],
            "source": d["source"], "layout": d["layout"], "pages": d["pages"], "chars": len(d["text"]), "words": len(toks),
            "tokens_in_vocabulary": round(in_vocab / max(1, len(toks)), 3), "nonzero_features": int(vec.transform([d["text"]]).nnz),
            "top3": top3, "top1_probability": top3[0][1], "top1_minus_top2": round(top3[0][1] - top3[1][1], 4), "threshold": thr,
            "top1_correct": top3[0][0] == d["type"], "first_lines": " | ".join(lines[:3])[:140]}


def attribution(d, bundle, cls, k=6):
    vec, model = bundle["vectorizer"], bundle["model"]
    names = np.array(vec.get_feature_names_out())
    x = vec.transform([d["text"]]).toarray()[0]
    coef = model.coef_[list(model.classes_).index(cls)]
    contrib = x * coef
    top = np.argsort(contrib)[::-1][:k]
    sig = np.argsort(coef)[::-1][:30]
    return {"class": cls, "top_positive_features": [(str(names[i]), round(float(contrib[i]), 3)) for i in top if contrib[i] > 0],
            "class_signature_present": f"{int((x[sig] > 0).sum())}/30 of the class's 30 strongest features",
            "sum_contribution": round(float(contrib.sum()), 3)}


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    return "\n".join(out + ["| " + " | ".join("" if c is None else str(c) for c in r) + " |" for r in rows])


def render(report):
    o = report["observed"]
    g = o["grouped_oof_on_training_documents"]
    L = ["# Phase A - why 18 test documents stayed unresolved (diagnosis only)", "",
         "**SYNTHETIC DATASET RESULTS.** Template-generated dataset, generator labels. The historical test documents are already seen "
         "(earlier work used the test split); they are read here to EXPLAIN the abstentions. Nothing was tuned on them.", "",
         f"Model `{report['model_version']}`, global threshold {report['threshold']}. Documents: {json.dumps(o['documents'])}.", "",
         "## 1. Baseline reproduced", "", f"`{json.dumps(o['baseline_reproduction_on_historical_test'])}`", "",
         "## 2. The unresolved documents (OBSERVED)", "",
         md_table(["doc", "true", "lang", "company", "layout", "pages", "chars", "tokens in vocab", "top-3 (probability)", "top1-top2", "top-1 right?"],
                  [[u["document_id"][-6:], u["truth"], u["locale"], u["company"], u["layout"], u["pages"], u["chars"], u["tokens_in_vocabulary"],
                    "; ".join(f"{c} {p}" for c, p in u["top3"]), u["top1_minus_top2"], u["top1_correct"]] for u in o["unresolved_documents"]]), "",
         f"Summary: `{json.dumps(o['unresolved_summary'], ensure_ascii=False)}`", "",
         "Per-document feature attribution (linear model: tf-idf value x class weight) is in the JSON (`explanation`, `runner_up`).", "",
         "## 3. Invoice across splits (OBSERVED)", "",
         md_table(["split", "docs", "companies", "locales", "median P(invoice)", "share below threshold"],
                  [[x["split"], x["documents"], x.get("companies"), x.get("locales"), x.get("median_invoice_probability"), x.get("share_below_threshold")]
                   for x in o["invoice_by_split"]]), "",
         "## 4. Company-grouped out-of-fold probabilities on TRAINING documents (OBSERVED; each document predicted by a model that never saw its company)", "",
         f"argmax accuracy {g['argmax_accuracy']}", "",
         md_table(["class", "median top-1 p", "share below threshold"],
                  [[c, v, g["per_class_share_below_threshold"][c]] for c, v in g["per_class_median_top1_probability"].items()]), "",
         "## 5. Vocabulary coverage (OBSERVED)", "", "```", json.dumps(o["vocabulary_coverage"], indent=1), "```", "",
         "## 6. Title reliance, diagnostic masking with the existing title vocabulary (OBSERVED)", "", "```", json.dumps(o["title_masked_diagnostic"], indent=1), "```", "",
         "## 7. Calibration of the existing model (OBSERVED)", "", "```", json.dumps(o["calibration_existing_model"], indent=1), "```", "",
         "## 8. Template specificity of the strongest features (OBSERVED)", "",
         md_table(["class", "training companies", "top-40 features seen in <=2 companies", "top-10 features (n companies)"],
                  [[c, v["companies_in_training"], v["top40_features_seen_in_<=2_companies"], v["top10_features"]]
                   for c, v in o["feature_template_specificity"]["per_class"].items()]), "",
         "Plots: " + ", ".join(report.get("plots", [])), "",
         "## Interpretation", "", report.get("interpretation_text", "")]
    return "\n".join(L)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    C.RESULTS.mkdir(parents=True, exist_ok=True)
    bundle = P.load_bundle()
    classes = [str(c) for c in bundle["model"].classes_]
    thr = bundle["min_probability"]
    report = {"model_version": bundle["version"], "threshold": thr, "observed": {}, "hypotheses": []}

    docs, skipped = C.load_cached_docs(("train", "validation", "test"))
    test_ids = C.historical_test_ids()
    test = [d for d in docs if d["document_id"] in test_ids]
    tr = json.loads((Path(bundle["directory"]) / "training_report.json").read_text(encoding="utf-8"))
    train_keys = {f"train__{m['type']}__{m['offset']}" for m in tr["training_manifest"]}
    val_keys = {f"validation__{m['type']}__{m['offset']}" for m in tr["validation_manifest"] if m["used_for_threshold"]}
    train = [d for d in docs if d["key"] in train_keys]
    val = [d for d in docs if d["key"] in val_keys]
    report["observed"]["documents"] = {"train(manifest)": len(train), "validation(used for threshold)": len(val), "historical_test": len(test),
                                       "cached_documents_without_metadata_skipped": skipped}

    # ---- 1. reproduce the reported baseline
    def probs_of(ds):
        return bundle["model"].predict_proba(bundle["vectorizer"].transform([d["text"] for d in ds]))
    pt = probs_of(test)
    ans = C.apply_policy(pt, classes, threshold=thr)
    rep = C.selective_metrics([d["type"] for d in test], ans)
    saved = json.loads(C.HISTORICAL_TEST_RESULT.read_text(encoding="utf-8"))["metrics"]
    rep["matches_saved_result"] = (rep["correct"], rep["wrong"], rep["unresolved"]) == (saved["correct"], saved["wrong"], saved["unresolved"])
    report["observed"]["baseline_reproduction_on_historical_test"] = rep

    # ---- 2. the 18 unresolved documents
    unresolved = [doc_row(d, bundle, pt[i], classes, thr) | {"explanation": attribution(d, bundle, d["type"]),
                                                              "runner_up": attribution(d, bundle, classes[np.argsort(pt[i])[::-1][1]])}
                  for i, d in enumerate(test) if ans[i] == "unresolved"]
    report["observed"]["unresolved_documents"] = unresolved
    report["observed"]["unresolved_summary"] = {
        "count": len(unresolved), "by_true_class": dict(collections.Counter(u["truth"] for u in unresolved)),
        "top1_correct": sum(u["top1_correct"] for u in unresolved), "by_company": dict(collections.Counter((u["company"], u["locale"]) .__repr__() for u in unresolved)),
        "probability_range": [min(u["top1_probability"] for u in unresolved), max(u["top1_probability"] for u in unresolved)],
        "margin_range": [min(u["top1_minus_top2"] for u in unresolved), max(u["top1_minus_top2"] for u in unresolved)]}

    # ---- 3. invoice: training vs validation vs test
    def inv_stats(ds, name):
        ds = [d for d in ds if d["type"] == "invoice"]
        if not ds:
            return {"split": name, "documents": 0}
        p = probs_of(ds)[:, classes.index("invoice")]
        return {"split": name, "documents": len(ds), "companies": len({d["company"] for d in ds}), "locales": dict(collections.Counter(d["locale"] for d in ds)),
                "sources": dict(collections.Counter(d["source"] for d in ds)), "mean_chars": round(float(np.mean([len(d["text"]) for d in ds])), 0),
                "median_invoice_probability": round(float(np.median(p)), 4), "share_below_threshold": round(float((p < thr).mean()), 3)}
    report["observed"]["invoice_by_split"] = [inv_stats(train, "train (resubstitution: the model saw these)"), inv_stats(val, "validation"), inv_stats(test, "test")]

    # ---- 4. group-aware out-of-fold probabilities on TRAINING documents: does unseen-company invoice confidence look like the test?
    texts = [d["text"] for d in train]; y = np.array([d["type"] for d in train]); groups = [d["company"] for d in train]
    cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=0)
    oof = np.zeros((len(train), len(classes)))
    for tri, tei in cv.split(texts, y, groups):
        vec = M.make_vectorizer("word"); mdl = M.make_model(1.0)
        xtr = vec.fit_transform([texts[i] for i in tri]); mdl.fit(xtr, y[tri])
        pr = mdl.predict_proba(vec.transform([texts[i] for i in tei]))
        for j, c in enumerate(mdl.classes_):
            oof[np.ix_(tei, [classes.index(c)])] = pr[:, [j]]
    report["observed"]["grouped_oof_on_training_documents"] = {
        "argmax_accuracy": round(float((np.array(classes)[oof.argmax(1)] == y).mean()), 4),
        "per_class_median_top1_probability": {c: round(float(np.median(oof.max(1)[y == c])), 3) for c in classes},
        "per_class_share_below_threshold": {c: round(float((oof.max(1)[y == c] < thr).mean()), 3) for c in classes}}

    # ---- 5. per-class probability and coverage on validation vs test (threshold effect by class)
    pv = probs_of(val)
    per_class = {}
    for c in classes:
        row = {}
        for name, ds, pp in (("validation", val, pv), ("test", test, pt)):
            idx = [i for i, d in enumerate(ds) if d["type"] == c]
            if idx:
                top = pp[idx].max(1)
                row[name] = {"n": len(idx), "median_top1": round(float(np.median(top)), 3), "share_below_threshold": round(float((top < thr).mean()), 3)}
        per_class[c] = row
    report["observed"]["per_class_threshold_effect"] = per_class

    # ---- 6. out-of-vocabulary / density
    def mean_stat(ds, f):
        return round(float(np.mean([f(d) for d in ds])), 3) if ds else None
    an = bundle["vectorizer"].build_analyzer(); voc = bundle["vectorizer"].vocabulary_
    def oov(d):
        t = an(d["text"]); return 1 - sum(x in voc for x in t) / max(1, len(t))
    report["observed"]["vocabulary_coverage"] = {
        "oov_fraction_train_resubstitution": mean_stat(train, oov), "oov_validation": mean_stat(val, oov), "oov_test": mean_stat(test, oov),
        "oov_test_resolved": mean_stat([d for i, d in enumerate(test) if ans[i] != "unresolved"], oov),
        "oov_test_unresolved": mean_stat([d for i, d in enumerate(test) if ans[i] == "unresolved"], oov),
        "nonzero_features_test_resolved": mean_stat([d for i, d in enumerate(test) if ans[i] != "unresolved"], lambda d: bundle["vectorizer"].transform([d["text"]]).nnz),
        "nonzero_features_test_unresolved": mean_stat([d for i, d in enumerate(test) if ans[i] == "unresolved"], lambda d: bundle["vectorizer"].transform([d["text"]]).nnz)}

    # ---- 7. template specificity of the features (dataset artifacts)
    xt = bundle["vectorizer"].transform([d["text"] for d in train])
    comp_of = np.array([d["company"] for d in train]); companies = sorted(set(comp_of))
    n_comp = np.zeros(xt.shape[1])
    for c in companies:
        n_comp += (xt[comp_of == c].sum(0).A1 > 0)
    names = np.array(bundle["vectorizer"].get_feature_names_out())
    spec = {}
    for ci, c in enumerate(classes):
        w = bundle["model"].coef_[ci]; pos = np.argsort(w)[::-1][:40]
        class_companies = len({d["company"] for d in train if d["type"] == c})
        few = [str(names[i]) for i in pos if n_comp[i] <= 2]
        spec[c] = {"companies_in_training": class_companies, "top40_features_seen_in_<=2_companies": len(few), "examples": few[:6],
                   "top10_features": [(str(names[i]), int(n_comp[i])) for i in pos[:10]]}
    report["observed"]["feature_template_specificity"] = {"note": "n companies of the training sample in which a feature occurs", "per_class": spec}

    # ---- 8. title reliance (diagnostic only): masking the title blocks with the existing vocabulary
    sys.path.insert(0, str(C.ROOT / "understanding"))
    import label_matcher  # noqa: E402
    vocab_index, _ = label_matcher.load_vocabulary(C.ROOT / "config" / "label_vocabulary.json")
    def masked_eval(ds, name):
        m = [C.mask_titles(d["reading"], vocab_index) for d in ds]
        txt = [M.reading_text(r) or "" for r in m]
        pp = bundle["model"].predict_proba(bundle["vectorizer"].transform(txt))
        a = C.apply_policy(pp, classes, threshold=thr)
        s = C.selective_metrics([d["type"] for d in ds], a)
        s["argmax_accuracy"] = round(float((np.array(classes)[pp.argmax(1)] == np.array([d["type"] for d in ds])).mean()), 4)
        s["title_blocks_removed_mean"] = round(float(np.mean([r["_masked_blocks"] for r in m])), 2)
        s["documents_with_no_title_found"] = int(sum(1 for r in m if r["_masked_blocks"] == 0))
        return {name: s}
    report["observed"]["title_masked_diagnostic"] = masked_eval(val, "validation") | masked_eval(test, "test")

    # ---- 9. calibration of the existing model
    def cal(ds, pp, name):
        yi = np.array([classes.index(d["type"]) for d in ds])
        m = C.probability_metrics(pp, yi, classes); m.pop("reliability_table")
        return {name: m}
    report["observed"]["calibration_existing_model"] = cal(val, pv, "validation") | cal(test, pt, "test")

    # ---- plots
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(11, 4.5))
        data, labels = [], []
        for c in classes:
            for name, ds, pp in (("val", val, pv), ("test", test, pt)):
                idx = [i for i, d in enumerate(ds) if d["type"] == c]
                if idx:
                    data.append(pp[idx].max(1)); labels.append(f"{c[:9]}\n{name}")
        ax.boxplot(data, tick_labels=labels, showfliers=True)
        ax.axhline(thr, color="red", ls="--", label=f"threshold {thr}")
        ax.set_ylabel("top-1 probability"); ax.legend(); ax.tick_params(axis="x", labelsize=6, rotation=90)
        ax.set_title("Top-1 probability by true class (validation vs historical test), existing model")
        fig.tight_layout(); fig.savefig(C.RESULTS / "phase_a_top1_probability_by_class.png", dpi=110); plt.close(fig)
        fig, ax = plt.subplots(figsize=(4.5, 4.5))
        for name, ds, pp in (("validation", val, pv), ("test", test, pt)):
            conf = pp.max(1); ok = np.array(classes)[pp.argmax(1)] == np.array([d["type"] for d in ds])
            e, tab = C.ece(conf, ok)
            ax.plot([t["mean_confidence"] for t in tab], [t["accuracy"] for t in tab], "o-", label=f"{name} (ECE {e:.2f})")
        ax.plot([0, 1], [0, 1], "k--", lw=0.8); ax.set_xlabel("mean confidence"); ax.set_ylabel("accuracy"); ax.legend(); ax.set_title("Reliability (existing model)")
        fig.tight_layout(); fig.savefig(C.RESULTS / "phase_a_reliability.png", dpi=110); plt.close(fig)
        report["plots"] = ["phase_a_top1_probability_by_class.png", "phase_a_reliability.png"]
    except Exception as exc:  # plots are optional
        report["plots"] = [f"not produced: {exc}"]

    report["interpretation_text"] = INTERPRETATION
    (C.RESULTS / "phase_a_diagnosis.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    (C.RESULTS / "phase_a_diagnosis.md").write_text(render(report), encoding="utf-8")
    print(json.dumps({k: report["observed"][k] for k in ("documents", "baseline_reproduction_on_historical_test", "unresolved_summary",
                                                           "invoice_by_split", "vocabulary_coverage", "title_masked_diagnostic", "calibration_existing_model")}, indent=1, ensure_ascii=False))
    print("grouped OOF:", json.dumps(report["observed"]["grouped_oof_on_training_documents"], indent=1))


if __name__ == "__main__":
    main()
