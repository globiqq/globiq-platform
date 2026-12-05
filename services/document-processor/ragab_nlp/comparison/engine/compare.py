"""The comparison engine: two Stage 07 Output documents + a declared relationship -> ONE comparison result (schema cmp-0.1).

    Input Validation -> Pair Eligibility -> Field Normalisation -> Rule-Based Comparison -> Discrepancy Analysis -> Evidence References -> Comparison Result

Deterministic: no timestamps, no randomness, no ML; the same inputs and options give byte-identical JSON. It reads Output files only (never a PDF, never an earlier stage result) and writes nothing.
"""
import sys

sys.dont_write_bytecode = True

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import comparison as C  # noqa: E402
from comparison.engine import items as IT  # noqa: E402
from comparison.engine.findings import make_finding  # noqa: E402
from comparison.models import vocabulary as V  # noqa: E402
from comparison.models.document_view import DocumentView, side_reference, trust_of  # noqa: E402
from comparison.pairing import pair_policy as PP  # noqa: E402
from comparison.rules import checks as K  # noqa: E402
from comparison.validation import input_validation as IV  # noqa: E402
from comparison.validation import result_check as RC  # noqa: E402

# ----------------------------------------------------------------------------------------------------------------------- header checks
def run_header_checks(rules_pair, va, vb, opts):
    out = []
    for rule in rules_pair["header_checks"]:
        fa, fb, kind = rule["a"], rule["b"], rule["kind"]
        cands_a, cands_b = va.header_candidates(fa), vb.header_candidates(fb)
        ca = cands_a[0] if cands_a else None
        cb = cands_b[0] if cands_b else None
        if va.header_conflict(fa) or vb.header_conflict(fb):
            v = K.Verdict(V.AMBIGUOUS, ["CONFLICTING_INSTANCES"], "The document carries several conflicting candidates for this field; no single value is chosen.")
        elif kind == "reference":
            v = K.cmp_reference(ca, cb)
        elif kind == "name":
            v = K.cmp_name(ca, cb)
        elif kind == "date":
            v = K.cmp_date(ca, cb)
        elif kind == "receipt_date":
            order = vb.header_candidates(rule.get("b_order"))
            v = K.cmp_receipt_date(ca, cb, order[0] if order else None)
        elif kind == "count":
            v = K.cmp_count(ca, cb)
        elif kind == "weight":
            v = K.cmp_weight(ca, cb)
        elif kind == "money":
            v = K.cmp_money(ca, cb, policy=rule.get("policy", "equal_review"))
        elif kind == "currency":
            v = K.cmp_currency(ca, cb)
        elif kind == "role_note":
            v = K.cmp_role_note(ca, cb)
        else:  # a catalogue error must never pass silently
            raise ValueError("unknown rule kind %r in rule %s" % (kind, rule["id"]))
        out.append(make_finding(rule, "header", None, v, side_reference(va, fa, ca, v.norm_a, path_hint="header/" + fa), side_reference(vb, fb, cb, v.norm_b, path_hint="header/" + fb)))
    return out


# ----------------------------------------------------------------------------------------------------------------------- overall
def _required_status(findings, required):
    """-> list of {"requirement", "satisfied", "detail"}. A single id: every finding of that rule is MATCH and there is at least one. A nested list: at least one MATCH and none MISMATCH / REQUIRES_REVIEW / NOT_COMPARABLE."""
    res = []
    for req in required:
        ids = req if isinstance(req, list) else [req]
        fs = [f for f in findings if f["rule_id"] in ids]
        if isinstance(req, list):
            ok = any(f["outcome"] == V.MATCH for f in fs) and not any(f["outcome"] in (V.MISMATCH, V.REQUIRES_REVIEW, V.NOT_COMPARABLE) for f in fs)
        else:
            ok = bool(fs) and all(f["outcome"] == V.MATCH for f in fs)
        res.append({"requirement": "any of " + ", ".join(ids) if isinstance(req, list) else req, "satisfied": ok,
                    "detail": "%d finding(s): %s" % (len(fs), ", ".join(sorted({f["outcome"] for f in fs})) or "none")})
    return res


