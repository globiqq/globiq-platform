"""Backend validator for the PROPOSED extraction_result/1 message (WP-M5-03 S3b).

The contract is PROPOSED and NOT FROZEN until the AI owner agrees in writing
(packages/contracts/extraction_result/README.md). This module grants no authority and is not called by any route or
command today. It is pure: standard library plus mock_extractor only, no Django, no database, no file or network I/O.

It accepts a message only as a candidate. It never trusts the message for identity: the echo is compared with the
Backend's own record (`Expected`), and no producer, tenant or organisation key exists in the body. The producer is a
separate argument of the future receiving function, never read from here.

Backend restrictions on top of the reference oracle (tests/harness/extraction_result_v1.py). Each is deliberate and is
asserted as a declared difference by tests/harness/test_extraction_result_backend.py:

* One strict converter turns a decimal string into the plain integer the database stores today. It rejects fractions,
  signs, whitespace, exponents, leading zeros and values above 10**12, and never builds a float (Q3).
* Only the evidence reason the database stores today is accepted (Q4).
* Only the error code PARTIAL_RESULT is accepted. UNSUPPORTED_INPUT and PRODUCER_FAILURE are rejected until the AI
  owner decides what they mean (Q8).
* The pipeline allow-list is a code constant, effective only in the CI-synthetic environment.
"""

from dataclasses import dataclass
import re

from . import mock_extractor

CONTRACT_VERSION = "extraction_result/1"
# Restated here to keep this module free of Django. A product case asserts it equals extraction_models.PRODUCER.
PRODUCER = "globiq.local.mock-syn-v1"
ALLOWED_PRODUCERS = {PRODUCER: mock_extractor.PIPELINE}
FAMILY_FIELDS = {"COMMERCIAL_INVOICE": mock_extractor.FIELD_KEYS}
NOT_APPLICABLE_FIELDS = {"COMMERCIAL_INVOICE": frozenset()}
STATES = frozenset(mock_extractor.VALUE_STATES)
STATUSES = ("COMPLETED", "FAILED")
STORABLE_ERROR_CODES = ("PARTIAL_RESULT",)
EVIDENCE_REASON = mock_extractor.EVIDENCE_REASON
UNREADABLE_REASON = mock_extractor.UNREADABLE_REASON
NUMERIC_FIELDS = frozenset(("total_value", "quantity", "net_weight", "gross_weight"))
MAX_STORED_INTEGER = 10**12
INTEGER = re.compile(r"0|[1-9][0-9]{0,12}")
DIGEST = re.compile(r"[0-9a-f]{64}")
ECHO_KEYS = ("contract_version", "attempt_id", "document_version_id", "source_digest", "document_type",
             "family_profile_revision", "pipeline_version", "processing_status")
CANDIDATE_KEYS = {"field_key", "value_state", "raw_value", "normalized_value", "uom", "value_reason", "evidence"}
# Defence in depth only: the closed key sets already make these unrepresentable.
FORBIDDEN_KEY = re.compile(r"approv|match|verif|confiden|certif|review|score|decision", re.IGNORECASE)


class InvalidResult(mock_extractor.InvalidResult):
    """A message failed the proposed extraction_result/1 Backend contract."""


@dataclass(frozen=True)
class Expected:
    """The Backend's own record for the attempt. The message must echo it exactly."""

    attempt_id: str
    document_version_id: str
    source_digest: str
    document_type: str
    family_profile_revision: str
    pipeline_version: str

    def echo(self):
        return {"contract_version": CONTRACT_VERSION, "attempt_id": self.attempt_id,
                "document_version_id": self.document_version_id, "source_digest": self.source_digest,
                "document_type": self.document_type, "family_profile_revision": self.family_profile_revision,
                "pipeline_version": self.pipeline_version}


@dataclass(frozen=True)
class ValidatedResult:
    """A message that passed validation, in the form the Backend stores.

    Anyone can construct this type, so a consumer must re-check it against its own record and must not treat the type
    as proof of validation. `candidates` is empty for FAILED. `error_code` is empty for COMPLETED.
    """

    attempt_id: str
    document_version_id: str
    source_digest: str
    document_type: str
    family_profile_revision: str
    pipeline_version: str
    processing_status: str
    candidates: tuple
    error_code: str


def allowed_pipelines(synthetic):
    """The pipeline versions that may be accepted. Empty outside the CI-synthetic environment."""
    if synthetic is not True:
        return frozenset()
    return frozenset(ALLOWED_PRODUCERS.values())


def pipeline_for(producer, *, synthetic):
    """The pipeline the allow-list binds to a producer, or None. Empty outside the CI-synthetic environment."""
    if synthetic is not True or type(producer) is not str:
        return None
    return ALLOWED_PRODUCERS.get(producer)


def to_stored_integer(text):
    """The single strict converter: a decimal string to the plain integer the database stores. Never a float."""
    if type(text) is not str or INTEGER.fullmatch(text) is None:
        raise InvalidResult("Numeric value must be a plain non-negative integer string")
    value = int(text)
    if value > MAX_STORED_INTEGER:
        raise InvalidResult("Numeric value exceeds the stored bound")
    return value


def _text(value, limit):
    return type(value) is str and 0 < len(value) <= limit


def _walk_keys(node):
    if type(node) is dict:
        for key, value in node.items():
            yield key
            yield from _walk_keys(value)
    elif type(node) is list:
        for value in node:
            yield from _walk_keys(value)


