"""Append-only evidence for the bounded internal review slice."""

from uuid import uuid4

from django.db import models

from .provenance_models import ExactVersionScope


class _ReviewRecord(ExactVersionScope):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    source_digest = models.CharField(max_length=64)
    attempt_id = models.UUIDField()
    candidate_id = models.PositiveBigIntegerField()
    actor_id = models.PositiveBigIntegerField()
    membership_id = models.UUIDField()
    evidence_ref = models.UUIDField()
    evidence_digest = models.CharField(max_length=64)
    maker_decision_ref = models.UUIDField()
    maker_revision = models.PositiveBigIntegerField()
    provenance_revision = models.PositiveBigIntegerField()
    rights_revision = models.PositiveBigIntegerField()
    hold_revision = models.PositiveBigIntegerField()
    revision = models.PositiveBigIntegerField()
    quantity = models.PositiveBigIntegerField()
    recorded_at = models.DateTimeField()

    class Meta:
        abstract = True


class CorrectionProposal(_ReviewRecord):
    class Meta:
        app_label = "identity"
        constraints = [
            models.UniqueConstraint(fields=("version_id", "revision"), name="correction_version_revision"),
            models.UniqueConstraint(
                fields=("organization_id", "case_id", "document_id", "version_id", "attempt_id", "candidate_id",
                        "evidence_ref", "evidence_digest", "quantity", "id"),
                name="correction_exact_confirmation",
            ),
            models.CheckConstraint(condition=models.Q(quantity__gt=0, revision__gt=1), name="correction_bounds"),
        ]


class ReviewEvent(_ReviewRecord):
    proposal = models.OneToOneField(CorrectionProposal, on_delete=models.PROTECT)

    class Meta:
        app_label = "identity"
        constraints = [
            models.UniqueConstraint(fields=("version_id", "revision"), name="review_event_version_revision"),
            models.CheckConstraint(condition=models.Q(quantity__gt=0, revision__gt=1), name="review_event_bounds"),
        ]
