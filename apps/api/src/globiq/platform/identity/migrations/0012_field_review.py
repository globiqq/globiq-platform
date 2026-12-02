import django.db.models.deletion
import uuid
from django.db import migrations, models


def refuse_populated_reversal(apps, schema_editor):
    db = schema_editor.connection
    with db.cursor() as cursor:
        cursor.execute("LOCK TABLE identity_correctionproposal, identity_reviewevent IN ACCESS EXCLUSIVE MODE")
    if any(apps.get_model("identity", name).objects.using(db.alias).exists()
           for name in ("CorrectionProposal", "ReviewEvent")):
        raise RuntimeError("Review evidence exists; reversal refused")


class Migration(migrations.Migration):

    dependencies = [
        ('identity', '0011_extraction_jobs'),
    ]

    operations = [
        migrations.CreateModel(
            name='CorrectionProposal',
            fields=[
                ('organization_id', models.UUIDField()),
                ('case_id', models.UUIDField()),
                ('document_id', models.UUIDField()),
                ('version_id', models.UUIDField()),
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('source_digest', models.CharField(max_length=64)),
                ('attempt_id', models.UUIDField()),
                ('candidate_id', models.PositiveBigIntegerField()),
                ('actor_id', models.PositiveBigIntegerField()),
                ('membership_id', models.UUIDField()),
                ('evidence_ref', models.UUIDField()),
                ('evidence_digest', models.CharField(max_length=64)),
                ('maker_decision_ref', models.UUIDField()),
                ('maker_revision', models.PositiveBigIntegerField()),
                ('provenance_revision', models.PositiveBigIntegerField()),
                ('rights_revision', models.PositiveBigIntegerField()),
                ('hold_revision', models.PositiveBigIntegerField()),
                ('revision', models.PositiveBigIntegerField()),
                ('quantity', models.PositiveBigIntegerField()),
                ('recorded_at', models.DateTimeField()),
            ],
            options={
                'constraints': [models.UniqueConstraint(fields=('version_id', 'revision'), name='correction_version_revision'), models.UniqueConstraint(fields=('organization_id', 'case_id', 'document_id', 'version_id', 'attempt_id', 'candidate_id', 'evidence_ref', 'evidence_digest', 'quantity', 'id'), name='correction_exact_confirmation'), models.CheckConstraint(condition=models.Q(('quantity__gt', 0), ('revision__gt', 1)), name='correction_bounds')],
            },
        ),
        migrations.CreateModel(
            name='ReviewEvent',
            fields=[
                ('organization_id', models.UUIDField()),
                ('case_id', models.UUIDField()),
                ('document_id', models.UUIDField()),
                ('version_id', models.UUIDField()),
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('source_digest', models.CharField(max_length=64)),
                ('attempt_id', models.UUIDField()),
                ('candidate_id', models.PositiveBigIntegerField()),
                ('actor_id', models.PositiveBigIntegerField()),
                ('membership_id', models.UUIDField()),
                ('evidence_ref', models.UUIDField()),
                ('evidence_digest', models.CharField(max_length=64)),
                ('maker_decision_ref', models.UUIDField()),
                ('maker_revision', models.PositiveBigIntegerField()),
                ('provenance_revision', models.PositiveBigIntegerField()),
                ('rights_revision', models.PositiveBigIntegerField()),
                ('hold_revision', models.PositiveBigIntegerField()),
                ('revision', models.PositiveBigIntegerField()),
                ('quantity', models.PositiveBigIntegerField()),
                ('recorded_at', models.DateTimeField()),
                ('proposal', models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, to='identity.correctionproposal')),
            ],
            options={
                'constraints': [models.UniqueConstraint(fields=('version_id', 'revision'), name='review_event_version_revision'), models.CheckConstraint(condition=models.Q(('quantity__gt', 0), ('revision__gt', 1)), name='review_event_bounds')],
            },
        ),
        migrations.RunSQL(
            """
            ALTER TABLE identity_fieldcandidate ADD CONSTRAINT review_candidate_exact_scope
                UNIQUE (organization_id, case_id, document_id, version_id, attempt_id, id);
            ALTER TABLE identity_correctionproposal
                ADD CONSTRAINT correction_exact_version_fk
                    FOREIGN KEY (organization_id, case_id, document_id, version_id, source_digest)
                    REFERENCES identity_documentversion (organization_id, case_id, document_id, id, digest),
                ADD CONSTRAINT correction_exact_candidate_fk
                    FOREIGN KEY (organization_id, case_id, document_id, version_id, attempt_id, candidate_id)
                    REFERENCES identity_fieldcandidate (organization_id, case_id, document_id, version_id, attempt_id, id),
                ADD CONSTRAINT correction_actor_fk FOREIGN KEY (organization_id, membership_id, actor_id)
                    REFERENCES identity_membership (organization_id, id, user_id);
            ALTER TABLE identity_reviewevent
                ADD CONSTRAINT review_exact_version_fk
                    FOREIGN KEY (organization_id, case_id, document_id, version_id, source_digest)
                    REFERENCES identity_documentversion (organization_id, case_id, document_id, id, digest),
                ADD CONSTRAINT review_exact_proposal_fk FOREIGN KEY (
                    organization_id, case_id, document_id, version_id, attempt_id, candidate_id,
                    evidence_ref, evidence_digest, quantity, proposal_id)
                    REFERENCES identity_correctionproposal (
                    organization_id, case_id, document_id, version_id, attempt_id, candidate_id,
                    evidence_ref, evidence_digest, quantity, id),
                ADD CONSTRAINT review_actor_fk FOREIGN KEY (organization_id, membership_id, actor_id)
                    REFERENCES identity_membership (organization_id, id, user_id);
            """,
            """
            ALTER TABLE identity_reviewevent DROP CONSTRAINT review_exact_version_fk,
                DROP CONSTRAINT review_exact_proposal_fk, DROP CONSTRAINT review_actor_fk;
            ALTER TABLE identity_correctionproposal DROP CONSTRAINT correction_exact_version_fk,
                DROP CONSTRAINT correction_exact_candidate_fk, DROP CONSTRAINT correction_actor_fk;
            ALTER TABLE identity_fieldcandidate DROP CONSTRAINT review_candidate_exact_scope;
            """,
        ),
        migrations.RunPython(migrations.RunPython.noop, refuse_populated_reversal),
    ]
