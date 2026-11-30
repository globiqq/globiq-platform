from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("wp_m2_01", "0001_initial")]
    operations = [
        migrations.AddConstraint("membership", models.UniqueConstraint(
            fields=["member"], condition=models.Q(status="ACTIVE"),
            name="wp_m2_01_one_active_membership",
        )),
        migrations.RunSQL(
            [
                """CREATE FUNCTION wp_m2_01_reject_original_overwrite() RETURNS trigger
                LANGUAGE plpgsql AS $$
                BEGIN
                    IF NEW.payload IS DISTINCT FROM OLD.payload THEN
                        RAISE EXCEPTION 'Original version payload is immutable'
                            USING ERRCODE = '23514', CONSTRAINT = 'wp_m2_01_original_immutable';
                    END IF;
                    RETURN NEW;
                END;
                $$""",
                """CREATE TRIGGER wp_m2_01_original_immutable
                BEFORE UPDATE ON wp_m2_01_version FOR EACH ROW
                EXECUTE FUNCTION wp_m2_01_reject_original_overwrite()""",
            ],
            [
                "DROP TRIGGER wp_m2_01_original_immutable ON wp_m2_01_version",
                "DROP FUNCTION wp_m2_01_reject_original_overwrite()",
            ],
        ),
    ]
