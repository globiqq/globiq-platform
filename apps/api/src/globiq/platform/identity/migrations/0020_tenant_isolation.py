"""Tenant isolation of IC-EP04-065: forced Row-Level Security, decided by a signed proof.

A restrictive policy compares each row with the company that `globiq_tenant()` proves. That proof is signed
by the application, and it is good for one transaction of one connection and a short time. A plain setting
proves nothing, because the runtime role can write one. The actor's own membership must be found before any
company is known, so narrow functions answer it. They work only as the role `globiq_actor_resolver`.

This migration creates no role and no key. Until `manage.py provision_tenant_isolation` runs, every
protected read fails: closed, and not empty by accident.

Reversal guard. The guard is the last operation, so on reversal it runs first. It refuses while a proof key
is present. Removing the key closes the application, so isolation never ends under a running one.
"""
from django.db import migrations

RESOLVER = "current_user = 'globiq_actor_resolver'"
ACTOR = "(SELECT globiq_proven('actor')::bigint)"
TENANT = "(SELECT globiq_tenant())"


def _row(own, tenant):
    """The resolver sees the rows of the proven actor only. Everyone else sees the proven company only."""
    return f"CASE WHEN {RESOLVER} THEN {own} ELSE {tenant} END"


OWN_COMPANY = "EXISTS (SELECT 1 FROM identity_membership m WHERE m.organization_id = identity_organization.id)"
# A grant has no company of its own. It is visible exactly when its membership is.
GRANTED = "EXISTS (SELECT 1 FROM identity_membership m WHERE m.id = identity_admingrant.membership_id)"
# Table, the tenant predicate, and the commands that some role may be granted. No command deletes a row.
PROTECTED = (
    ("identity_membership", _row(f"user_id = {ACTOR}", f"organization_id = {TENANT}"), "SELECT INSERT UPDATE"),
    ("identity_organization", _row(OWN_COMPANY, f"id = {TENANT}"), "SELECT INSERT"),
    ("identity_admingrant", GRANTED, "SELECT INSERT"),
    ("identity_invitation", _row(f"recipient_id = {ACTOR}", f"organization_id = {TENANT}"), "SELECT INSERT UPDATE"),
    ("identity_membershipevent", f"organization_id = {TENANT}", "SELECT INSERT"),
    # Kept evidence of IC-EP04-072 cannot skip the tenant policy either.
    ("identity_membershipversion", f"organization_id = {TENANT}", "SELECT INSERT"),
    ("identity_rightsversion", f"organization_id = {TENANT}", "SELECT INSERT"),
    ("identity_authorizationevidence", f"organization_id = {TENANT}", "SELECT INSERT"),
)

FUNCTIONS = """
CREATE TABLE identity_tenantproofkey (
    singleton boolean PRIMARY KEY DEFAULT true CHECK (singleton),
    inner_pad bytea NOT NULL CHECK (length(inner_pad) = 64),
    outer_pad bytea NOT NULL CHECK (length(outer_pad) = 64)
);
REVOKE ALL ON identity_tenantproofkey FROM PUBLIC;

-- The subject of a proof, or NULL. The key pads never leave this function.
CREATE FUNCTION globiq_proven(kind text) RETURNS text LANGUAGE plpgsql STABLE SECURITY DEFINER AS $$
DECLARE
    proof text := current_setting('globiq.' || kind || '_proof', true);
    part text[];
    pads identity_tenantproofkey;
BEGIN
    IF proof IS NULL
       OR proof !~ '^v1[|][a-z]+[|][0-9a-f-]{1,36}[|][0-9]{1,10}[|][0-9]{1,20}[|][0-9]{1,12}[|][0-9a-f]{64}$' THEN
        RETURN NULL;
    END IF;
    part := string_to_array(proof, '|');
    SELECT * INTO pads FROM identity_tenantproofkey;
    IF NOT FOUND
       OR part[2] <> kind
       OR part[4] <> pg_backend_pid()::text
       OR part[5] IS DISTINCT FROM pg_current_xact_id_if_assigned()::text
       OR part[6]::bigint <= extract(epoch FROM clock_timestamp())
       OR part[7] <> encode(sha256(pads.outer_pad || sha256(pads.inner_pad
            || convert_to(array_to_string(part[1:6], '|'), 'UTF8'))), 'hex')
    THEN
        RETURN NULL;
    END IF;
    RETURN part[3];
END $$;

CREATE FUNCTION globiq_tenant() RETURNS uuid LANGUAGE sql STABLE AS $$ SELECT globiq_proven('tenant')::uuid $$;

-- Whose own facts may be answered. An error, and never "none", when the answer cannot be trusted.
CREATE FUNCTION globiq_own_actor() RETURNS bigint LANGUAGE plpgsql STABLE AS $$
DECLARE
    actor bigint := globiq_proven('actor')::bigint;
BEGIN
    IF current_user <> 'globiq_actor_resolver' OR actor IS NULL THEN
        RAISE EXCEPTION USING ERRCODE = '42501', MESSAGE = 'The actor resolver is not available';
    END IF;
    RETURN actor;
END $$;

-- At most two ACTIVE memberships: the second one shows an inconsistency.
CREATE FUNCTION globiq_own_memberships() RETURNS jsonb LANGUAGE plpgsql STABLE SECURITY DEFINER AS $$
DECLARE
    actor bigint := globiq_own_actor();
BEGIN
    RETURN (SELECT coalesce(jsonb_agg(to_jsonb(own)), '[]'::jsonb) FROM (
        SELECT m.id, m.organization_id, o.name AS organization_name, m.role, m.revision,
               EXISTS (SELECT 1 FROM identity_admingrant g
                       WHERE g.membership_id = m.id AND g.revoked_at IS NULL) AS admin_grant
        FROM identity_membership m JOIN identity_organization o ON o.id = m.organization_id
        WHERE m.user_id = actor AND m.status = 'ACTIVE' ORDER BY m.id LIMIT 2
    ) own);
END $$;

CREATE FUNCTION globiq_has_membership() RETURNS boolean LANGUAGE plpgsql STABLE SECURITY DEFINER AS $$
DECLARE
    actor bigint := globiq_own_actor();
BEGIN
    RETURN EXISTS (SELECT 1 FROM identity_membership m WHERE m.user_id = actor);
END $$;

-- The company of an invitation to the actor, for its exact secret digest.
CREATE FUNCTION globiq_own_invitation(secret_digest text) RETURNS uuid
LANGUAGE plpgsql STABLE SECURITY DEFINER AS $$
DECLARE
    actor bigint := globiq_own_actor();
BEGIN
    RETURN (SELECT i.organization_id FROM identity_invitation i
            WHERE i.recipient_id = actor AND i.digest = secret_digest);
END $$;

DO $$
DECLARE
    signature text;
BEGIN
    FOREACH signature IN ARRAY ARRAY['globiq_proven(text)', 'globiq_tenant()', 'globiq_own_actor()',
        'globiq_own_memberships()', 'globiq_has_membership()', 'globiq_own_invitation(text)'] LOOP
        EXECUTE format('ALTER FUNCTION %s SET search_path = pg_catalog, %I, pg_temp', signature, current_schema());
    END LOOP;
END $$;
"""

