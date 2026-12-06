"""Pure conversion of a valid Stage 08 `cmp-0.1` result into a Stage 09 advisory boundary document.

Deterministic, no network, no database, no clock, no Backend call. The output is advice, never authority: it is not a ComparisonRun, not a
Finding, not a review, not a verified relationship, and no Backend document-version id is ever generated. Original values (raw,
normalized, interpreted, extraction state, outcome, reason codes) are copied verbatim; absence stays absence, ambiguity stays ambiguity.
"""

import hashlib
import json

from . import vocabulary as V
from .source import validate_source

LOCATION_KEYS = ("page_number", "block_orders", "block_no", "quote", "location_precision", "reference_id", "reference_status")


class AdapterResult:
    """valid is True only when `advisory` is a document; otherwise `errors` explains why nothing was produced."""

    def __init__(self, valid, advisory, errors):
        self.valid, self.advisory, self.errors = valid, advisory, errors

    def to_dict(self):
        return {"valid": self.valid, "advisory": self.advisory, "errors": self.errors}


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _document(role, source_input):
    mapping = V.map_document_type(source_input.get("document_type"))
    return {
        "role": role,
        "source_document_id": source_input.get("document_id"),
        "source_output_id": source_input.get("output_id"),
        "source_digest": source_input.get("source_digest"),
        "source_document_type": source_input.get("document_type"),
        "source_processing_outcome": source_input.get("processing_outcome"),
        "usable": source_input.get("usable"),
        "family_mapping": mapping,
        "backend_binding": V.unresolved_binding(),
    }


def _location(location):
    if not isinstance(location, dict):
        return None
    return {key: location[key] for key in LOCATION_KEYS if key in location}


def _side(side):
    return {
        "field_id": side.get("field_id"),
        "path": side.get("path"),
        "present": side.get("present"),
        "raw_value": side.get("raw_value"),
        "interpreted_value": side.get("interpreted_value"),
        "normalized_value": side.get("normalized_value"),
        "extraction_state": side.get("extraction_state"),
        "evidence": {
            "evidence_id": side.get("evidence_id"),
            "evidence_status": side.get("evidence_status"),
            "trust": side.get("trust"),
            "location": _location(side.get("location")),
        },
    }


def _finding(f):
    a, b = f["sides"]["A"], f["sides"]["B"]
    reasons, qualifiers = list(f.get("reason_codes") or []), list(f.get("qualifiers") or [])
    field_a, field_b = a.get("field_id"), b.get("field_id")
    units = V.map_units(field_a, reasons, qualifiers)
    quantity_like = field_a in V.QUANTITY_FIELDS or field_b in V.QUANTITY_FIELDS
    mappings = {
        "field": {"first": V.map_field(field_a), "second": V.map_field(field_b)},
        "outcome": V.map_outcome(f["outcome"]),
        "value_state": {"first": V.map_value_state(a.get("extraction_state"), a.get("present")),
                        "second": V.map_value_state(b.get("extraction_state"), b.get("present"))},
        "units": units,
        "scope": V.map_scope(f.get("scope")),
        "evidence": {"first": V.map_evidence(a.get("evidence_id"), a.get("evidence_status")),
                     "second": V.map_evidence(b.get("evidence_id"), b.get("evidence_status"))},
    }
    return {
        "source_finding_id": f["finding_id"],
        "rule_id": f["rule_id"],
        "scope": f["scope"],
        "item_key": f.get("item_key"),
        "source_outcome": f["outcome"],
        "source_result_category": f["result_category"],
        "reason_codes": reasons,
        "qualifiers": qualifiers,
        "review_required_by_source": f["outcome"] != "MATCH",
        "quantity_semantics": {
            "applicable": quantity_like,
            "ambiguous": quantity_like and (f["outcome"] == "AMBIGUOUS" or "ambiguous" in (a.get("extraction_state"), b.get("extraction_state"))),
            "value_absent": quantity_like and not (a.get("present") and b.get("present")),
        },
        "sides": {"first": _side(a), "second": _side(b)},
        "mappings": mappings,
    }


