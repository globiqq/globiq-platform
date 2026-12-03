from uuid import uuid4

from django.db import models


class VersionScopeLink(models.Model):
    """Immutable first-party synthetic linkage and its exact evidence bindings."""

    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    organization_id = models.UUIDField()
    case_id = models.UUIDField()
    invoice_document_id = models.UUIDField()
    invoice_version_id = models.UUIDField()
    invoice_digest = models.CharField(max_length=64)
    invoice_attempt_id = models.UUIDField()
    invoice_coverage_id = models.UUIDField()
    packing_document_id = models.UUIDField()
    packing_version_id = models.UUIDField()
    packing_digest = models.CharField(max_length=64)
    packing_attempt_id = models.UUIDField()
    packing_coverage_id = models.UUIDField()
    actor_id = models.PositiveBigIntegerField()
    membership_id = models.UUIDField()
    right_ref = models.UUIDField()
    rights_revision = models.PositiveBigIntegerField()
    revision = models.PositiveBigIntegerField()
    mapping_ref = models.CharField(max_length=48)
    issuer = models.CharField(max_length=64)
    attestation_ref = models.CharField(max_length=48)
    attestation_digest = models.CharField(max_length=64)
    recorded_at = models.DateTimeField()

    class Meta:
        app_label = "identity"
        constraints = [
            models.UniqueConstraint(fields=("invoice_version_id", "packing_version_id", "mapping_ref"),
                                    name="scope_link_one_per_mapping"),
            models.CheckConstraint(condition=~models.Q(invoice_document_id=models.F("packing_document_id")),
                                   name="scope_link_distinct_documents"),
        ]