def assess(findings, required, quality_blockers, qualifiers):
    counts = {o: 0 for o in V.OUTCOMES}
    for f in findings:
        counts[f["outcome"]] += 1
    req = _required_status(findings, required)
    material_bad = [f for f in findings if f["materiality"] == V.MATERIAL and f["outcome"] in (V.MISSING_VALUE, V.AMBIGUOUS) or (f["materiality"] == V.MATERIAL and f["outcome"] == V.REQUIRES_REVIEW and f["result_category"] == V.C_INSUFFICIENT)]
    material_limited_match = [f for f in findings if f["materiality"] == V.MATERIAL and f["outcome"] == V.MATCH and any((s or {}).get("trust") == "limited" for s in f["sides"].values())]
    blockers = []
    if any(f["result_category"] == V.C_POTENTIAL_MISMATCH for f in findings):
        category = V.C_POTENTIAL_MISMATCH
        blockers.append("a finding reports a difference or a case that needs human review")
    elif any(f["materiality"] == V.MATERIAL and f["outcome"] == V.NOT_COMPARABLE for f in findings):
        category = V.C_NOT_COMPARABLE
        blockers.append("a material check is not comparable (different meaning, scope, unit or currency)")
    else:
        category = V.C_MATCHED
    if category == V.C_MATCHED:
        if any(f["outcome"] == V.REQUIRES_REVIEW for f in findings):
            category = V.C_INSUFFICIENT
            blockers.append("%d check(s) ask for human review before the documents can be called matched" % sum(f["outcome"] == V.REQUIRES_REVIEW for f in findings))
        if material_bad:
            category = V.C_INSUFFICIENT
            blockers.append("%d material check(s) are missing, ambiguous or undecided" % len(material_bad))
        if material_limited_match:
            category = V.C_INSUFFICIENT
            blockers.append("%d material match(es) rest on values whose location or table row is not fully verified" % len(material_limited_match))
        if any(not r["satisfied"] for r in req):
            category = V.C_INSUFFICIENT
            blockers.append("required check(s) not satisfied: " + ", ".join(r["requirement"] for r in req if not r["satisfied"]))
        if quality_blockers:
            category = V.C_INSUFFICIENT
            blockers.append("document processing quality: " + "; ".join(quality_blockers))
    needs_review = category != V.C_MATCHED or any(f["outcome"] in (V.REQUIRES_REVIEW, V.AMBIGUOUS, V.MISSING_VALUE) for f in findings)
    stmt = {V.C_MATCHED: "Matched within the checked scope only (the checks listed below). This is not an approval and not a statement that the documents are correct.",
            V.C_POTENTIAL_MISMATCH: "Potential mismatch: at least one difference or unresolved case needs human review. No party is blamed and no financial action is implied.",
            V.C_INSUFFICIENT: "Insufficient data: the available, trustworthy values are not enough to call the documents matched. See the unresolved issues.",
            V.C_NOT_COMPARABLE: "Not comparable: a material check has different meaning, scope, unit or currency on the two documents."}[category]
    return {"status": V.S_COMPARED, "result_category": category, "human_review_needed": needs_review, "outcome_counts": counts, "required_checks": req,
            "blocking_reasons": blockers, "qualifiers": sorted(set(qualifiers)), "statement": stmt,
            "separate_axes_note": "Relationship provenance, field outcomes and document processing quality are three separate statements; this category is the field-outcome axis only."}


def _quality(view, profile, findings_side):
    flags, blockers = [], []
    if view.outcome != "processed":
        flags.append("PROCESSING_OUTCOME_" + str(view.outcome).upper())
        blockers.append("%s document processing outcome is %s" % (view.document_type, view.outcome))
    untrusted = [r for r in view.rows if r["untrusted_reasons"]]
    if untrusted:
        flags.append("UNTRUSTED_TABLE_ROWS")
        blockers.append("%s has %d table row(s) with unverified alignment or flagged cells; an item hidden in them cannot be compared" % (view.document_type, len(untrusted)))
    if profile.get("unverifiable_input_checks"):
        flags.append("INPUT_CHECK_UNAVAILABLE")
    limited = [s for s in findings_side if s and s.get("present") and s.get("trust") == "limited"]
    if limited:
        flags.append("COMPARED_VALUES_WITH_LIMITED_TRUST")
    return {"processing_outcome": view.outcome, "classification_status": profile.get("classification_status"), "classifier_score": profile.get("classifier_score"),
            "classifier_threshold": profile.get("classifier_threshold"), "attention_counts": profile.get("attention_counts"), "needs_attention_count": profile.get("needs_attention_count"),
            "untrusted_table_rows": [{"row_id": r["row_id"], "reasons": r["untrusted_reasons"]} for r in untrusted], "compared_values_with_limited_trust": len(limited),
            "flags": flags, "input_checks": profile.get("checks")}, blockers


