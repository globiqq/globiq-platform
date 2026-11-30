"""Append-only exact-version synthetic provenance facts and rights decisions."""

import uuid

from django.db import models


class ExactVersionScope(models.Model):
    organization_id = models.UUIDField()
    case_id = models.UUIDField()
    document_id = models.UUIDField()
    version_id = models.UUIDField()

    class Meta:
        abstract = True


class ProvenanceGrant(ExactVersionScope):
    membership_id = models.UUIDField()
    role = models.CharField(max_length=12)
    action = models.CharField(max_length=24)
    purpose = models.CharField(max_length=32)
    fixture_id = models.CharField(max_length=8)
    digest = models.CharField(max_length=64)
    issuer = models.CharField(max_length=40)
    evidence = models.CharField(max_length=32)
    policy_revision = models.PositiveSmallIntegerField()
    revision = models.PositiveBigIntegerField()
    effective_at = models.DateTimeField()
    expires_at = models.DateTimeField()
    revoked = models.BooleanField()
    signature = models.CharField(max_length=64)

    class Meta:
        app_label = "identity"
        constraints = [
            models.UniqueConstraint(fields=["organization_id", "version_id", "membership_id", "action", "revision"],
                                    name="provenance_grant_revision"),
            models.CheckConstraint(condition=models.Q(expires_at__gt=models.F("effective_at"), revision__gte=1),
                                   name="provenance_grant_validity"),
            models.CheckConstraint(condition=models.Q(
                action__in=("provenance:submit", "provenance:metadata:read"),
                purpose="internal_synthetic_provenance", role__in=("CONTRIBUTOR", "REVIEWER"), policy_revision=1,
            ), name="provenance_grant_fixed_scope"),
        ]


class ProvenanceClaim(ExactVersionScope):
    PENDING = "PENDING_UNQUALIFIED"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    claimant_actor_id = models.PositiveBigIntegerField()
    claimant_membership_id = models.UUIDField()
    preparer_actor_id = models.PositiveBigIntegerField()
    preparer_membership_id = models.UUIDField()
    evidence_grant = models.ForeignKey(ProvenanceGrant, on_delete=models.PROTECT)
    revision = models.PositiveBigIntegerField()
    state = models.CharField(max_length=19, default=PENDING)
    recorded_at = models.DateTimeField()

    class Meta:
        app_label = "identity"
        constraints = [
            models.UniqueConstraint(fields=["organization_id", "version_id", "revision"],
                                    name="provenance_claim_revision"),
            models.UniqueConstraint(
                fields=["organization_id", "version_id", "claimant_actor_id", "preparer_actor_id"],
                name="provenance_unique_assertion",
            ),
            models.CheckConstraint(condition=models.Q(revision__gte=2, state="PENDING_UNQUALIFIED"),
                                   name="provenance_pending_claim"),
        ]
