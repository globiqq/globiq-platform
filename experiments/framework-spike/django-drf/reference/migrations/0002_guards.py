"""PostgreSQL guards: immutable history, and anchor locks taken by every writer of decision facts.

A review decision locks the actor's account row and the document row. These
triggers make any other writer of the facts it relies on take the same lock, even
when that writer is plain SQL on another connection.
"""
from django.db import migrations

IMMUTABLE = ('reference_reviewevent', 'reference_auditevent', 'reference_documentversion')
USER_FACTS = ('reference_membership', 'reference_operationalrole', 'reference_reviewright')
DOCUMENT_ANCHORED = ('reference_documentversion', 'reference_hold', 'reference_makerprovenance')

FORWARD = """
-- guards
CREATE FUNCTION reference_reject_change() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'immutable history: % on % is not allowed', TG_OP, TG_TABLE_NAME;
END $$;

CREATE FUNCTION reference_lock_account() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF TG_OP <> 'INSERT' THEN
    PERFORM 1 FROM reference_account WHERE user_id = OLD.user_id FOR UPDATE;
  END IF;
  IF TG_OP = 'DELETE' THEN RETURN OLD; END IF;
  PERFORM 1 FROM reference_account WHERE user_id = NEW.user_id FOR UPDATE;
  RETURN NEW;
END $$;

CREATE FUNCTION reference_lock_document() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF TG_OP <> 'INSERT' THEN
    PERFORM 1 FROM reference_document WHERE id = OLD.document_id FOR UPDATE;
  END IF;
  IF TG_OP = 'DELETE' THEN RETURN OLD; END IF;
  PERFORM 1 FROM reference_document WHERE id = NEW.document_id FOR UPDATE;
  RETURN NEW;
END $$;

CREATE FUNCTION reference_lock_provenance_document() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF TG_OP <> 'INSERT' THEN
    PERFORM 1 FROM reference_document d JOIN reference_documentversion v ON v.document_id = d.id
      WHERE v.id = OLD.version_id FOR UPDATE OF d;
  END IF;
  IF TG_OP = 'DELETE' THEN RETURN OLD; END IF;
  PERFORM 1 FROM reference_document d JOIN reference_documentversion v ON v.document_id = d.id
    WHERE v.id = NEW.version_id FOR UPDATE OF d;
  RETURN NEW;
END $$;
"""
FORWARD += ''.join(f'CREATE TRIGGER {t}_immutable BEFORE UPDATE OR DELETE ON {t} '
                   f'FOR EACH ROW EXECUTE FUNCTION reference_reject_change();\n' for t in IMMUTABLE)
FORWARD += ''.join(f'CREATE TRIGGER {t}_anchor BEFORE INSERT OR UPDATE OR DELETE ON {t} '
                   f'FOR EACH ROW EXECUTE FUNCTION reference_lock_account();\n' for t in USER_FACTS)
# A version is immutable once written, so only its insertion (a superseding version) needs the anchor.
FORWARD += """
CREATE TRIGGER reference_documentversion_anchor BEFORE INSERT ON reference_documentversion
  FOR EACH ROW EXECUTE FUNCTION reference_lock_document();
CREATE TRIGGER reference_hold_anchor BEFORE INSERT OR UPDATE OR DELETE ON reference_hold
  FOR EACH ROW EXECUTE FUNCTION reference_lock_document();
CREATE TRIGGER reference_makerprovenance_anchor BEFORE INSERT OR UPDATE OR DELETE ON reference_makerprovenance
  FOR EACH ROW EXECUTE FUNCTION reference_lock_provenance_document();
"""

BACKWARD = ''.join(f'DROP TRIGGER {t}_immutable ON {t};\n' for t in IMMUTABLE)
BACKWARD += ''.join(f'DROP TRIGGER {t}_anchor ON {t};\n' for t in USER_FACTS + DOCUMENT_ANCHORED)
BACKWARD += ('DROP FUNCTION reference_reject_change();\n'
             'DROP FUNCTION reference_lock_account();\n'
             'DROP FUNCTION reference_lock_document();\n'
             'DROP FUNCTION reference_lock_provenance_document();\n')


class Migration(migrations.Migration):
    dependencies = [('reference', '0001_initial')]
    operations = [migrations.RunSQL(sql=FORWARD, reverse_sql=BACKWARD)]
