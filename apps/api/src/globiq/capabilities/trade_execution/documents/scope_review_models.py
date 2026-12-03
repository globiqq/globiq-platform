"""Append-only, exact-line BE-M06 evidence."""

from uuid import uuid4

from django.db import models

from ....platform.authorization.scope_review_authority import FIELDS
from .provenance_models import ExactVersionScope


class ScopeReviewCoverage(ExactVersionScope):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    source_digest = models.CharField(max_length=64)
    attempt_id = models.UUIDField()
    attempt_revision = models.PositiveBigIntegerField()
    result_digest = models.CharField(max_length=64)
    family = models.CharField(max_length=24)
    profile = models.CharField(max_length=32)
    line = models.CharField(max_length=32)
    actor_id = models.PositiveBigIntegerField()
    membership_id = models.UUIDField()
    membership_revision = models.PositiveBigIntegerField()
    reviewer_person_id = models.UUIDField()
    identity_revision = models.PositiveBigIntegerField()
    maker_ref = models.UUIDField()
    maker_revision = models.PositiveBigIntegerField()
    provenance_revision = models.PositiveBigIntegerField()
    right_ref = models.UUIDField()
    rights_revision = models.PositiveBigIntegerField()
    evidence_digest = models.CharField(max_length=64)
    evidence_revision = models.PositiveBigIntegerField()
    attestation_ref = models.CharField(max_length=48)
    mapping_digest = models.CharField(max_length=64)
    attestation_digest = models.CharField(max_length=64)
    mapping_revision = models.PositiveBigIntegerField()
    dependency_revision = models.PositiveBigIntegerField()
    policy_revision = models.PositiveBigIntegerField()
    hold_revision = models.PositiveBigIntegerField()
    effective_at = models.DateTimeField()
    expires_at = models.DateTimeField()
    recorded_at = models.DateTimeField()

    class Meta:
        app_label = "identity"
        constraints = [
            models.UniqueConstraint(fields=("version_id",), name="scope_review_one_per_version"),
            models.UniqueConstraint(
                fields=("organization_id", "case_id", "document_id", "version_id", "attempt_id", "id"),
                name="scope_review_exact_decisions",
            ),
            models.CheckConstraint(
                condition=models.Q(expires_at__gt=models.F("effective_at")), name="scope_review_validity",
            ),
        ]


class ScopeReviewFieldDecision(ExactVersionScope):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    coverage = models.ForeignKey(ScopeReviewCoverage, on_delete=models.PROTECT)
    attempt_id = models.UUIDField()
    candidate_id = models.PositiveBigIntegerField()
    field_key = models.CharField(max_length=24)
    selector = models.CharField(max_length=32)
    evidence_ref = models.UUIDField()
    evidence_revision = models.PositiveBigIntegerField()
    confirmed_value = models.JSONField()

    class Meta:
        app_label = "identity"
        constraints = [
            models.UniqueConstraint(fields=("coverage", "field_key"), name="scope_review_distinct_fields"),
            models.UniqueConstraint(fields=("coverage", "evidence_ref"), name="scope_review_distinct_evidence"),
            models.CheckConstraint(
                condition=models.Q(field_key__in=FIELDS), name="scope_review_required_field",
            ),
        ]
