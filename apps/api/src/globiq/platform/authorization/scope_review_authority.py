"""Trusted exact-endpoint facts for the synthetic BE-M06 prerequisite."""

from dataclasses import dataclass
from uuid import UUID

from .review_authority import PersonBinding, Validity


FIELDS = ("item_description", "quantity", "uom")
PURPOSE = "internal_synthetic_scope_review"
ACTION = "CONFIRM_MAPPED_SCOPE_REVIEW"
OPERATION = "confirm_mapped_scope_review"
ISSUER = "Mohamed Ayman / Founder / Backend Lead"
POLICY = 1
ATTESTATION_REF = "syn-m307-mapping-attestation-r1"
ATTESTATION_DIGEST = "5c925c32f82f66f4c072d62a29691e4dde3f9ebff70c4d2c25ae266723ac6ce6"
MAPPING_DIGEST = "4664f7fade681e241f2f2df82208c45923b3dc2837eeeca87cbc098fd1bae572"
EVIDENCE_DIGEST = "d9e1dadbc04047f0ec78c0b4f842f1e3e1e17718530c77eda250ed7c273358e3"
ENDPOINT_LINES = {"IV-01": "SYN-INV-LINE-01", "PV-01": "SYN-PL-LINE-01"}

# WP-M4-02 (L-077/L-078). The attestation digest is the raw SHA-256 of the
# issued Founder record, never the preserved draft. A draft is historical
# evidence and carries no operational authority.
M402 = "syn-m402-recheck-package-r1"
M402_ATTESTATION_REF = "syn-m402-mapping-attestation-r1"
M402_ATTESTATION_DIGEST = "644a2a6b3e4341a36dd0e95f725720e4bb1b754099086d7613b3bf6e2bae6fd5"
M402_MAPPING_DIGEST = "0dc06c0f03a427eec084338330dc025f7474cb82f318f17852d2d4b93d778dc1"
M402_EVIDENCE_DIGEST = "6389b91b4c19767336783830492e03ff3356bc6363de6a3a07619fa79f888646"
M402_LINES = (("IV-01", "SYN-INV-LINE-M402-01"), ("IV-02", "SYN-INV-LINE-M402-02"),
              ("PV-01", "SYN-PL-LINE-M402-01"))
AMBIENT = "syn-ambient-review-package"


@dataclass(frozen=True)
class ReviewPackage:
    """One immutable registered review package. Never assembled from a payload."""

    reference: str
    attestation_ref: str
    attestation_digest: str
    mapping_digest: str
    evidence_digest: str
    endpoint_lines: tuple[tuple[str, str], ...]

    def line_for(self, fixture_id):
        if type(fixture_id) is not str:
            return None
        return next((line for key, line in self.endpoint_lines if key == fixture_id), None)

    def lines(self):
        return frozenset(line for _, line in self.endpoint_lines)


_REGISTERED = {
    M402: ReviewPackage(M402, M402_ATTESTATION_REF, M402_ATTESTATION_DIGEST, M402_MAPPING_DIGEST,
                        M402_EVIDENCE_DIGEST, M402_LINES),
}


def ambient_package():
    """Read the module constants at call time; never snapshot them at import.

    The accepted S1 and S2 runners resolve their endpoints through these
    constants, and the S2 suite replaces them for the duration of its run. A
    package built at import would capture stale values and change that
    behaviour, so the ambient package is always constructed on demand.
    """
    return ReviewPackage(AMBIENT, ATTESTATION_REF, ATTESTATION_DIGEST, MAPPING_DIGEST, EVIDENCE_DIGEST,
                         tuple(sorted(ENDPOINT_LINES.items())))


def resolve_package(reference):
    """Resolve a registered immutable package, or the ambient one for None.

    Registration is fixed in this module. There is no mutable global override
    and no caller-supplied package definition.
    """
    if reference is None:
        return ambient_package()
    if type(reference) is not str:
        return None
    return _REGISTERED.get(reference)


@dataclass(frozen=True)
class Mapping:
    reference: str
    issuer: str
    record_digest: str
    fixture_digest: str
    validity: Validity


@dataclass(frozen=True)
class FieldEvidence:
    reference: UUID
    field: str
    selector: str
    candidate_id: int
    value: str | int
    state: str
    revision: int


@dataclass(frozen=True)
class Facts:
    """Immutable snapshot from the accountable authority, never from a command payload."""

    scope: tuple[UUID, UUID, UUID, UUID]
    source_digest: str
    line: str
    attempt_id: UUID
    result_digest: str
    issuer: str
    maker_ref: UUID
    maker_history_revision: int
    makers: tuple[PersonBinding, ...]
    complete_makers: bool
    maker_validity: Validity
    reviewer: PersonBinding
    right_ref: UUID
    action: str
    purpose: str
    right_validity: Validity
    evidence_digest: str
    evidence_validity: Validity
    fields: tuple[FieldEvidence, ...]
    mapping: Mapping


def qualified_facts(scope, actor_id):
    """Uncommissioned live source. Only disposable tests supply qualified snapshots."""
    return None
