"""Kept authorization evidence of IC-EP04-072: the versions, the evidence, the refusal signal.

Existing effects get no evidence: what authorized them was not kept, and it is not invented here. Each
existing membership gets one version that starts now, so an effect after this migration can name it.
Existing audit records and receipts are not touched.

Reversal guard. The guard is the last operation, so on reversal it runs first. It refuses when evidence
exists. Versions without evidence support nothing, and refusal signals age out in 30 days.
"""
import uuid

from django.db import migrations, models
import django.db.models.deletion

# Revision 1 of the operations that the product binds: the approved obligations of the contract.
# A later change of an obligation is a new migration with the next revision, never an edit here.
POLICIES = (
    ("case.create", "O09", "OPERATIONAL_ROLE", "TRADE_OPERATION"),
    ("document.upload", "O12", "OPERATIONAL_ROLE", "DOCUMENT_PROCESSING"),
    ("document.version.commit", "O13", "OPERATIONAL_ROLE", "DOCUMENT_PROCESSING"),
    ("provenance.amendment.submit", "O31", "OPERATIONAL_ROLE", "DOCUMENT_PROCESSING"),
    ("extraction.request", "O16", "OPERATIONAL_ROLE", "DOCUMENT_PROCESSING"),
    ("correction.propose", "O20", "OPERATIONAL_ROLE", "TRADE_OPERATION"),
    ("comparison.request", "O23", "OPERATIONAL_ROLE", "TRADE_OPERATION"),
    ("comparison.recheck", "O24", "OPERATIONAL_ROLE", "TRADE_OPERATION"),
    ("review.field.decide", "O21", "OPERATIONAL_ROLE", "INDEPENDENT_REVIEW"),
    ("review.link.confirm", "O22", "OPERATIONAL_ROLE", "INDEPENDENT_REVIEW"),
    ("membership.invite", "O02", "ADMIN_GRANT", "MEMBERSHIP_ADMINISTRATION"),
    ("membership.role.change", "O04", "ADMIN_GRANT", "MEMBERSHIP_ADMINISTRATION"),
    ("membership.suspend", "O05", "ADMIN_GRANT", "MEMBERSHIP_ADMINISTRATION"),
    ("membership.remove", "O05", "ADMIN_GRANT", "MEMBERSHIP_ADMINISTRATION"),
)

HISTORY = """
CREATE FUNCTION refuse_authorization_history_change() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION USING ERRCODE = '42501', MESSAGE = 'Authorization history is append-only';
END $$;
CREATE TRIGGER policy_version_history BEFORE UPDATE OR DELETE ON identity_policyversion
    FOR EACH ROW EXECUTE FUNCTION refuse_authorization_history_change();
CREATE TRIGGER membership_version_history BEFORE UPDATE OR DELETE ON identity_membershipversion
    FOR EACH ROW EXECUTE FUNCTION refuse_authorization_history_change();
CREATE TRIGGER rights_version_history BEFORE UPDATE OR DELETE ON identity_rightsversion
    FOR EACH ROW EXECUTE FUNCTION refuse_authorization_history_change();
CREATE TRIGGER authorization_evidence_history BEFORE UPDATE OR DELETE ON identity_authorizationevidence
    FOR EACH ROW EXECUTE FUNCTION refuse_authorization_history_change();
"""

HISTORY_REVERSE = """
DROP TRIGGER policy_version_history ON identity_policyversion;
DROP TRIGGER membership_version_history ON identity_membershipversion;
DROP TRIGGER rights_version_history ON identity_rightsversion;
DROP TRIGGER authorization_evidence_history ON identity_authorizationevidence;
DROP FUNCTION refuse_authorization_history_change();
"""

