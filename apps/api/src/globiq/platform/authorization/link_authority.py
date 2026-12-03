"""BE-M07 trusted facts. Positive issuers exist only in the disposable test runner."""

from dataclasses import dataclass
from uuid import UUID

from .review_authority import PersonBinding, Validity

PURPOSE = "internal_synthetic_version_scope_link"
OPERATION = "confirm_version_scope_link"
MAPPING = "syn-m307-mapping-a"
RELATION = ("SYN-SHIP-M307-01", "LOT-SYN-A", "SYN-INV-LINE-01", "SYN-PL-LINE-01")
PROJECTION = ("reference", "revision", "disposition")


@dataclass(frozen=True)
class Grant:
    reference: UUID
    issuer: str
    actor: PersonBinding
    scope: tuple  # organization, case, invoice document/version, packing document/version
    coverage: tuple
    relation: tuple
    mapping_ref: str
    attestation_digest: str
    action: str
    purpose: str
    fields: tuple
    policy_revision: int
    scope_revision: int
    validity: Validity


def qualified_grant(scope, actor_id, action):
    """Writers must serialize on the same actor, organization and exact version locks."""
    return None
