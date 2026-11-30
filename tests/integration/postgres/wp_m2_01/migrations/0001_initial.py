from django.db import migrations, models
from django.db.models import deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel("Organization", [
            ("id", models.CharField(max_length=20, primary_key=True, serialize=False)),
        ]),
        migrations.CreateModel("Document", [
            ("id", models.CharField(max_length=20, primary_key=True, serialize=False)),
            ("org", models.ForeignKey(on_delete=deletion.PROTECT, to="wp_m2_01.organization")),
        ]),
        migrations.CreateModel("Version", [
            ("id", models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("document_id", models.CharField(max_length=20)),
            ("number", models.PositiveIntegerField()),
            ("payload", models.TextField()),
            ("org", models.ForeignKey(on_delete=deletion.PROTECT, to="wp_m2_01.organization")),
        ]),
        migrations.CreateModel("Membership", [
            ("id", models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("member", models.CharField(max_length=20)),
            ("status", models.CharField(max_length=10)),
            ("org", models.ForeignKey(on_delete=deletion.PROTECT, to="wp_m2_01.organization")),
        ]),
        migrations.AddConstraint("document", models.UniqueConstraint(
            fields=["org", "id"], name="wp_m2_01_document_tenant_key",
        )),
        migrations.AddConstraint("version", models.UniqueConstraint(
            fields=["document_id", "number"], name="wp_m2_01_version_key",
        )),
        migrations.RunSQL(
            "ALTER TABLE wp_m2_01_version ADD CONSTRAINT wp_m2_01_version_document_tenant_fk "
            "FOREIGN KEY (org_id, document_id) REFERENCES wp_m2_01_document (org_id, id) "
            "DEFERRABLE INITIALLY DEFERRED",
            "ALTER TABLE wp_m2_01_version DROP CONSTRAINT wp_m2_01_version_document_tenant_fk",
        ),
    ]
