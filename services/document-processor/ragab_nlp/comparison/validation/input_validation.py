"""Comparison input validation: is this file a usable Stage 07 (out-0.1) Output of ONE document?

The checks reuse Stage 07's own independent verifier (`output_stage.validate_output`, read-only: schema, vocabulary, content identity, counts, outcome). Nothing is repaired: a file that fails is
REFUSED, with the reason, never "fixed". Processing quality (processed / partial / not_processed ...) is reported separately and is not a validity flag.
"""
import sys

sys.dont_write_bytecode = True

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "output"))
sys.path.insert(0, str(ROOT / "evidence"))
import output_stage as O  # noqa: E402  (read-only reuse: validate_output)

KNOWN_SCHEMA = ("globiq.document_output", "out-0.1")
HEX64 = __import__("re").compile(r"^[0-9a-f]{64}$")


def load_output_file(path):
    """-> (doc or None, issue or None). Unreadable / non-JSON / non-object files are reported, never raised."""
    p = Path(path)
    try:
        doc = json.loads(p.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as err:
        return None, {"code": "INPUT_INVALID", "detail": "cannot read %s as JSON: %s" % (p.name, type(err).__name__)}
    if not isinstance(doc, dict):
        return None, {"code": "INPUT_INVALID", "detail": "%s does not hold one JSON object" % p.name}
    return doc, None


def validate_output_document(doc):
    """-> {"usable": bool, "issues": [{code, detail}], "checks": [...Stage 07 CHK results...], "profile": {...}}. `usable` False means the engine must refuse this input."""
    issues, checks = [], []
    if not isinstance(doc, dict):
        return {"usable": False, "issues": [{"code": "INPUT_INVALID", "detail": "not a JSON object"}], "checks": [], "profile": {}}
    sch = doc.get("schema") or {}
    if (sch.get("name"), sch.get("version")) != KNOWN_SCHEMA:
        issues.append({"code": "INPUT_INVALID", "detail": "unknown or missing schema %r/%r (only %s/%s is understood; a version is never guessed)" % (sch.get("name"), sch.get("version"), *KNOWN_SCHEMA)})
    else:
        checks = O.validate_output(doc)
        for c in checks:
            if c["result"] == "fail":
                issues.append({"code": "INPUT_INVALID", "detail": "Stage 07 verification %s failed: %s" % (c["check"], c["detail"])})
    digest = ((doc.get("source_identity") or {}).get("source_digest") or {}).get("value")
    if not (isinstance(digest, str) and HEX64.match(digest)):
        issues.append({"code": "INPUT_INVALID", "detail": "no valid SHA-256 source digest: the comparison could not be bound to the exact document bytes"})
    if not (doc.get("document") or {}).get("document_id"):
        issues.append({"code": "INPUT_INVALID", "detail": "no document id"})
    unavailable = [c["check"] for c in checks if c["result"] == "unavailable"]
    cls = doc.get("classification") or {}
    out = doc.get("output_status") or {}
    profile = {"processing_outcome": out.get("processing_outcome"), "processing_reason": out.get("reason"), "source_binding": out.get("source_binding"),
               "document_type": cls.get("document_type"), "classification_status": cls.get("status"), "classification_reason": cls.get("reason"),
               "classifier_score": (cls.get("score") or {}).get("value"), "classifier_threshold": (cls.get("score") or {}).get("threshold"),
               "classifier_predicted_type": cls.get("predicted_type"), "stage_statuses": out.get("stage_statuses"),
               "attention_counts": {k: (doc.get("attention") or {}).get(k) for k in ("candidates", "by_extraction_state", "by_interpretation_status", "by_evidence_status")},
               "needs_attention_count": len((doc.get("attention") or {}).get("needs_attention") or []), "unverifiable_input_checks": unavailable}
    return {"usable": not issues, "issues": issues, "checks": [{"check": c["check"], "result": c["result"]} for c in checks], "profile": profile}
