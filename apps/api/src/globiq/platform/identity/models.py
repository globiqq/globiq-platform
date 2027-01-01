"""Account security is separate from organizational grants and roles."""
import uuid

from django.conf import settings
from django.db import models
from django.db.models.functions import Lower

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
from ..audit import evidence_models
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
    # Names one sign-in to its own client. It selects no grant and proves nothing.
    # A grant from before this column has none, and is not a valid session.
    binding = models.CharField(max_length=43, null=True, unique=True)

    class Meta:
        indexes = [models.Index(fields=["user", "revoked_at"], name="identity_user_revoked_idx")]


class EmailCredential(models.Model):
    """The one address that signs an account in, under its canonical key.

    A row in any state holds its key, so two accounts can never share an address.
    A pending row is an unproven claim and gives no sign-in.
    """

    class State(models.TextChoices):
        PENDING = "PENDING"
        VERIFIED = "VERIFIED"
        RETIRED = "RETIRED"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    email_key = models.CharField(max_length=254, unique=True)
    state = models.CharField(max_length=8, choices=State.choices)
    created_at = models.DateTimeField()
    verified_at = models.DateTimeField(null=True)
    # Preserve a retired reservation while its owner proves control again.
    prior_verification = models.DateTimeField(null=True)
    intent_digest = models.CharField(max_length=64, null=True, unique=True)
    intent_expires_at = models.DateTimeField(null=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user"], condition=models.Q(state="VERIFIED"),
                                    name="identity_one_verified_email"),
            models.UniqueConstraint(fields=["user"], condition=models.Q(state="PENDING"),
                                    name="identity_one_pending_email"),
            models.CheckConstraint(condition=models.Q(email_key=Lower("email_key")),
                                   name="identity_email_key_canonical"),
            models.CheckConstraint(
                condition=(
                    models.Q(state="PENDING", verified_at__isnull=True,
                             intent_digest__isnull=False, intent_expires_at__isnull=False)
                    | models.Q(state__in=("VERIFIED", "RETIRED"), verified_at__isnull=False,
                               intent_digest__isnull=True, intent_expires_at__isnull=True)
                ),
                name="identity_email_state_shape",
            ),
        ]


class SignInFailure(models.Model):
    """One refused sign-in. Keyed hashes only: no address and no client source is stored."""

    email_hash = models.CharField(max_length=64)
    source_hash = models.CharField(max_length=64)
    occurred_at = models.DateTimeField()

    class Meta:
        indexes = [
            models.Index(fields=["email_hash", "-occurred_at"], name="identity_failure_email_idx"),
            models.Index(fields=["source_hash", "-occurred_at"], name="identity_failure_source_idx"),
        ]


class SecurityEvent(models.Model):
    class Action(models.TextChoices):
        LOGIN = "LOGIN"
        SIGN_OUT = "SIGN_OUT"
        LOGOUT = "LOGOUT"  # Rows from before SIGN_OUT. Never written now.
        LOCK = "LOCK"
        UNLOCK = "UNLOCK"
        REVOKE = "REVOKE"
        EMAIL_VERIFIED = "EMAIL_VERIFIED"
        EMAIL_CHANGED = "EMAIL_CHANGED"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    action = models.CharField(max_length=14, choices=Action.choices)
    occurred_at = models.DateTimeField()
