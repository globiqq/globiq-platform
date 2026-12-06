"""Validation of a Stage 08 `cmp-0.1` result before it may be represented at the advisory boundary.

Pure and deterministic. It checks the properties the boundary depends on; it is not a replacement for the full Stage 08 JSON Schema
(a test proves the two agree on the committed fixtures and on every negative case below). Each error is
{"code", "path", "message"}; the list is empty when the result is acceptable.
"""

import re

from .vocabulary import (EVIDENCE_STATUSES, FORBIDDEN_KEYS, RELATIONSHIP_MODES, SOURCE_CATEGORIES, SOURCE_CONTRACT_NAME,
                         SOURCE_CONTRACT_VERSION, SOURCE_OUTCOMES, SOURCE_OVERALL_STATUSES)

DIGEST = re.compile(r"^[0-9a-f]{64}$")
COMPARISON_ID = re.compile(r"^cmp_[0-9a-f]{16}$")
EVIDENCE_ID = re.compile(r"^ev_[0-9a-f]{16}$")
TOP_LEVEL = ("schema", "comparison_id", "engine", "pair", "inputs", "relationship", "eligibility", "processing_quality", "findings",
             "unresolved_issues", "overall_assessment", "limitations")
SIDE_KEYS = ("document_id", "source_digest", "document_type", "field_id", "present", "evidence_id", "raw_value", "normalized_value",
             "evidence_status", "location")
FINDING_KEYS = ("finding_id", "rule_id", "scope", "materiality", "outcome", "result_category", "reason_codes", "explanation", "sides")


def _err(errors, code, path, message):
    errors.append({"code": code, "path": path, "message": message})


def _walk_keys(obj, path, errors):
    if isinstance(obj, dict):
        for key, value in obj.items():
            if isinstance(key, str) and key.lower() in FORBIDDEN_KEYS:
                _err(errors, "APPROVAL_LIKE_KEY", "%s/%s" % (path, key), "decision-like attribute %r is not allowed" % key)
            _walk_keys(value, "%s/%s" % (path, key), errors)
    elif isinstance(obj, list):
        for i, value in enumerate(obj):
            _walk_keys(value, "%s/%d" % (path, i), errors)


def validate_source(obj):
    errors = []
    if not isinstance(obj, dict):
        return [{"code": "NOT_AN_OBJECT", "path": "", "message": "a cmp-0.1 result must be a JSON object"}]
    schema = obj.get("schema")
    if not isinstance(schema, dict):
        _err(errors, "MISSING_KEY", "/schema", "missing source schema block")
    else:
        if schema.get("name") != SOURCE_CONTRACT_NAME:
            _err(errors, "UNKNOWN_SOURCE_CONTRACT", "/schema/name", "expected %r, found %r" % (SOURCE_CONTRACT_NAME, schema.get("name")))
        if schema.get("version") != SOURCE_CONTRACT_VERSION:
            _err(errors, "UNKNOWN_SOURCE_VERSION", "/schema/version",
                 "only %r is supported, found %r" % (SOURCE_CONTRACT_VERSION, schema.get("version")))
    for key in TOP_LEVEL:
        if key not in obj:
            _err(errors, "MISSING_KEY", "/" + key, "required key is missing")
    if errors and any(e["code"] in ("UNKNOWN_SOURCE_VERSION", "UNKNOWN_SOURCE_CONTRACT") for e in errors):
        return errors  # nothing else can be trusted about an unknown contract version
    _walk_keys(obj, "", errors)
    cid = obj.get("comparison_id")
    if "comparison_id" in obj and not (isinstance(cid, str) and COMPARISON_ID.match(cid)):
        _err(errors, "BAD_COMPARISON_ID", "/comparison_id", "expected cmp_ followed by 16 lowercase hex digits")

    inputs = obj.get("inputs")
    if isinstance(inputs, dict):
        for role in ("first", "second"):
            side = inputs.get(role)
            path = "/inputs/" + role
            if not isinstance(side, dict):
                _err(errors, "MISSING_KEY", path, "input block is missing")
                continue
            if not isinstance(side.get("usable"), bool):
                _err(errors, "BAD_INPUT", path + "/usable", "usable must be a boolean")
            digest = side.get("source_digest")
            if digest is None:
                if side.get("usable") is True:
                    _err(errors, "MISSING_DIGEST", path + "/source_digest", "a usable input must carry its SHA-256 source digest")
            elif not (isinstance(digest, str) and DIGEST.match(digest)):
                _err(errors, "MALFORMED_DIGEST", path + "/source_digest", "expected 64 lowercase hex digits")
    elif "inputs" in obj:
        _err(errors, "BAD_INPUT", "/inputs", "inputs must be an object")

    rel = obj.get("relationship")
    if isinstance(rel, dict):
        if rel.get("mode") not in RELATIONSHIP_MODES:
            _err(errors, "BAD_RELATIONSHIP_MODE", "/relationship/mode", "unknown relationship mode %r" % (rel.get("mode"),))
        if rel.get("independently_verified") is not False:
            _err(errors, "RELATIONSHIP_CLAIMED_VERIFIED", "/relationship/independently_verified",
                 "a cmp-0.1 relationship is never independently verified; the value must be false")
    elif "relationship" in obj:
        _err(errors, "BAD_RELATIONSHIP", "/relationship", "relationship must be an object")

    elig = obj.get("eligibility")
    if isinstance(elig, dict) and elig.get("status") not in ("eligible", "refused"):
        _err(errors, "BAD_ELIGIBILITY", "/eligibility/status", "expected eligible or refused")

    overall = obj.get("overall_assessment")
    if isinstance(overall, dict):
        if overall.get("status") not in SOURCE_OVERALL_STATUSES:
            _err(errors, "BAD_OVERALL", "/overall_assessment/status", "unknown overall status %r" % (overall.get("status"),))
        cat = overall.get("result_category")
        if cat is not None and cat not in SOURCE_CATEGORIES:
            _err(errors, "BAD_OVERALL", "/overall_assessment/result_category", "unknown result category %r" % (cat,))
    elif "overall_assessment" in obj:
        _err(errors, "BAD_OVERALL", "/overall_assessment", "overall_assessment must be an object")

    findings = obj.get("findings")
    if isinstance(findings, list):
        for i, f in enumerate(findings):
            _check_finding(f, "/findings/%d" % i, errors)
    elif "findings" in obj:
        _err(errors, "BAD_FINDING", "/findings", "findings must be a list")
    return errors


