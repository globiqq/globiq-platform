"""The PRIMARY document-type model: bundle format, loading, prediction, threshold selection.

This module reuses the existing TF-IDF + Logistic Regression code of `ml_classifier.py` (features, model,
prediction, text extraction) and adds only what a production path needs:

  * a model BUNDLE = vectorizer + model + decision policy (+ training report), in one folder;
  * loading that fails LOUDLY and tells the user how to train it (never a silent switch to the rule-based
    classifier);
  * the decision rule: the top class is accepted only if its probability is at or above the threshold stored
    in the bundle; otherwise the document stays `unresolved`;
  * threshold selection from VALIDATION predictions only (coverage-floor policy, see `select_threshold`).

Logistic Regression probabilities are NOT calibrated probabilities. They are scores in [0, 1] that sum to 1
over the classes the model knows; the threshold is a decision rule chosen on validation data, not a promise
about the error rate on other documents.

The model can only name types it was trained on. A document of any other type is either given a wrong known
type with high probability or, with luck, stays below the threshold: this module cannot tell the two apart.
"""
import sys

sys.dont_write_bytecode = True

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ml_classifier as M  # noqa: E402  (existing module, reused unchanged)

DEFAULT_MODELS_DIR = HERE / "artifacts" / "primary"   # the archived first experiment is in artifacts/legacy_experiment/
POLICY_FILE = "decision_policy.json"
BUNDLE_FORMAT = "primary-1"
TRAIN_COMMAND = "python ragab_nlp/understanding/classification/ml/train_primary.py"
REQUIRED_FILES = (M.VECTORIZER_FILE, M.MODEL_FILE, POLICY_FILE)
METHOD_ID = "ml_tfidf_logreg"


class MLClassifierUnavailable(RuntimeError):
    """The primary ML classifier cannot be used. Never answered by falling back to another classifier."""


def unavailable_message(models_dir, problem):
    return (f"The primary ML document-type classifier is not available: {problem} (models folder: {models_dir}). "
            "The rule-based classifier is NOT used instead. Train the model first, from the project root: "
            f"{TRAIN_COMMAND}   (or pass --models-dir / models_dir pointing at a trained bundle). "
            "For the experimental rule-based baseline use type_method='rules_baseline' explicitly.")


def _read_policy(directory):
    if not (directory / POLICY_FILE).is_file():
        raise MLClassifierUnavailable(unavailable_message(directory, f"missing file(s) {POLICY_FILE}"))
    try:
        policy = json.loads((directory / POLICY_FILE).read_text(encoding="utf-8"))
        threshold = float(policy["min_probability"])
        if policy.get("format") not in (BUNDLE_FORMAT, "primary-2") or not 0.0 <= threshold <= 1.0:
            raise ValueError("unexpected format or threshold outside [0, 1]")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise MLClassifierUnavailable(unavailable_message(directory, f"{POLICY_FILE} is unusable ({exc})")) from exc
    return policy, threshold


def load_bundle(models_dir=None):
    """Load the primary bundle (format primary-1 or primary-2) or raise MLClassifierUnavailable with an actionable message."""
    directory = Path(models_dir) if models_dir else DEFAULT_MODELS_DIR
    policy, threshold = _read_policy(directory)
    if policy["format"] == "primary-2":
        import pipeline_bundle as PB
        try:
            extra = PB.load(directory, policy, unavailable_message)
        except Exception as exc:
            raise MLClassifierUnavailable(unavailable_message(directory, f"the primary-2 bundle could not be loaded ({type(exc).__name__}: {exc})")) from exc
        digest = hashlib.sha256()
        for name in PB.REQUIRED:
            digest.update((directory / name).read_bytes())
        return {"format": "primary-2", "directory": str(directory), "policy": policy, "min_probability": threshold, **extra,
                "version": f"{policy.get('model_family', 'tfidf')}-{digest.hexdigest()[:12]}"}
    missing = [name for name in REQUIRED_FILES if not (directory / name).is_file()]
    if missing:
        raise MLClassifierUnavailable(unavailable_message(directory, f"missing file(s) {', '.join(missing)}"))
    try:
        vectorizer, model = M.load_artifacts(directory)
    except Exception as exc:  # joblib/sklearn raise many types for version or corruption problems
        raise MLClassifierUnavailable(unavailable_message(
            directory, f"the saved model could not be loaded ({type(exc).__name__}: {exc}); it was probably saved with an "
                       "incompatible scikit-learn version, so retrain it with the installed one")) from exc
    digest = hashlib.sha256()
    for name in REQUIRED_FILES:
        digest.update((directory / name).read_bytes())
    return {"format": BUNDLE_FORMAT, "directory": str(directory), "vectorizer": vectorizer, "model": model, "policy": policy,
            "min_probability": threshold, "classes": [str(c) for c in model.classes_],
            "version": "tfidf-logreg-" + digest.hexdigest()[:12]}