FUNCTIONS_REVERSE = """
DROP FUNCTION globiq_own_invitation(text);
DROP FUNCTION globiq_has_membership();
DROP FUNCTION globiq_own_memberships();
DROP FUNCTION globiq_own_actor();
DROP FUNCTION globiq_tenant();
DROP FUNCTION globiq_proven(text);
DROP TABLE identity_tenantproofkey;
"""

# The issuer of an invitation belongs to its company. The key it refers to exists since 0007.
ISSUER = """
ALTER TABLE identity_invitation ADD CONSTRAINT invitation_issuer_scope
    FOREIGN KEY (organization_id, issuer_id) REFERENCES identity_membership (organization_id, id);
"""


def _policies():
    for table, predicate, commands in PROTECTED:
        yield f"CREATE POLICY tenant_boundary ON {table} AS RESTRICTIVE USING ({predicate}) WITH CHECK ({predicate});"
        for command in commands.split():
            clause = {"SELECT": "USING (true)", "INSERT": "WITH CHECK (true)",
                      "UPDATE": "USING (true) WITH CHECK (true)"}[command]
            yield f"CREATE POLICY permitted_{command.lower()} ON {table} FOR {command} {clause};"
        yield f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;"
        yield f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY;"


def _policies_reverse():
    for table, _, commands in reversed(PROTECTED):
        yield f"ALTER TABLE {table} NO FORCE ROW LEVEL SECURITY;"
        yield f"ALTER TABLE {table} DISABLE ROW LEVEL SECURITY;"
        for command in commands.split():
            yield f"DROP POLICY permitted_{command.lower()} ON {table};"
        yield f"DROP POLICY tenant_boundary ON {table};"


def refuse_reversal_in_use(apps, schema_editor):
    with schema_editor.connection.cursor() as cursor:
        cursor.execute("LOCK TABLE identity_tenantproofkey IN ACCESS EXCLUSIVE MODE")
        cursor.execute("SELECT EXISTS(SELECT 1 FROM identity_tenantproofkey)")
        if cursor.fetchone()[0]:
            raise RuntimeError("Tenant isolation is in use; reversal refused")


class Migration(migrations.Migration):
    dependencies = [("identity", "0019_authorization_evidence")]
    operations = [
        migrations.RunSQL(FUNCTIONS, FUNCTIONS_REVERSE),
        migrations.RunSQL(ISSUER, "ALTER TABLE identity_invitation DROP CONSTRAINT invitation_issuer_scope;"),
        migrations.RunSQL("\n".join(_policies()), "\n".join(_policies_reverse())),
        migrations.RunPython(migrations.RunPython.noop, refuse_reversal_in_use),
    ]