def _check_finding(f, path, errors):
    if not isinstance(f, dict):
        _err(errors, "BAD_FINDING", path, "a finding must be an object")
        return
    for key in FINDING_KEYS:
        if key not in f:
            _err(errors, "BAD_FINDING", "%s/%s" % (path, key), "required finding key is missing")
    if "outcome" in f and f["outcome"] not in SOURCE_OUTCOMES:
        _err(errors, "BAD_FINDING", path + "/outcome", "unknown outcome %r" % (f.get("outcome"),))
    if "result_category" in f and f["result_category"] not in SOURCE_CATEGORIES:
        _err(errors, "BAD_FINDING", path + "/result_category", "unknown result category %r" % (f.get("result_category"),))
    sides = f.get("sides")
    if not isinstance(sides, dict) or set(sides) != {"A", "B"}:
        _err(errors, "BAD_SIDE", path + "/sides", "sides must hold exactly A and B")
        return
    for name, side in sorted(sides.items()):
        spath = "%s/sides/%s" % (path, name)
        if not isinstance(side, dict):
            _err(errors, "BAD_SIDE", spath, "a side must be an object")
            continue
        for key in SIDE_KEYS:
            if key not in side:
                _err(errors, "BAD_SIDE", "%s/%s" % (spath, key), "required side key is missing")
        eid = side.get("evidence_id")
        if eid is not None and not (isinstance(eid, str) and EVIDENCE_ID.match(eid)):
            _err(errors, "BAD_EVIDENCE_ID", spath + "/evidence_id", "expected ev_ followed by 16 lowercase hex digits")
        status = side.get("evidence_status")
        if status is not None and status not in EVIDENCE_STATUSES:
            _err(errors, "BAD_EVIDENCE_STATUS", spath + "/evidence_status", "unknown evidence status %r" % (status,))
        if not isinstance(side.get("present"), bool):
            _err(errors, "BAD_SIDE", spath + "/present", "present must be a boolean")
        digest = side.get("source_digest")
        if digest is not None and not (isinstance(digest, str) and DIGEST.match(digest)):
            _err(errors, "MALFORMED_DIGEST", spath + "/source_digest", "expected 64 lowercase hex digits")
