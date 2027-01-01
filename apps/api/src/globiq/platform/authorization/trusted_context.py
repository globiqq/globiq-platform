"""IC-EP04-061 v1.0.0: who acts, resolved on the server from the presented session and current records.

RESOLVED is never an authorization. The owner of a protected operation still decides, and it
resolves again after its last lock. There is no route and no stored snapshot.
"""
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from uuid import UUID

from django.db import Error as DatabaseLayerError
from django.db.models import BooleanField, ExpressionWrapper, Func, JSONField, Q
from django.utils.crypto import constant_time_compare

from ..identity import tenancy
from ..identity.clock import ClockTimestamp
from ..identity.membership.models import Role
from ..identity.models import AccountSecurity, SessionGrant
from ..identity.services import BINDING, CURRENT_GRANT, ELIGIBLE_ACCOUNT, session_digest


class Phase(StrEnum):
    INITIAL = "INITIAL"
    UNDER_LOCK = "UNDER_LOCK"


class Outcome(StrEnum):
    RESOLVED = "RESOLVED"
    DENY = "DENY"
    UNKNOWN = "UNKNOWN"


class Reason(StrEnum):
    """Internal only. A reason never leaves the server."""

    SESSION_INVALID = "SESSION_INVALID"
    ACCOUNT_INELIGIBLE = "ACCOUNT_INELIGIBLE"
    NO_ACTIVE_MEMBERSHIP = "NO_ACTIVE_MEMBERSHIP"
    ACTOR_CHANGED = "ACTOR_CHANGED"
    AUTHORITY_UNAVAILABLE = "AUTHORITY_UNAVAILABLE"
    INCONSISTENT_CONTEXT = "INCONSISTENT_CONTEXT"
    PERSON_UNQUALIFIED = "PERSON_UNQUALIFIED"


# The two answers that mean that nobody is signed in.
NOT_AUTHENTICATED = {Reason.SESSION_INVALID, Reason.ACCOUNT_INELIGIBLE}


@dataclass(frozen=True)
class TrustedActor:
    user_id: int
    person_evidence: str
    person_id: UUID | None
    organization_id: UUID
    membership_id: UUID
    membership_revision: int
    operational_role: str | None
    admin_grant: bool
    checked_at: datetime


@dataclass(frozen=True)
class Resolution:
    outcome: Outcome
    reason: Reason | None = None
    actor: TrustedActor | None = None


class _OwnMemberships(Func):
    """The ACTIVE memberships of the proven person, across companies, answered by the narrow resolver."""

    function = "globiq_own_memberships"
    arity = 0
    output_field = JSONField()


def _deny(reason):
    return Resolution(Outcome.DENY, reason)


def _unknown(reason):
    return Resolution(Outcome.UNKNOWN, reason)


def _flag(condition):
    return ExpressionWrapper(condition, output_field=BooleanField())


class TrustedContext:
    """The context of one request. It takes no claim from the client, in any channel.

    INITIAL remembers the session, user, organization and membership. UNDER_LOCK reads the
    current facts again and never accepts another actor in their place.
    """

    def __init__(self, request):
        self._request = request
        self._origin = None
        # Facts of the verified grant for the owner of the context route. No part of the result.
        self.user_id = self.binding = self.organization_name = None

    def resolve(self, phase, *, requires_qualified_person):
        if not isinstance(phase, Phase) or type(requires_qualified_person) is not bool:
            raise TypeError("A trusted phase and person requirement are required")
        self.user_id = self.binding = self.organization_name = None
        try:
            return self._resolve(phase, requires_qualified_person)
        except DatabaseLayerError:
            # Never a missing right. Inside a transaction the owner must stop and roll back.
            return _unknown(Reason.AUTHORITY_UNAVAILABLE)

    def _resolve(self, phase, requires_qualified_person):
        key, user = session_digest(self._request), self._request.user
        if phase is Phase.UNDER_LOCK and (self._origin is None or self._origin[:2] != (key, user.pk)):
            return _deny(Reason.ACTOR_CHANGED)
        grant = self._read(key, user) if key is not None and user.is_authenticated else None
        if grant is None or not grant.is_current or not constant_time_compare(
            grant.user.get_session_auth_hash(), user.get_session_auth_hash(),
        ):
            return _deny(Reason.SESSION_INVALID)
        if not isinstance(grant.binding, str) or not BINDING.fullmatch(grant.binding):
            return _deny(Reason.SESSION_INVALID)
        if not grant.is_eligible:
            return _deny(Reason.ACCOUNT_INELIGIBLE)
        self.user_id, self.binding = grant.user_id, grant.binding
        if not grant.memberships:
            return _deny(Reason.NO_ACTIVE_MEMBERSHIP)
        member = grant.memberships[0]
        if (
            len(grant.memberships) > 1 or member["revision"] < 1 or not member["organization_name"].strip()
            or member["role"] not in (None, *Role.values)
        ):
            return _unknown(Reason.INCONSISTENT_CONTEXT)
        organization_id, membership_id = UUID(member["organization_id"]), UUID(member["id"])
        origin = (key, grant.user_id, organization_id, membership_id)
        security = grant.user.accountsecurity
        if self._origin is not None and self._origin != origin:
            return _deny(Reason.ACTOR_CHANGED)
        if requires_qualified_person and security.evidence != AccountSecurity.Evidence.QUALIFIED:
            return _unknown(Reason.PERSON_UNQUALIFIED)
        if phase is Phase.INITIAL:
            self._origin = origin
        self.organization_name = member["organization_name"]
        return Resolution(Outcome.RESOLVED, actor=TrustedActor(
            user_id=grant.user_id, person_evidence=security.evidence, person_id=security.person_id,
            organization_id=organization_id, membership_id=membership_id,
            membership_revision=member["revision"], operational_role=member["role"],
            admin_grant=member["admin_grant"], checked_at=grant.checked_at,
        ))

    @staticmethod
    def _read(key, user):
        """One statement, so one snapshot: facts of different commits are never combined.

        One grant with up to two ACTIVE memberships, or none.
        """
        with tenancy.in_transaction():
            tenancy.prove_actor(user.pk)
            return SessionGrant.objects.select_related("user__accountsecurity").filter(
                pk=key, user_id=user.pk,
            ).annotate(
                memberships=_OwnMemberships(), is_current=_flag(CURRENT_GRANT), is_eligible=_flag(ELIGIBLE_ACCOUNT),
                checked_at=ClockTimestamp(),
            ).first()