def _candidate(candidate, key, document_type):
    if type(candidate) is not dict or candidate.keys() != CANDIDATE_KEYS or candidate["field_key"] != key:
        raise InvalidResult("Candidate keys or order differ from the closed contract")
    state = candidate["value_state"]
    excluded = key in NOT_APPLICABLE_FIELDS[document_type]
    if type(state) is not str or state not in STATES or (state == "NOT_APPLICABLE") != excluded:
        raise InvalidResult("Unsupported or inapplicable value state")
    evidence = candidate["evidence"]
    if (type(evidence) is not dict or evidence.keys() != {"status", "reason"}
            or evidence["status"] != "UNAVAILABLE" or evidence["reason"] != EVIDENCE_REASON):
        raise InvalidResult("Evidence must be UNAVAILABLE with the one stored reason and no locator")
    raw, value, unit = (candidate[name] for name in ("raw_value", "normalized_value", "uom"))
    if state == "PRESENT":
        if not _text(raw, 256) or not _text(value, 256) or (unit is not None and not _text(unit, 32)):
            raise InvalidResult("Invalid present value (decimals and numbers are strings, never JSON numbers)")
        if key in NUMERIC_FIELDS:
            value = to_stored_integer(value)
    elif (value is not None or unit is not None
          or (raw is not None and (state != "AMBIGUOUS" or not _text(raw, 256)))):
        raise InvalidResult("Inconsistent value or unit for the declared state")
    if candidate["value_reason"] != (UNREADABLE_REASON if state == "UNREADABLE" else ""):
        raise InvalidResult("Inconsistent value-state reason")
    return mock_extractor.Candidate(key, state, raw, value, unit, candidate["value_reason"])


def validate(expected, message, *, synthetic):
    """Accept only a complete COMPLETED result or an explicit PARTIAL_RESULT error. Never a partial result."""
    if (type(expected) is not Expected or type(expected.pipeline_version) is not str
            or expected.pipeline_version not in allowed_pipelines(synthetic)):
        raise InvalidResult("Pipeline is not allow-listed for this environment")
    if type(message) is not dict:
        raise InvalidResult("Message must be an object")
    if any(FORBIDDEN_KEY.search(key) for key in _walk_keys(message) if type(key) is str):
        raise InvalidResult("Keys that could carry a decision, match, verification or confidence are not allowed")
    if expected.document_type not in FAMILY_FIELDS:
        raise InvalidResult("document_type is not specified in extraction_result/1")
    status = message.get("processing_status")
    if status not in STATUSES:
        raise InvalidResult("processing_status must be COMPLETED or FAILED; UNKNOWN is never a producer claim")
    body = "field_candidates" if status == "COMPLETED" else "error"
    if message.keys() != {*ECHO_KEYS, body}:
        raise InvalidResult("Message keys differ from the closed contract for this status")
    echo = expected.echo()
    if (any(message[key] != echo[key] for key in echo) or type(message["source_digest"]) is not str
            or DIGEST.fullmatch(message["source_digest"]) is None):
        raise InvalidResult("Version echo does not match the Backend's own attempt record")
    fields = {name: message[name] for name in ECHO_KEYS if name not in ("contract_version", "processing_status")}
    if status == "FAILED":
        error = message["error"]
        if type(error) is not dict or error.keys() != {"code"} or error["code"] not in STORABLE_ERROR_CODES:
            raise InvalidResult("Only the listed storable error code, with no payload, is accepted")
        return ValidatedResult(**fields, processing_status=status, candidates=(), error_code=error["code"])
    candidates = message["field_candidates"]
    keys = FAMILY_FIELDS[expected.document_type]
    if type(candidates) is not list or len(candidates) != len(keys):
        raise InvalidResult("A result must carry exactly the candidates its family defines; a partial is an error")
    converted = tuple(_candidate(candidate, key, expected.document_type) for key, candidate in zip(keys, candidates))
    return ValidatedResult(**fields, processing_status=status, candidates=converted, error_code="")


def _wire_candidate(candidate):
    value = candidate.normalized_value
    if candidate.field_key in NUMERIC_FIELDS and candidate.value_state == "PRESENT" and type(value) is int:
        value = str(value)
    return {"field_key": candidate.field_key, "value_state": candidate.value_state, "raw_value": candidate.raw_value,
            "normalized_value": value, "uom": candidate.uom, "value_reason": candidate.value_reason,
            "evidence": {"status": candidate.evidence_status, "reason": candidate.evidence_reason}}


def recheck(expected, result, *, synthetic):
    """Validate a ValidatedResult again, as if it had just arrived, and require the same value back.

    The type is forgeable by construction, so a consumer must not treat it as proof. The result is turned back into the
    wire form (integers as decimal strings) and validated against the Backend's own record. Anything that is not
    byte-for-byte what validation would have produced is rejected.
    """
    if (type(result) is not ValidatedResult or type(result.candidates) is not tuple
            or any(type(candidate) is not mock_extractor.Candidate for candidate in result.candidates)):
        raise InvalidResult("Not a validated result")
    message = {"contract_version": CONTRACT_VERSION, "attempt_id": result.attempt_id,
               "document_version_id": result.document_version_id, "source_digest": result.source_digest,
               "document_type": result.document_type, "family_profile_revision": result.family_profile_revision,
               "pipeline_version": result.pipeline_version, "processing_status": result.processing_status}
    if result.processing_status == "COMPLETED":
        message["field_candidates"] = [_wire_candidate(candidate) for candidate in result.candidates]
    else:
        message["error"] = {"code": result.error_code}
    fresh = validate(expected, message, synthetic=synthetic)
    if fresh != result:
        raise InvalidResult("The result differs from what validation produces")
    return fresh

