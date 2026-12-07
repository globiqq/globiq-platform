"""Pure pre-persistence validation of a Stage 09 advisory (Phase 04, independently safe component).

Given an advisory document and the Backend-supplied bindings to two EXACT document versions, decide whether the pair is acceptable for
append-only storage and prepare the exact record to store. It performs NO I/O: no database, no network, no clock, no audit. It does not
qualify anything: the caller (the Backend, in a transaction it owns, after its own authorization, tenancy, custody and version checks)
supplies the bindings, and this function only checks that they are well-formed and consistent with the advisory. A decision of
`accepted` is therefore never an authorization; it means "nothing in this input is malformed, inconsistent, authoritative or unbound".

Never done here: creating a Backend ComparisonRun, Finding, link or review; inventing a document-version id; upgrading advice to
authority; marking a relationship verified.
"""

import hashlib
import re
from uuid import UUID

from . import vocabulary as V
from .adapter import canonical
from .source import DIGEST, EVIDENCE_ID, COMPARISON_ID

ADVISORY_ID = re.compile(r"^adv_[0-9a-f]{16}$")
NIL = UUID(int=0)
BINDING_KEYS = {"organization_id", "case_id", "first", "second"}
SIDE_KEYS = {"document_id", "version_id", "digest"}
AUTHORITY_FALSE = ("backend_comparison_run", "backend_finding", "human_review_completed", "relationship_independently_verified")


class StorageDecision:
    """accepted is True only with a prepared `record` and no errors; otherwise errors say why and record is None."""

    def __init__(self, accepted, errors, record):
        self.accepted, self.errors, self.record = accepted, errors, record

    def to_dict(self):
        return {"accepted": self.accepted, "errors": self.errors, "record": self.record}


def payload_digest(advisory):
    """SHA-256 of the canonical JSON of the advisory: the immutable identity of the stored payload."""
    return hashlib.sha256(canonical(advisory).encode("utf-8")).hexdigest()


def _err(errors, code, path, message):
    errors.append({"code": code, "path": path, "message": message})


def _uuid(value):
    """A real, non-nil UUID given as a UUID or its canonical lower-case string; anything else is not a qualified identifier."""
    if isinstance(value, UUID):
        return value if value != NIL else None
    if isinstance(value, str) and len(value) == 36 and value == value.lower():
        try:
            parsed = UUID(value)
        except ValueError:
            return None
        return parsed if parsed != NIL and str(parsed) == value else None
    return None


def _walk_forbidden(value, path, errors):
    if isinstance(value, dict):
        for key, inner in value.items():
            if isinstance(key, str) and key.lower() in V.FORBIDDEN_KEYS:
                _err(errors, "ADVISORY_APPROVAL_LIKE_KEY", f"{path}/{key}", "decision-like attribute is not allowed in advice")
            _walk_forbidden(inner, f"{path}/{key}", errors)
    elif isinstance(value, list):
        for index, inner in enumerate(value):
            _walk_forbidden(inner, f"{path}/{index}", errors)


