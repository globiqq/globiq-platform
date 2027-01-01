"""IC-EP04-071 v1.0.0: one closed table from an internal refusal to a safe reply."""
from dataclasses import dataclass
from enum import StrEnum


class Surface(StrEnum):
    PRIVATE_OBJECT = "PRIVATE_OBJECT"
    WORKSPACE = "WORKSPACE"


class SessionState(StrEnum):
    VALID = "VALID"
    INVALID = "INVALID"
    UNVERIFIED = "UNVERIFIED"


class Decision(StrEnum):
    ALLOW = "ALLOW"
    DENY = "DENY"
    UNKNOWN = "UNKNOWN"


class Failure(StrEnum):
    NONE = "NONE"
    AUTHORITY_UNAVAILABLE = "AUTHORITY_UNAVAILABLE"
    STALE = "STALE"
    UNCLASSIFIED = "UNCLASSIFIED"
    OWNER_FAILURE = "OWNER_FAILURE"


@dataclass(frozen=True)
class SafeReply:
    status: int
    code: str
    message: str

    @property
    def body(self):
        return {"error": {"code": self.code, "message": self.message}}


SESSION_REQUIRED = SafeReply(401, "AUTHENTICATION_REQUIRED", "Please sign in again.")
HIDDEN_RESOURCE = SafeReply(404, "RESOURCE_NOT_AVAILABLE", "This item is not available.")
WORKSPACE_DENIED = SafeReply(403, "CONTEXT_ACCESS_DENIED", "This action is not available.")
SAFE_OUTAGE = SafeReply(503, "AUTHORIZATION_UNAVAILABLE", "Service unavailable.")
AUTHORIZED_STALE = SafeReply(409, "STALE_STATE", "This page is out of date.")
UNCLASSIFIED_FAILURE = SafeReply(500, "INTERNAL_ERROR", "Something went wrong.")


@dataclass(frozen=True)
class OwnerReply:
    """One error that the reviewed contract of a route declares."""

    status: int
    body: dict
    headers: tuple[str, ...] = ()


@dataclass(frozen=True)
class RouteContract:
    """Fixed in the owner's code and looked up by route. A draft declares nothing."""

    reviewed: bool = False
    stale: bool = False
    replies: tuple[OwnerReply, ...] = ()


def classify(*, surface, session, decision, failure, independent_outage, all_owner_guards_passed, contract=None):
    """A safe reply, or None when the protected operation may answer for itself.

    Session first, then the outage that was known before any target, then the guards. Only after all of
    them may the owner say anything about its item.
    """
    if (
        type(surface) is not Surface or type(session) is not SessionState or type(decision) is not Decision
        or type(failure) is not Failure or type(independent_outage) is not bool
        or type(all_owner_guards_passed) is not bool
    ):
        raise TypeError("Exact denial facts are required")
    refusal = HIDDEN_RESOURCE if surface is Surface.PRIVATE_OBJECT else WORKSPACE_DENIED
    if session is SessionState.INVALID:
        return SESSION_REQUIRED
    if session is SessionState.VALID and decision is Decision.DENY:
        return refusal  # A refusal is never reported as an outage.
    if independent_outage:
        return SAFE_OUTAGE
    if (session is not SessionState.VALID or decision is not Decision.ALLOW or not all_owner_guards_passed
            or failure is Failure.AUTHORITY_UNAVAILABLE):
        return refusal
    if failure is Failure.NONE:
        return None
    if failure is Failure.STALE and contract is not None and contract.reviewed and contract.stale:
        return AUTHORIZED_STALE
    return UNCLASSIFIED_FAILURE


def owner_reply(contract, status, body, headers=()):
    """The owner's own error after every guard passed, exactly as declared, or the sanitized 500."""
    if contract is not None and contract.reviewed:
        for declared in contract.replies:
            if (declared.status, declared.body) == (status, body) and set(headers) <= set(declared.headers):
                return declared
    return UNCLASSIFIED_FAILURE
