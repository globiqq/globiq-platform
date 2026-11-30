"""Persisted state for the reference slice. A spike model, not a product schema.

Triggers (immutable history, anchor locks) live in migrations/versions/0002_guards.py.
"""
import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, UniqueConstraint, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

PENDING, ACTIVE, ENDED = 'PENDING', 'ACTIVE', 'ENDED'
REVIEWER, CONTRIBUTOR = 'REVIEWER', 'CONTRIBUTOR'
QUALIFIED = 'QUALIFIED'
SUCCESS, DENIED = 'SUCCESS', 'DENIED'


def new_id():
    return uuid.uuid4().hex


class Base(DeclarativeBase):
    pass


class Organization(Base):
    __tablename__ = 'ref_organization'
    id: Mapped[str] = mapped_column(String(64), primary_key=True)


class Person(Base):
    """One human. Two accounts of the same human share a Person (S4-I29)."""
    __tablename__ = 'ref_person'
    id: Mapped[str] = mapped_column(String(64), primary_key=True)


class User(Base):
    __tablename__ = 'ref_user'
    __table_args__ = (UniqueConstraint('username', name='one_user_per_name'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(150))
    password_hash: Mapped[str] = mapped_column(String(256))


class LoginSession(Base):
    """Server-side session. Only the SHA-256 of the cookie token is stored. user_id is null before sign-in."""
    __tablename__ = 'ref_session'
    token_digest: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey('ref_user.id'))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class Account(Base):
    """Per-user identity facts. Its row is the lock anchor for that user's authorization facts."""
    __tablename__ = 'ref_account'
    user_id: Mapped[int] = mapped_column(ForeignKey('ref_user.id'), primary_key=True, autoincrement=False)
    person_id: Mapped[str | None] = mapped_column(String(64), ForeignKey('ref_person.id'))


class Membership(Base):
    __tablename__ = 'ref_membership'
    __table_args__ = (
        UniqueConstraint('user_id', 'organization_id', name='one_membership_per_user_org'),
        Index('one_active_membership_per_user', 'user_id', unique=True, postgresql_where=text("status = 'ACTIVE'")),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('ref_user.id'))
    organization_id: Mapped[str] = mapped_column(String(64), ForeignKey('ref_organization.id'))
    status: Mapped[str] = mapped_column(String(16))


class OperationalRole(Base):
    __tablename__ = 'ref_operational_role'
    __table_args__ = (UniqueConstraint('user_id', 'organization_id', name='one_role_per_user_org'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('ref_user.id'))
    organization_id: Mapped[str] = mapped_column(String(64), ForeignKey('ref_organization.id'))
    role: Mapped[str] = mapped_column(String(16))


class AdminGrant(Base):
    """Administrative authority. Deliberately never consulted for review (S4-I03)."""
    __tablename__ = 'ref_admin_grant'
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('ref_user.id'))
    organization_id: Mapped[str] = mapped_column(String(64), ForeignKey('ref_organization.id'))


class ReviewRight(Base):
    __tablename__ = 'ref_review_right'
    __table_args__ = (UniqueConstraint('user_id', 'organization_id', name='one_right_per_user_org'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('ref_user.id'))
    organization_id: Mapped[str] = mapped_column(String(64), ForeignKey('ref_organization.id'))
    effect: Mapped[str] = mapped_column(String(8))          # ALLOW or DENY; no row means no right


class Document(Base):
    """Its row is the lock anchor for versions, provenance, holds and reviews of the document."""
    __tablename__ = 'ref_document'
    __table_args__ = (CheckConstraint('review_revision >= 0', name='document_revision_not_negative'),)
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    organization_id: Mapped[str] = mapped_column(String(64), ForeignKey('ref_organization.id'))
    current_version: Mapped[str] = mapped_column(String(16))
    review_revision: Mapped[int] = mapped_column(default=0)


class DocumentVersion(Base):
    """Immutable (database trigger)."""
    __tablename__ = 'ref_document_version'
    __table_args__ = (UniqueConstraint('document_id', 'label', name='one_label_per_document'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    document_id: Mapped[str] = mapped_column(String(64), ForeignKey('ref_document.id'))
    label: Mapped[str] = mapped_column(String(16))
    field_name: Mapped[str] = mapped_column(String(64))
    evidence_ref: Mapped[str] = mapped_column(String(128))


class MakerProvenance(Base):
    __tablename__ = 'ref_maker_provenance'
    __table_args__ = (UniqueConstraint('version_id', name='one_provenance_per_version'),
                      CheckConstraint('revision >= 0', name='provenance_revision_not_negative'))
    id: Mapped[int] = mapped_column(primary_key=True)
    version_id: Mapped[int] = mapped_column(ForeignKey('ref_document_version.id'))
    maker_user_id: Mapped[int | None] = mapped_column(ForeignKey('ref_user.id'))
    maker_person_id: Mapped[str | None] = mapped_column(String(64), ForeignKey('ref_person.id'))
    qualification: Mapped[str] = mapped_column(String(32))
    revision: Mapped[int]


class Hold(Base):
    __tablename__ = 'ref_hold'
    id: Mapped[int] = mapped_column(primary_key=True)
    document_id: Mapped[str] = mapped_column(String(64), ForeignKey('ref_document.id'))
    version_id: Mapped[int] = mapped_column(ForeignKey('ref_document_version.id'))
    kind: Mapped[str] = mapped_column(String(16))
    active: Mapped[bool]


class ReviewEvent(Base):
    """Immutable (database trigger). One review per document revision."""
    __tablename__ = 'ref_review_event'
    __table_args__ = (UniqueConstraint('document_id', 'revision', name='one_review_per_revision'),
                      CheckConstraint('revision >= 0', name='review_revision_not_negative'))
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    document_id: Mapped[str] = mapped_column(String(64), ForeignKey('ref_document.id'))
    version_id: Mapped[int] = mapped_column(ForeignKey('ref_document_version.id'))
    reviewer_id: Mapped[int] = mapped_column(ForeignKey('ref_user.id'))
    person_id: Mapped[str] = mapped_column(String(64), ForeignKey('ref_person.id'))
    organization_id: Mapped[str] = mapped_column(String(64), ForeignKey('ref_organization.id'))
    field_name: Mapped[str] = mapped_column(String(64))
    resolution: Mapped[str] = mapped_column(String(128))
    evidence_ref: Mapped[str] = mapped_column(String(128))
    revision: Mapped[int]


class AuditEvent(Base):
    """Immutable (database trigger). Refs are plain text: a denied request may name unknown things."""
    __tablename__ = 'ref_audit_event'
    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=new_id)
    organization_ref: Mapped[str] = mapped_column(String(64))
    actor_id: Mapped[int | None] = mapped_column(ForeignKey('ref_user.id'))
    action: Mapped[str] = mapped_column(String(32))
    outcome: Mapped[str] = mapped_column(String(8))
    reason: Mapped[str] = mapped_column(String(32), default='')
    document_ref: Mapped[str] = mapped_column(String(64), default='')
    version_ref: Mapped[str] = mapped_column(String(16), default='')
    review_id: Mapped[str | None] = mapped_column(String(64), ForeignKey('ref_review_event.id'))
