"""Allow one more terminal pair on an extraction attempt: FAILED, VERIFIED, PARTIAL_RESULT.

The lifecycle constraint is dropped and recreated in this one migration (one transaction, so the table is never
without it). It keeps its name and its three existing branches unchanged and adds one pair. No code path writes the
new pair yet.

Reversal guard. The guard is the last operation, so on reversal it runs first, before the new constraint is dropped
and the old one is added back. It locks the attempt table and refuses only when a PARTIAL_RESULT row exists, because
that is the only row the old constraint would reject. It does not refuse on every populated table, unlike the guards of
0008 and 0016, which protect tables that their own migration created. Here the table is older than this migration and
holds attempts in every deployment where it matters (the product runners reverse past 0017 with populated attempts), and
every such attempt already satisfies the old constraint. Refusing them would block a reversal that loses nothing.
"""

from django.db import migrations, models


def protect_partial_results(apps, schema_editor):
    with schema_editor.connection.cursor() as cursor:
        cursor.execute("LOCK TABLE identity_extractionattempt IN ACCESS EXCLUSIVE MODE")
        cursor.execute("SELECT EXISTS(SELECT 1 FROM identity_extractionattempt WHERE failure_code = 'PARTIAL_RESULT')")
        if cursor.fetchone()[0]:
            raise RuntimeError("Partial extraction results exist; reversal refused")


class Migration(migrations.Migration):
    dependencies = [("identity", "0016_finding")]

    operations = [
        migrations.RemoveConstraint(model_name="extractionattempt", name="extract_attempt_lifecycle"),
        migrations.AddConstraint(
            model_name="extractionattempt",
            constraint=models.CheckConstraint(condition=(
                models.Q(state="REQUESTED", revision=1, source_state="UNCHECKED", failure_code="",
                         result_grant__isnull=True, result_digest="")
                | (models.Q(state="COMPLETED", revision=2, source_state="VERIFIED", failure_code="",
                            result_grant__isnull=False) & ~models.Q(result_digest=""))
                | (models.Q(state="FAILED", revision=2, result_grant__isnull=False, result_digest="") & (
                    models.Q(source_state="UNAVAILABLE", failure_code="SOURCE_UNAVAILABLE")
                    | models.Q(source_state="VERIFIED", failure_code="INVALID_RESULT")
                    | models.Q(source_state="VERIFIED", failure_code="PARTIAL_RESULT")
                ))
            ), name="extract_attempt_lifecycle"),
        ),
        migrations.RunPython(migrations.RunPython.noop, protect_partial_results),
    ]
