"""Append-only exact-version coverage evidence for the partial O35 slice."""

import uuid

from django.db import models

from ...capabilities.trade_execution.documents.provenance_models import ExactVersionScope

FIXTURE_ORIGIN = "TECHNICAL_FIXTURE"
FIXTURE_PURPOSE = "SYNTHETIC_O35_TEST_ONLY"


class RelianceFact(ExactVersionScope):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    origin = models.CharField(max_length=24)
    purpose = models.CharField(max_length=32)
    issuer = models.CharField(max_length=48)
    evidence_ref = models.UUIDField()
    kind = models.CharField(max_length=12)
    complete = models.BooleanField()
    digest = models.CharField(max_length=64)
    policy_revision = models.PositiveBigIntegerField()
    version_number = models.PositiveIntegerField()
    provenance_revision = models.PositiveBigIntegerField()
    dependency_revision = models.PositiveBigIntegerField()
    revision = models.PositiveBigIntegerField()
    effective_at = models.DateTimeField()
    expires_at = models.DateTimeField()
    signature = models.CharField(max_length=64)

    class Meta:
        app_label = "identity"
        constraints = [
            models.UniqueConstraint(fields=["version_id", "revision"], name="reliance_fact_revision"),
            models.CheckConstraint(
                condition=models.Q(origin=FIXTURE_ORIGIN, purpose=FIXTURE_PURPOSE),
                name="reliance_technical_only",
            ),
            models.CheckConstraint(
                condition=models.Q(kind="CLEAR") | models.Q(kind__in=("HOLD", "REVOKED"), complete=False),
                name="reliance_fact_kind",
            ),
            models.CheckConstraint(condition=models.Q(
                expires_at__gt=models.F("effective_at"), revision__gte=1, policy_revision__gte=1,
                version_number__gte=1, provenance_revision__gte=1, dependency_revision__gte=1,
            ), name="reliance_fact_validity"),
        ]
