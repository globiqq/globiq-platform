"""U4 - Document type: explainable rules + resolver.

Rule classifier: scores each configured document type from label matches
(config/type_anchors.json): a type's title label found in the title region of a
page is strong evidence; supporting labels add a little. Every score comes with
the evidence (label, page, block, quoted raw text).

Resolver: turns the scores into a decision. If no type is clearly ahead the
result is `unresolved` with the candidates; nothing is forced into the nearest
type. If a declared type is given (from the application, never from the dataset
config) it is compared with the detected one and a conflict is recorded, not
overwritten.

No machine learning here. Types without any configured anchor cannot be found.
The type-name helpers (canonical_type, load_type_names) are not rule-based and live in understanding/type_names.py.

STATUS (2026-11-24): this is the EXPERIMENTAL BASELINE. The primary document-type classifier is the
TF-IDF + Logistic Regression model (classification/ml/ml_type_resolver.py). This module lives in
classification/rule_based/ and its functions are reached only through rule_baseline.py, i.e. when the baseline is requested explicitly; they are not a fallback.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))   # understanding/ (shared modules)


def load_anchors(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def score_types(matches, zones, anchors):
    """Candidates sorted by score. zones: {page_number: [zone entries]} from zone_detector."""
    rules = anchors["decision"]
    zone_of = {(page, e["block_order"]): e for page, entries in zones.items() for e in entries}
    candidates = []
    for type_id, spec in anchors["types"].items():
        evidence, title_score = [], 0.0
        for m in matches:
            if m["kind"] != "document_title" or m["label_id"] not in spec["title_labels"]:
                continue
            entry = zone_of.get((m["page_number"], m["block_order"]))
            if not entry or not entry["title_region"]:
                continue
            value = rules["title_scores"]["block_exact_in_title_region" if m["match"] == "block_exact"
                                          else "line_exact_in_title_region"]
            title_score = max(title_score, value)
            evidence.append({**{k: m[k] for k in ("label_id", "match", "page_number", "block_order", "quote")},
                             "text_source": m.get("text_source"),   # provenance: "text_layer" or "ocr" (never lost on the way to the evidence)
                             "role": "title", "score": value})
        support, seen = 0.0, set()
        for m in matches:
            weight = spec.get("supporting_labels", {}).get(m["label_id"])
            entry = zone_of.get((m["page_number"], m["block_order"]))
            if weight is None or m["label_id"] in seen or not entry or entry["zone"] in ("page_marker", "footer"):
                continue
            seen.add(m["label_id"])
            support += weight
            evidence.append({**{k: m[k] for k in ("label_id", "match", "page_number", "block_order", "quote")},
                             "text_source": m.get("text_source"),
                             "role": "supporting", "score": weight})
        score = round(title_score + min(support, rules["supporting_cap"]), 4)
        if score > 0:
            candidates.append({"type": type_id, "score": score, "evidence": evidence})
    return sorted(candidates, key=lambda c: (-c["score"], c["type"]))


def resolve_type(candidates, anchors, declared_given=None, declared_canonical=None):
    rules = anchors["decision"]
    top = candidates[0] if candidates else None
    second = candidates[1] if len(candidates) > 1 else None
    if top is None:
        status, detected, reason = "unresolved", None, "no_candidate"
    elif top["score"] < rules["min_score"]:
        status, detected, reason = "unresolved", None, "best_score_below_min_score"
    elif second and top["score"] - second["score"] < rules["min_margin"]:
        status, detected, reason = "unresolved", None, "top_candidates_too_close"
    else:
        status, detected, reason = "detected", top["type"], "top_score_clear"
    if declared_given is None:
        check = "not_given"
    elif declared_canonical is None:
        check = "declared_type_not_recognized"
    elif detected is None:
        check = "not_verified"
    else:
        check = "agrees" if detected == declared_canonical else "conflict"
    return {"method": "rules", "status": status, "detected_type": detected, "reason": reason,
            "declared_type": {"given": declared_given, "canonical": declared_canonical, "check": check},
            "conflict": ({"declared": declared_canonical, "detected": detected,
                          "note": "declared and detected types differ; neither is overwritten"}
                         if check == "conflict" else None),
            "decision_rule": {"min_score": rules["min_score"], "min_margin": rules["min_margin"]},
            "candidates": candidates}
