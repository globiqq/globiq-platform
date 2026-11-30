"""Effect-time decisions. Deny by default: every fact is re-read inside the writing transaction.

Each operation owns one explicit transaction. Lock order is always account, then
document. Database triggers make every writer of authorization facts take the
same anchor lock, so a fact cannot change between its check and the commit.
"""
import logging

from sqlalchemy import exists, select
from sqlalchemy.exc import DBAPIError

from .models import (ACTIVE, CONTRIBUTOR, DENIED, PENDING, QUALIFIED, REVIEWER, SUCCESS, Account, AuditEvent,
                     Document, DocumentVersion, Hold, MakerProvenance, Membership, OperationalRole, ReviewEvent,
                     ReviewRight)

log = logging.getLogger(__name__)

ACTIVATE, CONFIRM = 'activate_membership', 'confirm_review'


class Denied(Exception):
    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


class NotCommitted(Exception):
    """The database refused the transaction. Nothing was committed and no success may be reported."""


def _has_active_membership(db, user_id, org_id):
    return db.scalar(select(exists().where(Membership.user_id == user_id, Membership.organization_id == org_id,
                                           Membership.status == ACTIVE)))


def _record_denial(sessions, user_id, org_id, action, reason, document_id='', label=''):
    """A separate transaction. Failing to record a denial never turns it into an approval."""
    try:
        with sessions.begin() as db:
            db.add(AuditEvent(organization_ref=org_id[:64], actor_id=user_id, action=action, outcome=DENIED,
                              reason=reason, document_ref=document_id[:64], version_ref=label[:16]))
    except DBAPIError:
        log.error('denial audit could not be written')


def activate_membership(sessions, user_id, org_id):
    try:
        with sessions.begin() as db:
            account = db.scalar(select(Account).where(Account.user_id == user_id).with_for_update())
            if account is None:
                raise Denied('IDENTITY_UNKNOWN')
            if db.scalar(select(exists().where(Membership.user_id == user_id, Membership.status == ACTIVE))):
                raise Denied('ALREADY_ACTIVE')
            pending = db.scalar(select(Membership).where(
                Membership.user_id == user_id, Membership.organization_id == org_id, Membership.status == PENDING))
            if pending is None:
                raise Denied('NOT_ELIGIBLE')
            pending.status = ACTIVE
            db.flush()
            db.add(AuditEvent(organization_ref=org_id, actor_id=user_id, action=ACTIVATE, outcome=SUCCESS))
    except Denied as denial:
        _record_denial(sessions, user_id, org_id, ACTIVATE, denial.reason)
        raise
    except DBAPIError as error:
        raise NotCommitted() from error


def present_version(sessions, user_id, org_id, document_id, label):
    """Read-only view of one exact version. Any missing authority looks like 'not found'."""
    with sessions.begin() as db:
        if not _has_active_membership(db, user_id, org_id):
            raise Denied('NO_ACTIVE_MEMBERSHIP')
        document = db.scalar(select(Document).where(Document.id == document_id, Document.organization_id == org_id))
        if document is None:
            raise Denied('NOT_FOUND')
        role = db.scalar(select(OperationalRole.role).where(OperationalRole.user_id == user_id,
                                                            OperationalRole.organization_id == org_id))
        if role not in (REVIEWER, CONTRIBUTOR):
            raise Denied('NOT_FOUND')
        version = db.scalar(select(DocumentVersion).where(DocumentVersion.document_id == document.id,
                                                          DocumentVersion.label == label))
        if version is None:
            raise Denied('NOT_FOUND')
        revision = db.scalar(select(MakerProvenance.revision).where(MakerProvenance.version_id == version.id))
        return {
            'version': version.label,
            'is_current': document.current_version == version.label,
            'review_revision': document.review_revision,
            'maker_revision': revision,
            'field': version.field_name,
            'evidence_ref': version.evidence_ref,
        }


def confirm_review(sessions, user_id, org_id, document_id, label, intent):
    """Commit one immutable review and its mandatory audit together, or nothing."""
    try:
        with sessions.begin() as db:
            account = db.scalar(select(Account).where(Account.user_id == user_id).with_for_update())
            document = db.scalar(select(Document)
                                 .where(Document.id == document_id, Document.organization_id == org_id)
                                 .with_for_update())
            version = _authorize_review(db, user_id, org_id, account, document, label, intent)
            review = ReviewEvent(
                document_id=document.id, version_id=version.id, reviewer_id=user_id, person_id=account.person_id,
                organization_id=org_id, field_name=intent.reviewed_field, resolution=intent.resolution,
                evidence_ref=intent.evidence_ref, revision=document.review_revision + 1)
            db.add(review)
            db.flush()                      # the review is written before anything else changes
            document.review_revision = review.revision
            db.flush()
            db.add(AuditEvent(organization_ref=org_id, actor_id=user_id, action=CONFIRM, outcome=SUCCESS,
                              document_ref=document.id, version_ref=version.label, review_id=review.id))
    except Denied as denial:
        _record_denial(sessions, user_id, org_id, CONFIRM, denial.reason, document_id, label)
        raise
    except DBAPIError as error:
        raise NotCommitted() from error
    return review


def _authorize_review(db, user_id, org_id, account, document, label, intent):
    """Return the exact version, or raise Denied unless every effect-time fact permits this review."""
    if account is None:
        raise Denied('IDENTITY_UNKNOWN')
    if not _has_active_membership(db, user_id, org_id):  # effect-time membership
        raise Denied('NO_ACTIVE_MEMBERSHIP')
    if document is None:
        raise Denied('NOT_FOUND')
    role = db.scalar(select(OperationalRole.role).where(OperationalRole.user_id == user_id,
                                                        OperationalRole.organization_id == org_id))
    if role != REVIEWER:
        raise Denied('ROLE_NOT_REVIEWER')
    effect = db.scalar(select(ReviewRight.effect).where(ReviewRight.user_id == user_id,
                                                        ReviewRight.organization_id == org_id))
    if effect != 'ALLOW':
        raise Denied('NO_REVIEW_RIGHT')
    version = db.scalar(select(DocumentVersion).where(DocumentVersion.document_id == document.id,
                                                      DocumentVersion.label == label))
    if version is None:
        raise Denied('NOT_FOUND')
    if document.current_version != version.label:
        raise Denied('STALE_VERSION')
    if db.scalar(select(exists().where(Hold.document_id == document.id, Hold.version_id == version.id,
                                       Hold.active))):
        raise Denied('HELD')
    provenance = db.scalar(select(MakerProvenance).where(MakerProvenance.version_id == version.id))
    if (provenance is None or provenance.qualification != QUALIFIED
            or provenance.maker_user_id is None or provenance.maker_person_id is None):
        raise Denied('MAKER_UNRESOLVED')
    if account.person_id is None:
        raise Denied('IDENTITY_UNKNOWN')
    if provenance.maker_user_id == user_id or provenance.maker_person_id == account.person_id:
        raise Denied('MAKER_CHECKER')
    if intent.expected_maker_revision != provenance.revision:
        raise Denied('STALE_MAKER_REVISION')
    if intent.expected_review_revision != document.review_revision:
        raise Denied('STALE_REVIEW_REVISION')
    if (intent.reviewed_field, intent.evidence_ref) != (version.field_name, version.evidence_ref):
        raise Denied('SUBJECT_MISMATCH')
    return version
