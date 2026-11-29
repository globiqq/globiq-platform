"""Effect-time decisions. Deny by default: every fact is re-read inside the writing transaction.

Lock order is always account, then document. Database triggers make every writer
of authorization facts take the same anchor lock (migration 0002), so a fact
cannot change between its check and the commit of the decision.
"""
import logging

from django.db import DatabaseError, transaction

from .models import (Account, AuditEvent, Document, DocumentVersion, Hold, MakerProvenance, Membership,
                     OperationalRole, ReviewEvent, ReviewRight)

log = logging.getLogger(__name__)

ACTIVATE, CONFIRM = 'activate_membership', 'confirm_review'


class Denied(Exception):
    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


class NotCommitted(Exception):
    """The database refused the transaction. Nothing was committed and no success may be reported."""


def _has_active_membership(user, org_id):
    return Membership.objects.filter(user=user, organization_id=org_id, status=Membership.ACTIVE).exists()


def _record_denial(user, org_id, action, reason, document_id='', label=''):
    """A separate transaction. Failing to record a denial never turns it into an approval."""
    try:
        with transaction.atomic():
            AuditEvent.objects.create(organization_ref=org_id[:64], actor=user, action=action,
                                      outcome=AuditEvent.DENIED, reason=reason,
                                      document_ref=document_id[:64], version_ref=label[:16])
    except DatabaseError:
        log.error('denial audit could not be written')


def activate_membership(user, org_id):
    try:
        with transaction.atomic():
            account = Account.objects.select_for_update().filter(user=user).first()
            if account is None:
                raise Denied('IDENTITY_UNKNOWN')
            if Membership.objects.filter(user=user, status=Membership.ACTIVE).exists():
                raise Denied('ALREADY_ACTIVE')
            pending = Membership.objects.filter(user=user, organization_id=org_id, status=Membership.PENDING).first()
            if pending is None:
                raise Denied('NOT_ELIGIBLE')
            pending.status = Membership.ACTIVE
            pending.save(update_fields=['status'])
            AuditEvent.objects.create(organization_ref=org_id, actor=user, action=ACTIVATE,
                                      outcome=AuditEvent.SUCCESS)
    except Denied as denial:
        _record_denial(user, org_id, ACTIVATE, denial.reason)
        raise
    except DatabaseError as error:
        raise NotCommitted() from error


def present_version(user, org_id, document_id, label):
    """Read-only view of one exact version. Any missing authority looks like 'not found'."""
    with transaction.atomic():
        if not _has_active_membership(user, org_id):
            raise Denied('NO_ACTIVE_MEMBERSHIP')
        document = Document.objects.filter(pk=document_id, organization_id=org_id).first()
        if document is None:
            raise Denied('NOT_FOUND')
        role = OperationalRole.objects.filter(user=user, organization_id=org_id).first()
        if role is None or role.role not in (OperationalRole.REVIEWER, OperationalRole.CONTRIBUTOR):
            raise Denied('NOT_FOUND')
        version = DocumentVersion.objects.filter(document=document, label=label).first()
        if version is None:
            raise Denied('NOT_FOUND')
        provenance = MakerProvenance.objects.filter(version=version).first()
        return {
            'version': version.label,
            'is_current': document.current_version == version.label,
            'review_revision': document.review_revision,
            'maker_revision': provenance.revision if provenance else None,
            'field': version.field_name,
            'evidence_ref': version.evidence_ref,
        }


def confirm_review(user, org_id, document_id, label, intent):
    """Commit one immutable review and its mandatory audit together, or nothing."""
    try:
        with transaction.atomic():
            account = Account.objects.select_for_update().filter(user=user).first()
            document = Document.objects.select_for_update().filter(pk=document_id, organization_id=org_id).first()
            version = _authorize_review(user, org_id, account, document, label, intent)
            review = ReviewEvent.objects.create(
                document=document, version=version, reviewer=user, person_id=account.person_id,
                organization_id=org_id, field_name=intent['reviewed_field'], resolution=intent['resolution'],
                evidence_ref=intent['evidence_ref'], revision=document.review_revision + 1)
            document.review_revision = review.revision
            document.save(update_fields=['review_revision'])
            AuditEvent.objects.create(organization_ref=org_id, actor=user, action=CONFIRM,
                                      outcome=AuditEvent.SUCCESS, document_ref=document.pk,
                                      version_ref=version.label, review=review)
    except Denied as denial:
        _record_denial(user, org_id, CONFIRM, denial.reason, document_id, label)
        raise
    except DatabaseError as error:
        raise NotCommitted() from error
    return review


def _authorize_review(user, org_id, account, document, label, intent):
    """Return the exact version, or raise Denied unless every effect-time fact permits this review."""
    if account is None:
        raise Denied('IDENTITY_UNKNOWN')
    if not _has_active_membership(user, org_id):  # effect-time membership
        raise Denied('NO_ACTIVE_MEMBERSHIP')
    if document is None:
        raise Denied('NOT_FOUND')
    role = OperationalRole.objects.filter(user=user, organization_id=org_id).first()
    if role is None or role.role != OperationalRole.REVIEWER:
        raise Denied('ROLE_NOT_REVIEWER')
    right = ReviewRight.objects.filter(user=user, organization_id=org_id).first()
    if right is None or right.effect != 'ALLOW':
        raise Denied('NO_REVIEW_RIGHT')
    version = DocumentVersion.objects.filter(document=document, label=label).first()
    if version is None:
        raise Denied('NOT_FOUND')
    if document.current_version != version.label:
        raise Denied('STALE_VERSION')
    if Hold.objects.filter(document=document, version=version, active=True).exists():
        raise Denied('HELD')
    provenance = MakerProvenance.objects.filter(version=version).first()
    if (provenance is None or provenance.qualification != MakerProvenance.QUALIFIED
            or provenance.maker_user_id is None or provenance.maker_person_id is None):
        raise Denied('MAKER_UNRESOLVED')
    if account.person_id is None:
        raise Denied('IDENTITY_UNKNOWN')
    if provenance.maker_user_id == user.pk or provenance.maker_person_id == account.person_id:
        raise Denied('MAKER_CHECKER')
    if intent['expected_maker_revision'] != provenance.revision:
        raise Denied('STALE_MAKER_REVISION')
    if intent['expected_review_revision'] != document.review_revision:
        raise Denied('STALE_REVIEW_REVISION')
    if (intent['reviewed_field'], intent['evidence_ref']) != (version.field_name, version.evidence_ref):
        raise Denied('SUBJECT_MISMATCH')
    return version
