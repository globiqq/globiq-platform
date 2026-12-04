"""Train the PRIMARY document-type classifier (TF-IDF + Logistic Regression) and write its model bundle.

Data discipline (every step is recorded in the training report):
  * TRAIN split   : fits the TF-IDF vectorizer and the model, and chooses features/C by cross-validation INSIDE the
                    training sample. The CV is GROUP-aware (all documents of one company stay in one fold) when the
                    dataset metadata could be read, so one company cannot sit on both sides of a fold.
  * VALIDATION    : used ONLY to choose the confidence threshold (coverage-floor policy, primary_model.select_threshold).
                    Validation documents that share a company with the training sample, or whose text is identical to a
                    training text, are excluded from that choice and listed. The vectorizer is never fitted on them.
  * TEST split    : never read here. It is used only by evaluation/evaluate_classifier.py for the final numbers.
  * Track B / real documents: never used.

Labels are the dataset config names (generator labels, not human-verified); they are the training target only.
Company/template metadata is used only for CV groups and for the audit, never as a feature.

Writes to ragab_nlp/understanding/classification/ml/artifacts/primary/ (the archived first experiment in artifacts/legacy_experiment/ is not touched):
    tfidf_vectorizer.joblib  logreg_model.joblib  decision_policy.json  training_report.json

Run (from the project root; needs network unless everything is already cached):
    python ragab_nlp/understanding/classification/ml/train_primary.py
    python ragab_nlp/understanding/classification/ml/train_primary.py --offline          # only documents already in the temp cache
"""
import sys

sys.dont_write_bytecode = True

import argparse
import collections
import hashlib
import json
import platform
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import sklearn
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import dataset_access as DA  # noqa: E402
import ml_classifier as M  # noqa: E402
import primary_model as P  # noqa: E402

GRID_C = (1.0, 10.0, 100.0)
MIN_DOCS_PER_CLASS = 10
MIN_VALIDATION_DOCS_WARNING = 100


def brief(doc, **extra):
    return {"type": doc["type"], "split": doc["split"], "offset": doc["offset"], "document_id": doc["document_id"],
            "company": doc.get("company"), "template": doc.get("template"), "locale": doc.get("locale"),
            "text_sha256": hashlib.sha256(doc["text"].encode("utf-8")).hexdigest() if doc.get("text") else None, **extra}


def make_cv(y, groups, folds):
    """Group-aware stratified CV when every document has a company; plain stratified CV otherwise."""
    classes = sorted(set(y))
    if groups is not None:
        per_class_groups = min(len({g for g, label in zip(groups, y) if label == c}) for c in classes)
        n = max(2, min(folds, per_class_groups))
        return StratifiedGroupKFold(n_splits=n, shuffle=True, random_state=M.SEED), n, True
    n = max(2, min(folds, min(collections.Counter(y).values())))
    return StratifiedKFold(n_splits=n, shuffle=True, random_state=M.SEED), n, False


def select_features(texts, y, groups, folds):
    cv, n_folds, grouped = make_cv(y, groups, folds)
    grid = []
    print(f"\n{n_folds}-fold {'GROUP (company)' if grouped else 'plain stratified'} cross-validation on the training sample "
          "(vectorizer re-fitted in every fold):")
    for kind in M.FEATURE_KINDS:
        for c in GRID_C:
            pipe = Pipeline([("tfidf", M.make_vectorizer(kind)), ("clf", M.make_model(c))])
            pred = cross_val_predict(pipe, texts, y, cv=cv, groups=groups if grouped else None)
            row = {"features": kind, "C": c, "cv_accuracy": round(float(accuracy_score(y, pred)), 4),
                   "cv_macro_f1": round(float(f1_score(y, pred, average="macro")), 4)}
            grid.append(row)
            print(f"  features={kind:<10} C={c:<6} cv_accuracy={row['cv_accuracy']:.4f}  cv_macro_f1={row['cv_macro_f1']:.4f}", flush=True)
    order = {k: i for i, k in enumerate(M.FEATURE_KINDS)}
    best = sorted(grid, key=lambda r: (-r["cv_macro_f1"], r["C"], order[r["features"]]))[0]
    return grid, best, n_folds, grouped


