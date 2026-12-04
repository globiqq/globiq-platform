"""Bundle format `primary-2`: a scikit-learn Pipeline over `features.document_fields` + a calibration and decision policy.

Files:  classifier.joblib (Pipeline: FeatureUnion of FieldVec/LayoutVec -> linear classifier), decision_policy.json, training_report.json.
Policy: temperature T (calibrated p = softmax(log p_raw / T)), min_probability and min_margin applied to the CALIBRATED scores, optional
        class_thresholds, preprocessing_version (must equal features.PREPROCESSING_VERSION, otherwise the bundle is refused: training and
        inference must preprocess identically).

Calibration is temperature scaling fitted on out-of-fold predictions of unseen companies; it is a rescaling of the model's scores that makes them
better behaved, NOT a guarantee about documents unlike the development data (a template-generated dataset).
"""
import sys

sys.dont_write_bytecode = True

from pathlib import Path

import joblib
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import features as FT  # noqa: E402

FORMAT = "primary-2"
CLASSIFIER_FILE = "classifier.joblib"
REQUIRED = (CLASSIFIER_FILE, "decision_policy.json")


def load(directory, policy, unavailable):
    """Load the pipeline of a primary-2 bundle. `unavailable(directory, problem)` builds the error (raised by the caller's exception type)."""
    directory = Path(directory)
    missing = [n for n in REQUIRED if not (directory / n).is_file()]
    if missing:
        raise FileNotFoundError(f"missing file(s) {', '.join(missing)}")
    if policy.get("preprocessing_version") != FT.PREPROCESSING_VERSION:
        raise ValueError(f"the bundle was trained with preprocessing '{policy.get('preprocessing_version')}' but this code is "
                         f"'{FT.PREPROCESSING_VERSION}': retrain the model so training and inference preprocess identically")
    pipe = joblib.load(directory / CLASSIFIER_FILE)
    return {"pipeline": pipe, "classes": [str(c) for c in pipe.classes_], "temperature": float(policy.get("temperature", 1.0)),
            "min_margin": float(policy.get("min_margin", 0.0)), "class_thresholds": dict(policy.get("class_thresholds") or {})}


def softmax(z, t=1.0):
    z = np.asarray(z, float) / t
    z = z - z.max(axis=-1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=-1, keepdims=True)


def raw_probabilities(pipe, fields):
    clf = pipe.steps[-1][1]
    if hasattr(pipe, "predict_proba"):
        return pipe.predict_proba([fields])[0]
    return softmax(pipe.decision_function([fields])[0])


def classify(bundle, pages):
    """Scores for one document given its text_readable pages. Returns raw and calibrated top-3 and the decision (no side effects)."""
    fields = FT.document_fields({"pages": pages})
    raw = raw_probabilities(bundle["pipeline"], fields)
    cal = softmax(np.log(np.clip(raw, 1e-9, 1)), bundle["temperature"])
    order = np.argsort(cal)[::-1]
    classes = bundle["classes"]
    top = [(classes[i], round(float(cal[i]), 4), round(float(raw[i]), 4)) for i in order[:3]]
    p1, m = float(cal[order[0]]), float(cal[order[0]] - cal[order[1]])
    label = classes[order[0]]
    threshold = bundle["class_thresholds"].get(label, bundle["min_probability"])
    if p1 < threshold:
        accepted, reason = False, "ml_calibrated_probability_below_threshold"
    elif m < bundle["min_margin"]:
        accepted, reason = False, "ml_margin_to_second_class_below_minimum"
    else:
        accepted, reason = True, "ml_calibrated_probability_and_margin_ok"
    return {"predicted_label": label, "probability": round(float(raw[order[0]]), 4), "calibrated_probability": round(p1, 4), "margin": round(m, 4),
            "top": top, "accepted": accepted, "reason": reason, "threshold_used": threshold, "fields": fields}


def explain(bundle, pages, label, k=6):
    """Evidence for a linear pipeline: the features with the largest positive contribution (tf-idf value x class weight) to `label`,
    each located in the first text block that contains it (page, block order, quote). Char n-gram features are reported without a block."""
    pipe = bundle["pipeline"]
    clf = pipe.steps[-1][1]
    if not hasattr(clf, "coef_"):
        return []
    fields = FT.document_fields({"pages": pages})
    feat = pipe.steps[0][1]
    x = feat.transform([fields])
    names = feat.get_feature_names_out()
    coef = clf.coef_[list(clf.classes_).index(label)]
    x = x.tocsr()
    contrib = x.multiply(coef).tocsr()
    idx = contrib.indices[np.argsort(contrib.data)[::-1][:k * 3]]
    analyzers = {}
    for name, t in feat.transformer_list:
        if isinstance(t, FT.FieldVec):
            analyzers[t.field] = (t.vec_.build_analyzer(), t.vec_.analyzer)
    out = []
    for j in idx:
        value = float(contrib[0, j])
        if value <= 0:
            continue
        prefix, _, term = str(names[j]).partition("__")
        field = prefix.rstrip("0123456789")            # transformer names are '<field><index>'
        item = {"term": term, "contribution": round(value, 4), "field": field}
        an = analyzers.get(field)
        if an and an[1] == "word":
            for p in pages:
                for b in p.get("blocks", []):
                    if b.get("type") == "text" and term in an[0](b.get("text") or ""):
                        item.update(page_number=p["page_number"], block_order=b["order"], quote=(b["text"].strip()[:100]))
                        break
                if "page_number" in item:
                    break
        out.append(item)
        if len(out) == k:
            break
    return out
