"""Tenant-owned BE-M03 case state and append-only qualification records."""

import uuid

from django.db import models


class TradeCase(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey("identity.Organization", on_delete=models.PROTECT)
    title = models.CharField(max_length=80)
    revision = models.PositiveBigIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "identity"
        constraints = [
            models.UniqueConstraint(fields=("organization", "id"), name="trade_case_tenant_identity"),
            models.CheckConstraint(condition=models.Q(revision__gte=1), name="trade_case_valid_revision"),
        ]


class CaseGrant(models.Model):
    # A row is a signed decision, including a revocation. Old rows are evidence.
    organization = models.ForeignKey("identity.Organization", on_delete=models.PROTECT)
    case_id = models.UUIDField(null=True)
    recipient_id = models.UUIDField(null=True)
    audience = models.CharField(max_length=12)
    action = models.CharField(max_length=12)
    purpose = models.CharField(max_length=32)
    fields = models.CharField(max_length=24)
    issuer = models.CharField(max_length=40)
    evidence = models.CharField(max_length=64)
    effective_at = models.DateTimeField()
    expires_at = models.DateTimeField()
    revoked = models.BooleanField()
    revision = models.PositiveBigIntegerField()
    signature = models.CharField(max_length=64)

    class Meta:
        app_label = "identity"
        constraints = [
            models.UniqueConstraint(fields=("organization", "revision"), name="case_grant_tenant_revision"),
            models.CheckConstraint(condition=models.Q(expires_at__gt=models.F("effective_at"), revision__gte=1),
                                   name="case_grant_valid_lifetime"),
            models.CheckConstraint(condition=(
                models.Q(action="case:create", case_id__isnull=True, recipient_id__isnull=False,
                         audience="MEMBERSHIP", fields="")
                | models.Q(action="case:read", case_id__isnull=False, recipient_id__isnull=False,
                           audience="MEMBERSHIP", fields="case_id,title")
                | models.Q(action="case:read", case_id__isnull=False, recipient_id__isnull=True,
                           audience="REVIEWER", fields="case_id,title")
            ), name="case_grant_valid_scope"),
        ]
        indexes = [
            models.Index(fields=["organization", "action", "audience", "recipient_id", "case_id", "-revision"],
                         name="case_grant_current_scope"),
        ]
