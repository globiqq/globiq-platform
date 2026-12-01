"""Versioned, local synthetic result contract. No model inference or file I/O."""

from dataclasses import dataclass
import json

PIPELINE = "mock-syn-v1"
PROFILES = {"COMMERCIAL_INVOICE": "profile-syn-inv-r1", "PACKING_LIST": "profile-syn-pl-r1"}
FIELD_KEYS = (
    "supplier_name", "buyer_name", "invoice_number", "po_number", "total_value", "currency",
    "incoterms", "item_description", "quantity", "uom", "net_weight", "gross_weight",
)
PACKING_EXCLUSIONS = frozenset(("total_value", "currency", "incoterms"))
VALUE_STATES = ("PRESENT", "NOT_APPLICABLE", "MISSING", "AMBIGUOUS", "UNAVAILABLE", "UNREADABLE")
EVIDENCE_REASON = "FICTIONAL_FIXTURE_NO_SOURCE_PDF"
UNREADABLE_REASON = "FIELD_DECODER_UNREADABLE"


class InvalidResult(ValueError):
    """Invalid or unsupported synthetic result."""


class UnreadableField(ValueError):
    """A verified structured field could not be decoded."""


@dataclass(frozen=True)
class Candidate:
    field_key: str
    value_state: str
    raw_value: str | None
    normalized_value: str | int | None
    uom: str | None
    value_reason: str
    evidence_status: str = "UNAVAILABLE"
    evidence_reason: str = EVIDENCE_REASON


def decode_field(key, field):
    if type(field) is not dict or set(field) != {"state", "raw_value", "normalized_value", "uom"}:
        raise InvalidResult
    return Candidate(key, field["state"], field["raw_value"], field["normalized_value"], field["uom"], "")


def _bounded_text(value, limit):
    return type(value) is str and 0 < len(value) <= limit


def validate_result(candidates, family):
    if (family not in PROFILES or type(candidates) is not tuple or len(candidates) != len(FIELD_KEYS)
            or any(type(candidate) is not Candidate for candidate in candidates)
            or tuple(candidate.field_key for candidate in candidates) != FIELD_KEYS):
        raise InvalidResult
    for candidate in candidates:
        state = candidate.value_state
        raw, value, unit = candidate.raw_value, candidate.normalized_value, candidate.uom
        excluded = family == "PACKING_LIST" and candidate.field_key in PACKING_EXCLUSIONS
        if (state not in VALUE_STATES or (state == "NOT_APPLICABLE") != excluded
                or candidate.evidence_status != "UNAVAILABLE" or candidate.evidence_reason != EVIDENCE_REASON):
            raise InvalidResult
        if state == "PRESENT":
            if (not _bounded_text(raw, 256)
                    or not (_bounded_text(value, 256) or type(value) is int and abs(value) <= 10**12)
                    or (unit is not None and not _bounded_text(unit, 32))):
                raise InvalidResult
        elif (value is not None or unit is not None
              or (raw is not None and (state != "AMBIGUOUS" or not _bounded_text(raw, 256)))):
            raise InvalidResult
        if candidate.value_reason != (UNREADABLE_REASON if state == "UNREADABLE" else ""):
            raise InvalidResult


def extract(data, *, fixture_id, family, profile):
    """Copy the twelve source-defined values from a previously verified byte buffer."""
    try:
        payload = json.loads(data)
        fields = payload["fields"]
        identity = (payload["fixture_id"], payload["document_type"], payload["family_profile_revision"])
    except (KeyError, TypeError, ValueError):
        raise InvalidResult from None
    if (PROFILES.get(family) != profile or identity != (fixture_id, family, profile)
            or payload.get("is_synthetic") is not True or type(fields) is not dict or set(fields) != set(FIELD_KEYS)):
        raise InvalidResult
    candidates = []
    for key in FIELD_KEYS:
        try:
            candidates.append(decode_field(key, fields[key]))
        except UnreadableField:
            candidates.append(Candidate(key, "UNREADABLE", None, None, None, UNREADABLE_REASON))
    result = tuple(candidates)
    validate_result(result, family)
    return result
