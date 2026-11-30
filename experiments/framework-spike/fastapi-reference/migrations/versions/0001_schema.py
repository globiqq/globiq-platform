"""Tables of the reference slice. Handwritten; `migrate drift` checks it against the models."""
import sqlalchemy as sa
from alembic import op

revision = '0001'
down_revision = None
branch_labels = None
depends_on = None

# Creation order; dropped in reverse.
TABLES = ('ref_organization', 'ref_person', 'ref_user', 'ref_session', 'ref_account', 'ref_membership',
          'ref_operational_role', 'ref_admin_grant', 'ref_review_right', 'ref_document', 'ref_document_version',
          'ref_maker_provenance', 'ref_hold', 'ref_review_event', 'ref_audit_event')


def text(name, length, **kwargs):
    return sa.Column(name, sa.String(length), nullable=kwargs.pop('nullable', False), **kwargs)


def number(name, **kwargs):
    return sa.Column(name, sa.Integer, nullable=kwargs.pop('nullable', False), **kwargs)


def ref(name, target, kind=None, **kwargs):
    kind = kind or (sa.Integer if target in ('ref_user.id', 'ref_document_version.id') else sa.String(64))
    return sa.Column(name, kind, sa.ForeignKey(target), nullable=kwargs.pop('nullable', False), **kwargs)


def upgrade():
    op.create_table('ref_organization', text('id', 64, primary_key=True))
    op.create_table('ref_person', text('id', 64, primary_key=True))
    op.create_table('ref_user', number('id', primary_key=True), text('username', 150), text('password_hash', 256),
                    sa.UniqueConstraint('username', name='one_user_per_name'))
    op.create_table('ref_session', text('token_digest', 64, primary_key=True),
                    ref('user_id', 'ref_user.id', nullable=True),
                    sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False))
    op.create_table('ref_account', ref('user_id', 'ref_user.id', primary_key=True, autoincrement=False),
                    ref('person_id', 'ref_person.id', nullable=True))
    op.create_table('ref_membership', number('id', primary_key=True), ref('user_id', 'ref_user.id'),
                    ref('organization_id', 'ref_organization.id'), text('status', 16),
                    sa.UniqueConstraint('user_id', 'organization_id', name='one_membership_per_user_org'))
    op.create_index('one_active_membership_per_user', 'ref_membership', ['user_id'], unique=True,
                    postgresql_where=sa.text("status = 'ACTIVE'"))
    op.create_table('ref_operational_role', number('id', primary_key=True), ref('user_id', 'ref_user.id'),
                    ref('organization_id', 'ref_organization.id'), text('role', 16),
                    sa.UniqueConstraint('user_id', 'organization_id', name='one_role_per_user_org'))
    op.create_table('ref_admin_grant', number('id', primary_key=True), ref('user_id', 'ref_user.id'),
                    ref('organization_id', 'ref_organization.id'))
    op.create_table('ref_review_right', number('id', primary_key=True), ref('user_id', 'ref_user.id'),
                    ref('organization_id', 'ref_organization.id'), text('effect', 8),
                    sa.UniqueConstraint('user_id', 'organization_id', name='one_right_per_user_org'))
    op.create_table('ref_document', text('id', 64, primary_key=True),
                    ref('organization_id', 'ref_organization.id'), text('current_version', 16),
                    number('review_revision'),
                    sa.CheckConstraint('review_revision >= 0', name='document_revision_not_negative'))
    op.create_table('ref_document_version', number('id', primary_key=True), ref('document_id', 'ref_document.id'),
                    text('label', 16), text('field_name', 64), text('evidence_ref', 128),
                    sa.UniqueConstraint('document_id', 'label', name='one_label_per_document'))
    op.create_table('ref_maker_provenance', number('id', primary_key=True),
                    ref('version_id', 'ref_document_version.id'),
                    ref('maker_user_id', 'ref_user.id', nullable=True),
                    ref('maker_person_id', 'ref_person.id', nullable=True), text('qualification', 32),
                    number('revision'),
                    sa.UniqueConstraint('version_id', name='one_provenance_per_version'),
                    sa.CheckConstraint('revision >= 0', name='provenance_revision_not_negative'))
    op.create_table('ref_hold', number('id', primary_key=True), ref('document_id', 'ref_document.id'),
                    ref('version_id', 'ref_document_version.id'), text('kind', 16),
                    sa.Column('active', sa.Boolean, nullable=False))
    op.create_table('ref_review_event', text('id', 64, primary_key=True), ref('document_id', 'ref_document.id'),
                    ref('version_id', 'ref_document_version.id'), ref('reviewer_id', 'ref_user.id'),
                    ref('person_id', 'ref_person.id'), ref('organization_id', 'ref_organization.id'),
                    text('field_name', 64), text('resolution', 128), text('evidence_ref', 128), number('revision'),
                    sa.UniqueConstraint('document_id', 'revision', name='one_review_per_revision'),
                    sa.CheckConstraint('revision >= 0', name='review_revision_not_negative'))
    op.create_table('ref_audit_event', text('id', 64, primary_key=True), text('organization_ref', 64),
                    ref('actor_id', 'ref_user.id', nullable=True), text('action', 32), text('outcome', 8),
                    text('reason', 32), text('document_ref', 64), text('version_ref', 16),
                    ref('review_id', 'ref_review_event.id', nullable=True))


def downgrade():
    for table in reversed(TABLES):
        op.drop_table(table)
