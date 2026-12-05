"""Shared helpers for the comparison tests.

The golden Output files in `golden_outputs/` are REAL Stage 07 results: the synthetic fixture PDFs of evaluation/comparison_fixtures/ run through the seven unchanged stages (see
golden_outputs/README.md). Unit tests derive variants from them by changing a value and recomputing the Output content identity, so every variant is still a valid out-0.1 document.
"""
import sys

sys.dont_write_bytecode = True

import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "output"))
from comparison.engine import compare as CE  # noqa: E402
from comparison.models import vocabulary as V  # noqa: E402
import output_stage as O  # noqa: E402

GOLDEN = HERE / "golden_outputs"
OUT_RULES = O.load_rules()


def golden(name):
    return json.loads((GOLDEN / (name + ".07_output.json")).read_text(encoding="utf-8"))


def refresh(doc):
    """Recompute the counts and the content identity after a test changed a candidate, so the variant is a VALID out-0.1 document again."""
    cands = O._all_candidates(doc["header_fields"], doc["item_tables"])
    att = doc["attention"]
    att["candidates"] = len(cands)
    att["by_extraction_state"] = O._sorted_counts(c["extraction_state"] for c in cands)
    att["by_interpretation_status"] = O._sorted_counts(c["interpreted"]["status"] for c in cands)
    att["by_evidence_status"] = O._sorted_counts(c["evidence"]["evidence_status"] for c in cands)
    doc["output_id"] = O.compute_output_id(doc, OUT_RULES)
    return doc


def header(doc, field_id):
    return next(c for c in doc["header_fields"] if c["target"]["field_id"] == field_id)


def rows(doc):
    return [r for t in doc["item_tables"] for r in t["rows"]]


def cell(doc, item_code, field_id):
    for r in rows(doc):
        if any(c["target"]["field_id"] == "item_code" and c["raw_value"] == item_code for c in r["cells"]):
            for c in r["cells"]:
                if c["target"]["field_id"] == field_id:
                    return c
    raise KeyError((item_code, field_id))


def set_value(cand, raw, interpreted=None):
    """Change the extracted value of a candidate (raw text and interpreted value together)."""
    cand["raw_value"] = raw
    cand["interpreted"]["value"] = raw if interpreted is None else interpreted
    for ref in cand["evidence"]["references"]:
        ref["as_given"]["quote"] = raw


def new_digest(doc, hex_char):
    """A different (fake) SHA-256 so that two variants of one golden file are not 'the same document'."""
    d = hex_char * 64
    doc["source_identity"]["source_digest"]["value"] = d
    return d


def claim(*docs, pair_id=None, synthetic=True, mode=V.REL_SYNTHETIC):
    digests = sorted(v for v in (d["source_identity"]["source_digest"]["value"] for d in docs) if v)
    return {"mode": mode, "source": {"kind": "fixture_manifest", "file": "test", "fixture_id": "unit-test", "case_id": "unit", "synthetic": synthetic, "pair_id": pair_id, "document_digests": digests}}


def compare(a, b, pair_id=None, rel_mode=V.REL_SYNTHETIC, **kw):
    cl = claim(a, b, pair_id=pair_id, mode=rel_mode)
    if rel_mode == V.REL_DATASET:
        cl["source"].update({"kind": "audit_manifest", "set": "T", "audit_status": "CATEGORY_2_test", "file": "test"})
    return CE.compare_documents(a, b, claim=cl, pair_id=pair_id, **kw)


def finding(result, finding_id):
    return next(f for f in result["findings"] if f["finding_id"] == finding_id)


def outcomes(result):
    return {f["finding_id"]: f["outcome"] for f in result["findings"]}


def grn_po(grn="grn_base", po="po_base", **kw):
    g, p = golden(grn), golden(po)
    return g, p


def clone(name):
    return copy.deepcopy(golden(name))
