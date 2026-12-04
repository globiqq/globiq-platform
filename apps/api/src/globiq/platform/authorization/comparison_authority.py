"""Independent O23 rights for the exact synthetic Mapping B comparison."""

from dataclasses import dataclass
from uuid import UUID

from .review_authority import Validity


EXECUTE = "O23"
DISCLOSE = "O23_RESULT"
ISSUER = "Mohamed Ayman / Founder / Backend Lead"
RESULT_FIELDS = frozenset({
    "representation", "comparison_id", "source_versions", "link_confirmation_id", "scope",
    "comparison_outcome", "freshness", "current_reliance", "differences",
})


@dataclass(frozen=True)
class Scope:
    actor_id: int
    person_id: UUID
    identity_revision: int
    membership_id: UUID
    membership_revision: int
    organization_id: UUID
    link_id: UUID
    link_revision: int
    mapping_ref: str
    attestation_digest: str
    source_versions: tuple[UUID, UUID]
    coverage_ids: tuple[UUID, UUID]
    purpose: str
    rule_id: str
    rule_version: str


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
    """Live authority is uncommissioned. Test bindings use the owning command's locks."""
    return None
