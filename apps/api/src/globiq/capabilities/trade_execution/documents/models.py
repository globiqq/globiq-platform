"""Tenant-qualified intake and append-only source version facts."""

import uuid

from django.db import models


class Family(models.TextChoices):
    INVOICE = "COMMERCIAL_INVOICE"
    PACKING = "PACKING_LIST"


class Document(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization_id = models.UUIDField()
    case_id = models.UUIDField()
    family = models.CharField(max_length=24, choices=Family.choices)

    class Meta:
        app_label = "identity"
        constraints = [
            models.UniqueConstraint(fields=("organization_id", "case_id", "id"), name="document_tenant_case_identity"),
            models.CheckConstraint(condition=models.Q(family__in=Family.values), name="document_allowed_family"),
        ]


class UploadIntent(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization_id = models.UUIDField()
    case_id = models.UUIDField()
    membership_id = models.UUIDField()
    actor_id = models.PositiveBigIntegerField()
    membership_revision = models.PositiveBigIntegerField()
    case_revision = models.PositiveBigIntegerField()
    case_grant_revision = models.PositiveBigIntegerField()
    document_id = models.UUIDField(null=True)
    new_document_id = models.UUIDField(default=uuid.uuid4, editable=False)
    version_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    expected_version = models.PositiveBigIntegerField()
    family = models.CharField(max_length=24, choices=Family.choices)
    fixture_id = models.CharField(max_length=8)
    digest = models.CharField(max_length=64)
    byte_count = models.PositiveIntegerField()
    upload_revision = models.PositiveBigIntegerField()
    store_revision = models.PositiveBigIntegerField()
    expires_at = models.DateTimeField()

    class Meta:
        app_label = "identity"
        constraints = [
            models.UniqueConstraint(fields=("organization_id", "case_id", "id", "version_id"),
                                    name="upload_tenant_case_identity"),
            models.CheckConstraint(condition=(
                models.Q(document_id__isnull=True, expected_version=0)
                | models.Q(document_id__isnull=False, expected_version__gte=1)
            ), name="upload_target_revision"),
        ]


class DocumentVersion(models.Model):
    id = models.UUIDField(primary_key=True, editable=False)
    organization_id = models.UUIDField()
    case_id = models.UUIDField()
    document = models.ForeignKey(Document, on_delete=models.PROTECT)
    intent = models.OneToOneField(UploadIntent, on_delete=models.PROTECT)
    number = models.PositiveBigIntegerField()
    fixture_id = models.CharField(max_length=8)
    digest = models.CharField(max_length=64)
    byte_count = models.PositiveIntegerField()
    maker_actor_id = models.PositiveBigIntegerField()
    maker_membership_id = models.UUIDField()
    commit_revision = models.PositiveBigIntegerField()
    committed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "identity"
        constraints = [
            models.UniqueConstraint(fields=("document", "number"), name="document_version_number"),
            models.UniqueConstraint(fields=("organization_id", "case_id", "document", "id"),
                                    name="document_version_exact_scope"),
            models.CheckConstraint(condition=models.Q(number__gte=1), name="document_positive_version"),
        ]


class DocumentGrant(models.Model):
    organization_id = models.UUIDField()
    case_id = models.UUIDField()
    membership_id = models.UUIDField()
    action = models.CharField(max_length=20)
    purpose = models.CharField(max_length=32)
    fixture_id = models.CharField(max_length=8)
    digest = models.CharField(max_length=64)
    issuer = models.CharField(max_length=40)
    effective_at = models.DateTimeField()
    expires_at = models.DateTimeField()
    revision = models.PositiveBigIntegerField()
    revoked = models.BooleanField()
    signature = models.CharField(max_length=64)

    class Meta:
        app_label = "identity"
        constraints = [
            models.UniqueConstraint(fields=("organization_id", "revision"), name="document_grant_tenant_revision"),
            models.CheckConstraint(condition=models.Q(expires_at__gt=models.F("effective_at"), revision__gte=1),
                                   name="document_grant_validity"),
            models.CheckConstraint(condition=models.Q(action__in=("document:upload", "document:store", "document:commit")),
                                   name="document_grant_supported_action"),
        ]
        indexes = [
            models.Index(fields=("organization_id", "case_id", "membership_id", "action", "fixture_id", "-revision"),
                         name="document_grant_latest_scope"),
        ]



class DocumentReadGrant(models.Model):
    organization_id = models.UUIDField()
    case_id = models.UUIDField()
    document_id = models.UUIDField()
    version_id = models.UUIDField()
    membership_id = models.UUIDField()
    role = models.CharField(max_length=12)
    action = models.CharField(max_length=20)
    purpose = models.CharField(max_length=32)
    byte_scope = models.CharField(max_length=16)
    fixture_id = models.CharField(max_length=8)
    digest = models.CharField(max_length=64)
    issuer = models.CharField(max_length=40)
    evidence = models.CharField(max_length=32)
    effective_at = models.DateTimeField()
    expires_at = models.DateTimeField()
    revision = models.PositiveBigIntegerField()
    revoked = models.BooleanField()
    signature = models.CharField(max_length=64)

    class Meta:
        app_label = "identity"
        constraints = [
            models.UniqueConstraint(fields=("organization_id", "revision"), name="doc_read_tenant_revision"),
            models.CheckConstraint(condition=models.Q(expires_at__gt=models.F("effective_at"), revision__gte=1),
                                   name="doc_read_validity"),
            models.CheckConstraint(condition=models.Q(
                action="document:read", purpose="internal_synthetic_read", byte_scope="FULL_FIXTURE",
                role__in=("CONTRIBUTOR", "REVIEWER"),
            ), name="doc_read_fixed_scope"),
        ]
        indexes = [
            models.Index(fields=("organization_id", "version_id", "membership_id", "-revision"),
                         name="doc_read_latest_scope"),
        ]


class EvidenceReadGrant(models.Model):
    organization_id = models.UUIDField()
    case_id = models.UUIDField()
    document_id = models.UUIDField()
    version_id = models.UUIDField()
    membership_id = models.UUIDField()
    role = models.CharField(max_length=12)
    action = models.CharField(max_length=20)
    purpose = models.CharField(max_length=32)
    byte_scope = models.CharField(max_length=16)
    fixture_id = models.CharField(max_length=8)
    digest = models.CharField(max_length=64)
    byte_count = models.PositiveIntegerField()
    issuer = models.CharField(max_length=40)
    evidence = models.CharField(max_length=32)
    effective_at = models.DateTimeField()
    expires_at = models.DateTimeField()
    revision = models.PositiveBigIntegerField()
    revoked = models.BooleanField()
    signature = models.CharField(max_length=64)

    class Meta:
        app_label = "identity"
        constraints = [
            models.UniqueConstraint(fields=("organization_id", "revision"), name="evidence_read_tenant_revision"),
            models.CheckConstraint(condition=models.Q(expires_at__gt=models.F("effective_at"), revision__gte=1),
                                   name="evidence_read_validity"),
            models.CheckConstraint(condition=models.Q(
                action="evidence:read", purpose="internal_synthetic_evidence", byte_scope="VERIFIED_JSON",
                role__in=("CONTRIBUTOR", "REVIEWER"),
            ), name="evidence_read_fixed_scope"),
        ]
        indexes = [
            models.Index(fields=("organization_id", "version_id", "membership_id", "-revision"),
                         name="evidence_read_latest_scope"),
        ]
