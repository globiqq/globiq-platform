"""Exact output allowlists for the Phase 03 reviewer reads.

Every function takes the result of an EXISTING authoritative Backend read and returns a plain dictionary containing exactly the fields
named here. A result with a missing or an extra field, or a value of an unexpected type, is rejected (fail closed) instead of being
passed on: a new field added to an underlying service can therefore never leak through these endpoints by accident. Nothing here reads a
database or the clock.
"""

from uuid import UUID

from ....platform.audit.services import Unavailable

ALLOWED_OUTCOMES = frozenset({"MATCHED", "POTENTIAL_DISCREPANCY"})  # the only outcomes an O25 detail may disclose today
ALLOWED_FRESHNESS = frozenset({"CURRENT"})                           # a read is denied unless freshness is CURRENT (O36)
ALLOWED_RELIANCE = frozenset({"UNKNOWN"})                            # reliance is never established by these reads
ALLOWED_PROVENANCE_AVAILABILITY = frozenset({"AVAILABLE", "UNAVAILABLE"})

COMPARISON_DETAIL_KEYS = ("representation", "comparison_id", "source_versions", "link_confirmation_id", "scope", "comparison_outcome",
                          "freshness", "current_reliance", "differences")
DIFFERENCE_KEYS = ("field", "invoice_value", "packing_list_value", "uom")
SUMMARY_KEYS = ("representation", "comparison")
SUMMARY_INNER_KEYS = ("execution_state", "freshness")
FINDING_KEYS = ("finding_id", "revision", "field", "disposition")
LINK_KEYS = ("reference", "revision", "disposition")
METADATA_KEYS = ("version_id", "document_id", "provenance_revision", "evidence_availability", "observed_at")


def _exact(data, keys):
    if type(data) is not dict or set(data) != set(keys):
        raise Unavailable("Unqualified review projection")
    return data


def _text(value):
    if type(value) is UUID:
        return str(value)
    if type(value) is not str or not value:
        raise Unavailable("Unqualified review projection")
    return value


def _revision(value):
    if type(value) is not int or value < 1:
        raise Unavailable("Unqualified review projection")
    return value


def comparison_detail(data):
    data = _exact(data, COMPARISON_DETAIL_KEYS)
    if (data["representation"] != "DETAILED_COMPARISON" or data["comparison_outcome"] not in ALLOWED_OUTCOMES
            or data["freshness"] not in ALLOWED_FRESHNESS or data["current_reliance"] not in ALLOWED_RELIANCE
            or type(data["source_versions"]) is not list or len(data["source_versions"]) != 2
            or type(data["differences"]) is not list or type(data["scope"]) is not dict):
        raise Unavailable("Unqualified review projection")
    scope = _exact(data["scope"], ("lot_ref",))
    return {
        "representation": "DETAILED_COMPARISON",
        "comparison_id": _text(data["comparison_id"]),
        "source_versions": [_text(v) for v in data["source_versions"]],
        "link_confirmation_id": _text(data["link_confirmation_id"]),
        "scope": {"lot_ref": _text(scope["lot_ref"])},
        "comparison_outcome": data["comparison_outcome"],
        "freshness": data["freshness"],
        "current_reliance": data["current_reliance"],
        "differences": [{key: _exact(item, DIFFERENCE_KEYS)[key] for key in DIFFERENCE_KEYS} for item in data["differences"]],
    }


def comparison_summary(data):
    data = _exact(data, SUMMARY_KEYS)
    inner = _exact(data["comparison"], SUMMARY_INNER_KEYS)
    if (data["representation"] != "LIFECYCLE_SUMMARY" or inner["execution_state"] != "COMPLETED"
            or inner["freshness"] not in ALLOWED_FRESHNESS):
        raise Unavailable("Unqualified review projection")
    return {"representation": "LIFECYCLE_SUMMARY",
            "comparison": {"execution_state": "COMPLETED", "freshness": inner["freshness"]}}


def finding(data):
    data = _exact(data, FINDING_KEYS)
    if data["disposition"] != "OPEN" or data["field"] != "quantity":
        raise Unavailable("Unqualified review projection")   # no disposition other than OPEN exists or may be shown
    return {"finding_id": _text(data["finding_id"]), "revision": _revision(data["revision"]), "field": "quantity", "disposition": "OPEN"}


# The two shapes below belong to internal reads. No route returns them until their public contract is approved.
def link_state(data):
    data = _exact(data, LINK_KEYS)
    if data["disposition"] != "QUALIFIED":
        raise Unavailable("Unqualified review projection")
    return {"reference": _text(data["reference"]), "revision": _revision(data["revision"]), "disposition": "QUALIFIED"}


def version_metadata(data):
    data = _exact(data, METADATA_KEYS)
    if data["evidence_availability"] not in ALLOWED_PROVENANCE_AVAILABILITY or type(data["provenance_revision"]) is not int \
            or data["provenance_revision"] < 0:
        raise Unavailable("Unqualified review projection")
    return {"version_id": _text(data["version_id"]), "document_id": _text(data["document_id"]),
            "provenance_revision": data["provenance_revision"], "evidence_availability": data["evidence_availability"],
            "observed_at": _text(data["observed_at"])}
