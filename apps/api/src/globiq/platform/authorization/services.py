"""Resolve and enforce accepted disclosure actions at their database effect."""

from uuid import UUID

from django.db import DatabaseError, connection, transaction
from django.http import HttpRequest
from django.utils import timezone

from ..identity.membership.models import Membership, MembershipStatus, Role
from ..identity.membership.services import Denied, locked_org, users_locked
from ..identity.services import resolve
from .policy import Action, PROJECTIONS, Purpose
from .ports import Decision, Qualification, ResourceOwner, Result, Revisions, RightUse, Unavailable
from .projections import project


def _active_membership(user_id):
    try:
        return Membership.objects.get(user_id=user_id, status=MembershipStatus.ACTIVE)
    except (Membership.DoesNotExist, Membership.MultipleObjectsReturned):
        raise Denied from None


def _rights_decision(scope, actor_id, action, fields):
    # Every source in the lineage and the derivative itself require independent
    # disclosure qualification. A source view right does not match either use.
    required = [(RightUse.DISCLOSE_FROM_SOURCE, source) for source in scope.source_ids]
    required.append((RightUse.DISCLOSE_DERIVATIVE, scope.resource_id))
    now = timezone.now()
    for use, reference in required:
        matches = [
            right for right in scope.rights
            if (right.use, right.reference, right.action, right.purpose, right.recipient_user_id)
            == (use, reference, action, Purpose.INTERNAL_CASE_WORK, actor_id)
        ]
        if len(matches) != 1:
            return Decision.UNKNOWN
        right = matches[0]
        if timezone.is_naive(right.valid_until) or right.qualification is Qualification.UNKNOWN:
            return Decision.UNKNOWN
        if right.qualification is Qualification.DENIED or right.revoked is not False or right.valid_until <= now:
            return Decision.DENY
        if right.qualification is not Qualification.QUALIFIED:
            return Decision.UNKNOWN
        if not set(fields) <= right.fields:
            return Decision.DENY
    return Decision.ALLOW


class AuthorizationPort:
    """Constructed with a trusted owner, then invoked by an internal consumer.

    Actions and resource selectors come from the owner call site. A client
    identifier can be used as a selector only. There is no client auth context
    or cached-decision input and no generic protected command callback.
    """

    def __init__(self, owner: ResourceOwner):
        self._owner = owner

    def read(self, request, *, action: Action, case_id: UUID, resource_id: UUID, expected: Revisions) -> Result:
        if not isinstance(request, HttpRequest):
            return Result(Decision.DENY, "current_actor_required")
        if not isinstance(action, Action):
            return Result(Decision.DENY, "action_unavailable")
        if not isinstance(case_id, UUID) or not isinstance(resource_id, UUID) or type(expected) is not Revisions:
            return Result(Decision.DENY, "unavailable_scope")
        try:
            if connection.vendor != "postgresql" or connection.in_atomic_block or not connection.get_autocommit():
                return Result(Decision.UNKNOWN, "isolated_transaction_required")
            with transaction.atomic(durable=True):
                return self._read(request, action, case_id, resource_id, expected)
        except Denied:
            return Result(Decision.DENY, "unavailable_scope")
        except (DatabaseError, Unavailable):
            return Result(Decision.UNKNOWN, "dependency_unavailable")

    def _read(self, request, action, case_id, resource_id, expected):
        resolved = resolve(request)
        if resolved is None:
            raise Denied
        actor_id = resolved[1].user_id
        users_locked(actor_id)
        membership = _active_membership(actor_id)
        org_id = locked_org(membership.organization_id).pk
        if action is Action.REVIEW_VERSION:
            # D1.21 role eligibility is necessary, but maker/checker and
            # version/hold authorities do not exist at this port.
            if membership.role != Role.REVIEWER:
                return Result(Decision.DENY, "operational_role_required")
            return Result(Decision.UNKNOWN, "review_owner_required")
        policy = PROJECTIONS.get(action)
        if policy is None:
            return Result(Decision.DENY, "action_unavailable")
        roles, fields = policy
        if membership.role not in roles:
            return Result(Decision.DENY, "operational_role_required")
        scope = self._owner.lock_scope(org_id, case_id, resource_id)
        if scope is None or (scope.organization_id, scope.case_id, scope.resource_id) != (
            org_id, case_id, resource_id,
        ):
            raise Denied
        if scope.eligible is not True or not scope.source_ids:
            return Result(Decision.UNKNOWN, "resource_unqualified")
        # Re-read after acquiring the owner lock, which may have waited.
        current = resolve(request)
        membership = _active_membership(actor_id)
        if (current is None or current[1].user_id != actor_id
                or membership.organization_id != org_id or membership.role not in roles):
            raise Denied
        actual = Revisions(membership.pk, membership.revision, scope.resource_revision,
                           scope.rights_revision, scope.policy_revision)
        if expected != actual:
            return Result(Decision.DENY, "stale_revision")
        decision = _rights_decision(scope, actor_id, action, fields)
        if decision is not Decision.ALLOW:
            return Result(decision, "disclosure_not_qualified")
        payload = project(self._owner.read_fields(scope, fields), fields)
        return Result(Decision.ALLOW, "qualified", payload)
