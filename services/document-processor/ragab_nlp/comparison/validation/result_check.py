"""Independent verification of a finished comparison result (cmp-0.1): schema, vocabulary, content identity and the invariants that keep a comparison from over-claiming.

Used by the CLI (`--check`), by the engine itself before it writes a file, and by the tests. A result that fails is never delivered as valid.
"""
import sys

sys.dont_write_bytecode = True

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from comparison.models import vocabulary as V  # noqa: E402

SCHEMA_PATH = ROOT / "comparison" / "contracts" / "cmp-0.1.schema.json"


def load_schema():
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def _canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def compute_comparison_id(doc):
    """Content identity of a result: everything EXCEPT the id itself and the LOCATIONS of the input files (`inputs.*.output_file`, `inputs.*.artifacts`), exactly as Output's `output_id`
    ignores artifact locations. The same documents compared from another folder therefore give the same id."""
    body = {k: v for k, v in doc.items() if k != "comparison_id"}
    inputs = body.get("inputs")
    if isinstance(inputs, dict):
        body["inputs"] = {k: ({kk: vv for kk, vv in v.items() if kk not in ("output_file", "artifacts")} if isinstance(v, dict) else v) for k, v in inputs.items()}
    return "cmp_" + hashlib.sha256(_canon(body).encode("utf-8")).hexdigest()[:16]


def forbidden_key_paths(obj, path="$"):
    bad = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if str(k).lower() in V.FORBIDDEN_KEYS:
                bad.append("%s.%s" % (path, k))
            bad.extend(forbidden_key_paths(v, "%s.%s" % (path, k)))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            bad.extend(forbidden_key_paths(v, "%s[%d]" % (path, i)))
    return bad


def _schema_errors(doc):
    try:
        import jsonschema
    except ImportError:
        return None
    validator = jsonschema.Draft202012Validator(load_schema())
    return ["%s: %s" % ("/".join(str(p) for p in e.absolute_path) or "<root>", e.message) for e in sorted(validator.iter_errors(doc), key=lambda e: list(e.absolute_path))]


def _ck(out, cid, result, detail):
    out.append({"check": cid, "result": result, "detail": detail})


def validate_result(doc):
    out = []
    if not isinstance(doc, dict):
        return [{"check": "RES-1", "result": "fail", "detail": "the file does not hold one JSON object"}]
    errs = _schema_errors(doc)
    _ck(out, "RES-1", "unavailable" if errs is None else ("fail" if errs else "pass"), "jsonschema is not installed" if errs is None else ("; ".join(errs[:3]) if errs else "validates against cmp-0.1.schema.json"))
    bad = forbidden_key_paths(doc)
    _ck(out, "RES-2", "fail" if bad else "pass", ("forbidden keys: %s" % bad[:5]) if bad else "no key means approval, verification, certification, decision or success")
    want = compute_comparison_id(doc)
    _ck(out, "RES-3", "pass" if want == doc.get("comparison_id") else "fail", "comparison_id equals the content identity" if want == doc.get("comparison_id") else "comparison_id %s differs from the content identity %s" % (doc.get("comparison_id"), want))
    problems = []
    try:
        rel, elig, oa = doc["relationship"], doc["eligibility"], doc["overall_assessment"]
        findings = doc["findings"]
        if rel.get("independently_verified") is not False:
            problems.append("relationship.independently_verified is not false")
        if rel.get("mode") not in V.RELATIONSHIP_MODES:
            problems.append("unknown relationship mode")
        ids = [f["finding_id"] for f in findings]
        if len(set(ids)) != len(ids):
            problems.append("duplicate finding ids")
        for f in findings:
            if f["outcome"] not in V.OUTCOMES or f["result_category"] not in V.CATEGORIES:
                problems.append("finding %s has an unknown outcome or category" % f["finding_id"])
            for tag in ("A", "B"):
                s = f["sides"][tag]
                if s.get("present"):
                    if not (s.get("evidence_id") and s.get("source_digest") and s.get("document_id")):
                        problems.append("finding %s side %s is present but lacks evidence id, digest or document id" % (f["finding_id"], tag))
                elif s.get("evidence_id") is not None:
                    problems.append("finding %s side %s is absent but carries an evidence id (evidence must not be invented)" % (f["finding_id"], tag))
        counts = {o: sum(f["outcome"] == o for f in findings) for o in V.OUTCOMES}
        if oa["status"] == V.S_COMPARED and oa["outcome_counts"] != counts:
            problems.append("outcome_counts do not equal the findings")
        if elig["status"] == V.REFUSED:
            if findings or oa["status"] != V.S_NOT_RUN or oa["result_category"] is not None:
                problems.append("a refused comparison must have no findings, status not_run and no category")
        else:
            if oa["status"] != V.S_COMPARED:
                problems.append("an eligible comparison must have status compared")
            if rel.get("mode") == V.REL_UNRESOLVED:
                problems.append("an unresolved relationship must be refused")
        if oa.get("result_category") == V.C_MATCHED:
            if any(f["outcome"] in (V.MISMATCH, V.REQUIRES_REVIEW) for f in findings):
                problems.append("category matched although a finding is MISMATCH or REQUIRES_REVIEW")
            if any(f["materiality"] == V.MATERIAL and f["outcome"] in (V.MISSING_VALUE, V.AMBIGUOUS, V.NOT_COMPARABLE) for f in findings):
                problems.append("category matched although a material finding is missing, ambiguous or not comparable")
            if any(not r["satisfied"] for r in oa.get("required_checks", [])):
                problems.append("category matched although a required check is not satisfied")
            if any(q.get("processing_outcome") != "processed" or q.get("untrusted_table_rows") for q in (doc.get("processing_quality") or {}).values()):
                problems.append("category matched although a document was not fully processed or has untrusted table rows")
            if not any(f["outcome"] == V.MATCH for f in findings):
                problems.append("category matched without a single MATCH finding")
    except (KeyError, TypeError) as err:
        problems.append("the structure is damaged: %s: %s" % (type(err).__name__, err))
    _ck(out, "RES-4", "fail" if problems else "pass", "; ".join(problems[:4]) if problems else "invariants hold: provenance never verified, evidence not invented, counts equal findings, 'matched' not over-claimed")
    return out
