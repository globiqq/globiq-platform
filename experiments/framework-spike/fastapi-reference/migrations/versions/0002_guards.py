"""PostgreSQL guards: immutable history, and anchor locks taken by every writer of decision facts.

A review decision locks the actor's account row and the document row. These
triggers make any other writer of the facts it relies on take the same lock, even
when that writer is plain SQL on another connection.
"""
from alembic import op

revision = '0002'
down_revision = '0001'
branch_labels = None
depends_on = None

# function name -> the lock query for one row; {row} is OLD or NEW
ANCHORS = {
    'ref_anchor_account': 'PERFORM 1 FROM ref_account WHERE user_id = {row}.user_id FOR UPDATE',
    'ref_anchor_document': 'PERFORM 1 FROM ref_document WHERE id = {row}.document_id FOR UPDATE',
    'ref_anchor_provenance': 'PERFORM 1 FROM ref_document d JOIN ref_document_version v ON v.document_id = d.id '
                             'WHERE v.id = {row}.version_id FOR UPDATE OF d',
}
IMMUTABLE = ('ref_review_event', 'ref_audit_event', 'ref_document_version')
# table -> (anchor function, guarded operations). A version is immutable once written,
# so only its insertion (a superseding version) needs the anchor.
GUARDED = {
    'ref_membership': ('ref_anchor_account', 'INSERT OR UPDATE OR DELETE'),
    'ref_operational_role': ('ref_anchor_account', 'INSERT OR UPDATE OR DELETE'),
    'ref_review_right': ('ref_anchor_account', 'INSERT OR UPDATE OR DELETE'),
    'ref_document_version': ('ref_anchor_document', 'INSERT'),
    'ref_hold': ('ref_anchor_document', 'INSERT OR UPDATE OR DELETE'),
    'ref_maker_provenance': ('ref_anchor_provenance', 'INSERT OR UPDATE OR DELETE'),
}


def upgrade():
    op.execute("""
        CREATE FUNCTION ref_refuse_change() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
          RAISE EXCEPTION 'immutable history: % on % is not allowed', TG_OP, TG_TABLE_NAME;
        END $$""")
    for name, lock in ANCHORS.items():
        op.execute(f"""
            CREATE FUNCTION {name}() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN
              IF TG_OP <> 'INSERT' THEN {lock.format(row='OLD')}; END IF;
              IF TG_OP = 'DELETE' THEN RETURN OLD; END IF;
              {lock.format(row='NEW')};
              RETURN NEW;
            END $$""")
    for table in IMMUTABLE:
        op.execute(f'CREATE TRIGGER {table}_immutable BEFORE UPDATE OR DELETE ON {table} '
                   f'FOR EACH ROW EXECUTE FUNCTION ref_refuse_change()')
    for table, (function, operations) in GUARDED.items():
        op.execute(f'CREATE TRIGGER {table}_anchor BEFORE {operations} ON {table} '
                   f'FOR EACH ROW EXECUTE FUNCTION {function}()')
    # guards installed


def downgrade():
    for table in GUARDED:
        op.execute(f'DROP TRIGGER {table}_anchor ON {table}')
    for table in IMMUTABLE:
        op.execute(f'DROP TRIGGER {table}_immutable ON {table}')
    for function in ('ref_refuse_change', *ANCHORS):
        op.execute(f'DROP FUNCTION {function}()')
