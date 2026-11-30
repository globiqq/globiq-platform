"""Types exchanged only between trusted in-process owners."""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Protocol
from uuid import UUID

from .policy import Action, Purpose


class Decision(Enum):
    ALLOW = "allow"
    DENY = "deny"
    UNKNOWN = "unknown"


class RightUse(Enum):
    VIEW_ORIGINAL = "view_original"
    DISCLOSE_FROM_SOURCE = "disclose_from_source"
    DISCLOSE_DERIVATIVE = "disclose_derivative"


class Qualification(Enum):
    QUALIFIED = "qualified"
    DENIED = "denied"
    UNKNOWN = "unknown"


class Unavailable(Exception):
    """The owner cannot provide a safely qualified snapshot or effect."""


@dataclass(frozen=True)
class Revisions:
    membership_id: UUID
    membership: int
    resource: int
    rights: int
    policy: int


@dataclass(frozen=True)
class QualifiedRight:
    use: RightUse
    action: Action
    purpose: Purpose
    recipient_user_id: int
    reference: UUID
    fields: frozenset[str]
    qualification: Qualification
    valid_until: datetime
    revoked: bool


@dataclass(frozen=True)
class ResourceScope:
    organization_id: UUID
    case_id: UUID
    resource_id: UUID
    resource_revision: int
    rights_revision: int
    policy_revision: int
    source_ids: tuple[UUID, ...]
    eligible: bool
    rights: tuple[QualifiedRight, ...]


@dataclass(frozen=True)
class Result:
    """Internal decision. Only the explicitly projected payload may be serialized."""

    decision: Decision
    reason: str
    payload: dict[str, str] | None = None


class ResourceOwner(Protocol):
    def lock_scope(self, organization_id: UUID, case_id: UUID, resource_id: UUID) -> ResourceScope | None:
        """Scope lookup by all selectors and lock ownership, lineage, rights and policy.

        Use the caller's PostgreSQL transaction. Every change to decisive state,
        including grant insertions and revocations, must serialize against the
        returned snapshot until commit. Raise Unavailable if this cannot be
        guaranteed. Missing and foreign resources both return None.
        """
        ...

    def read_fields(self, scope: ResourceScope, fields: tuple[str, ...]) -> dict[str, object]:
        """Read only the locked resource using the same DB connection.

        Any required local audit must succeed in this transaction. No external
        effects, delayed work, alternate resource lookup or serialization here.
        """
        ...
