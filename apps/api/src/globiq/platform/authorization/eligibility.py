"""IC-EP04-062, 063 and 065: may this person try this action, and on which data path of which company.

ELIGIBLE and SCOPED are never ALLOW. The owner still checks the exact record, version, right and
independence, and it evaluates again after its last lock. Reasons stay inside the server.
"""
from dataclasses import dataclass, field
from enum import StrEnum
from uuid import UUID

from . import registry
from .registry import DataPath, Gate
from .trusted_context import Outcome as ContextOutcome, Resolution, TrustedActor

ACTION_LENGTH = 100


class Outcome(StrEnum):
    ELIGIBLE = "ELIGIBLE"
    SCOPED = "SCOPED"
    DENY = "DENY"
    UNKNOWN = "UNKNOWN"


class Reason(StrEnum):
    ROLE_MATCH = "ROLE_MATCH"
    ADMIN_GRANT_MATCH = "ADMIN_GRANT_MATCH"
    CONTEXT_DENIED = "CONTEXT_DENIED"
    UNREGISTERED = "UNREGISTERED"
    ROLE_MISMATCH = "ROLE_MISMATCH"
    GRANT_REQUIRED = "GRANT_REQUIRED"
    DISABLED = "DISABLED"
    CONTEXT_UNKNOWN = "CONTEXT_UNKNOWN"
    OWNER_PATH_REQUIRED = "OWNER_PATH_REQUIRED"
    POLICY_UNAVAILABLE = "POLICY_UNAVAILABLE"
    UNREGISTERED_ACTION = "UNREGISTERED_ACTION"
    ACTION_INELIGIBLE = "ACTION_INELIGIBLE"
    PATH_NOT_ENABLED = "PATH_NOT_ENABLED"
    SCOPE_UNAVAILABLE = "SCOPE_UNAVAILABLE"


class Basis(StrEnum):
    OPERATIONAL_ROLE = "OPERATIONAL_ROLE"
    ADMIN_GRANT = "ADMIN_GRANT"


@dataclass(frozen=True)
class Eligibility:
    outcome: Outcome
    reason: Reason
    basis: Basis | None = None


@dataclass(frozen=True)
class TenantScope:
    organization_id: UUID
    membership_id: UUID
    path: DataPath
    action: str
    # The operation that asked. Four equal values of another operation are another scope.
    issued_for: object = field(repr=False)


@dataclass(frozen=True)
class Scoping:
    outcome: Outcome
    reason: Reason | None = None
    scope: TenantScope | None = None


def _checked(action, context):
    """Malformed input is a defect of the caller, so it gets no decision at all."""
    if type(action) is not str or not 1 <= len(action) <= ACTION_LENGTH:
        raise TypeError("An action name is required")
    if type(context) is not Resolution or type(context.outcome) is not ContextOutcome:
        raise TypeError("A trusted context is required")
    if (context.outcome is ContextOutcome.RESOLVED) != (type(context.actor) is TrustedActor):
        raise TypeError("A resolved context names one actor")
    if context.actor is not None and (
        context.actor.operational_role not in (None, *registry.Role.values)
        or type(context.actor.admin_grant) is not bool
    ):
        raise TypeError("An exact role and grant are required")


def evaluate(action, context, *, actions=registry.ACTIONS):
    """The order is fixed: context, readable policy, registered name, then the one authority of its gate."""
    _checked(action, context)
    if context.outcome is ContextOutcome.DENY:
        return Eligibility(Outcome.DENY, Reason.CONTEXT_DENIED)
    if context.outcome is ContextOutcome.UNKNOWN:
        return Eligibility(Outcome.UNKNOWN, Reason.CONTEXT_UNKNOWN)
    if actions is None:
        return Eligibility(Outcome.UNKNOWN, Reason.POLICY_UNAVAILABLE)
    entry = actions.get(action)
    if entry is None:
        return Eligibility(Outcome.DENY, Reason.UNREGISTERED)
    if entry.gate is Gate.BLOCKED:
        return Eligibility(Outcome.DENY, Reason.DISABLED)
    if entry.gate is Gate.ADMIN_GRANT:
        if context.actor.admin_grant is True:
            return Eligibility(Outcome.ELIGIBLE, Reason.ADMIN_GRANT_MATCH, Basis.ADMIN_GRANT)
        return Eligibility(Outcome.DENY, Reason.GRANT_REQUIRED)
    if context.actor.operational_role not in entry.roles:
        return Eligibility(Outcome.DENY, Reason.ROLE_MISMATCH)
    if entry.gate is Gate.MISSING_OWNER_PATH:
        return Eligibility(Outcome.UNKNOWN, Reason.OWNER_PATH_REQUIRED)
    return Eligibility(Outcome.ELIGIBLE, Reason.ROLE_MATCH, Basis.OPERATIONAL_ROLE)


def fits(decision, action, context, *, actions=registry.ACTIONS):
    """An ELIGIBLE answer counts only for this action, its authority class and this actor."""
    return (
        type(decision) is Eligibility and decision.outcome is Outcome.ELIGIBLE
        and decision == evaluate(action, context, actions=actions)
    )


def issue_scope(action, path, context, *, issued_for, actions=registry.ACTIONS, paths=registry.ACTION_PATHS):
    if type(path) is not DataPath or issued_for is None:
        raise TypeError("A data path and its operation are required")
    decision = evaluate(action, context, actions=actions)
    if decision.reason is Reason.CONTEXT_DENIED or decision.reason is Reason.CONTEXT_UNKNOWN:
        return Scoping(decision.outcome, decision.reason)
    if decision.reason is Reason.POLICY_UNAVAILABLE or paths is None:
        return Scoping(Outcome.UNKNOWN, Reason.POLICY_UNAVAILABLE)
    if decision.reason is Reason.UNREGISTERED:
        return Scoping(Outcome.DENY, Reason.UNREGISTERED_ACTION)
    if decision.outcome is Outcome.DENY:
        return Scoping(Outcome.DENY, Reason.ACTION_INELIGIBLE)
    if path not in registry.OPEN_PATHS:
        return Scoping(Outcome.DENY, Reason.PATH_NOT_ENABLED)
    if decision.outcome is Outcome.UNKNOWN:
        return Scoping(Outcome.UNKNOWN, Reason.SCOPE_UNAVAILABLE)
    listed = paths.get(action)
    if listed is None:
        return Scoping(Outcome.UNKNOWN, Reason.POLICY_UNAVAILABLE)
    if path not in listed:
        return Scoping(Outcome.DENY, Reason.PATH_NOT_ENABLED)
    return Scoping(Outcome.SCOPED, scope=TenantScope(
        context.actor.organization_id, context.actor.membership_id, path, action, issued_for,
    ))


def scope_fits(scope, *, action, path, actor, issued_for):
    return (
        type(scope) is TenantScope and scope.issued_for is issued_for
        and (scope.organization_id, scope.membership_id, scope.path, scope.action)
        == (actor.organization_id, actor.membership_id, path, action)
    )


def same_person(actor, target_user_id, target_membership_id, target_evidence, target_person_id):
    """The administrator's own membership, also through a second account with qualified evidence."""
    return (
        actor.user_id == target_user_id or actor.membership_id == target_membership_id
        or (actor.person_evidence == target_evidence == "QUALIFIED"
            and actor.person_id is not None and actor.person_id == target_person_id)
    )
