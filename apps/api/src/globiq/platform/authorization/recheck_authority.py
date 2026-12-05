"""Independent O24 rights for the exact synthetic M402 explicit recheck.

Execution authority and result-disclosure authority are separate, separately
identified and separately revocable grants (L-077 section 5F). An execution
grant never discloses a protected result, a reference used for both execution
and disclosure is invalid, and every grant is re-qualified at the effect
boundary. The authenticated requester is the recipient of its own command
response; there is no separate result-delivery operation.
"""

from dataclasses import dataclass
from uuid import UUID

from . import comparison_authority, link_authority
from .review_authority import Validity
from ..identity.membership.models import Role


EXECUTE = "O24"
DISCLOSE = "O24_RESULT"
PURPOSE = "internal_synthetic_explicit_recheck"
ISSUER = "Mohamed Ayman / Founder / Backend Lead"
# Both an actual Contributor and an actual Reviewer may hold O24. The role is a
# qualification fact of the grant, never a substitute for it.
ROLES = (Role.CONTRIBUTOR, Role.REVIEWER)
RESULT_FIELDS = frozenset({
    "representation", "comparison_id", "source_versions", "link_confirmation_id", "scope",
    "comparison_outcome", "freshness", "current_reliance", "differences",
})
# The only response an execute-only request is authorized to return.
ACKNOWLEDGEMENT_FIELDS = frozenset({"representation", "disposition"})
ACKNOWLEDGEMENT = {"representation": "RECHECK_COMMITTED", "disposition": "COMMITTED"}


@dataclass(frozen=True)
class Scope:
    """Server-bound selectors for one exact recheck. No caller supplies these."""

    actor_id: int
    person_id: UUID
    session_ref: str
    membership_id: UUID
    membership_revision: int
    role: str
    organization_id: UUID
    case_id: UUID
    link_id: UUID
    link_revision: int
    pair_ref: str
    prior_pair_ref: str
    prior_run_id: UUID
    prior_run_revision: int
    mapping_ref: str
    attestation_digest: str
    source_versions: tuple[UUID, UUID]
    version_numbers: tuple[int, int]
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


@dataclass(frozen=True)
class OriginalExecution:
    """Actual issuer records used at the original O23 execution, retained by custody.

    The original comparison is immutable history. Its attribution is proved
    from committed rows, receipts and these retained records, so no historical
    actor has to keep current operational authority. The original disclosure
    grant is optional, because an execute-only original run is authorized.
    """

    link_read: link_authority.Grant
    execute: comparison_authority.Grant
    disclose: comparison_authority.Grant | None


def original_execution(run_id):
    """Historical evidence custody is uncommissioned outside disposable tests."""
    return None


def qualified_grant(scope, action):
    """Live authority is uncommissioned. Test bindings use the owning command's locks."""
    return None
