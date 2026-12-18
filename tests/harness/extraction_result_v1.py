"""Reference oracle for the PROPOSED extraction_result/1 message (WP-M5-03 S1).

Test-only. It grants no authority, accepts nothing into the Backend and records no decision. The contract is
PROPOSED and NOT FROZEN until the AI owner agrees in writing: packages/contracts/extraction_result/README.md.
Any fixture projected through this module is NOT_INDEPENDENT (hand-authored, L-018 scope); no GQ-02 claim.
"""

from dataclasses import dataclass
import re

from extraction_interface_v1 import FIELDS, STATES, UNREADABLE

CONTRACT_VERSION = "extraction_result/1"
# The field-key list, its order and its count are keyed by document_type. Only COMMERCIAL_INVOICE is specified in v1
# (PROPOSED, OPEN for the AI owner, D-PL / BD-7). A family that is absent is rejected, never defaulted.
FAMILY_FIELDS = {"COMMERCIAL_INVOICE": FIELDS}
NOT_APPLICABLE_FIELDS = {"COMMERCIAL_INVOICE": frozenset()}
STATUSES = ("COMPLETED", "FAILED")
# PROPOSED and OPEN for the AI owner. PARTIAL_RESULT also names the intended Backend failure code (not yet storable).
ERROR_CODES = ("PARTIAL_RESULT", "UNSUPPORTED_INPUT", "PRODUCER_FAILURE")
# PROPOSED closed list of true reasons while the Backend cannot bind a locator. OPEN for the AI owner.
EVIDENCE_REASONS = ("FICTIONAL_FIXTURE_NO_SOURCE_PDF", "BACKEND_CANNOT_BIND_LOCATOR", "PRODUCER_HAS_NO_LOCATION")
NUMERIC_FIELDS = {"total_value", "quantity", "net_weight", "gross_weight"}
DECIMAL = re.compile(r"-?(0|[1-9][0-9]{0,17})(\.[0-9]{1,6})?\Z")
DIGEST = re.compile(r"[0-9a-f]{64}\Z")
ECHO_KEYS = ("contract_version", "attempt_id", "document_version_id", "source_digest", "document_type",
             "family_profile_revision", "pipeline_version", "processing_status")
CANDIDATE_KEYS = {"field_key", "value_state", "raw_value", "normalized_value", "uom", "value_reason", "evidence"}
# Defence in depth only: the closed key sets already make these unrepresentable.
FORBIDDEN_KEY = re.compile(r"approv|match|verif|confiden|certif|review|score|decision", re.IGNORECASE)


class InvalidResult(ValueError):
    """A message failed the proposed extraction_result/1 reference contract."""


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


def _check_candidate(candidate, key, document_type):
    if type(candidate) is not dict or candidate.keys() != CANDIDATE_KEYS or candidate["field_key"] != key:
        raise InvalidResult("Candidate keys or order differ from the closed contract")
    state = candidate["value_state"]
    excluded = key in NOT_APPLICABLE_FIELDS[document_type]
    if type(state) is not str or state not in STATES or (state == "NOT_APPLICABLE") != excluded:
        raise InvalidResult("Unsupported or inapplicable value state")
    evidence = candidate["evidence"]
    if (type(evidence) is not dict or evidence.keys() != {"status", "reason"}
            or evidence["status"] != "UNAVAILABLE" or evidence["reason"] not in EVIDENCE_REASONS):
        raise InvalidResult("Evidence must be UNAVAILABLE with a listed true reason and no locator")
    raw, value, unit = (candidate[name] for name in ("raw_value", "normalized_value", "uom"))
    if state == "PRESENT":
        if not _text(raw, 256) or not _text(value, 256) or (unit is not None and not _text(unit, 32)):
            raise InvalidResult("Invalid present value (decimals and numbers are strings, never JSON numbers)")
        if key in NUMERIC_FIELDS and not DECIMAL.match(value):
            raise InvalidResult("Numeric field must be a bounded decimal string")
    elif (value is not None or unit is not None
          or (raw is not None and (state != "AMBIGUOUS" or not _text(raw, 256)))):
        raise InvalidResult("Inconsistent value or unit for the declared state")
    if candidate["value_reason"] != (UNREADABLE if state == "UNREADABLE" else ""):
        raise InvalidResult("Inconsistent value-state reason")


def validate_message(expected, message):
    """Accept only a complete COMPLETED result or an explicit FAILED error. Never a partial."""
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
    if any(message[key] != echo[key] for key in echo) or not DIGEST.match(message["source_digest"]):
        raise InvalidResult("Version echo does not match the Backend's own attempt record")
    if status == "FAILED":
        error = message["error"]
        if type(error) is not dict or error.keys() != {"code"} or error["code"] not in ERROR_CODES:
            raise InvalidResult("Error must carry exactly one listed code and no payload")
        return
    candidates = message["field_candidates"]
    fields = FAMILY_FIELDS[expected.document_type]
    if type(candidates) is not list or len(candidates) != len(fields):
        raise InvalidResult("A result must carry exactly the candidates its family defines; a partial is an error")
    for key, candidate in zip(fields, candidates):
        _check_candidate(candidate, key, expected.document_type)
