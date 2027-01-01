"""IC-EP04-072 v1.0.0: what authorized an effect of a person, kept as it was at that moment.

Every row is history. A trigger refuses UPDATE and DELETE for everyone, and the application holds no
such right. The versions are referenced by value of the moment and never by the latest state.
"""
import uuid

from django.db import models

from ..identity.membership.models import MembershipEvent, Role
from .models import AuditDecisionRecord


class PolicyVersion(models.Model):
    """One approved obligation. Migrations write it. Its window ends where the next revision starts."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    revision = models.PositiveIntegerField()
    action = models.CharField(max_length=48)
    owner_operation = models.CharField(max_length=8)
    authority_basis = models.CharField(max_length=16)
    purpose = models.CharField(max_length=32)
    rights_required = models.BooleanField()
    effective_from = models.DateTimeField()

    class Meta:
        app_label = "identity"
        constraints = [models.UniqueConstraint(fields=["action", "revision"], name="policy_version_unique")]


class MembershipVersion(models.Model):
    """One state of one membership. A database trigger writes it, whatever changed the membership.

    Its window ends where the next version of the same membership starts.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    sequence = models.BigIntegerField(unique=True)
    membership_id = models.UUIDField()
    organization_id = models.UUIDField()
    user_id = models.PositiveIntegerField()
    revision = models.PositiveIntegerField()
    role = models.CharField(max_length=11, null=True)
    status = models.CharField(max_length=9)
    admin_grant = models.BooleanField()
    effective_from = models.DateTimeField()

    class Meta:
        app_label = "identity"
        indexes = [models.Index(fields=["membership_id", "sequence"], name="membership_version_idx")]


class RightsVersion(models.Model):
    """The qualified owner right that one effect used, for one item. Copied while the owner held its locks."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization_id = models.UUIDField()
    resource_id = models.UUIDField()
    action = models.CharField(max_length=48)
    purpose = models.CharField(max_length=32)
    source = models.CharField(max_length=64)
    source_reference = models.CharField(max_length=80)
    revision = models.PositiveBigIntegerField()
    effective_from = models.DateTimeField()
    effective_until = models.DateTimeField()

    class Meta:
        app_label = "identity"
        constraints = [
            models.UniqueConstraint(fields=["source", "source_reference", "revision", "action", "resource_id"],
                                    name="rights_version_unique"),
            models.CheckConstraint(condition=models.Q(effective_from__lt=models.F("effective_until")),
                                   name="rights_version_window"),
        ]


class AuthorizationEvidence(models.Model):
    """ALLOW and APPLIED of one effect of one person. Written in the transaction of the effect only."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    correlation_id = models.UUIDField(unique=True)
    # Exactly one owner record: the audit and receipt of an intent, or the event of a membership command.
    audit = models.OneToOneField(AuditDecisionRecord, null=True, on_delete=models.PROTECT)
    event = models.OneToOneField(MembershipEvent, null=True, on_delete=models.PROTECT)
    user_id = models.PositiveIntegerField()
    organization_id = models.UUIDField()
    membership_id = models.UUIDField()
    membership_revision = models.PositiveIntegerField()
    operational_role = models.CharField(max_length=11, choices=Role.choices, null=True)
    authority_basis = models.CharField(max_length=16)
    action = models.CharField(max_length=48)
    purpose = models.CharField(max_length=32)
    resource_id = models.UUIDField()
    resource_revision = models.PositiveBigIntegerField()
    before_revision = models.PositiveBigIntegerField()
    after_revision = models.PositiveBigIntegerField()
    effect_id = models.UUIDField()
    policy = models.ForeignKey(PolicyVersion, on_delete=models.PROTECT)
    policy_revision = models.PositiveIntegerField()
    membership_version = models.ForeignKey(MembershipVersion, on_delete=models.PROTECT)
    rights = models.ForeignKey(RightsVersion, null=True, on_delete=models.PROTECT)
    rights_revision = models.PositiveBigIntegerField(null=True)
    authorization_outcome = models.CharField(max_length=8, default="ALLOW")
    effect_outcome = models.CharField(max_length=8, default="APPLIED")
    authorized_at = models.DateTimeField()
    recorded_at = models.DateTimeField()

    class Meta:
        app_label = "identity"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(audit__isnull=False, event__isnull=True)
                | models.Q(audit__isnull=True, event__isnull=False), name="evidence_one_owner_record"),
            models.CheckConstraint(
                condition=models.Q(rights__isnull=True, rights_revision__isnull=True)
                | models.Q(rights__isnull=False, rights_revision__gte=1), name="evidence_rights_state"),
            models.CheckConstraint(
                condition=models.Q(authorization_outcome="ALLOW", effect_outcome="APPLIED"),
                name="evidence_applied_only"),
            models.CheckConstraint(
                condition=models.Q(authority_basis__in=("ADMIN_GRANT", "OPERATIONAL_ROLE")),
                name="evidence_authority_basis"),
            models.CheckConstraint(
                condition=models.Q(membership_revision__gte=1, policy_revision__gte=1, after_revision__gte=1),
                name="evidence_revisions"),
            models.CheckConstraint(condition=models.Q(recorded_at__gte=models.F("authorized_at")),
                                   name="evidence_time_order"),
        ]


class RefusalSignal(models.Model):
    """A refused try. It has no field for what was asked for, and an actor only if the server verified one.

    Kept for 30 days: `manage.py expire_refusal_signals`, under a maintenance role.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    correlation_id = models.UUIDField(default=uuid.uuid4)
    recorded_at = models.DateTimeField()
    category = models.CharField(max_length=20)
    outcome = models.CharField(max_length=7)
    user_id = models.PositiveIntegerField(null=True)
    organization_id = models.UUIDField(null=True)
    membership_id = models.UUIDField(null=True)

    class Meta:
        app_label = "identity"
        indexes = [models.Index(fields=["recorded_at"], name="refusal_signal_time_idx")]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(category__in=("AUTHENTICATION", "AUTHORIZATION", "TENANT_SCOPE"), outcome="DENY")
                | models.Q(category="POLICY_UNAVAILABLE", outcome="UNKNOWN"), name="refusal_category"),
            models.CheckConstraint(
                condition=models.Q(user_id__isnull=True, organization_id__isnull=True, membership_id__isnull=True)
                | models.Q(user_id__isnull=False, organization_id__isnull=False, membership_id__isnull=False),
                name="refusal_actor_whole"),
        ]