# The function runs as its owner, so the application needs no right to write a version, and has none.
# The trigger of the grant table also sees a membership that is only read here.
VERSIONS = """
CREATE SEQUENCE identity_membershipversion_sequence;
CREATE FUNCTION keep_membership_version() RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER AS $$
DECLARE
    member identity_membership;
BEGIN
    IF TG_TABLE_NAME = 'identity_admingrant' THEN
        IF TG_OP = 'DELETE' THEN
            SELECT * INTO member FROM identity_membership WHERE id = OLD.membership_id;
        ELSE
            SELECT * INTO member FROM identity_membership WHERE id = NEW.membership_id;
        END IF;
        IF NOT FOUND THEN
            RAISE EXCEPTION USING ERRCODE = '42501', MESSAGE = 'The membership of this grant cannot be kept';
        END IF;
    ELSE
        member := NEW;
    END IF;
    INSERT INTO identity_membershipversion
        (id, sequence, membership_id, organization_id, user_id, revision, role, status, admin_grant, effective_from)
    VALUES (gen_random_uuid(), nextval('identity_membershipversion_sequence'), member.id, member.organization_id,
            member.user_id, member.revision, member.role, member.status,
            EXISTS (SELECT 1 FROM identity_admingrant g WHERE g.membership_id = member.id AND g.revoked_at IS NULL),
            clock_timestamp());
    RETURN NULL;
END $$;
REVOKE ALL ON FUNCTION keep_membership_version() FROM PUBLIC;
DO $$ BEGIN
    EXECUTE format('ALTER FUNCTION keep_membership_version() SET search_path = pg_catalog, %I, pg_temp',
                   current_schema());
END $$;
INSERT INTO identity_membershipversion
    (id, sequence, membership_id, organization_id, user_id, revision, role, status, admin_grant, effective_from)
SELECT gen_random_uuid(), nextval('identity_membershipversion_sequence'), m.id, m.organization_id, m.user_id,
       m.revision, m.role, m.status,
       EXISTS (SELECT 1 FROM identity_admingrant g WHERE g.membership_id = m.id AND g.revoked_at IS NULL),
       clock_timestamp()
FROM identity_membership m;
CREATE TRIGGER membership_version_created AFTER INSERT ON identity_membership
    FOR EACH ROW EXECUTE FUNCTION keep_membership_version();
CREATE TRIGGER membership_version_changed AFTER UPDATE ON identity_membership
    FOR EACH ROW WHEN (OLD.* IS DISTINCT FROM NEW.*) EXECUTE FUNCTION keep_membership_version();
CREATE TRIGGER membership_version_granted AFTER INSERT OR UPDATE OR DELETE ON identity_admingrant
    FOR EACH ROW EXECUTE FUNCTION keep_membership_version();
"""

VERSIONS_REVERSE = """
DROP TRIGGER membership_version_granted ON identity_admingrant;
DROP TRIGGER membership_version_changed ON identity_membership;
DROP TRIGGER membership_version_created ON identity_membership;
DROP FUNCTION keep_membership_version();
DROP SEQUENCE identity_membershipversion_sequence;
"""


def keep_policies(apps, schema_editor):
    with schema_editor.connection.cursor() as cursor:
        cursor.executemany(
            "INSERT INTO identity_policyversion "
            "(id, revision, action, owner_operation, authority_basis, purpose, rights_required, effective_from) "
            "VALUES (gen_random_uuid(), 1, %s, %s, %s, %s, %s, clock_timestamp())",
            [(*policy, policy[2] == "OPERATIONAL_ROLE") for policy in POLICIES],
        )


def refuse_populated_reversal(apps, schema_editor):
    with schema_editor.connection.cursor() as cursor:
        cursor.execute("LOCK TABLE identity_authorizationevidence IN ACCESS EXCLUSIVE MODE")
        cursor.execute("SELECT EXISTS(SELECT 1 FROM identity_authorizationevidence)")
        if cursor.fetchone()[0]:
            raise RuntimeError("Authorization evidence exists; reversal refused")


