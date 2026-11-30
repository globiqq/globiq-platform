import django.db.models.deletion
import uuid
from django.db import migrations, models


def refuse_populated_reversal(apps, schema_editor):
    db = schema_editor.connection
    with db.cursor() as cursor:
        cursor.execute("""LOCK TABLE identity_documentgrant, identity_documentversion,
                          identity_uploadintent, identity_document IN ACCESS EXCLUSIVE MODE""")
    records = ("DocumentGrant", "DocumentVersion", "UploadIntent", "Document")
    if any(apps.get_model("identity", name).objects.using(db.alias).exists() for name in records):
        raise RuntimeError("Document intake or authority evidence exists; reversal refused")


def scoped_fk(name, child, parent, fields, target):
    return migrations.RunSQL(
        f"ALTER TABLE identity_{child} ADD CONSTRAINT {name} FOREIGN KEY ({fields}) "
        f"REFERENCES identity_{parent} ({target})",
        f"ALTER TABLE identity_{child} DROP CONSTRAINT {name}",
    )


class Migration(migrations.Migration):

    dependencies = [
        ('identity', '0004_trade_case'),
    ]

    operations = [
        migrations.CreateModel(
            name='Document',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('organization_id', models.UUIDField()),
                ('case_id', models.UUIDField()),
                ('family', models.CharField(choices=[('COMMERCIAL_INVOICE', 'Invoice'), ('PACKING_LIST', 'Packing')], max_length=24)),
            ],
            options={
                'constraints': [models.UniqueConstraint(fields=('organization_id', 'case_id', 'id'), name='document_tenant_case_identity'), models.CheckConstraint(condition=models.Q(('family__in', ['COMMERCIAL_INVOICE', 'PACKING_LIST'])), name='document_allowed_family')],
            },
        ),
        migrations.CreateModel(
            name='DocumentGrant',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('organization_id', models.UUIDField()),
                ('case_id', models.UUIDField()),
                ('membership_id', models.UUIDField()),
                ('action', models.CharField(max_length=20)),
                ('purpose', models.CharField(max_length=32)),
                ('fixture_id', models.CharField(max_length=8)),
                ('digest', models.CharField(max_length=64)),
                ('issuer', models.CharField(max_length=40)),
                ('effective_at', models.DateTimeField()),
                ('expires_at', models.DateTimeField()),
                ('revision', models.PositiveBigIntegerField()),
                ('revoked', models.BooleanField()),
                ('signature', models.CharField(max_length=64)),
            ],
            options={
                'indexes': [models.Index(fields=['organization_id', 'case_id', 'membership_id', 'action', 'fixture_id', '-revision'], name='document_grant_latest_scope')],
                'constraints': [models.UniqueConstraint(fields=('organization_id', 'revision'), name='document_grant_tenant_revision'), models.CheckConstraint(condition=models.Q(('expires_at__gt', models.F('effective_at')), ('revision__gte', 1)), name='document_grant_validity'), models.CheckConstraint(condition=models.Q(('action__in', ('document:upload', 'document:store', 'document:commit'))), name='document_grant_supported_action')],
            },
        ),
        migrations.CreateModel(
            name='UploadIntent',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('organization_id', models.UUIDField()),
                ('case_id', models.UUIDField()),
                ('membership_id', models.UUIDField()),
                ('actor_id', models.PositiveBigIntegerField()),
                ('membership_revision', models.PositiveBigIntegerField()),
                ('case_revision', models.PositiveBigIntegerField()),
                ('case_grant_revision', models.PositiveBigIntegerField()),
                ('document_id', models.UUIDField(null=True)),
                ('new_document_id', models.UUIDField(default=uuid.uuid4, editable=False)),
                ('version_id', models.UUIDField(default=uuid.uuid4, editable=False, unique=True)),
                ('expected_version', models.PositiveBigIntegerField()),
                ('family', models.CharField(choices=[('COMMERCIAL_INVOICE', 'Invoice'), ('PACKING_LIST', 'Packing')], max_length=24)),
                ('fixture_id', models.CharField(max_length=8)),
                ('digest', models.CharField(max_length=64)),
                ('byte_count', models.PositiveIntegerField()),
                ('upload_revision', models.PositiveBigIntegerField()),
                ('store_revision', models.PositiveBigIntegerField()),
                ('expires_at', models.DateTimeField()),
            ],
            options={
                'constraints': [models.UniqueConstraint(fields=('organization_id', 'case_id', 'id', 'version_id'), name='upload_tenant_case_identity'), models.CheckConstraint(condition=models.Q(models.Q(('document_id__isnull', True), ('expected_version', 0)), models.Q(('document_id__isnull', False), ('expected_version__gte', 1)), _connector='OR'), name='upload_target_revision')],
            },
        ),
        migrations.CreateModel(
            name='DocumentVersion',
            fields=[
                ('id', models.UUIDField(editable=False, primary_key=True, serialize=False)),
                ('organization_id', models.UUIDField()),
                ('case_id', models.UUIDField()),
                ('number', models.PositiveBigIntegerField()),
                ('fixture_id', models.CharField(max_length=8)),
                ('digest', models.CharField(max_length=64)),
                ('byte_count', models.PositiveIntegerField()),
                ('maker_actor_id', models.PositiveBigIntegerField()),
                ('maker_membership_id', models.UUIDField()),
                ('commit_revision', models.PositiveBigIntegerField()),
                ('committed_at', models.DateTimeField(auto_now_add=True)),
                ('document', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='identity.document')),
                ('intent', models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, to='identity.uploadintent')),
            ],
            options={
                'constraints': [models.UniqueConstraint(fields=('document', 'number'), name='document_version_number'), models.CheckConstraint(condition=models.Q(('number__gte', 1)), name='document_positive_version')],
            },
        ),
        scoped_fk("document_case_scope_fk", "document", "tradecase", "organization_id, case_id", "organization_id, id"),
        scoped_fk("document_grant_case_scope_fk", "documentgrant", "tradecase",
                  "organization_id, case_id", "organization_id, id"),
        scoped_fk("upload_case_scope_fk", "uploadintent", "tradecase", "organization_id, case_id", "organization_id, id"),
        scoped_fk("upload_document_scope_fk", "uploadintent", "document",
                  "organization_id, case_id, document_id", "organization_id, case_id, id"),
        scoped_fk("version_document_scope_fk", "documentversion", "document",
                  "organization_id, case_id, document_id", "organization_id, case_id, id"),
        scoped_fk("version_intent_scope_fk", "documentversion", "uploadintent",
                  "organization_id, case_id, intent_id, id", "organization_id, case_id, id, version_id"),
        migrations.RunPython(migrations.RunPython.noop, refuse_populated_reversal),
    ]
