"""Test-only envelope for the local mock result contract. No runtime authority."""

from dataclasses import dataclass
from hashlib import sha256
import json
from uuid import UUID

import sources


FIELDS = (
    "supplier_name", "buyer_name", "invoice_number", "po_number", "total_value", "currency",
    "incoterms", "item_description", "quantity", "uom", "net_weight", "gross_weight",
)
PROFILES = {"COMMERCIAL_INVOICE": "profile-syn-inv-r1", "PACKING_LIST": "profile-syn-pl-r1"}
PACKING_EXCLUSIONS = {"total_value", "currency", "incoterms"}
STATES = {"PRESENT", "AMBIGUOUS", "MISSING", "NOT_APPLICABLE", "UNREADABLE", "UNAVAILABLE"}
NO_ORIGINAL = "FICTIONAL_FIXTURE_NO_SOURCE_PDF"
UNREADABLE = "FIELD_DECODER_UNREADABLE"
EVIDENCE = {"status": "UNAVAILABLE", "reason": NO_ORIGINAL, "page": None, "snippet": None}
CANDIDATE_KEYS = {
    "field_key", "value_state", "raw_value", "normalized_value", "uom", "value_reason",
    "evidence_status", "evidence_reason",
}


@dataclass(frozen=True)
class FixturePin:
    family: str
    version_id: str
    version: int
    supersedes: str | None
    source_sha256: str
    expected_sha256: str


PINS = {
    "IV-01": FixturePin(
        "COMMERCIAL_INVOICE", "dv-syn-iv-01", 1, None,
        "1302f028f0fca6467d082422ae2e7e13f390b2227548bc1017059da438e87b26",
        "b04bc85f9f8f930c261a9a526ed16f9443b5b119583ee4a6e74c167cd566d06e",
    ),
    "IV-02": FixturePin(
        "COMMERCIAL_INVOICE", "dv-syn-iv-02", 2, "dv-syn-iv-01",
        "ed36d27597a2413a7548333059bec2b68e958ee9860c0e087d9435e4e5d1f963",
        "255f466e398cea4efa1294616047db25af3ed742c45a01cf438c6888e215dd68",
    ),
    "PV-01": FixturePin(
        "PACKING_LIST", "dv-syn-pv-01", 1, None,
        "f40e5d173f197f84f920a21594bd2815756b2a6229561cde8cb9fefb7538f6da",
        "562cbd93e526972d9e7ca2faa6d7be8e83ce70059457f8417946ce21f599b532",
    ),
}


class InvalidInterface(ValueError):
    """An input failed the bounded reference contract."""


def qualified_blob(raw, row, *, fixture_id, expectation):
    """Check the pinned authorization independently of mutable inventory metadata."""
    pin = PINS.get(fixture_id)
    if pin is None:
        raise InvalidInterface("Fixture is outside the scoped authorization")
    suffix, kind, digest = (
        ("expected_extraction", "EXPECTED_EXTRACTION", pin.expected_sha256) if expectation
        else ("content", "DOCUMENT_CONTENT_MODEL", pin.source_sha256)
    )
    required = {
        "path": f"{sources.INVOICE_PL}/{fixture_id}.{suffix}.json",
        "fixture_id": f"{fixture_id}-{'expected' if expectation else 'content'}",
        "kind": kind, "family": pin.family, "family_profile_revision": PROFILES[pin.family],
        "document_version_id": pin.version_id, "version": str(pin.version), "sha256": digest,
        "origin_label": "SYNTHETIC_HAND_AUTHORED", "rights_status": "QUALIFIED_FOR_SCOPE",
        "permitted_operations": "BACKEND_TEST_AND_INTERFACE_ONLY", "ledger_ref": "L-018",
    }
    if any(row.get(key) != value for key, value in required.items()) or sha256(raw).hexdigest() != digest:
        raise InvalidInterface("Tracked fixture bytes or qualification differ from the scoped pin")
    return json.loads(raw)


def load_pair(fixture_id):
    if fixture_id not in PINS:
        raise InvalidInterface("Fixture is outside the scoped authorization")
    inventory = sources.read_csv(sources.INVOICE_PL_INVENTORY)
    artifacts = []
    for expectation, suffix in enumerate(("content", "expected_extraction")):
        path = f"{sources.INVOICE_PL}/{fixture_id}.{suffix}.json"
        matches = [row for row in inventory if row["path"] == path]
        if len(matches) != 1:
            raise InvalidInterface("Expected exactly one qualification row per artifact")
        artifacts.append(qualified_blob(sources.read(path), matches[0], fixture_id=fixture_id,
                                        expectation=bool(expectation)))
    return tuple(artifacts)


