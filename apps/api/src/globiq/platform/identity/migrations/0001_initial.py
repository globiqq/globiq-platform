import uuid

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(
            name="Person",
            fields=[("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False))],
        ),
        migrations.CreateModel(
            name="AccountSecurity",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("locked", models.BooleanField(default=False)),
                ("evidence", models.CharField(choices=[("UNKNOWN", "Unknown"), ("QUALIFIED", "Qualified"), ("CONFLICT", "Conflict")], default="UNKNOWN", max_length=9)),
                ("person", models.ForeignKey(null=True, on_delete=django.db.models.deletion.PROTECT, to="identity.person")),
                ("user", models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, to=settings.AUTH_USER_MODEL)),
            ],
            options={"constraints": [models.CheckConstraint(
                condition=models.Q(evidence="QUALIFIED", person__isnull=False) | models.Q(evidence__in=("UNKNOWN", "CONFLICT"), person__isnull=True),
                name="identity_person_requires_qualified_evidence",
            )]},
        ),
        migrations.CreateModel(
            name="SessionGrant",
            fields=[
                ("digest", models.CharField(max_length=64, primary_key=True, serialize=False)),
                ("issued_at", models.DateTimeField()),
                ("expires_at", models.DateTimeField()),
                ("revoked_at", models.DateTimeField(null=True)),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to=settings.AUTH_USER_MODEL)),
            ],
            options={"indexes": [models.Index(fields=["user", "revoked_at"], name="identity_user_revoked_idx")]},
        ),
        migrations.CreateModel(
            name="SecurityEvent",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("action", models.CharField(choices=[("LOGIN", "Login"), ("LOGOUT", "Logout"), ("LOCK", "Lock"), ("UNLOCK", "Unlock"), ("REVOKE", "Revoke")], max_length=6)),
                ("occurred_at", models.DateTimeField()),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to=settings.AUTH_USER_MODEL)),
            ],
        ),
    ]