def validate_advisory(advisory):
    """Structural and semantic validation of a stored-form advisory (mirrors advisory-boundary.schema.json for what storage depends on)."""
    errors = []
    if not isinstance(advisory, dict):
        return [{"code": "ADVISORY_NOT_AN_OBJECT", "path": "", "message": "an advisory must be a JSON object"}]
    contract = advisory.get("advisory_contract")
    if not (isinstance(contract, dict) and contract.get("name") == V.CONTRACT_NAME and contract.get("version") == V.CONTRACT_VERSION):
        _err(errors, "ADVISORY_UNKNOWN_VERSION", "/advisory_contract", f"only {V.CONTRACT_VERSION} can be stored")
        return errors
    _walk_forbidden(advisory, "", errors)
    if not (isinstance(advisory.get("advisory_id"), str) and ADVISORY_ID.match(advisory["advisory_id"])):
        _err(errors, "ADVISORY_BAD_ID", "/advisory_id", "expected adv_ followed by 16 lowercase hex digits")
    authority = advisory.get("authority")
    if not (isinstance(authority, dict) and authority.get("class") == "ADVISORY_NON_AUTHORITATIVE" and authority.get("granted_authority") == "NONE"
            and all(authority.get(key) is False for key in AUTHORITY_FALSE)):
        _err(errors, "ADVISORY_NOT_NON_AUTHORITATIVE", "/authority", "advice must declare itself non-authoritative with every authority flag false")
    source = advisory.get("source")
    if not (isinstance(source, dict) and isinstance(source.get("contract"), dict) and source["contract"].get("version") == V.SOURCE_CONTRACT_VERSION
            and source["contract"].get("name") == V.SOURCE_CONTRACT_NAME):
        _err(errors, "ADVISORY_UNKNOWN_SOURCE_VERSION", "/source/contract", f"only source contract {V.SOURCE_CONTRACT_VERSION} can be stored")
    elif not (isinstance(source.get("comparison_id"), str) and COMPARISON_ID.match(source["comparison_id"])):
        _err(errors, "ADVISORY_BAD_COMPARISON_ID", "/source/comparison_id", "expected cmp_ followed by 16 lowercase hex digits")
    relationship = advisory.get("relationship")
    if not (isinstance(relationship, dict) and relationship.get("mode") in V.RELATIONSHIP_MODES and relationship.get("independently_verified") is False
            and relationship.get("backend_link") == {"status": "NOT_A_BACKEND_LINK"}):
        _err(errors, "ADVISORY_RELATIONSHIP", "/relationship", "the relationship must be a known mode, unverified, and not a Backend link")
    documents = advisory.get("documents")
    if not (isinstance(documents, list) and len(documents) == 2 and [d.get("role") if isinstance(d, dict) else None for d in documents] == ["first", "second"]):
        _err(errors, "ADVISORY_DOCUMENTS", "/documents", "exactly the first and the second source document are required")
    else:
        for index, doc in enumerate(documents):
            digest = doc.get("source_digest")
            if not (isinstance(digest, str) and DIGEST.match(digest)):
                _err(errors, "ADVISORY_BAD_DIGEST", f"/documents/{index}/source_digest", "a stored advisory needs the SHA-256 digest of each source document")
            if doc.get("backend_binding") != V.unresolved_binding():
                _err(errors, "ADVISORY_CLAIMS_BINDING", f"/documents/{index}/backend_binding", "the payload never carries a Backend version binding")
            mapping = doc.get("family_mapping")
            if not (isinstance(mapping, dict) and mapping.get("status") in V.MAPPING_STATUSES):
                _err(errors, "ADVISORY_BAD_MAPPING", f"/documents/{index}/family_mapping", "unknown mapping status")
    findings = advisory.get("findings")
    if not isinstance(findings, list):
        _err(errors, "ADVISORY_FINDINGS", "/findings", "findings must be a list")
    else:
        for index, finding in enumerate(findings):
            for side in ("first", "second"):
                evidence = (((finding or {}).get("sides") or {}).get(side) or {}).get("evidence") if isinstance(finding, dict) else None
                evidence_id = evidence.get("evidence_id") if isinstance(evidence, dict) else None
                if evidence_id is not None and not (isinstance(evidence_id, str) and EVIDENCE_ID.match(evidence_id)):
                    _err(errors, "ADVISORY_BAD_EVIDENCE_ID", f"/findings/{index}/sides/{side}/evidence/evidence_id", "invalid evidence reference")
            outcome_mapping = (finding or {}).get("mappings", {}).get("outcome") if isinstance(finding, dict) and isinstance(finding.get("mappings"), dict) else None
            if not (isinstance(outcome_mapping, dict) and outcome_mapping.get("status") in V.MAPPING_STATUSES):
                _err(errors, "ADVISORY_BAD_MAPPING", f"/findings/{index}/mappings/outcome", "unknown or missing mapping status")
    validation = advisory.get("validation")
    if not (isinstance(validation, dict) and validation.get("status") == "VALID" and validation.get("errors") == []):
        _err(errors, "ADVISORY_NOT_VALIDATED", "/validation", "only a validated advisory can be stored")
    return errors


