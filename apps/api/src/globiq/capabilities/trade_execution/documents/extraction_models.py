"""Exact-version synthetic extraction attempts, grants and immutable proposals."""

import uuid

from django.db import models

from .mock_extractor import EVIDENCE_REASON, FIELD_KEYS, PIPELINE, PROFILES, UNREADABLE_REASON, VALUE_STATES
from .provenance_models import ExactVersionScope

REQUEST = "extraction:request"
SOURCE = "extraction:source:read"
STORE = "extraction:derivative:store"
SUBMIT = "extraction:result:submit"
STATUS = "extraction:status:read"
CANDIDATES = "extraction:candidate:read"
PURPOSE = "DOCUMENT_EXTRACTION"
PRODUCER = "globiq.local.mock-syn-v1"
ACTIONS = (REQUEST, SOURCE, STORE, SUBMIT, STATUS, CANDIDATES)
PROCESSING_ACTIONS = (SOURCE, STORE, SUBMIT)


class ExtractionGrant(ExactVersionScope):
    membership_id = models.UUIDField()
    actor_id = models.PositiveBigIntegerField()
    role = models.CharField(max_length=12)
    attempt_id = models.UUIDField(null=True)
    producer = models.CharField(max_length=32)
    action = models.CharField(max_length=32)
    purpose = models.CharField(max_length=24)
    fixture_id = models.CharField(max_length=8)
    digest = models.CharField(max_length=64)
    fields = models.JSONField(default=list)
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
            models.UniqueConstraint(fields=["version_id", "membership_id", "action", "attempt_id", "revision"],
                                    nulls_distinct=False, name="extract_grant_revision"),
            models.CheckConstraint(condition=models.Q(expires_at__gt=models.F("effective_at"), revision__gte=1),
                                   name="extract_grant_validity"),
            models.CheckConstraint(condition=models.Q(
                action__in=ACTIONS, purpose=PURPOSE, role__in=("CONTRIBUTOR", "REVIEWER"), policy_revision=1,
            ), name="extract_grant_fixed_scope"),
            models.CheckConstraint(condition=(
                models.Q(action=SOURCE, producer=PRODUCER)
                | models.Q(action__in=(STORE, SUBMIT), producer=PRODUCER, attempt_id__isnull=False)
                | models.Q(action__in=(REQUEST, STATUS, CANDIDATES), producer="", attempt_id__isnull=True)
            ), name="extract_grant_subject"),
        ]


class ExtractionAttempt(ExactVersionScope):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    membership_id = models.UUIDField()
    actor_id = models.PositiveBigIntegerField()
    digest = models.CharField(max_length=64)
    profile = models.CharField(max_length=24)
    pipeline = models.CharField(max_length=24)
    request_grant = models.ForeignKey(ExtractionGrant, on_delete=models.PROTECT, related_name="+")
    source_grant = models.ForeignKey(ExtractionGrant, on_delete=models.PROTECT, related_name="+")
    result_grant = models.ForeignKey(ExtractionGrant, on_delete=models.PROTECT, related_name="+", null=True)
    state = models.CharField(max_length=12, default="REQUESTED")
    revision = models.PositiveSmallIntegerField(default=1)
    source_state = models.CharField(max_length=12, default="UNCHECKED")
    failure_code = models.CharField(max_length=24, default="")
    result_digest = models.CharField(max_length=64, default="")

    class Meta:
        app_label = "identity"
        constraints = [
            models.UniqueConstraint(fields=["organization_id", "case_id", "document_id", "version_id", "id"],
                                    name="extract_attempt_scope"),
            models.CheckConstraint(condition=models.Q(pipeline=PIPELINE, profile__in=tuple(PROFILES.values())),
                                   name="extract_attempt_profile"),
            models.CheckConstraint(condition=(
                models.Q(state="REQUESTED", revision=1, source_state="UNCHECKED", failure_code="",
                         result_grant__isnull=True, result_digest="")
                | (models.Q(state="COMPLETED", revision=2, source_state="VERIFIED", failure_code="",
                            result_grant__isnull=False) & ~models.Q(result_digest=""))
                | (models.Q(state="FAILED", revision=2, result_grant__isnull=False, result_digest="") & (
                    models.Q(source_state="UNAVAILABLE", failure_code="SOURCE_UNAVAILABLE")
                    | models.Q(source_state="VERIFIED", failure_code="INVALID_RESULT")
                    | models.Q(source_state="VERIFIED", failure_code="PARTIAL_RESULT")
                ))
            ), name="extract_attempt_lifecycle"),
        ]


class FieldCandidate(ExactVersionScope):
    attempt = models.ForeignKey(ExtractionAttempt, on_delete=models.PROTECT)
    field_key = models.CharField(max_length=24)
    value_state = models.CharField(max_length=16)
    raw_value = models.CharField(max_length=256, null=True)
    normalized_value = models.JSONField(null=True)
    uom = models.CharField(max_length=32, null=True)
    value_reason = models.CharField(max_length=32)
    evidence_status = models.CharField(max_length=12)
    evidence_reason = models.CharField(max_length=40)

    class Meta:
        app_label = "identity"
        constraints = [
            models.UniqueConstraint(fields=["attempt", "field_key"], name="extract_unique_candidate"),
            models.CheckConstraint(condition=models.Q(
                field_key__in=FIELD_KEYS, value_state__in=VALUE_STATES,
                evidence_status="UNAVAILABLE", evidence_reason=EVIDENCE_REASON,
            ), name="extract_candidate_contract"),
            models.CheckConstraint(condition=(
                models.Q(value_state="PRESENT", raw_value__isnull=False, normalized_value__isnull=False,
                         value_reason="")
                | models.Q(value_state="AMBIGUOUS", normalized_value__isnull=True, uom__isnull=True, value_reason="")
                | models.Q(value_state="UNREADABLE", raw_value__isnull=True, normalized_value__isnull=True,
                           uom__isnull=True, value_reason=UNREADABLE_REASON)
                | models.Q(value_state__in=("NOT_APPLICABLE", "MISSING", "UNAVAILABLE"), raw_value__isnull=True,
                           normalized_value__isnull=True, uom__isnull=True, value_reason="")
            ), name="extract_candidate_values"),
        ]
