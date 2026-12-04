"""Shared helpers for the Stage 07 tests.

The Stage 06 fixtures are reused unchanged (tests/evidence/evidence_fixtures.py): a REAL small PDF is read by the REAL Reading stage, the Extraction result is hand-built from the real
blocks, Interpretation and Evidence are the REAL stage functions. The only thing written by hand for Stage 07 is a minimal Understanding result (a test double: these core tests do not
exercise the classifier; the ML integration tests do, with the real active model). Nothing about Output is faked.
"""
import sys

sys.dont_write_bytecode = True

import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tests" / "evidence"))
sys.path.insert(0, str(ROOT / "output"))
import evidence_fixtures as F  # noqa: E402
import output_stage as O  # noqa: E402
import output_summary as S  # noqa: E402

EV, I, R = F.EV, F.I, F.R


def understanding_stub(rd, doc_type="invoice", detected=True, probability=0.9):
    """A HAND-BUILT Understanding result with the real shape (core tests only; the integration tests use the real model)."""
    tr = {"method": "ml_tfidf_logreg", "status": "detected" if detected else "unresolved", "detected_type": doc_type if detected else None,
          "reason": "ml_probability_at_or_above_threshold" if detected else "ml_probability_below_threshold",
          "declared_type": {"given": None, "canonical": None, "check": "not_given"}, "conflict": None,
          "decision_rule": {"min_probability": 0.26, "policy": "coverage_floor_on_validation", "probabilities_calibrated": False},
          "ml": {"model_version": "tfidf-logreg-test-double", "probabilities_calibrated": False, "predicted_type": doc_type, "probability": probability,
                 "top": [[doc_type, probability], ["receipt", 0.05], ["quote", 0.02]]},
          "candidates": [{"type": doc_type, "score": probability, "score_kind": "probability_uncalibrated", "evidence": []}]}
    return {"stage": "understanding", "status": "understood", "reason": "ok", "document_id": rd["document_id"], "config_version": "0.4.1", "type_resolution": tr}


def docs(tmp_path, clean=True, **kw):
    """The Stage 06 fixture documents + a stub Understanding result. clean=True removes the freight_charge field (state not_processed_failed), which would make the outcome 'partial'."""
    d = F.build_docs(tmp_path, **kw)
    if clean:
        del d["ext"]["header_fields"]["freight_charge"]
        d["interp"] = I.interpret(copy.deepcopy(d["ext"]), I.load_rules())
    d["und"] = understanding_stub(d["reading"])
    return d


def build(d, **kw):
    """Output for the fixture documents (inputs are deep-copied so a test can compare them afterwards)."""
    pdf_for_evidence = kw.pop("evidence_pdf", None)
    ev = F.evidence(d, **({"pdf_path": pdf_for_evidence} if pdf_for_evidence else {}))
    out = O.build_output(copy.deepcopy(d["reading"]), copy.deepcopy(d["und"]), copy.deepcopy(d["ext"]), copy.deepcopy(d["interp"]), ev, **kw)
    return out, ev


def cands(out):
    return O._all_candidates(out["header_fields"], out["item_tables"])


def cand(out, path):
    return next(c for c in cands(out) if c["target"]["path"] == path)


def codes(out):
    return [e["code"] for e in out["errors"]]


def check(out, cid):
    return next(c for c in out["consistency_checks"] if c["check"] == cid)


def dumps(x):
    return json.dumps(x, indent=2, ensure_ascii=False, sort_keys=False)


def keys_anywhere(obj):
    found = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            found.add(k)
            found |= keys_anywhere(v)
    elif isinstance(obj, list):
        for v in obj:
            found |= keys_anywhere(v)
    return found