# ----------------------------------------------------------------------------------------------------------------------- the entry point
def compare_documents(doc_x, doc_y, claim=None, pair_id=None, experimental=False, strict_units=False, paths=(None, None), rules=None, catalogue=None, load_issues=(None, None)):
    rules = rules or PP.load_rules()
    catalogue = catalogue or PP.load_pair_catalogue()
    opts = {"experimental": bool(experimental), "strict_units": bool(strict_units), "requested_pair_id": pair_id}
    checks_x, checks_y = IV.validate_output_document(doc_x), IV.validate_output_document(doc_y)
    for chk, li in ((checks_x, load_issues[0]), (checks_y, load_issues[1])):
        if li:
            chk["issues"].insert(0, li)
    reasons = []
    for tag, chk in (("first", checks_x), ("second", checks_y)):
        for issue in chk["issues"]:
            reasons.append({"code": issue["code"], "detail": "%s input: %s" % (tag, issue["detail"])})
    views, profiles = {}, {}
    inputs = {}
    for tag, doc, chk, path in (("x", doc_x, checks_x, paths[0]), ("y", doc_y, checks_y, paths[1])):
        profiles[tag] = dict(chk["profile"], checks=chk["checks"])
        if chk["usable"]:
            views[tag] = DocumentView(doc, path)
    pair, orient = None, None
    rel_record = None
    if len(views) == 2:
        vx, vy = views["x"], views["y"]
        if vx.digest == vy.digest:
            reasons.append({"code": "SAME_DOCUMENT", "detail": "both inputs describe the same PDF bytes (identical SHA-256): a document is not compared with itself"})
        for tag, v in (("first", vx), ("second", vy)):
            if v.outcome not in ("processed", "partial"):
                p = profiles["x" if tag == "first" else "y"]
                reasons.append({"code": "DOCUMENT_NOT_PROCESSED", "detail": "%s document: processing outcome is %s (%s); classifier status %s, score %s against threshold %s. The refusal is preserved; no value exists to compare." %
                                (tag, v.outcome, p.get("processing_reason"), p.get("classification_status"), p.get("classifier_score"), p.get("classifier_threshold"))})
        if vx.outcome in ("processed", "partial") and vy.outcome in ("processed", "partial"):
            pair, orient, pr = PP.resolve_pair(vx.document_type, vy.document_type, pair_id, catalogue, rules)
            reasons.extend(pr)
        rel_record, rr = PP.evaluate_relationship(claim, vx.digest, vy.digest, pair["id"] if pair else pair_id, experimental)
        reasons.extend(rr)
    else:
        rel_record, rr = PP.evaluate_relationship(claim, None, None, pair_id, experimental)
        reasons.extend(r for r in rr if r["code"] in ("RELATIONSHIP_UNRESOLVED",))

    result = {"schema": {"name": C.SCHEMA_NAME, "version": C.SCHEMA_VERSION, "provisional": True,
                         "note": "INTERNAL provisional comparison result of the NLP workstream. Not the Backend contract, not an approval, not a compliance certification."},
              "comparison_id": None, "engine": {"engine_version": C.ENGINE_VERSION, "rules_version": rules.get("rules_version"), "rules_file": "config/comparison_rules.json",
                                                "pairs_file": "config/comparison_pairs.json", "pairs_config_version": catalogue.get("config_version"), "options": opts}}
    result["pair"] = None if pair is None else {"pair_id": pair["id"], "label": pair["label"], "types": pair["types"],
                                                "A_role": pair["types"][0], "B_role": pair["types"][1], "orientation": {"A": "first input" if orient["A"] == "x" else "second input", "B": "second input" if orient["B"] == "y" else "first input"}}

    def desc(tag):
        if tag not in views:
            return {"usable": False, "issues": (checks_x if tag == "x" else checks_y)["issues"]}
        v = views[tag]
        return dict(v.identity(), file_name=v.file_name, output_file=v.source_path, usable=True, processing_outcome=v.outcome,
                    artifacts=[{"kind": a.get("kind"), "file": a.get("file"), "exists": a.get("exists"), "sha256": a.get("sha256")} for a in (v.doc.get("artifacts") or [])])

    inputs_xy = {"first": desc("x"), "second": desc("y")}
    result["inputs"] = inputs_xy
    result["relationship"] = rel_record
    findings, issues, quality = [], [], {}
    eligible = not reasons
    result["eligibility"] = {"status": V.ELIGIBLE if eligible else V.REFUSED, "reasons": reasons}
    if not eligible:
        for tag in ("x", "y"):
            if tag in views:
                q, _ = _quality(views[tag], profiles[tag], [])
                quality["first" if tag == "x" else "second"] = q
        result["processing_quality"] = quality
        result["findings"] = []
        result["unresolved_issues"] = [{"code": r["code"], "severity": "blocking", "rule_id": None, "item_key": None, "detail": r["detail"]} for r in reasons]
        result["overall_assessment"] = {"status": V.S_NOT_RUN, "result_category": None, "human_review_needed": True, "outcome_counts": {o: 0 for o in V.OUTCOMES}, "required_checks": [],
                                        "blocking_reasons": [r["code"] for r in reasons], "qualifiers": [],
                                        "statement": "Not run: the comparison was refused (see eligibility). No field was compared and no result category exists.",
                                        "separate_axes_note": "Relationship provenance, field outcomes and document processing quality are three separate statements."}
        result["limitations"] = limitations()
        result["comparison_id"] = RC.compute_comparison_id(result)
        return result

    va, vb = (views[orient["A"]], views[orient["B"]])
    rp = rules["pairs"][pair["id"]]
    ctx = {"strict_units": strict_units, "unit_field": rules["unit_policy"]["unit_field"]}
    findings = run_header_checks(rp, va, vb, ctx) + IT.run_item_checks(rp, va, vb, ctx)
    qualifiers = [PP_QUAL[rel_record["mode"]]] + [q for f in findings for q in f["qualifiers"]]
    sides_a = [f["sides"]["A"] for f in findings]
    sides_b = [f["sides"]["B"] for f in findings]
    qa, ba = _quality(va, profiles[orient["A"]], sides_a)
    qb, bb = _quality(vb, profiles[orient["B"]], sides_b)
    quality = {"A": qa, "B": qb}
    result["processing_quality"] = quality
    result["findings"] = findings
    unresolved = []
    for f in findings:
        if f["outcome"] != V.MATCH:
            unresolved.append({"code": f["reason_codes"][0] if f["reason_codes"] else f["outcome"], "severity": "blocking" if f["materiality"] == V.MATERIAL else "info", "rule_id": f["rule_id"],
                               "item_key": f["item_key"], "detail": "%s: %s" % (f["outcome"], f["explanation"])})
    for tag, q in (("A", qa), ("B", qb)):
        for fl in q["flags"]:
            unresolved.append({"code": fl, "severity": "blocking" if fl in ("UNTRUSTED_TABLE_ROWS",) or fl.startswith("PROCESSING_OUTCOME_") else "info", "rule_id": None, "item_key": None,
                               "detail": "document %s (%s): %s" % (tag, (va if tag == "A" else vb).document_type, fl)})
    result["unresolved_issues"] = unresolved
    result["overall_assessment"] = assess(findings, rp["required_for_match"], ba + bb, qualifiers + (["UNITS_STRICT_MODE"] if strict_units else []))
    result["limitations"] = limitations()
    result["comparison_id"] = RC.compute_comparison_id(result)
    return result


PP_QUAL = {V.REL_SYNTHETIC: "RELATIONSHIP_ASSUMED_BY_FIXTURE", V.REL_DATASET: "RELATIONSHIP_EXPERIMENTAL_UNVERIFIED", V.REL_UNRESOLVED: "RELATIONSHIP_UNRESOLVED"}


def limitations():
    return ["Evidence is block-level only (Stage 06): a reference points at the text block that holds the value, not at the word.",
            "Stage 07 `processed` does not mean values or table alignment are accurate; this engine adds conservative checks (row alignment, flagged cells, evidence status) but cannot repair Stage 07.",
            "The shipping-order issuer is not carried by Stage 07 Output: that party check reports MISSING_VALUE until Stage 07 is extended (proposal only).",
            "No unit is converted, no tolerance is applied, and several documents are never summed against one (each pair is compared separately).",
            "A comparison result is not an approval and not a compliance certification; relationship provenance is declared, never verified."]


def compare_files(path_x, path_y, **kw):
    dx, ix = IV.load_output_file(path_x)
    dy, iy = IV.load_output_file(path_y)
    return compare_documents(dx if dx is not None else {}, dy if dy is not None else {}, paths=(path_x, path_y), load_issues=(ix, iy), **kw)
