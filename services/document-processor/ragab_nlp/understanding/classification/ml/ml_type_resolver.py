"""U4 (PRIMARY) - document type by the TF-IDF + Logistic Regression model.

Builds the `type_resolution` of the Understanding result from the primary ML bundle. The shape is the one
Extraction and Phase 3 already read (`status`, `detected_type`, `reason`, `declared_type`, `conflict`,
`candidates`), plus an `ml` block with what the model actually said.

Rules of this module:
  * The rule-based classifier is neither imported nor called here, and it is never a fallback: a missing
    model raises MLClassifierUnavailable when the config is built; a low-confidence answer stays `unresolved`.
  * The model reads ONLY the page text of the text_readable pages (same input as in training): no file name,
    dataset config, document id or label.
  * An explicitly declared type is kept as declared. The model's answer is compared with it and a
    disagreement is exposed (`declared_type.check == "conflict"`, `conflict`, `ml.agrees_with_declared`);
    nothing is overwritten.
  * Logistic Regression probabilities are not calibrated; `candidates[*].score` is such a probability.
"""
import sys

sys.dont_write_bytecode = True

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ml_classifier  # noqa: E402  (reused for the text the model reads)
import primary_model  # noqa: E402

METHOD = primary_model.METHOD_ID
LABEL_TO_TYPE_NOTE = "model class labels are dataset config names; document_types.json maps each to a canonical type id"


def load_class_map(document_types_path):
    """model class label -> canonical type id, from config/document_types.json (dataset configs and type ids)."""
    registry = json.loads(Path(document_types_path).read_text(encoding="utf-8"))
    mapping = {t["id"]: t["id"] for t in registry["document_types"]}
    for cfg in registry.get("dataset_configs", []):
        if cfg.get("kind") == "document_type" and cfg.get("maps_to"):
            mapping[cfg["id"]] = cfg["maps_to"]
    return mapping


def build_resolver(models_dir, document_types_path):
    """Load the bundle (raises MLClassifierUnavailable) and return resolver(...) for Understanding."""
    bundle = primary_model.load_bundle(models_dir)
    class_map = load_class_map(document_types_path)
    unknown = [c for c in bundle["classes"] if c not in class_map]
    if unknown:
        raise primary_model.MLClassifierUnavailable(primary_model.unavailable_message(
            bundle["directory"], f"the model knows classes that are not document types of config/document_types.json: {unknown}"))

    def resolver(pages, declared_given=None, declared_canonical=None, **_ignored):
        text = ml_classifier.reading_text({"pages": pages})
        sources = {p["page_number"]: p.get("text_source") or "text_layer" for p in pages}
        rule = {"min_probability": bundle["min_probability"], "policy": bundle["policy"].get("policy_name"),
                "probabilities_calibrated": False}
        base_ml = {"model_version": bundle["version"], "features": bundle["policy"].get("features"),
                   "classes": [class_map[c] for c in bundle["classes"]], "page_text_sources": sources,
                   "probabilities_calibrated": False, "label_mapping": LABEL_TO_TYPE_NOTE}
        if text is None:
            return _result(None, "unresolved", "no_readable_text_for_classifier", declared_given, declared_canonical,
                           rule, {**base_ml, "predicted_type": None, "probability": None, "top": [], "agrees_with_declared": None}, [])
        if bundle["format"] == "primary-2":
            return _resolve_v2(bundle, pages, class_map, rule, base_ml, declared_given, declared_canonical)
        pred = primary_model.classify_text(bundle, text)
        top = [{"type": class_map[label], "score": prob, "score_kind": "probability_uncalibrated", "evidence": []}
               for label, prob in pred["top"]]
        predicted = class_map[pred["predicted_label"]]
        accepted = primary_model.decide(bundle, pred)
        agrees = None if declared_canonical is None else (predicted == declared_canonical)
        ml = {**base_ml, "predicted_type": predicted, "probability": pred["probability"],
              "top": [(t["type"], t["score"]) for t in top], "text_chars": len(text), "agrees_with_declared": agrees}
        if accepted:
            return _result(predicted, "detected", "ml_probability_at_or_above_threshold", declared_given, declared_canonical,
                           rule, ml, top)
        return _result(None, "unresolved", "ml_probability_below_threshold", declared_given, declared_canonical, rule, ml, top)

    resolver.method = METHOD
    resolver.bundle = bundle
    return resolver


def _resolve_v2(bundle, pages, class_map, rule, base_ml, declared_given, declared_canonical):
    import pipeline_bundle as PB
    res = PB.classify(bundle, pages)
    top = [{"type": class_map[label], "score": cal, "raw_score": raw, "score_kind": "probability_temperature_calibrated", "evidence": []}
           for label, cal, raw in res["top"]]
    predicted = class_map[res["predicted_label"]]
    agrees = None if declared_canonical is None else (predicted == declared_canonical)
    evidence = PB.explain(bundle, pages, res["predicted_label"])
    rule = {"min_probability": bundle["min_probability"], "min_margin": bundle["min_margin"], "class_thresholds": bundle["class_thresholds"],
            "policy": bundle["policy"].get("policy_name"), "probabilities_calibrated": True, "calibration": bundle["policy"].get("calibration"),
            "applied_threshold": res["threshold_used"]}
    ml = {**base_ml, "classes": [class_map[c] for c in bundle["classes"]], "probabilities_calibrated": True, "preprocessing_version": bundle["policy"].get("preprocessing_version"),
          "predicted_type": predicted, "probability": res["probability"], "calibrated_probability": res["calibrated_probability"], "margin": res["margin"],
          "top": [(t["type"], t["score"]) for t in top], "agrees_with_declared": agrees, "evidence": evidence,
          "confidence_status": "accepted" if res["accepted"] else "below_policy",
          "calibration_note": "temperature scaling fitted on out-of-fold development predictions; not a guarantee for documents unlike the development data"}
    if res["accepted"]:
        return _result(predicted, "detected", res["reason"], declared_given, declared_canonical, rule, ml, top)
    return _result(None, "unresolved", res["reason"], declared_given, declared_canonical, rule, ml, top)


def _result(detected, status, reason, declared_given, declared_canonical, rule, ml, candidates):
    if declared_given is None:
        check = "not_given"
    elif declared_canonical is None:
        check = "declared_type_not_recognized"
    elif detected is None:
        check = "not_verified"
    else:
        check = "agrees" if detected == declared_canonical else "conflict"
    return {"method": METHOD, "status": status, "detected_type": detected, "reason": reason,
            "declared_type": {"given": declared_given, "canonical": declared_canonical, "check": check},
            "conflict": ({"declared": declared_canonical, "detected": detected,
                          "note": "declared and detected types differ; neither is overwritten"}
                         if check == "conflict" else None),
            "decision_rule": rule, "ml": ml, "candidates": candidates}
