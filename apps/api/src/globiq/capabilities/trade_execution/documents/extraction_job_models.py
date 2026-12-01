"""Durable synthetic dispatch state, separate from extraction domain state."""

import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone

from .extraction_models import PROCESSING_ACTIONS, PRODUCER, PURPOSE, ExtractionAttempt
from .provenance_models import ExactVersionScope

PRINCIPAL = "globiq.synthetic.extraction.worker.v1"
EXECUTOR_PRINCIPAL = "globiq.synthetic.extraction.executor.v1"


class ExtractionWorker(models.Model):
    """A tenant-bound service identity with a noninteractive BE-M12 audit anchor."""

    organization_id = models.UUIDField(unique=True)
    login_role = models.CharField(max_length=63, unique=True)
    executor_login_role = models.CharField(max_length=63, unique=True)
    executor_principal = models.CharField(max_length=48, default=EXECUTOR_PRINCIPAL)
    audit_actor = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    principal = models.CharField(max_length=48, default=PRINCIPAL)

    class Meta:
        app_label = "identity"
        constraints = [
            models.CheckConstraint(condition=models.Q(principal=PRINCIPAL, executor_principal=EXECUTOR_PRINCIPAL),
                                   name="worker_fixed_principal"),
        ]


class ExtractionJob(ExactVersionScope):
    attempt = models.OneToOneField(ExtractionAttempt, primary_key=True, on_delete=models.PROTECT)
    session_ref = models.CharField(max_length=64)
    state = models.CharField(max_length=12, default="READY")
    generation = models.PositiveIntegerField(default=0)
    lease_owner = models.UUIDField(null=True)
    lease_until = models.DateTimeField(null=True)
    available_at = models.DateTimeField(default=timezone.now)
    failure = models.CharField(max_length=24, default="")
    receipt = models.OneToOneField("identity.CommittedIntent", null=True, on_delete=models.PROTECT)

    class Meta:
        app_label = "identity"
        indexes = [models.Index(fields=["organization_id", "state", "available_at"], name="extract_job_dispatch")]
        constraints = [
            models.UniqueConstraint(fields=["organization_id", "case_id", "document_id", "version_id", "attempt"],
                                    name="extract_job_exact_scope"),
            models.CheckConstraint(condition=(
                models.Q(state="READY", lease_owner__isnull=True, lease_until__isnull=True, receipt__isnull=True,
                         failure="")
                | models.Q(state="LEASED", generation__gt=0, lease_owner__isnull=False,
                           lease_until__isnull=False, receipt__isnull=True, failure="")
                | models.Q(state="COMPLETED", generation__gt=0, lease_owner__isnull=False,
                           lease_until__isnull=False, receipt__isnull=False, failure="")
                | (models.Q(state="QUARANTINED", lease_owner__isnull=True, lease_until__isnull=True,
                            receipt__isnull=True) & ~models.Q(failure=""))
            ), name="extract_job_state_shape"),
        ]


class ExtractionWorkerGrant(ExactVersionScope):
    job = models.ForeignKey(ExtractionJob, on_delete=models.PROTECT)
    worker = models.ForeignKey(ExtractionWorker, on_delete=models.PROTECT)
    action = models.CharField(max_length=32)
    purpose = models.CharField(max_length=24)
    producer = models.CharField(max_length=32)
    digest = models.CharField(max_length=64)
    family = models.CharField(max_length=24)
    profile = models.CharField(max_length=24)
    issuer = models.CharField(max_length=40)
    evidence = models.CharField(max_length=32)
    revision = models.PositiveBigIntegerField()
    policy_revision = models.PositiveSmallIntegerField()
    effective_at = models.DateTimeField()
    expires_at = models.DateTimeField()
    revoked = models.BooleanField()
    signature = models.CharField(max_length=64)

    class Meta:
        app_label = "identity"
        constraints = [
            models.UniqueConstraint(fields=["job", "worker", "action", "revision"], name="worker_grant_revision"),
            models.CheckConstraint(condition=models.Q(
                action__in=PROCESSING_ACTIONS, purpose=PURPOSE, producer=PRODUCER, policy_revision=1,
                revision__gt=0, expires_at__gt=models.F("effective_at"),
            ), name="worker_grant_contract"),
        ]
