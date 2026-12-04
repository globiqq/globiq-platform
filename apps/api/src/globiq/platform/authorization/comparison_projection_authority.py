"""Separate S2 recipient rights and custody of original execution evidence."""

from dataclasses import dataclass
from uuid import UUID

from django.utils import timezone

from . import comparison_authority, link_authority
from .review_authority import Validity
from ..identity.membership.models import Role
from ..identity.membership.services import Denied


DETAIL = "O25"
SUMMARY = "O26"
PURPOSE = "internal_synthetic_comparison_projection"
ISSUER = comparison_authority.ISSUER
DETAIL_FIELDS = frozenset({
    "representation", "comparison_id", "source_versions", "link_confirmation_id", "scope.lot_ref",
    "comparison_outcome", "freshness", "current_reliance", "differences[].field",
    "differences[].invoice_value", "differences[].packing_list_value", "differences[].uom",
})
SUMMARY_FIELDS = frozenset({"representation", "comparison.execution_state", "comparison.freshness"})
POLICY = {
    DETAIL: ((Role.CONTRIBUTOR, Role.REVIEWER), DETAIL_FIELDS, "QUALIFIED_CASE"),
    SUMMARY: ((Role.VIEWER,), SUMMARY_FIELDS, "LIFECYCLE_ONLY"),
}


@dataclass(frozen=True)
class Scope:
    actor_id: int
    person_id: UUID
    session_ref: str
    membership_id: UUID
    membership_revision: int
    role: str
    organization_id: UUID
    case_id: UUID
    run_id: UUID
    run_revision: int
    link_id: UUID
    link_revision: int
    mapping_ref: str
    attestation_digest: str
    sources: tuple[tuple[UUID, UUID, str], ...]
    purpose: str


@dataclass(frozen=True)
class Right:
    use: str
    resource: UUID
    fields: frozenset[str]
    validity: Validity


@dataclass(frozen=True)
class Grant:
    scope: Scope
    action: str
    issuer: str
    policy_revision: int
    validity: Validity
    case_visibility: Right
    source_rights: tuple[Right, ...]
    derivative: Right
    audit_required: bool


@dataclass(frozen=True)
class OriginalExecution:
    """Actual issuer records used at O23 execution, retained by test custody."""

    link_read: link_authority.Grant
    execute: comparison_authority.Grant
    disclose: comparison_authority.Grant


def original_execution(run_id):
    """Historical evidence custody is uncommissioned outside disposable tests."""
    return None


def qualified_grant(scope, action):
    """No live authority supplies positive grants."""
    return None


def require_grant(scope, action):
    if type(scope) is not Scope or type(action) is not str or action not in POLICY:
        raise Denied
    roles, fields, visibility = POLICY[action]
    grant = qualified_grant(scope, action)
    now = timezone.now()
    if (type(grant) is not Grant or grant.scope != scope or scope.role not in roles
            or scope.purpose != PURPOSE or grant.action != action or grant.issuer != ISSUER
            or type(grant.policy_revision) is not int or grant.policy_revision != 1
            or type(grant.validity) is not Validity or not grant.validity.current(now)
            or grant.audit_required is not False):
        # This slice has no commissioned sink for a mandatory per-purpose audit.
        raise Denied
    required = [(grant.case_visibility, visibility, scope.case_id, frozenset()),
                (grant.derivative, "RESULT" if action == DETAIL else "SUMMARY", scope.run_id, fields)]
    if action == DETAIL:
        if type(grant.source_rights) is not tuple or len(grant.source_rights) != len(scope.sources):
            raise Denied
        required.extend((right, "DISCLOSE_FROM_SOURCE", source[1], fields)
                        for source, right in zip(scope.sources, grant.source_rights, strict=True))
    elif grant.source_rights != ():
        raise Denied
    for right, use, resource, allowed in required:
        if (type(right) is not Right or (right.use, right.resource) != (use, resource)
                or type(right.fields) is not frozenset or right.fields != allowed
                or type(right.validity) is not Validity or not right.validity.current(now)):
            raise Denied
    return grant