def classify_text(bundle, text):
    """Raw model answer for one text: top class, its probability, the top three. No decision is made here."""
    label, prob, top = M.predict_texts(bundle["vectorizer"], bundle["model"], [text])[0]
    return {"predicted_label": label, "probability": prob, "top": top}


def decide(bundle, prediction):
    """The decision rule: accept the top class only at or above the stored threshold."""
    return prediction["probability"] >= bundle["min_probability"]


def fit_primary(train_texts, train_labels, features, c):
    """Fit the vectorizer and the model on TRAINING texts only (the vectorizer never sees any other text)."""
    vectorizer = M.make_vectorizer(features)
    x = vectorizer.fit_transform(list(train_texts))
    model = M.make_model(c).fit(x, list(train_labels))
    return vectorizer, model


def select_threshold(top_probabilities, is_correct, coverage_floor=0.95, step=0.01):
    """Coverage-floor policy, VALIDATION predictions only.

    Among thresholds t = 0.00, 0.01, ... 0.99 keep those for which at least `coverage_floor` of the validation
    documents that the model classified CORRECTLY still have probability >= t; take the LARGEST such t.
    Raising t rejects more uncertain answers (wrong ones included); the floor stops it from rejecting more than
    (1 - coverage_floor) of the answers that were right. It is a decision rule, not a calibration, and it gives
    no guarantee about documents unlike the validation set (validation is mostly English; see the report).
    Returns (threshold, rows) where rows is the whole table for the report."""
    probs = [float(p) for p in top_probabilities]
    ok = [bool(x) for x in is_correct]
    if len(probs) != len(ok) or not probs:
        raise ValueError("select_threshold needs one probability and one correctness flag per validation document")
    total_ok = sum(ok)
    if total_ok == 0:
        raise ValueError("no validation document was classified correctly: a threshold cannot be chosen from this model")
    rows, best = [], 0.0
    for i in range(int(round(1 / step))):
        t = round(i * step, 4)
        kept_ok = sum(1 for p, c in zip(probs, ok) if c and p >= t)
        kept_wrong = sum(1 for p, c in zip(probs, ok) if not c and p >= t)
        accepted = kept_ok + kept_wrong
        rows.append({"threshold": t, "accepted": accepted, "accepted_wrong": kept_wrong,
                     "rejected_correct": total_ok - kept_ok, "rejected_wrong": (len(ok) - total_ok) - kept_wrong,
                     "coverage_of_correct": round(kept_ok / total_ok, 4),
                     "coverage": round(accepted / len(probs), 4)})
        if kept_ok / total_ok >= coverage_floor:
            best = t
    return best, rows


def save_bundle(directory, vectorizer, model, policy, report):
    directory = Path(directory)
    M.save_artifacts(vectorizer, model, directory)
    (directory / POLICY_FILE).write_text(json.dumps(policy, indent=2, ensure_ascii=False), encoding="utf-8")
    (directory / M.REPORT_FILE).write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
