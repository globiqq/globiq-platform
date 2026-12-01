"""O41 storage on the owning command's PostgreSQL transaction.

The owner must lock and qualify current authority before a protected effect
and separately before disclosure. A stored receipt is internal evidence.
"""

from dataclasses import dataclass
from uuid import UUID

from django.db import connection

from .intents import EXTRACTION_RESULT, Intent, IntentConflict, InvalidIntent, intent_key_digest, positive_revision
from .models import AuditDecisionRecord, CommittedIntent, ExtractionExecutionEvidence


class Unavailable(RuntimeError):
    """The required transaction or consistent authoritative state is unavailable."""


@dataclass(frozen=True)
class AppliedDecision:
    correlation_id: UUID
    membership_revision: int | None
    policy_revision: int
    after_revision: int
    effect_id: UUID


def _locked_actor_receipt(actor_id, key_digest):
    if connection.vendor != "postgresql" or not connection.in_atomic_block or connection.get_autocommit():
        raise Unavailable("Owning PostgreSQL transaction required")
    with connection.cursor() as cursor:
        cursor.execute("SHOW transaction_isolation")
        if cursor.fetchone()[0] != "read committed":
            raise Unavailable("Read committed intent reconciliation required")
        cursor.execute(
            "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
            [f"globiq.audit.intent:{actor_id}:{key_digest}"],
        )
    receipt = CommittedIntent.objects.select_related("audit").filter(
        actor_id=actor_id, key_digest=key_digest,
    ).first()
    if receipt is not None and receipt.audit.actor_id != actor_id:
        raise Unavailable("Inconsistent committed intent")
    return receipt


def locked_create_receipt(actor_id, key):
    """Internal resource preallocation lookup. Callers must bind the full intent before using it."""
    if not positive_revision(actor_id):
        raise InvalidIntent("Invalid intent actor")
    return _locked_actor_receipt(actor_id, intent_key_digest(key))


def locked_receipt(intent: Intent) -> CommittedIntent | None:
    """Serialize this actor/key until the caller's transaction completes."""
    receipt = _locked_actor_receipt(intent.actor_id, intent.key_digest)
    if receipt is None:
        return None
    audit = receipt.audit
    if (audit.membership_id, audit.organization_id, audit.operation, audit.purpose, audit.resource_id,
            audit.resource_revision, receipt.payload_digest) != (
        intent.membership_id, intent.organization_id, intent.operation, intent.purpose, intent.resource_id,
        intent.resource_revision, intent.payload_digest,
    ):
        raise IntentConflict("Intent does not match")
    if intent.operation == EXTRACTION_RESULT and not ExtractionExecutionEvidence.objects.filter(
        pk=audit.pk, origin_receipt_id=intent.origin_receipt_id, generation=intent.execution_generation,
    ).exists():
        raise IntentConflict("Extraction execution does not match")
    return receipt


def record_applied(intent: Intent, decision: AppliedDecision) -> CommittedIntent:
    """Insert required audit and receipt on the same connection as the effect.

    The owning command must let all failures escape its transaction and
    return success only after commit. Never call for a replay.
    """
    if locked_receipt(intent) is not None:
        raise IntentConflict("Intent already committed")
    service = intent.operation == EXTRACTION_RESULT
    if (service and (decision.membership_revision is not None or intent.membership_id is not None
                     or type(intent.origin_receipt_id) is not UUID or not positive_revision(intent.execution_generation))
            or not service and (not positive_revision(decision.membership_revision)
                                or intent.origin_receipt_id is not None or intent.execution_generation is not None)
            or type(decision.correlation_id) is not UUID or type(decision.effect_id) is not UUID
            or not all(map(positive_revision, (
                decision.policy_revision, decision.after_revision,
            )))):
        raise InvalidIntent("Invalid decision evidence")
    audit = AuditDecisionRecord.objects.create(
        actor_id=intent.actor_id, membership_id=intent.membership_id,
        organization_id=intent.organization_id, operation=intent.operation, purpose=intent.purpose,
        resource_id=intent.resource_id, resource_revision=intent.resource_revision,
        decision="APPLIED", policy_revision=decision.policy_revision,
        membership_revision=decision.membership_revision, before_revision=intent.resource_revision,
        after_revision=decision.after_revision, correlation_id=decision.correlation_id,
    )
    if service:
        ExtractionExecutionEvidence.objects.create(
            audit=audit, origin_receipt_id=intent.origin_receipt_id, generation=intent.execution_generation,
        )
    return CommittedIntent.objects.create(
        audit=audit, actor_id=intent.actor_id, key_digest=intent.key_digest,
        payload_digest=intent.payload_digest, effect_id=decision.effect_id,
    )
