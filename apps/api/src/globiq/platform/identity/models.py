"""Account security is separate from organizational grants and roles."""
import uuid

from django.conf import settings
from django.db import models

# Register platform model groups in the existing identity migration graph.
from ...capabilities.trade_execution.cases import models as case_models
from ...capabilities.trade_execution.documents import extraction_models
from ...capabilities.trade_execution.documents import extraction_job_models
from ...capabilities.trade_execution.documents import models as document_models
from ...capabilities.trade_execution.documents import provenance_models
from ...capabilities.trade_execution.documents import review_models
from ...capabilities.trade_execution.documents import scope_review_models
from ...capabilities.trade_execution.links import models as link_models
from ...capabilities.trade_execution.comparison import models as comparison_models
from ...capabilities.trade_execution.findings import models as finding_models
from ..audit import models as audit_models
from ..decision_qualification import models as reliance_models
from .membership import models as membership_models


class Person(models.Model):
    """Opaque reference. An account or email address alone supplies no person evidence."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)


class AccountSecurity(models.Model):
    class Evidence(models.TextChoices):
        UNKNOWN = "UNKNOWN"
        QUALIFIED = "QUALIFIED"
        CONFLICT = "CONFLICT"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    locked = models.BooleanField(default=False)
    evidence = models.CharField(max_length=9, choices=Evidence.choices, default=Evidence.UNKNOWN)
    person = models.ForeignKey(Person, null=True, on_delete=models.PROTECT)

    class Meta:
        constraints = [models.CheckConstraint(
            condition=(
                models.Q(evidence="QUALIFIED", person__isnull=False)
                | models.Q(evidence__in=("UNKNOWN", "CONFLICT"), person__isnull=True)
            ),
            name="identity_person_requires_qualified_evidence",
        )]


class SessionGrant(models.Model):
    digest = models.CharField(max_length=64, primary_key=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    issued_at = models.DateTimeField()
    expires_at = models.DateTimeField()
    revoked_at = models.DateTimeField(null=True)

    class Meta:
        indexes = [models.Index(fields=["user", "revoked_at"], name="identity_user_revoked_idx")]


class SecurityEvent(models.Model):
    class Action(models.TextChoices):
        LOGIN = "LOGIN"
        LOGOUT = "LOGOUT"
        LOCK = "LOCK"
        UNLOCK = "UNLOCK"
        REVOKE = "REVOKE"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    action = models.CharField(max_length=6, choices=Action.choices)
    occurred_at = models.DateTimeField()
