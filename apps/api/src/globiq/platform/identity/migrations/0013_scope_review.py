import django.db.models.deletion
import uuid
from django.db import migrations, models


def refuse_populated_reversal(apps, schema_editor):
    db = schema_editor.connection
    with db.cursor() as cursor:
        cursor.execute("LOCK TABLE identity_scopereviewcoverage, identity_scopereviewfielddecision IN ACCESS EXCLUSIVE MODE")
    if any(apps.get_model("identity", name).objects.using(db.alias).exists()
           for name in ("ScopeReviewCoverage", "ScopeReviewFieldDecision")):
        raise RuntimeError("Scope review evidence exists; reversal refused")


class Migration(migrations.Migration):

    dependencies = [
        ('identity', '0012_field_review'),
    ]

    operations = [
        migrations.CreateModel(
            name='ScopeReviewCoverage',
            fields=[
                ('organization_id', models.UUIDField()),
                ('case_id', models.UUIDField()),
                ('document_id', models.UUIDField()),
                ('version_id', models.UUIDField()),
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('source_digest', models.CharField(max_length=64)),
                ('attempt_id', models.UUIDField()),
                ('attempt_revision', models.PositiveBigIntegerField()),
                ('result_digest', models.CharField(max_length=64)),
                ('family', models.CharField(max_length=24)),
                ('profile', models.CharField(max_length=32)),
                ('line', models.CharField(max_length=32)),
                ('actor_id', models.PositiveBigIntegerField()),
                ('membership_id', models.UUIDField()),
                ('membership_revision', models.PositiveBigIntegerField()),
                ('reviewer_person_id', models.UUIDField()),
                ('identity_revision', models.PositiveBigIntegerField()),
                ('maker_ref', models.UUIDField()),
                ('maker_revision', models.PositiveBigIntegerField()),
                ('provenance_revision', models.PositiveBigIntegerField()),
                ('right_ref', models.UUIDField()),
                ('rights_revision', models.PositiveBigIntegerField()),
                ('evidence_digest', models.CharField(max_length=64)),
                ('evidence_revision', models.PositiveBigIntegerField()),
                ('attestation_ref', models.CharField(max_length=48)),
                ('mapping_digest', models.CharField(max_length=64)),
                ('attestation_digest', models.CharField(max_length=64)),
                ('mapping_revision', models.PositiveBigIntegerField()),
                ('dependency_revision', models.PositiveBigIntegerField()),
                ('policy_revision', models.PositiveBigIntegerField()),
                ('hold_revision', models.PositiveBigIntegerField()),
                ('effective_at', models.DateTimeField()),
                ('expires_at', models.DateTimeField()),
                ('recorded_at', models.DateTimeField()),
            ],
            options={
                'constraints': [models.UniqueConstraint(fields=('version_id',), name='scope_review_one_per_version'), models.UniqueConstraint(fields=('organization_id', 'case_id', 'document_id', 'version_id', 'attempt_id', 'id'), name='scope_review_exact_decisions'), models.CheckConstraint(condition=models.Q(('expires_at__gt', models.F('effective_at'))), name='scope_review_validity')],
            },
        ),
        migrations.CreateModel(
            name='ScopeReviewFieldDecision',
            fields=[
                ('organization_id', models.UUIDField()),
                ('case_id', models.UUIDField()),
                ('document_id', models.UUIDField()),
                ('version_id', models.UUIDField()),
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('attempt_id', models.UUIDField()),
                ('candidate_id', models.PositiveBigIntegerField()),
                ('field_key', models.CharField(max_length=24)),
                ('selector', models.CharField(max_length=32)),
                ('evidence_ref', models.UUIDField()),
                ('evidence_revision', models.PositiveBigIntegerField()),
                ('confirmed_value', models.JSONField()),
                ('coverage', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='identity.scopereviewcoverage')),
            ],
            options={
                'constraints': [models.UniqueConstraint(fields=('coverage', 'field_key'), name='scope_review_distinct_fields'), models.UniqueConstraint(fields=('coverage', 'evidence_ref'), name='scope_review_distinct_evidence'), models.CheckConstraint(condition=models.Q(('field_key__in', ('item_description', 'quantity', 'uom'))), name='scope_review_required_field')],
            },
        ),
        migrations.RunSQL(
            """
            ALTER TABLE identity_fieldcandidate ADD CONSTRAINT scope_review_candidate_identity
                UNIQUE (organization_id, case_id, document_id, version_id, attempt_id, id, field_key);
            ALTER TABLE identity_scopereviewcoverage
                ADD CONSTRAINT scope_review_version_fk
                    FOREIGN KEY (organization_id, case_id, document_id, version_id, source_digest)
                    REFERENCES identity_documentversion (organization_id, case_id, document_id, id, digest),
                ADD CONSTRAINT scope_review_attempt_fk
                    FOREIGN KEY (organization_id, case_id, document_id, version_id, attempt_id)
                    REFERENCES identity_extractionattempt (organization_id, case_id, document_id, version_id, id),
                ADD CONSTRAINT scope_review_member_fk FOREIGN KEY (organization_id, membership_id, actor_id)
                    REFERENCES identity_membership (organization_id, id, user_id);
            ALTER TABLE identity_scopereviewfielddecision
                ADD CONSTRAINT scope_review_decision_parent_fk
                    FOREIGN KEY (organization_id, case_id, document_id, version_id, attempt_id, coverage_id)
                    REFERENCES identity_scopereviewcoverage (
                        organization_id, case_id, document_id, version_id, attempt_id, id),
                ADD CONSTRAINT scope_review_decision_candidate_fk
                    FOREIGN KEY (organization_id, case_id, document_id, version_id, attempt_id, candidate_id, field_key)
                    REFERENCES identity_fieldcandidate (
                        organization_id, case_id, document_id, version_id, attempt_id, id, field_key),
                ADD CONSTRAINT scope_review_decision_selector CHECK (selector = '/fields/' || field_key);

            CREATE FUNCTION verify_scope_review_complete() RETURNS trigger LANGUAGE plpgsql AS $$
            DECLARE
                decision_count integer;
            BEGIN
                -- The child CHECK and UNIQUE constraints make this count
                -- equivalent to one decision for each of the three fields.
                EXECUTE format('SELECT count(*) FROM %I.identity_scopereviewfielddecision WHERE coverage_id = $1',
                               TG_TABLE_SCHEMA) INTO decision_count USING NEW.id;
                IF decision_count <> 3 THEN
                    RAISE EXCEPTION USING ERRCODE = '23514', CONSTRAINT = 'scope_review_complete',
                        MESSAGE = 'Scope review requires three distinct field decisions';
                END IF;
                RETURN NULL;
            END;
            $$;
            CREATE CONSTRAINT TRIGGER scope_review_complete
                AFTER INSERT ON identity_scopereviewcoverage DEFERRABLE INITIALLY DEFERRED
                FOR EACH ROW EXECUTE FUNCTION verify_scope_review_complete();
            """,
            """
            DROP TRIGGER scope_review_complete ON identity_scopereviewcoverage;
            DROP FUNCTION verify_scope_review_complete();
            ALTER TABLE identity_scopereviewfielddecision DROP CONSTRAINT scope_review_decision_selector,
                DROP CONSTRAINT scope_review_decision_candidate_fk, DROP CONSTRAINT scope_review_decision_parent_fk;
            ALTER TABLE identity_scopereviewcoverage DROP CONSTRAINT scope_review_attempt_fk,
                DROP CONSTRAINT scope_review_version_fk, DROP CONSTRAINT scope_review_member_fk;
            ALTER TABLE identity_fieldcandidate DROP CONSTRAINT scope_review_candidate_identity;
            """,
        ),
        migrations.RunPython(migrations.RunPython.noop, refuse_populated_reversal),
    ]