class Migration(migrations.Migration):
    dependencies = [("identity", "0018_email_sign_in")]
    operations = [
        migrations.CreateModel(
            name="MembershipVersion",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("sequence", models.BigIntegerField(unique=True)),
                ("membership_id", models.UUIDField()),
                ("organization_id", models.UUIDField()),
                ("user_id", models.PositiveIntegerField()),
                ("revision", models.PositiveIntegerField()),
                ("role", models.CharField(max_length=11, null=True)),
                ("status", models.CharField(max_length=9)),
                ("admin_grant", models.BooleanField()),
                ("effective_from", models.DateTimeField()),
            ],
            options={
                "indexes": [models.Index(fields=["membership_id", "sequence"], name="membership_version_idx")],
            },
        ),
        migrations.CreateModel(
            name="PolicyVersion",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("revision", models.PositiveIntegerField()),
                ("action", models.CharField(max_length=48)),
                ("owner_operation", models.CharField(max_length=8)),
                ("authority_basis", models.CharField(max_length=16)),
                ("purpose", models.CharField(max_length=32)),
                ("rights_required", models.BooleanField()),
                ("effective_from", models.DateTimeField()),
            ],
            options={
                "constraints": [models.UniqueConstraint(fields=("action", "revision"), name="policy_version_unique")],
            },
        ),
        migrations.CreateModel(
            name="RefusalSignal",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("correlation_id", models.UUIDField(default=uuid.uuid4)),
                ("recorded_at", models.DateTimeField()),
                ("category", models.CharField(max_length=20)),
                ("outcome", models.CharField(max_length=7)),
                ("user_id", models.PositiveIntegerField(null=True)),
                ("organization_id", models.UUIDField(null=True)),
                ("membership_id", models.UUIDField(null=True)),
            ],
            options={
                "indexes": [models.Index(fields=["recorded_at"], name="refusal_signal_time_idx")],
                "constraints": [
                    models.CheckConstraint(
                        condition=models.Q(models.Q(("category__in", ("AUTHENTICATION", "AUTHORIZATION", "TENANT_SCOPE")), ("outcome", "DENY")),
                            models.Q(("category", "POLICY_UNAVAILABLE"), ("outcome", "UNKNOWN")), _connector="OR"),
                        name="refusal_category"),
                    models.CheckConstraint(
                        condition=models.Q(models.Q(("membership_id__isnull", True), ("organization_id__isnull", True), ("user_id__isnull", True)),
                            models.Q(("membership_id__isnull", False), ("organization_id__isnull", False), ("user_id__isnull", False)), _connector="OR"),
                        name="refusal_actor_whole"),
                ],
            },
        ),
        migrations.CreateModel(
            name="RightsVersion",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("organization_id", models.UUIDField()),
                ("resource_id", models.UUIDField()),
                ("action", models.CharField(max_length=48)),
                ("purpose", models.CharField(max_length=32)),
                ("source", models.CharField(max_length=64)),
                ("source_reference", models.CharField(max_length=80)),
                ("revision", models.PositiveBigIntegerField()),
                ("effective_from", models.DateTimeField()),
                ("effective_until", models.DateTimeField()),
            ],
            options={
                "constraints": [
                    models.UniqueConstraint(fields=("source", "source_reference", "revision", "action", "resource_id"),
                        name="rights_version_unique"),
                    models.CheckConstraint(
                        condition=models.Q(("effective_from__lt", models.F("effective_until"))),
                        name="rights_version_window"),
                ],
            },
        ),
        migrations.CreateModel(
            name="AuthorizationEvidence",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("correlation_id", models.UUIDField(unique=True)),
                ("user_id", models.PositiveIntegerField()),
                ("organization_id", models.UUIDField()),
                ("membership_id", models.UUIDField()),
                ("membership_revision", models.PositiveIntegerField()),
                ("operational_role", models.CharField(choices=[("VIEWER", "Viewer"), ("CONTRIBUTOR", "Contributor"), ("REVIEWER", "Reviewer")], max_length=11, null=True)),
                ("authority_basis", models.CharField(max_length=16)),
                ("action", models.CharField(max_length=48)),
                ("purpose", models.CharField(max_length=32)),
                ("resource_id", models.UUIDField()),
                ("resource_revision", models.PositiveBigIntegerField()),
                ("before_revision", models.PositiveBigIntegerField()),
                ("after_revision", models.PositiveBigIntegerField()),
                ("effect_id", models.UUIDField()),
                ("policy_revision", models.PositiveIntegerField()),
                ("rights_revision", models.PositiveBigIntegerField(null=True)),
                ("authorization_outcome", models.CharField(default="ALLOW", max_length=8)),
                ("effect_outcome", models.CharField(default="APPLIED", max_length=8)),
                ("authorized_at", models.DateTimeField()),
                ("recorded_at", models.DateTimeField()),
                ("audit", models.OneToOneField(null=True, on_delete=django.db.models.deletion.PROTECT, to="identity.auditdecisionrecord")),
                ("event", models.OneToOneField(null=True, on_delete=django.db.models.deletion.PROTECT, to="identity.membershipevent")),
                ("membership_version", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to="identity.membershipversion")),
                ("policy", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to="identity.policyversion")),
                ("rights", models.ForeignKey(null=True, on_delete=django.db.models.deletion.PROTECT, to="identity.rightsversion")),
            ],
            options={
                "constraints": [
                    models.CheckConstraint(
                        condition=models.Q(models.Q(("audit__isnull", False), ("event__isnull", True)),
                            models.Q(("audit__isnull", True), ("event__isnull", False)), _connector="OR"),
                        name="evidence_one_owner_record"),
                    models.CheckConstraint(
                        condition=models.Q(models.Q(("rights__isnull", True), ("rights_revision__isnull", True)),
                            models.Q(("rights__isnull", False), ("rights_revision__gte", 1)), _connector="OR"),
                        name="evidence_rights_state"),
                    models.CheckConstraint(
                        condition=models.Q(("authorization_outcome", "ALLOW"), ("effect_outcome", "APPLIED")),
                        name="evidence_applied_only"),
                    models.CheckConstraint(
                        condition=models.Q(("authority_basis__in", ("ADMIN_GRANT", "OPERATIONAL_ROLE"))),
                        name="evidence_authority_basis"),
                    models.CheckConstraint(
                        condition=models.Q(("after_revision__gte", 1), ("membership_revision__gte", 1), ("policy_revision__gte", 1)),
                        name="evidence_revisions"),
                    models.CheckConstraint(
                        condition=models.Q(("recorded_at__gte", models.F("authorized_at"))),
                        name="evidence_time_order"),
                ],
            },
        ),
        migrations.RunPython(keep_policies, migrations.RunPython.noop),
        migrations.RunSQL(VERSIONS, VERSIONS_REVERSE),
        migrations.RunSQL(HISTORY, HISTORY_REVERSE),
        migrations.RunPython(migrations.RunPython.noop, refuse_populated_reversal),
    ]
