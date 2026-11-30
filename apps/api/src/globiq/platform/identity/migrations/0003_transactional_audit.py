import django.db.models.deletion
import uuid
from django.conf import settings
from django.db import migrations, models


def refuse_populated_reversal(apps, schema_editor):
    evidence = [
        apps.get_model("identity", "AuditDecisionRecord"),
        apps.get_model("identity", "CommittedIntent"),
    ]
    connection = schema_editor.connection
    tables = ", ".join(schema_editor.quote_name(model._meta.db_table) for model in evidence)
    # Hold both tables through reversal so an insert cannot race the check.
    with connection.cursor() as cursor:
        cursor.execute(f"LOCK TABLE {tables} IN ACCESS EXCLUSIVE MODE")
    if any(model.objects.using(connection.alias).exists() for model in evidence):
        raise RuntimeError("Protected audit evidence exists; reversal refused")


class Migration(migrations.Migration):

    dependencies = [
        ('identity', '0002_organization_membership'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='AuditDecisionRecord',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('operation', models.CharField(max_length=48)),
                ('purpose', models.CharField(max_length=48)),
                ('resource_id', models.UUIDField()),
                ('resource_revision', models.PositiveBigIntegerField()),
                ('decision', models.CharField(max_length=12)),
                ('policy_revision', models.PositiveBigIntegerField()),
                ('membership_revision', models.PositiveBigIntegerField()),
                ('before_revision', models.PositiveBigIntegerField()),
                ('after_revision', models.PositiveBigIntegerField()),
                ('correlation_id', models.UUIDField()),
                ('recorded_at', models.DateTimeField(auto_now_add=True)),
                ('actor', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to=settings.AUTH_USER_MODEL)),
                ('membership', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='identity.membership')),
                ('organization', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='identity.organization')),
            ],
        ),
        migrations.CreateModel(
            name='CommittedIntent',
            fields=[
                ('audit', models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, primary_key=True, serialize=False, to='identity.auditdecisionrecord')),
                ('key_digest', models.CharField(max_length=64)),
                ('payload_digest', models.CharField(max_length=64)),
                ('effect_id', models.UUIDField()),
                ('actor', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to=settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.AddConstraint(
            model_name='auditdecisionrecord',
            constraint=models.CheckConstraint(condition=models.Q(('decision', 'APPLIED')), name='audit_applied_only'),
        ),
        migrations.AddConstraint(
            model_name='committedintent',
            constraint=models.UniqueConstraint(fields=('actor', 'key_digest'), name='committed_intent_actor_key_unique'),
        ),
        migrations.RunPython(migrations.RunPython.noop, refuse_populated_reversal),
    ]
