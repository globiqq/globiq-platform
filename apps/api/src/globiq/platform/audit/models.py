"""Append-only decision evidence and committed local intent results."""

import uuid

from django.conf import settings
from django.db import models


class AuditDecisionRecord(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    # Historical scope is captured by the protected command, independently
    # of the lifecycle of the operational membership and tenant rows.
    membership_id = models.UUIDField()
    organization_id = models.UUIDField()
    operation = models.CharField(max_length=48)
    purpose = models.CharField(max_length=48)
    resource_id = models.UUIDField()
    resource_revision = models.PositiveBigIntegerField()
    decision = models.CharField(max_length=12)
    policy_revision = models.PositiveBigIntegerField()
    membership_revision = models.PositiveBigIntegerField()
    before_revision = models.PositiveBigIntegerField()
    after_revision = models.PositiveBigIntegerField()
    correlation_id = models.UUIDField()
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "identity"
        constraints = [
            models.CheckConstraint(condition=models.Q(decision="APPLIED"), name="audit_applied_only"),
        ]


class CommittedIntent(models.Model):
    # Shared key is both the required audit reference and durable intent ID.
    audit = models.OneToOneField(AuditDecisionRecord, primary_key=True, on_delete=models.PROTECT)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    key_digest = models.CharField(max_length=64)
    payload_digest = models.CharField(max_length=64)
    effect_id = models.UUIDField()

    class Meta:
        app_label = "identity"
        constraints = [
            models.UniqueConstraint(fields=("actor", "key_digest"), name="committed_intent_actor_key_unique"),
        ]
