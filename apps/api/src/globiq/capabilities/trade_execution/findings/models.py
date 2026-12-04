"""Append-only Finding linked to the immutable comparison evidence."""

from uuid import uuid4

from django.db import models

from ..comparison.models import ComparisonRun


class Finding(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    run = models.ForeignKey(ComparisonRun, on_delete=models.PROTECT)
    field = models.CharField(max_length=8, default="quantity")
    disposition = models.CharField(max_length=4, default="OPEN")
    revision = models.PositiveBigIntegerField(default=1)
    actor_id = models.PositiveBigIntegerField()
    person_id = models.UUIDField()
    identity_revision = models.PositiveBigIntegerField()
    membership_id = models.UUIDField()
    membership_revision = models.PositiveBigIntegerField()
    grant_ref = models.UUIDField()
    grant_revision = models.PositiveBigIntegerField()
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "identity"
        constraints = [
            models.UniqueConstraint(fields=("run", "field"), name="finding_run_field_unique"),
            models.CheckConstraint(condition=models.Q(field="quantity", disposition="OPEN"),
                                   name="finding_open_quantity_only"),
            models.CheckConstraint(condition=models.Q(revision__gte=1, actor_id__gte=1, identity_revision__gte=1,
                                                      membership_revision__gte=1, grant_revision__gte=1),
                                   name="finding_revisions_positive"),
        ]
