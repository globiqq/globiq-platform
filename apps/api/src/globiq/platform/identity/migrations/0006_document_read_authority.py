from django.db import migrations, models


def refuse_populated_reversal(apps, schema_editor):
    db = schema_editor.connection
    with db.cursor() as cursor:
        cursor.execute("LOCK TABLE identity_documentreadgrant IN ACCESS EXCLUSIVE MODE")
    if apps.get_model("identity", "DocumentReadGrant").objects.using(db.alias).exists():
        raise RuntimeError("Document read authority evidence exists; reversal refused")


class Migration(migrations.Migration):

    dependencies = [
        ('identity', '0005_document_intake'),
    ]

    operations = [
        migrations.CreateModel(
            name='DocumentReadGrant',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('organization_id', models.UUIDField()),
                ('case_id', models.UUIDField()),
                ('document_id', models.UUIDField()),
                ('version_id', models.UUIDField()),
                ('membership_id', models.UUIDField()),
                ('role', models.CharField(max_length=12)),
                ('action', models.CharField(max_length=20)),
                ('purpose', models.CharField(max_length=32)),
                ('byte_scope', models.CharField(max_length=16)),
                ('fixture_id', models.CharField(max_length=8)),
                ('digest', models.CharField(max_length=64)),
                ('issuer', models.CharField(max_length=40)),
                ('evidence', models.CharField(max_length=32)),
                ('effective_at', models.DateTimeField()),
                ('expires_at', models.DateTimeField()),
                ('revision', models.PositiveBigIntegerField()),
                ('revoked', models.BooleanField()),
                ('signature', models.CharField(max_length=64)),
            ],
        ),
        migrations.AddConstraint(
            model_name='documentversion',
            constraint=models.UniqueConstraint(fields=('organization_id', 'case_id', 'document', 'id'), name='document_version_exact_scope'),
        ),
        migrations.AddIndex(
            model_name='documentreadgrant',
            index=models.Index(fields=['organization_id', 'version_id', 'membership_id', '-revision'], name='doc_read_latest_scope'),
        ),
        migrations.AddConstraint(
            model_name='documentreadgrant',
            constraint=models.UniqueConstraint(fields=('organization_id', 'revision'), name='doc_read_tenant_revision'),
        ),
        migrations.AddConstraint(
            model_name='documentreadgrant',
            constraint=models.CheckConstraint(condition=models.Q(('expires_at__gt', models.F('effective_at')), ('revision__gte', 1)), name='doc_read_validity'),
        ),
        migrations.AddConstraint(
            model_name='documentreadgrant',
            constraint=models.CheckConstraint(condition=models.Q(('action', 'document:read'), ('byte_scope', 'FULL_FIXTURE'), ('purpose', 'internal_synthetic_read'), ('role__in', ('CONTRIBUTOR', 'REVIEWER'))), name='doc_read_fixed_scope'),
        ),
        migrations.RunSQL(
            """ALTER TABLE identity_documentreadgrant ADD CONSTRAINT doc_read_version_scope_fk
            FOREIGN KEY (organization_id, case_id, document_id, version_id)
            REFERENCES identity_documentversion (organization_id, case_id, document_id, id)""",
            "ALTER TABLE identity_documentreadgrant DROP CONSTRAINT doc_read_version_scope_fk",
        ),
        migrations.RunPython(migrations.RunPython.noop, refuse_populated_reversal),
    ]
