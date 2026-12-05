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

# What a protected command response must satisfy for both M402 result grants
# (L-077 sections 6 and 7). These are the product's own expected values: a source
# of facts must match them and is never taken on trust.
DISCLOSURE_PURPOSES = {
    comparison_authority.DISCLOSE: "internal_synthetic_demo_comparison",
    DISCLOSE: PURPOSE,
}
DISCLOSURE_ROLES = {comparison_authority.DISCLOSE: (Role.REVIEWER,), DISCLOSE: ROLES}
CASE_VISIBILITY = "EXACT_CURRENT_CASE_MEMBER_VISIBILITY"
SOURCE_FIELDS = ("item_description", "quantity", "uom")
SOURCE_SELECTORS = tuple(f"/fields/{field}" for field in SOURCE_FIELDS)
DERIVATIONS = frozenset({
    "normalized_quantity", "normalized_uom", "lot_reference", "comparison_outcome", "difference_set",
    "freshness", "current_reliance",
})
PROHIBITED = frozenset({
    "monetary_values", "unqualified_trade_conclusion", "stale_history_projection", "cross_case_aggregation",
})
# Each permitted response field with its exact nested content, in the order and
# under the keys of the existing projection. Nothing else may be disclosed.
REPRESENTATION = (
    ("representation", ("DETAILED_COMPARISON",)),
    ("comparison_id", ("committed_run_reference",)),
    ("source_versions", ("invoice_version_reference", "packing_version_reference")),
    ("link_confirmation_id", ("committed_link_reference",)),
    ("scope", ("lot_ref",)),
    ("comparison_outcome", ("qualified_outcome",)),
    ("freshness", ("derived_current_state",)),
    ("current_reliance", ("UNKNOWN",)),
    ("differences", ("field", "invoice_value", "packing_list_value", "uom")),
)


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


@dataclass(frozen=True)
class SourceRight:
    """The disclosure right over one exact source version."""

    version_id: UUID
    version_number: int
    digest: str
    fields: tuple[str, ...]
    selectors: tuple[str, ...]


@dataclass(frozen=True)
class DisclosureRight:
    """Qualified facts behind one independent result grant for one recipient."""

    grant_reference: UUID
    action: str
    purpose: str
    recipient_actor_id: int
    recipient_person_id: UUID
    identity_revision: int
    membership_id: UUID
    membership_revision: int
    role: str
    organization_id: UUID
    case_id: UUID
    case_visibility: str
    sources: tuple[SourceRight, SourceRight]
    derivations: frozenset[str]
    prohibited: frozenset[str]
    representation: tuple
    mandatory_audit: bool
    rights_revision: int
    scope_revision: int
    policy_revision: int
    validity: Validity


def qualified_disclosure(scope, action):
    """Live disclosure facts are uncommissioned, so protected disclosure fails closed."""
    return None


def original_execution(run_id):
    """Historical evidence custody is uncommissioned outside disposable tests."""
    return None


def qualified_grant(scope, action):
    """Live authority is uncommissioned. Test bindings use the owning command's locks."""
    return None