def _all_mappings(advisory):
    for doc in advisory["documents"]:
        yield doc["family_mapping"]
    for f in advisory["findings"]:
        m = f["mappings"]
        yield m["field"]["first"]
        yield m["field"]["second"]
        yield m["outcome"]
        yield m["value_state"]["first"]
        yield m["value_state"]["second"]
        if m["units"] is not None:
            yield m["units"]
        yield m["scope"]
        yield m["evidence"]["first"]
        yield m["evidence"]["second"]


def adapt(cmp_result):
    """Return AdapterResult. Invalid input yields valid=False, advisory=None and explicit errors (never a partial advisory)."""
    errors = validate_source(cmp_result)
    if errors:
        return AdapterResult(False, None, errors)
    inputs = cmp_result["inputs"]
    overall = cmp_result["overall_assessment"]
    rel = cmp_result["relationship"]
    documents = [_document("first", inputs["first"]), _document("second", inputs["second"])]
    advisory = {
        "advisory_contract": {"name": V.CONTRACT_NAME, "version": V.CONTRACT_VERSION},
        "advisory_id": None,
        "authority": {
            "class": "ADVISORY_NON_AUTHORITATIVE",
            "backend_comparison_run": False,
            "backend_finding": False,
            "human_review_completed": False,
            "relationship_independently_verified": False,
            "granted_authority": "NONE",
        },
        "source": {
            "contract": {"name": V.SOURCE_CONTRACT_NAME, "version": V.SOURCE_CONTRACT_VERSION},
            "comparison_id": cmp_result["comparison_id"],
            "engine_rules_version": (cmp_result.get("engine") or {}).get("rules_version"),
            "pair_id": (cmp_result.get("pair") or {}).get("pair_id"),
            "overall_status": overall["status"],
            "result_category": overall.get("result_category"),
            "human_review_needed_by_source": overall.get("human_review_needed"),
            "qualifiers": sorted(overall.get("qualifiers") or []),
        },
        "documents": documents,
        "relationship": {
            "mode": rel["mode"],
            "label": rel.get("label"),
            "basis": rel.get("basis"),
            "independently_verified": False,
            "backend_link": {"status": "NOT_A_BACKEND_LINK"},
        },
        "findings": [_finding(f) for f in cmp_result["findings"]],
        "unresolved_issues": [
            {"code": u.get("code"), "severity": u.get("severity"), "detail": u.get("detail")}
            for u in cmp_result.get("unresolved_issues") or [] if isinstance(u, dict)
        ],
        "mapping_summary": None,
        "validation": {"status": "VALID", "source_contract_version": V.SOURCE_CONTRACT_VERSION, "errors": []},
    }
    counts = {status: 0 for status in V.MAPPING_STATUSES}
    refs = set()
    for m in _all_mappings(advisory):
        counts[m["status"]] += 1
        if m["status"] != V.MAPPED:
            refs.update(m["decision_refs"])
    advisory["mapping_summary"] = {
        "counts": counts,
        "unresolved_backend_bindings": sum(1 for d in documents if d["backend_binding"]["status"] == "UNRESOLVED"),
        "pair_displayable_against_backend": all(d["family_mapping"]["status"] == V.MAPPED for d in documents)
        and all(d["backend_binding"]["status"] != "UNRESOLVED" for d in documents),
        "open_decisions": sorted(refs),
    }
    advisory["advisory_id"] = "adv_" + hashlib.sha256(canonical({
        "contract": V.CONTRACT_VERSION, "comparison_id": cmp_result["comparison_id"],
        "digests": [d["source_digest"] for d in documents],
    }).encode("utf-8")).hexdigest()[:16]
    return AdapterResult(True, advisory, [])
