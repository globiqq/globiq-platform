"""Add Finding history and preserve it when reversing migrations."""

import uuid

from django.db import migrations, models
import django.db.models.deletion


def protect_history(apps, schema_editor):
    with schema_editor.connection.cursor() as cursor:
        cursor.execute("LOCK TABLE identity_finding IN ACCESS EXCLUSIVE MODE")
        cursor.execute("SELECT EXISTS(SELECT 1 FROM identity_finding)")
        if cursor.fetchone()[0]:
            raise RuntimeError("Finding history exists; reversal refused")


class Migration(migrations.Migration):
    dependencies = [("identity", "0015_comparison_run")]

    operations = [
        migrations.CreateModel(
            name="Finding",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("field", models.CharField(default="quantity", max_length=8)),
                ("disposition", models.CharField(default="OPEN", max_length=4)),
                ("revision", models.PositiveBigIntegerField(default=1)),
                ("actor_id", models.PositiveBigIntegerField()),
                ("person_id", models.UUIDField()),
                ("identity_revision", models.PositiveBigIntegerField()),
                ("membership_id", models.UUIDField()),
                ("membership_revision", models.PositiveBigIntegerField()),
                ("grant_ref", models.UUIDField()),
                ("grant_revision", models.PositiveBigIntegerField()),
                ("recorded_at", models.DateTimeField(auto_now_add=True)),
                ("run", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to="identity.comparisonrun")),
            ],
            options={"constraints": [
                models.UniqueConstraint(fields=("run", "field"), name="finding_run_field_unique"),
                models.CheckConstraint(condition=models.Q(field="quantity", disposition="OPEN"),
                                       name="finding_open_quantity_only"),
                models.CheckConstraint(condition=models.Q(revision__gte=1, actor_id__gte=1, identity_revision__gte=1,
                                                          membership_revision__gte=1, grant_revision__gte=1),
                                       name="finding_revisions_positive"),
            ]},
        ),
        migrations.RunPython(migrations.RunPython.noop, protect_history),
    ]