def unseen_class_probe(train_docs, val_docs, best, threshold):
    """INFORMATION ONLY: for each class, train WITHOUT it (train documents only) and see how many VALIDATION documents of that
    class are still given a confident answer. Shows what the threshold does with a document type the model does not know."""
    rows = []
    for cls in sorted({d["type"] for d in train_docs}):
        mine = [d for d in val_docs if d["type"] == cls]
        rest = [d for d in train_docs if d["type"] != cls]
        if not mine or not rest:
            rows.append({"left_out_class": cls, "validation_documents": len(mine), "note": "no validation documents"})
            continue
        vec, model = P.fit_primary([d["text"] for d in rest], [d["type"] for d in rest], best["features"], best["C"])
        probs = model.predict_proba(vec.transform([d["text"] for d in mine])).max(axis=1)
        rows.append({"left_out_class": cls, "validation_documents": len(mine),
                     "confidently_misclassified": int((probs >= threshold).sum()),
                     "below_threshold_unresolved": int((probs < threshold).sum()),
                     "median_top_probability": round(float(np.median(probs)), 4)})
    return rows


def main():
    parser = argparse.ArgumentParser(description="Train the primary TF-IDF + Logistic Regression document-type classifier.")
    parser.add_argument("--per-type-train", type=int, default=30)
    parser.add_argument("--per-type-validation", type=int, default=20)
    parser.add_argument("--pause", type=float, default=2.0)
    parser.add_argument("--offline", action="store_true", help="only documents already in the temp cache (no network at all)")
    parser.add_argument("--no-metadata", action="store_true", help="skip company/template metadata: plain CV and no company audit (reported)")
    parser.add_argument("--cv-folds", type=int, default=5)
    parser.add_argument("--coverage-floor", type=float, default=0.95,
                        help="the threshold may reject at most (1 - floor) of the validation answers that were right")
    parser.add_argument("--models-dir", default=str(P.DEFAULT_MODELS_DIR))
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    with_meta = not args.no_metadata

    print(f"Collecting TRAIN documents (up to {args.per_type_train} per class)...")
    train_all, train_fail = DA.collect_documents("train", args.per_type_train, 0, args.pause, args.offline, with_meta)
    print(f"Collecting VALIDATION documents (up to {args.per_type_validation} per class; used only for the threshold)...")
    val_all, val_fail = DA.collect_documents("validation", args.per_type_validation, 0, args.pause, args.offline, with_meta)

    no_text_train = [brief({**d, "text": None}) for d in train_all if not d["text"]]
    train = [d for d in train_all if d["text"]]
    counts = {t: sum(1 for d in train if d["type"] == t) for t in DA.TYPES}
    learned = [t for t in DA.TYPES if counts[t] >= MIN_DOCS_PER_CLASS]
    not_learned = {t: counts[t] for t in DA.TYPES if counts[t] < MIN_DOCS_PER_CLASS}
    if len(learned) < 2:
        sys.exit(f"STOP: fewer than 2 classes have at least {MIN_DOCS_PER_CLASS} training documents: {counts}")
    train = [d for d in train if d["type"] in learned]
    texts, y = [d["text"] for d in train], [d["type"] for d in train]
    groups = [d["company"] for d in train] if all(d["company"] for d in train) else None
    print(f"\nTraining documents: {len(train)} in {len(learned)} classes; not learned: {not_learned or 'none'}; "
          f"failures: {len(train_fail)}; no readable text: {len(no_text_train)}; "
          f"companies: {len(set(groups)) if groups else 'unknown (metadata missing)'}")

    grid, best, n_folds, grouped = select_features(texts, y, groups, args.cv_folds)
    print(f"\nChosen (highest CV macro-F1; ties -> smaller C, simpler features): features={best['features']}  C={best['C']}")

    # ---- final fit: the vectorizer sees TRAINING text only ----
    vectorizer, model = P.fit_primary(texts, y, best["features"], best["C"])
    resub = model.predict(vectorizer.transform(texts))

    # ---- validation: audit, exclusions, threshold ----
    val = [d for d in val_all if d["text"] and d["type"] in learned]
    summary, flags = DA.audit_against_reference(train, val, vectorizer)
    excluded = [d for d in val if flags[d["document_id"]]["shared_company"] or flags[d["document_id"]]["identical_text"]
                or flags[d["document_id"]]["identical_text_digits_masked"]]
    ex_ids = {d["document_id"] for d in excluded}
    val_used = [d for d in val if d["document_id"] not in ex_ids]
    if not val_used:
        sys.exit("STOP: no usable validation document is left (none obtained, or all share a company/text with the training sample). "
                 "A threshold cannot be chosen without validation data and none is invented.")
    probs = model.predict_proba(vectorizer.transform([d["text"] for d in val_used]))
    top = probs.max(axis=1)
    pred = [str(model.classes_[i]) for i in probs.argmax(axis=1)]
    correct = [p == d["type"] for p, d in zip(pred, val_used)]
    threshold, table = P.select_threshold(top, correct, args.coverage_floor)
    chosen = next(r for r in table if r["threshold"] == threshold)
    val_accuracy = round(float(np.mean(correct)), 4)
    print(f"\nValidation (threshold selection only): {len(val_used)} documents used, {len(excluded)} excluded "
          f"(shared company / identical text); accuracy without any threshold {val_accuracy}")
    print(f"Threshold chosen on validation: {threshold}  (coverage floor {args.coverage_floor}; accepted {chosen['accepted']}/{len(val_used)}, "
          f"accepted wrong {chosen['accepted_wrong']}, rejected correct {chosen['rejected_correct']}, rejected wrong {chosen['rejected_wrong']})")
    locales = dict(collections.Counter(d.get("locale") or "unknown" for d in val_used))
    warnings = []
    if len(val_used) < MIN_VALIDATION_DOCS_WARNING:
        warnings.append(f"only {len(val_used)} validation documents were usable: the threshold is weakly supported")
    if summary["evaluation_documents_with_unknown_metadata"]:
        warnings.append("some validation documents have no company metadata: the company audit cannot vouch for them")
    if not grouped:
        warnings.append("CV was NOT group-aware (company metadata missing or --no-metadata): CV scores are more optimistic")
    if not with_meta:
        warnings.append("metadata was skipped: no company/template audit was possible")
    for w in warnings:
        print("WARNING:", w)
    probe = unseen_class_probe(train, val_used, best, threshold)

    policy = {"format": P.BUNDLE_FORMAT, "min_probability": threshold, "policy_name": "coverage_floor_on_validation",
              "coverage_floor": args.coverage_floor, "features": best["features"], "C": best["C"],
              "selected_on": {"split": "validation", "documents_used": len(val_used), "documents_excluded": len(excluded),
                              "locales": locales},
              "probabilities_calibrated": False,
              "meaning": "the top class is accepted only if its probability is >= min_probability; otherwise the document stays "
                         "'unresolved'. Logistic Regression probabilities are not calibrated and this is not an error-rate guarantee.",
              "no_fallback": "an unresolved document is NOT passed to the rule-based classifier"}
    registry = json.loads((DA.ROOT / "config" / "document_types.json").read_text(encoding="utf-8"))["document_types"]
    names = np.array(vectorizer.get_feature_names_out())
    report = {
        "what": "PRIMARY TF-IDF + Logistic Regression document-type classifier. Trained on the TRAIN split only; validation used only "
                "for the confidence threshold; test never read.",
        "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "command": "python " + " ".join(sys.argv),
        "environment": {"python": platform.python_version(), "scikit_learn": sklearn.__version__, "numpy": np.__version__,
                        "random_state": M.SEED},
        "dataset_note": "AyoubChLin/Company-document-dataset-v2: template-generated; labels = dataset config names (generator labels, "
                        "not human-verified). Results from this model are SYNTHETIC DATASET RESULTS.",
        "training_data": {"split": "train", "per_type_requested": args.per_type_train, "documents_used": len(train),
                          "documents_per_class": counts, "classes_learned": learned,
                          "classes_not_learned_too_few_documents": not_learned,
                          "failures": train_fail, "documents_without_readable_text": no_text_train,
                          "companies": len(set(groups)) if groups else None,
                          "types_in_registry_without_training_data": sorted(t["id"] for t in registry if t["id"] not in learned)},
        "model_selection": {"method": f"{n_folds}-fold {'group (company)' if grouped else 'plain'} stratified cross-validation inside the "
                                      "training sample; vectorizer re-fitted in every fold; validation/test never used",
                            "group_aware": grouped, "grid": grid, "chosen": best},
        "final_model": {"features": best["features"], "C": best["C"], "solver": "lbfgs (multinomial)", "class_weight": "balanced",
                        "max_iter": 3000, "n_features": int(len(names)), "classes": [str(c) for c in model.classes_],
                        "vectorizer_fitted_on": "training texts only"},
        "training_set_resubstitution": {"accuracy": round(float(accuracy_score(y, resub)), 4),
                                        "note": "on the documents the model was fitted on; not a generalization measure"},
        "validation": {"split": "validation", "purpose": "choose the confidence threshold ONLY", "per_type_requested": args.per_type_validation,
                       "documents_obtained": len(val_all), "documents_used": len(val_used), "failures": val_fail,
                       "excluded_from_threshold_selection": [brief(d) for d in excluded],
                       "locales_used": locales,
                       "accuracy_without_threshold": val_accuracy,
                       "audit_against_training": summary,
                       "threshold_table": table, "chosen_threshold": threshold, "chosen_row": chosen,
                       "note": "validation is development data for the threshold, not a final result"},
        "unseen_class_probe_informational": {
            "what": "model retrained WITHOUT one class (train documents only); validation documents of that class are then 'unknown "
                    "type' documents. Shows how often the threshold catches a type the model cannot name. Not used to choose the threshold.",
            "rows": probe},
        "warnings": warnings,
        "limitations": [
            "dataset is template-generated; a high score here is not evidence of accuracy on real documents",
            "validation/test contain only a few companies per type (see the dataset audit) and differ in language mix from train",
            "the model can only name the types it was trained on; other types are confidently misclassified or fall below the threshold",
            "Logistic Regression probabilities are not calibrated",
            "only text-layer PDFs were used; nothing here says how the model behaves on OCR text"],
        "training_manifest": [brief(d, n_chars=len(d["text"])) for d in train],
        "validation_manifest": [brief(d, used_for_threshold=d["document_id"] not in ex_ids) for d in val],
        "top_weighted_features_per_class": {str(cls): [str(n) for n in names[np.argsort(model.coef_[i])[::-1][:8]]]
                                            for i, cls in enumerate(model.classes_)},
        "artifacts": {"vectorizer": M.VECTORIZER_FILE, "model": M.MODEL_FILE, "policy": P.POLICY_FILE, "report": M.REPORT_FILE}}
    P.save_bundle(args.models_dir, vectorizer, model, policy, report)
    print(f"\nSaved bundle to {args.models_dir}: {M.VECTORIZER_FILE}, {M.MODEL_FILE}, {P.POLICY_FILE}, {M.REPORT_FILE}")
    print("Next: evaluate on the TEST split (evaluation/evaluate_classifier.py). Nothing from the test split was used here.")


if __name__ == "__main__":
    main()
