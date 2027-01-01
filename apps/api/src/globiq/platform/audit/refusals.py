"""The signal of a refused try. It can fail without changing the refusal, and the loss is counted."""
from enum import StrEnum
import logging
from threading import Lock
from time import monotonic

from django.db import transaction

from ..authorization.trusted_context import Outcome, Phase, TrustedContext
from ..identity.clock import ClockTimestamp
from .evidence_models import RefusalSignal

logger = logging.getLogger(__name__)
# A visitor needs no account to be refused. One process keeps at most this many such rows in a minute.
UNKNOWN_ACTOR_LIMIT, WINDOW = 60, 60.0
_guard, _lost, _recent = Lock(), 0, []


class Category(StrEnum):
    AUTHENTICATION = "AUTHENTICATION"
    AUTHORIZATION = "AUTHORIZATION"
    TENANT_SCOPE = "TENANT_SCOPE"
    POLICY_UNAVAILABLE = "POLICY_UNAVAILABLE"


def lost():
    """How many signals this process did not keep."""
    return _lost


def _lose(cause):
    global _lost
    with _guard:
        _lost += 1
    logger.error("A refusal signal was lost: %s", cause)


def _room():
    now = monotonic()
    with _guard:
        _recent[:] = [moment for moment in _recent if now - moment < WINDOW]
        if len(_recent) >= UNKNOWN_ACTOR_LIMIT:
            return False
        _recent.append(now)
        return True


def signal(request, category):
    """Call it after the refused transaction has ended. It has no parameter for the target."""
    category = Category(category)
    try:
        actor = None
        if category is not Category.AUTHENTICATION:
            facts = TrustedContext(request).resolve(Phase.INITIAL, requires_qualified_person=False)
            actor = facts.actor if facts.outcome is Outcome.RESOLVED else None
        if actor is None and not _room():
            return _lose("limit")
        with transaction.atomic():
            RefusalSignal.objects.create(
                recorded_at=ClockTimestamp(), category=category,
                outcome="UNKNOWN" if category is Category.POLICY_UNAVAILABLE else "DENY",
                user_id=actor and actor.user_id, organization_id=actor and actor.organization_id,
                membership_id=actor and actor.membership_id,
            )
    except Exception as error:  # Whatever happens here, the refusal was already decided.
        _lose(type(error).__name__)