def validate_bindings(advisory_documents, bindings):
    """Check the supplied exact-version bindings against the advisory's documents. Returns (errors, normalized bindings or None)."""
    errors = []
    if not isinstance(bindings, dict) or set(bindings) != BINDING_KEYS:
        return [{"code": "BINDING_MISSING", "path": "/bindings", "message": "organization, case and both exact versions are required, and nothing else"}], None
    org, case = _uuid(bindings["organization_id"]), _uuid(bindings["case_id"])
    if org is None:
        _err(errors, "BINDING_UNQUALIFIED", "/bindings/organization_id", "not a valid organization identifier")
    if case is None:
        _err(errors, "BINDING_UNQUALIFIED", "/bindings/case_id", "not a valid case identifier")
    sides = {}
    for index, role in enumerate(("first", "second")):
        side = bindings[role]
        if not isinstance(side, dict) or set(side) != SIDE_KEYS:
            _err(errors, "BINDING_MISSING", f"/bindings/{role}", "document, version and digest are required, and nothing else")
            continue
        document, version, digest = _uuid(side["document_id"]), _uuid(side["version_id"]), side["digest"]
        if document is None or version is None:
            _err(errors, "BINDING_UNQUALIFIED", f"/bindings/{role}", "document and version must be real identifiers; none is ever generated")
        if not (isinstance(digest, str) and DIGEST.match(digest)):
            _err(errors, "BINDING_UNQUALIFIED", f"/bindings/{role}/digest", "the version digest must be 64 lowercase hex digits")
        elif digest != advisory_documents[index].get("source_digest"):
            _err(errors, "BINDING_DIGEST_MISMATCH", f"/bindings/{role}/digest", "the bound version's digest differs from the advisory's source digest")
        sides[role] = (document, version, digest)
    if len(sides) == 2 and not errors:
        if sides["first"][1] == sides["second"][1]:
            _err(errors, "BINDING_DUPLICATE_VERSION", "/bindings", "the two sides must be two different exact versions")
        if sides["first"][0] == sides["second"][0]:
            _err(errors, "BINDING_DUPLICATE_DOCUMENT", "/bindings", "the two sides must be two different documents")
    if errors:
        return errors, None
    return [], {"organization_id": org, "case_id": case, "first": sides["first"], "second": sides["second"]}


def prepare_storage(advisory, bindings):
    """Return a StorageDecision. An accepted decision carries the exact column values to store (without actor, membership or audit
    fields, which the transactional service adds). The advisory is stored byte-for-byte as validated; the input is never modified."""
    errors = validate_advisory(advisory)
    if errors:
        return StorageDecision(False, errors, None)
    binding_errors, normalized = validate_bindings(advisory["documents"], bindings)
    if binding_errors:
        return StorageDecision(False, binding_errors, None)
    first, second = normalized["first"], normalized["second"]
    record = {
        "organization_id": str(normalized["organization_id"]), "case_id": str(normalized["case_id"]),
        "first_document_id": str(first[0]), "first_version_id": str(first[1]), "first_digest": first[2],
        "second_document_id": str(second[0]), "second_version_id": str(second[1]), "second_digest": second[2],
        "advisory_id": advisory["advisory_id"], "advisory_contract_version": V.CONTRACT_VERSION,
        "source_contract_version": V.SOURCE_CONTRACT_VERSION, "source_comparison_id": advisory["source"]["comparison_id"],
        "relationship_mode": advisory["relationship"]["mode"], "relationship_independently_verified": False,
        "authority_class": "ADVISORY_NON_AUTHORITATIVE", "payload": advisory, "payload_digest": payload_digest(advisory),
    }
    return StorageDecision(True, [], record)


def classify_resubmission(existing_payload_digest, record):
    """For a second submission of the same exact comparison: identical content is a replay, anything else a conflict. Never an update."""
    if not (isinstance(existing_payload_digest, str) and DIGEST.match(existing_payload_digest)):
        return "UNKNOWN"
    return "REPLAY" if existing_payload_digest == record["payload_digest"] else "CONFLICT"
