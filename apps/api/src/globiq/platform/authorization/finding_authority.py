"""Independent Findings rights for the exact S2 disposable-test evidence."""

from dataclasses import dataclass
from uuid import UUID

from .review_authority import Validity


EXECUTE = "O27"
DISCLOSE = "O28"
PURPOSE = "internal_synthetic_quantity_finding"
ISSUER = "Mohamed Ayman / Founder / Backend Lead"
PROJECTION = frozenset({"finding_id", "revision", "field", "disposition"})


@dataclass(frozen=True)
class Scope:
    actor_id: int
    person_id: UUID
    identity_revision: int
    membership_id: UUID
    membership_revision: int
    organization_id: UUID
    case_id: UUID
    run_id: UUID
    run_revision: int
    link_id: UUID
    link_revision: int
    mapping_ref: str
    mapping_revision: int
    attestation_ref: str
    attestation_digest: str
    version_ids: tuple[UUID, UUID]
    source_digests: tuple[str, str]
    coverage_ids: tuple[UUID, UUID]
    quantity_evidence_ids: tuple[int, int]
    comparison_receipt_id: UUID
    purpose: str
    rule_id: str
    rule_version: str
    field: str


@dataclass(frozen=True)
class Grant:
    reference: UUID
    scope: Scope
    action: str
    issuer: str
    policy_revision: int
    fields: frozenset[str]
    validity: Validity


def qualified_grant(scope, action):
    """No live issuer. Only a process-local disposable adapter supplies grants."""
    return None
