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