@dataclass(frozen=True)
class Scope:
    """Values supplied by the test as the Backend side of the interface."""

    fixture_id: str
    attempt_id: UUID
    document_version_id: UUID

    def metadata(self):
        pin = PINS.get(self.fixture_id)
        if pin is None or any(type(value) is not UUID or value.int == 0
                              for value in (self.attempt_id, self.document_version_id)):
            raise InvalidInterface("Unqualified test scope")
        return {
            "interface_version": "extraction_interface_v1", "attempt_id": str(self.attempt_id),
            "document_version_id": str(self.document_version_id), "source_sha256": pin.source_sha256,
            "family": pin.family, "profile": PROFILES[pin.family], "requested_fields": list(FIELDS),
            "purpose": "DOCUMENT_EXTRACTION", "producer": "globiq.local.mock-syn-v1",
            "pipeline_version": "mock-syn-v1",
        }


def _bounded_text(value, limit):
    return type(value) is str and 0 < len(value) <= limit


def validate_result(scope, result):
    metadata = scope.metadata()
    if (type(result) is not dict or result.keys() != metadata.keys() | {"field_candidates"}
            or any(result[key] != value for key, value in metadata.items())):
        raise InvalidInterface("Result metadata does not match the trusted scope")
    candidates = result["field_candidates"]
    if (type(candidates) is not list or len(candidates) != len(FIELDS)
            or any(type(candidate) is not dict or candidate.keys() != CANDIDATE_KEYS for candidate in candidates)
            or tuple(candidate["field_key"] for candidate in candidates) != FIELDS):
        raise InvalidInterface("Expected the twelve canonical candidate keys in order")
    for key, candidate in zip(FIELDS, candidates):
        state = candidate["value_state"]
        excluded = metadata["family"] == "PACKING_LIST" and key in PACKING_EXCLUSIONS
        if type(state) is not str or state not in STATES or (state == "NOT_APPLICABLE") != excluded:
            raise InvalidInterface("Unsupported or inapplicable value state")
        if (candidate["evidence_status"], candidate["evidence_reason"]) != ("UNAVAILABLE", NO_ORIGINAL):
            raise InvalidInterface("Original evidence is unavailable for these sources")
        raw, value, unit = (candidate[name] for name in ("raw_value", "normalized_value", "uom"))
        if state == "PRESENT":
            if (not _bounded_text(raw, 256)
                    or not (_bounded_text(value, 256) or type(value) is int and abs(value) <= 10**12)
                    or (unit is not None and not _bounded_text(unit, 32))):
                raise InvalidInterface("Invalid present value")
        elif (value is not None or unit is not None
              or (raw is not None and (state != "AMBIGUOUS" or not _bounded_text(raw, 256)))):
            raise InvalidInterface("Inconsistent value or units for the declared state")
        if candidate["value_reason"] != (UNREADABLE if state == "UNREADABLE" else ""):
            raise InvalidInterface("Inconsistent value-state reason")


def fixture_result(scope, source, expectation):
    """Project a paired expectation into the test envelope without asserting extraction."""
    metadata = scope.metadata()
    pin = PINS[scope.fixture_id]
    source_identity = {
        "fixture_id": scope.fixture_id, "is_synthetic": True, "document_type": pin.family,
        "family_profile_revision": metadata["profile"], "document_version_id": pin.version_id,
        "version": pin.version, "supersedes_document_version_id": pin.supersedes,
        "source_file": "NONE_NO_PDF_OR_IMAGE",
    }
    if any(source.get(key) != value for key, value in source_identity.items()) or tuple(source["fields"]) != FIELDS:
        raise InvalidInterface("Unexpected fixture identity or fields")
    if (expectation.keys() != {"attempt_id", "document_version_id", "processing_status", "pipeline_version",
                               "field_candidates"}
            or expectation["attempt_id"] != f"att-syn-demo-{scope.fixture_id.lower()}"
            or expectation["document_version_id"] != pin.version_id
            or expectation["processing_status"] != "COMPLETED"
            or expectation["pipeline_version"] != "none-fixture-expectation-v0"):
        raise InvalidInterface("Expectation does not identify the same fictional version")
    candidates = []
    for field in expectation["field_candidates"]:
        if (field.keys() != {"field_key", "value_state", "raw_value", "normalized_value", "uom", "evidence"}
                or field["evidence"] != EVIDENCE or field["field_key"] not in FIELDS):
            raise InvalidInterface("Unexpected fixture candidate or original evidence")
        values = {name: field[name] for name in ("raw_value", "normalized_value", "uom")}
        if source["fields"][field["field_key"]] != {"state": field["value_state"], **values}:
            raise InvalidInterface("Expectation differs from the pinned source value")
        candidates.append({
            "field_key": field["field_key"], "value_state": field["value_state"], **values,
            "value_reason": "", "evidence_status": "UNAVAILABLE", "evidence_reason": NO_ORIGINAL,
        })
    result = {**metadata, "field_candidates": candidates}
    validate_result(scope, result)
    return result
