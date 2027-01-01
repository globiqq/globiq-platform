"""How an owner refuses. A leaf module: the authorization package raises these too."""
from contextlib import contextmanager

from django.db import DatabaseError


class Denied(Exception):
    pass


class SessionEnded(Denied):
    """The session or its account ended, perhaps while the command waited for a lock."""


class Conflict(Exception):
    pass


class AuthorityUnavailable(DatabaseError):
    """The current authority cannot be read or is ambiguous. Never a permission.

    A database error, so that every owner answers it with its own outage and rolls back.
    """


@contextmanager
def private_lookup():
    """An outage in here answers like a missing object (BR-EP04-US071-03).

    From the first read that depends on the caller's selector until the owner authorized that object.
    Never before it, where an outage is known for every selector, and never the effect, receipt, audit
    or commit. A refusal passes through unchanged, so an ended session stays an ended session.
    """
    try:
        yield
    except DatabaseError:
        raise Denied from None
