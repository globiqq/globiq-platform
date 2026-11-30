"""D1 membership state owned by the existing Django identity app."""
import uuid

from django.conf import settings
from django.db import models


class Role(models.TextChoices):
    VIEWER = "VIEWER"
    CONTRIBUTOR = "CONTRIBUTOR"
    REVIEWER = "REVIEWER"


class MembershipStatus(models.TextChoices):
    ACTIVE = "ACTIVE"
    SUSPENDED = "SUSPENDED"
    REMOVED = "REMOVED"


class Organization(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=63)

    class Meta:
        app_label = "identity"
        constraints = [models.UniqueConstraint(fields=["slug"], name="identity_unique_org_slug")]


class FounderBootstrap(models.Model):
    """Trusted synthetic enrollment, provisioned outside the application role."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, primary_key=True)
    organization = models.OneToOneField(Organization, null=True, on_delete=models.PROTECT)

    class Meta:
        app_label = "identity"


class Membership(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.PROTECT)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    status = models.CharField(max_length=9, choices=MembershipStatus.choices)
    role = models.CharField(max_length=11, choices=Role.choices, null=True)
    revision = models.PositiveIntegerField(default=1)

    class Meta:
        app_label = "identity"
        constraints = [
            models.UniqueConstraint(fields=["user"], condition=models.Q(status="ACTIVE"),
                                    name="identity_one_active_membership"),
            models.UniqueConstraint(fields=["user", "organization"], condition=~models.Q(status="REMOVED"),
                                    name="identity_one_current_org_membership"),
            models.CheckConstraint(condition=models.Q(status__in=MembershipStatus.values),
                                   name="identity_valid_membership_status"),
            models.CheckConstraint(condition=models.Q(role__isnull=True) | models.Q(role__in=Role.values),
                                   name="identity_valid_operational_role"),
        ]


class AdminGrant(models.Model):
    membership = models.OneToOneField(Membership, primary_key=True, on_delete=models.PROTECT)
    revoked_at = models.DateTimeField(null=True)

    class Meta:
        app_label = "identity"


class Invitation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    issuer = models.ForeignKey(Membership, on_delete=models.PROTECT)
    organization = models.ForeignKey(Organization, on_delete=models.PROTECT)
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    role = models.CharField(max_length=11, choices=Role.choices)
    digest = models.CharField(max_length=64, unique=True)
    expires_at = models.DateTimeField()
    closed_at = models.DateTimeField(null=True)

    class Meta:
        app_label = "identity"
        constraints = [
            models.UniqueConstraint(fields=["organization", "recipient"],
                                    condition=models.Q(closed_at__isnull=True),
                                    name="identity_one_pending_invitation"),
            models.CheckConstraint(condition=models.Q(role__in=Role.values),
                                   name="identity_valid_invitation_role"),
        ]


class MembershipEvent(models.Model):
    """Minimal membership decision evidence, written in the command transaction."""

    organization = models.ForeignKey(Organization, on_delete=models.PROTECT)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    action = models.CharField(max_length=24)
    target = models.UUIDField()
    before = models.JSONField(default=dict)
    after = models.JSONField(default=dict)
    occurred_at = models.DateTimeField()

    class Meta:
        app_label = "identity"
