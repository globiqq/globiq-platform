"""Persisted state for the reference slice. A spike model, not a product schema."""
import uuid

from django.conf import settings
from django.db import models
from django.db.models import Q


def new_id():
    return uuid.uuid4().hex


def key():
    return models.CharField(primary_key=True, max_length=64)


def fk(to, **kwargs):
    return models.ForeignKey(to, on_delete=models.PROTECT, related_name='+', **kwargs)


class Organization(models.Model):
    id = key()


class Person(models.Model):
    """One human. Two accounts of the same human share a Person (S4-I29)."""
    id = key()


class Account(models.Model):
    """Per-user identity facts. Its row is the lock anchor for that user's authorization facts."""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, primary_key=True, on_delete=models.PROTECT,
                                related_name='+')
    person = fk(Person, null=True)


class Membership(models.Model):
    PENDING, ACTIVE, ENDED = 'PENDING', 'ACTIVE', 'ENDED'
    user = fk(settings.AUTH_USER_MODEL)
    organization = fk(Organization)
    status = models.CharField(max_length=16)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'organization'], name='one_membership_per_user_org'),
            models.UniqueConstraint(fields=['user'], condition=Q(status='ACTIVE'),
                                    name='one_active_membership_per_user'),
        ]


class OperationalRole(models.Model):
    REVIEWER, CONTRIBUTOR = 'REVIEWER', 'CONTRIBUTOR'
    user = fk(settings.AUTH_USER_MODEL)
    organization = fk(Organization)
    role = models.CharField(max_length=16)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['user', 'organization'], name='one_role_per_user_org')]


class AdminGrant(models.Model):
    """Administrative authority. Deliberately never consulted for review (S4-I03)."""
    user = fk(settings.AUTH_USER_MODEL)
    organization = fk(Organization)


class ReviewRight(models.Model):
    user = fk(settings.AUTH_USER_MODEL)
    organization = fk(Organization)
    effect = models.CharField(max_length=8)          # ALLOW or DENY; no row means no right

    class Meta:
        constraints = [models.UniqueConstraint(fields=['user', 'organization'], name='one_right_per_user_org')]


class Document(models.Model):
    """Its row is the lock anchor for versions, provenance, holds and reviews of the document."""
    id = key()
    organization = fk(Organization)
    current_version = models.CharField(max_length=16)
    review_revision = models.PositiveIntegerField(default=0)


class DocumentVersion(models.Model):
    """Immutable (database trigger)."""
    document = fk(Document)
    label = models.CharField(max_length=16)
    field_name = models.CharField(max_length=64)
    evidence_ref = models.CharField(max_length=128)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['document', 'label'], name='one_label_per_document')]


class MakerProvenance(models.Model):
    QUALIFIED = 'QUALIFIED'
    version = models.OneToOneField(DocumentVersion, on_delete=models.PROTECT, related_name='+')
    maker_user = fk(settings.AUTH_USER_MODEL, null=True)
    maker_person = fk(Person, null=True)
    qualification = models.CharField(max_length=32)
    revision = models.PositiveIntegerField()


class Hold(models.Model):
    document = fk(Document)
    version = fk(DocumentVersion)
    kind = models.CharField(max_length=16)
    active = models.BooleanField()


class ReviewEvent(models.Model):
    """Immutable (database trigger). One review per document revision."""
    id = models.CharField(primary_key=True, max_length=64, default=new_id)
    document = fk(Document)
    version = fk(DocumentVersion)
    reviewer = fk(settings.AUTH_USER_MODEL)
    person = fk(Person)
    organization = fk(Organization)
    field_name = models.CharField(max_length=64)
    resolution = models.CharField(max_length=128)
    evidence_ref = models.CharField(max_length=128)
    revision = models.PositiveIntegerField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=['document', 'revision'], name='one_review_per_revision')]


class AuditEvent(models.Model):
    """Immutable (database trigger). Refs are plain text: a denied request may name unknown things."""
    SUCCESS, DENIED = 'SUCCESS', 'DENIED'
    id = models.CharField(primary_key=True, max_length=64, default=new_id)
    organization_ref = models.CharField(max_length=64)
    actor = fk(settings.AUTH_USER_MODEL, null=True)
    action = models.CharField(max_length=32)
    outcome = models.CharField(max_length=8)
    reason = models.CharField(max_length=32, blank=True)
    document_ref = models.CharField(max_length=64, blank=True)
    version_ref = models.CharField(max_length=16, blank=True)
    review = fk(ReviewEvent, null=True)
