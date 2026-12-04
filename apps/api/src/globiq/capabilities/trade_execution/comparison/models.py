"""Append-only exact-link comparison history for the internal demo rule."""

from uuid import uuid4

from django.db import models

from ..links.models import VersionScopeLink

RULE_ID = "demo_quantity_lot"
RULE_VERSION = "demo-v0.1-not-qualified-for-trade"
RULE_STATUS = "DEMO_TEST_ONLY_NOT_QUALIFIED_FOR_TRADE"
OUTCOMES = ("NOT_RUN", "INCONCLUSIVE", "MATCHED", "POTENTIAL_DISCREPANCY")


class ComparisonRun(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    link = models.ForeignKey(VersionScopeLink, on_delete=models.PROTECT, related_name="comparison_runs")
    organization_id = models.UUIDField()
    case_id = models.UUIDField()
    invoice_document_id = models.UUIDField()
    invoice_version_id = models.UUIDField()
    invoice_version_number = models.PositiveBigIntegerField()
    invoice_digest = models.CharField(max_length=64)
    invoice_attempt_id = models.UUIDField()
    packing_document_id = models.UUIDField()
    packing_version_id = models.UUIDField()
    packing_version_number = models.PositiveBigIntegerField()
    packing_digest = models.CharField(max_length=64)
    packing_attempt_id = models.UUIDField()
    lot_ref = models.CharField(max_length=48)
    rule_id = models.CharField(max_length=32, default=RULE_ID)
    rule_version = models.CharField(max_length=64, default=RULE_VERSION)
    rule_status = models.CharField(max_length=48, default=RULE_STATUS)
    comparison_outcome = models.CharField(max_length=24)
    freshness_at_creation = models.CharField(max_length=8, default="CURRENT")
    current_reliance = models.CharField(max_length=8, default="UNKNOWN")
    differences = models.JSONField(default=list)
    actor_id = models.PositiveBigIntegerField()
    membership_id = models.UUIDField()
    membership_revision = models.PositiveBigIntegerField()
    link_revision = models.PositiveBigIntegerField()
    revision = models.PositiveBigIntegerField()
    recorded_at = models.DateTimeField()

    class Meta:
        app_label = "identity"
        constraints = [
            models.UniqueConstraint(fields=("link", "revision"), name="comparison_link_revision"),
            models.CheckConstraint(
                condition=models.Q(rule_id=RULE_ID, rule_version=RULE_VERSION, rule_status=RULE_STATUS),
                name="comparison_demo_rule_fixed",
            ),
            models.CheckConstraint(
                condition=models.Q(comparison_outcome__in=OUTCOMES), name="comparison_outcome_allowed",
            ),
            models.CheckConstraint(
                condition=models.Q(freshness_at_creation="CURRENT", current_reliance="UNKNOWN"),
                name="comparison_demo_reliance_unknown",
            ),
            models.CheckConstraint(
                condition=models.Q(revision__gte=1, membership_revision__gte=1, link_revision__gte=1,
                                   invoice_version_number__gte=1, packing_version_number__gte=1),
                name="comparison_revisions_positive",
            ),
        ]
        indexes = [models.Index(fields=("link", "-revision"), name="comparison_link_recent")]
