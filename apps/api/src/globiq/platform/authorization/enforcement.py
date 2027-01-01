"""Bind one owner operation to the trusted context, the action registry and the tenant scopes."""
from enum import StrEnum

from django.conf import settings
from django.db import connection

from ..identity import tenancy
from ..identity.membership.errors import AuthorityUnavailable, Denied, SessionEnded
from ..identity.membership.models import Membership, MembershipStatus
from . import eligibility
from .registry import DataPath
from .trusted_context import NOT_AUTHENTICATED, Outcome as ContextOutcome, Phase, TrustedContext

READ = (DataPath.DATABASE_READ,)
CHANGE = (DataPath.DATABASE_READ, DataPath.DATABASE_WRITE, DataPath.AUDIT)
LINKED_CHANGE = (*CHANGE, DataPath.RELATIONSHIP)


class InternalOperation(StrEnum):
    """The closed list of owner operations that the approved registry does not name (owner decision D6).

    They are older synthetic work. Each gets the trusted context and keeps its owner guards. It gets no eligibility,
    no scope and no evidence obligation, and no route may start one. A new operation needs an approved action name in
    the registry, not an entry here.
    """

    AUTHORIZATION_PORT = "authorization.port.read"
    COMPARISON_RUN_QUALIFICATION = "comparison.run.qualify"
    EXTRACTION_PROCESS = "extraction.process"
    FIELD_REVIEW_READ = "review.field.read"
    LINK_READ = "link.read"
    RELIANCE_QUALIFICATION = "reliance.qualify"
    SCOPE_REVIEW_CONFIRM = "review.scope.confirm"
    SOURCE_READ = "document.source.internal.read"
    STORAGE_LIFECYCLE = "document.storage.lifecycle"
    VERSION_METADATA = "document.version.metadata.read"


class OwnerOperation:
    """One run of one protected operation. The owner's code names the action and paths, never the client.

    The first `qualify` pins the session, person, company and membership. Every later one reads the
    current facts again, and discards the earlier decision and scopes. Older work that the approved
    registry does not name passes its `InternalOperation`: it gets the trusted context only, and no scope.
    It runs in the synthetic environment only. Nothing runs without a name.
    """

    def __init__(self, request, action, paths=()):
        self.internal = action if type(action) is InternalOperation else None
        if type(action) is not str and self.internal is None or (self.internal is None) != bool(paths):
            raise TypeError("A registered action with its data paths, or a listed internal operation, is required")
        if self.internal is not None and settings.SYNTHETIC_ORG_BOOTSTRAP is not True:
            raise Denied
        self.action, self._paths = None if self.internal else action, tuple(paths)
        self._context, self._phase = TrustedContext(request), Phase.INITIAL
        self._scopes, self.actor, self.basis = {}, None, None

    def qualify(self):
        self._scopes, self.actor, self.basis = {}, None, None
        resolved = self._context.resolve(self._phase, requires_qualified_person=False)
        if resolved.reason in NOT_AUTHENTICATED:
            raise SessionEnded
        if resolved.outcome is ContextOutcome.UNKNOWN:
            raise AuthorityUnavailable
        if resolved.outcome is not ContextOutcome.RESOLVED:
            raise Denied
        if self.action is not None:
            decision = eligibility.evaluate(self.action, resolved)
            if decision.outcome is eligibility.Outcome.UNKNOWN:
                raise AuthorityUnavailable
            if not eligibility.fits(decision, self.action, resolved):
                raise Denied
            for path in self._paths:
                answer = eligibility.issue_scope(self.action, path, resolved, issued_for=self)
                if answer.outcome is eligibility.Outcome.UNKNOWN:
                    raise AuthorityUnavailable
                if answer.outcome is not eligibility.Outcome.SCOPED or not eligibility.scope_fits(
                    answer.scope, action=self.action, path=path, actor=resolved.actor, issued_for=self,
                ):
                    raise Denied
                self._scopes[path] = answer.scope
            self.basis = decision.basis
        if connection.in_atomic_block:
            # The owner's queries of this transaction see this company only. A later check proves it again.
            tenancy.enter(resolved.actor.organization_id, tenancy.Basis.ACTOR)
        self._phase, self.actor = Phase.UNDER_LOCK, resolved.actor
        return resolved.actor

    def member(self, roles):
        """The current membership row of the qualified actor, for the owner's own role guard."""
        with tenancy.in_transaction():
            actor = self.qualify()
            row = Membership.objects.filter(
                pk=actor.membership_id, organization_id=actor.organization_id, user_id=actor.user_id,
                status=MembershipStatus.ACTIVE,
            ).first()
        if row is None or row.role not in roles:
            raise Denied
        return row
