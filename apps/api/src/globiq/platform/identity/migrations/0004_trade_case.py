import django.db.models.deletion
import uuid
from django.db import migrations, models


def refuse_populated_reversal(apps, schema_editor):
    db = schema_editor.connection
    with db.cursor() as cursor:
        cursor.execute("LOCK TABLE identity_casegrant, identity_tradecase IN ACCESS EXCLUSIVE MODE")
    if any(apps.get_model("identity", name).objects.using(db.alias).exists()
           for name in ("CaseGrant", "TradeCase")):
        raise RuntimeError("Case state or authority evidence exists; reversal refused")


class Migration(migrations.Migration):

    dependencies = [
        ('identity', '0003_transactional_audit'),
    ]

    operations = [
        migrations.CreateModel(
            name='CaseGrant',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('case_id', models.UUIDField(null=True)),
                ('recipient_id', models.UUIDField(null=True)),
                ('audience', models.CharField(max_length=12)),
                ('action', models.CharField(max_length=12)),
                ('purpose', models.CharField(max_length=32)),
                ('fields', models.CharField(max_length=24)),
                ('issuer', models.CharField(max_length=40)),
                ('evidence', models.CharField(max_length=64)),
                ('effective_at', models.DateTimeField()),
                ('expires_at', models.DateTimeField()),
                ('revoked', models.BooleanField()),
                ('revision', models.PositiveBigIntegerField()),
                ('signature', models.CharField(max_length=64)),
                ('organization', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='identity.organization')),
            ],
            options={
                'indexes': [models.Index(fields=['organization', 'action', 'audience', 'recipient_id', 'case_id', '-revision'], name='case_grant_current_scope')],
                'constraints': [models.UniqueConstraint(fields=('organization', 'revision'), name='case_grant_tenant_revision'), models.CheckConstraint(condition=models.Q(('expires_at__gt', models.F('effective_at')), ('revision__gte', 1)), name='case_grant_valid_lifetime'), models.CheckConstraint(condition=models.Q(models.Q(('action', 'case:create'), ('audience', 'MEMBERSHIP'), ('case_id__isnull', True), ('fields', ''), ('recipient_id__isnull', False)), models.Q(('action', 'case:read'), ('audience', 'MEMBERSHIP'), ('case_id__isnull', False), ('fields', 'case_id,title'), ('recipient_id__isnull', False)), models.Q(('action', 'case:read'), ('audience', 'REVIEWER'), ('case_id__isnull', False), ('fields', 'case_id,title'), ('recipient_id__isnull', True)), _connector='OR'), name='case_grant_valid_scope')],
            },
        ),
        migrations.CreateModel(
            name='TradeCase',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('title', models.CharField(max_length=80)),
                ('revision', models.PositiveBigIntegerField(default=1)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('organization', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='identity.organization')),
            ],
            options={
                'constraints': [models.UniqueConstraint(fields=('organization', 'id'), name='trade_case_tenant_identity'), models.CheckConstraint(condition=models.Q(('revision__gte', 1)), name='trade_case_valid_revision')],
            },
        ),
        migrations.RunSQL(
            """ALTER TABLE identity_casegrant ADD CONSTRAINT case_grant_case_tenant_fk
            FOREIGN KEY (organization_id, case_id) REFERENCES identity_tradecase (organization_id,id)""",
            "ALTER TABLE identity_casegrant DROP CONSTRAINT case_grant_case_tenant_fk",
        ),
        migrations.RunPython(migrations.RunPython.noop, refuse_populated_reversal),
    ]
