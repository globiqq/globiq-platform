"""Email sign-in: the credential table, the attempt counters, the session binding and new event names.

Nothing is backfilled. An address that is already stored was never verified, so no account is
moved here (AC-001-17): `manage.py email_accounts` reports the accounts and enrolls verified ones.
A grant from before this migration has no binding and is no longer a valid session.

Reversal guard. The guard is the last operation, so on reversal it runs first. It refuses when a
credential exists, because dropping the table would lose which address was verified for whom, and
when an event has a name that the old column cannot hold. Attempt rows age out in 15 minutes and
bindings end with their session, so neither blocks a reversal.
"""
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import django.db.models.functions.text


def refuse_populated_reversal(apps, schema_editor):
    with schema_editor.connection.cursor() as cursor:
        cursor.execute("LOCK TABLE identity_emailcredential, identity_securityevent IN ACCESS EXCLUSIVE MODE")
        cursor.execute("SELECT EXISTS(SELECT 1 FROM identity_emailcredential) "
                       "OR EXISTS(SELECT 1 FROM identity_securityevent WHERE length(action) > 6)")
        if cursor.fetchone()[0]:
            raise RuntimeError("Email sign-in evidence exists; reversal refused")


class Migration(migrations.Migration):
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("identity", "0017_extraction_partial_result"),
    ]
    operations = [
        migrations.AddField(
            model_name="sessiongrant", name="binding",
            field=models.CharField(max_length=43, null=True, unique=True),
        ),
        migrations.AlterField(
            model_name="securityevent", name="action",
            field=models.CharField(choices=[
                ("LOGIN", "Login"), ("SIGN_OUT", "Sign Out"), ("LOGOUT", "Logout"), ("LOCK", "Lock"),
                ("UNLOCK", "Unlock"), ("REVOKE", "Revoke"), ("EMAIL_VERIFIED", "Email Verified"),
                ("EMAIL_CHANGED", "Email Changed"),
            ], max_length=14),
        ),
        migrations.CreateModel(
            name="SignInFailure",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("email_hash", models.CharField(max_length=64)),
                ("source_hash", models.CharField(max_length=64)),
                ("occurred_at", models.DateTimeField()),
            ],
            options={"indexes": [
                models.Index(fields=["email_hash", "-occurred_at"], name="identity_failure_email_idx"),
                models.Index(fields=["source_hash", "-occurred_at"], name="identity_failure_source_idx"),
            ]},
        ),
        migrations.CreateModel(
            name="EmailCredential",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("email_key", models.CharField(max_length=254, unique=True)),
                ("state", models.CharField(choices=[
                    ("PENDING", "Pending"), ("VERIFIED", "Verified"), ("RETIRED", "Retired"),
                ], max_length=8)),
                ("created_at", models.DateTimeField()),
                ("verified_at", models.DateTimeField(null=True)),
                ("prior_verification", models.DateTimeField(null=True)),
                ("intent_digest", models.CharField(max_length=64, null=True, unique=True)),
                ("intent_expires_at", models.DateTimeField(null=True)),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to=settings.AUTH_USER_MODEL)),
            ],
            options={"constraints": [
                models.UniqueConstraint(condition=models.Q(state="VERIFIED"), fields=("user",),
                                        name="identity_one_verified_email"),
                models.UniqueConstraint(condition=models.Q(state="PENDING"), fields=("user",),
                                        name="identity_one_pending_email"),
                models.CheckConstraint(
                    condition=models.Q(email_key=django.db.models.functions.text.Lower("email_key")),
                    name="identity_email_key_canonical",
                ),
                models.CheckConstraint(
                    condition=(
                        models.Q(state="PENDING", verified_at__isnull=True,
                                 intent_digest__isnull=False, intent_expires_at__isnull=False)
                        | models.Q(state__in=("VERIFIED", "RETIRED"), verified_at__isnull=False,
                                   intent_digest__isnull=True, intent_expires_at__isnull=True)
                    ),
                    name="identity_email_state_shape",
                ),
            ]},
        ),
        migrations.RunPython(migrations.RunPython.noop, refuse_populated_reversal),
    ]
