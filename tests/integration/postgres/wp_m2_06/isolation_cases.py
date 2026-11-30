"""Fixture-only composite-reference, RLS and PostgreSQL session proofs."""

import json
import unittest

from psycopg import errors

from wp_m2_01 import MIGRATOR, RUNNER


TENANT_A = "tenant_a"
TENANT_B = "tenant_b"


def set_context(db, tenant, *, local=True):
    db.execute("SELECT set_config('globiq.fixture_tenant', %s, %s)", (tenant, local))


def visible(db):
    return db.execute("SELECT tenant FROM proof.m206_rows ORDER BY tenant, id").fetchall()


def emit(case, **observed):
    print(json.dumps({"case": case, "evidence_class": "EXECUTED_TEST_FIXTURE", **observed}), flush=True)


class IsolationCases(unittest.TestCase):
    def test_composite_fk_rejects_foreign_parent_on_insert_and_reassignment(self):
        with self.cluster.connect(RUNNER) as db:
            definition = db.execute("""
                SELECT pg_get_constraintdef(oid), convalidated, confrelid='proof.m206_parent'::regclass
                FROM pg_constraint
                WHERE conrelid='proof.m206_child'::regclass AND conname='m206_child_tenant_parent_fk'
            """).fetchone()
            self.assertEqual(definition[1:], (True, True))
            self.assertTrue(definition[0].startswith("FOREIGN KEY (tenant, parent_id)"))
            self.assertTrue(definition[0].endswith("(tenant, resource_id)"))
            db.execute("INSERT INTO proof.m206_child VALUES (3, 'tenant_a', 10)")
            try:
                for statement in (
                    "INSERT INTO proof.m206_child VALUES (4, 'tenant_a', 20)",
                    "UPDATE proof.m206_child SET parent_id=20 WHERE id=3",
                    "UPDATE proof.m206_child SET tenant='tenant_b' WHERE id=3",
                ):
                    with self.subTest(statement=statement), self.assertRaises(errors.ForeignKeyViolation) as caught:
                        db.execute(statement)
                    self.assertEqual((caught.exception.sqlstate, caught.exception.diag.constraint_name),
                                     ("23503", "m206_child_tenant_parent_fk"))
                self.assertEqual(db.execute("SELECT * FROM proof.m206_child ORDER BY id").fetchall(),
                                 [(1, TENANT_A, 10), (2, TENANT_B, 20), (3, TENANT_A, 10)])
            finally:
                db.execute("DELETE FROM proof.m206_child WHERE id=3")
        emit("composite_fk", constraint="m206_child_tenant_parent_fk", sqlstate="23503",
             committed_tenants=[TENANT_A, TENANT_B])

    def test_rls_scopes_reads_writes_deletes_joins_and_with_check(self):
        with self.cluster.connect(RUNNER) as db:
            self.assertEqual(visible(db), [])
            self.assertEqual(db.execute("UPDATE proof.m206_rows SET label='missing context'").rowcount, 0)
            self.assertEqual(db.execute("DELETE FROM proof.m206_rows").rowcount, 0)
            with self.assertRaises(errors.InsufficientPrivilege) as missing_context:
                db.execute("INSERT INTO proof.m206_rows VALUES ('tenant_a', 2, 'missing context')")
            self.assertEqual(missing_context.exception.sqlstate, "42501")
            for tenant, foreign in ((TENANT_A, TENANT_B), (TENANT_B, TENANT_A)):
                with self.subTest(tenant=tenant), db.transaction():
                    set_context(db, tenant)
                    self.assertEqual(visible(db), [(tenant,)])
                    self.assertEqual(db.execute("""
                        SELECT r.tenant, l.tenant FROM proof.m206_rows r JOIN proof.m206_labels l USING (id)
                    """).fetchall(), [(tenant, tenant)])
                    self.assertEqual(db.execute("SELECT * FROM proof.m206_rows WHERE tenant=%s", (foreign,)).fetchall(), [])
                    for statement in (
                        "UPDATE proof.m206_rows SET label='changed' WHERE tenant=%s",
                        "DELETE FROM proof.m206_rows WHERE tenant=%s",
                    ):
                        self.assertEqual(db.execute(statement, (foreign,)).rowcount, 0)
                    with self.assertRaises(errors.InsufficientPrivilege) as insert_denied, db.transaction():
                        db.execute("INSERT INTO proof.m206_rows VALUES (%s, 2, 'fictional')", (foreign,))
                    with self.assertRaises(errors.InsufficientPrivilege) as update_denied, db.transaction():
                        db.execute("UPDATE proof.m206_rows SET tenant=%s WHERE tenant=%s", (foreign, tenant))
                    self.assertEqual((insert_denied.exception.sqlstate, update_denied.exception.sqlstate),
                                     ("42501", "42501"))
                    self.assertEqual(db.execute(
                        "INSERT INTO proof.m206_rows VALUES (%s, 2, 'own') RETURNING tenant", (tenant,),
                    ).fetchone(), (tenant,))
                    self.assertEqual(db.execute("UPDATE proof.m206_rows SET label='own edit' WHERE id=2").rowcount, 1)
                    self.assertEqual(db.execute("DELETE FROM proof.m206_rows WHERE id=2").rowcount, 1)
            self.assertEqual(visible(db), [])
        with self.cluster.connect(MIGRATOR) as owner, owner.transaction():
            for tenant, expected in ((TENANT_A, "fictional-a"), (TENANT_B, "fictional-b")):
                set_context(owner, tenant)
                self.assertEqual(owner.execute("SELECT tenant,id,label FROM proof.m206_rows").fetchall(),
                                 [(tenant, 1, expected)])
        emit("rls_dml_and_joins", denied_sqlstate="42501", foreign_update_delete_rows=0,
             unrelated_rows_preserved=True)

    def test_role_flags_policy_catalog_owner_and_bypass_controls(self):
        self.cluster.verify_receipt(self.cluster.receipt)
        with self.cluster.connect(MIGRATOR) as owner, self.cluster.connect(RUNNER) as db:
            flags = db.execute("""
                SELECT rolname, rolsuper, rolbypassrls, rolcreaterole, rolcreatedb
                FROM pg_roles WHERE rolname IN (%s,%s) ORDER BY rolname
            """, (MIGRATOR, RUNNER)).fetchall()
            self.assertEqual(flags, [(name, False, False, False, False) for name in sorted((MIGRATOR, RUNNER))])

            def catalog():
                return owner.execute("""
                    SELECT relrowsecurity, relforcerowsecurity, pg_get_userbyid(relowner)
                    FROM pg_class WHERE oid='proof.m206_rows'::regclass
                """).fetchone()

            policy = db.execute("""
                SELECT polcmd, pg_get_expr(polqual, polrelid), pg_get_expr(polwithcheck, polrelid)
                FROM pg_policy WHERE polrelid='proof.m206_rows'::regclass AND polname='m206_rows_context'
            """).fetchone()
            self.assertEqual(policy[0], "*")
            self.assertEqual(policy[1], policy[2])
            self.assertIn("globiq.fixture_tenant", policy[1])
            self.assertEqual(catalog(), (True, True, MIGRATOR))
            self.assertEqual(visible(owner), [])
            try:
                owner.execute("ALTER TABLE proof.m206_rows NO FORCE ROW LEVEL SECURITY")
                self.assertEqual(catalog(), (True, False, MIGRATOR))
                self.assertEqual(visible(owner), [(TENANT_A,), (TENANT_B,)])
                self.assertEqual(visible(db), [])
                owner.execute("ALTER TABLE proof.m206_rows DISABLE ROW LEVEL SECURITY")
                self.assertEqual(catalog(), (False, False, MIGRATOR))
                self.assertEqual(visible(db), [(TENANT_A,), (TENANT_B,)])
            finally:
                owner.execute("ALTER TABLE proof.m206_rows ENABLE ROW LEVEL SECURITY")
                owner.execute("ALTER TABLE proof.m206_rows FORCE ROW LEVEL SECURITY")

        observed = self.cluster.admin("""
            BEGIN;
            SELECT current_user, rolsuper, (SELECT count(*) FROM proof.m206_rows)
            FROM pg_roles WHERE rolname=current_user;
            CREATE ROLE m206_bypass_control NOLOGIN NOSUPERUSER BYPASSRLS;
            GRANT USAGE ON SCHEMA proof TO m206_bypass_control;
            GRANT SELECT ON proof.m206_rows TO m206_bypass_control;
            SET LOCAL ROLE m206_bypass_control;
            SELECT current_user, rolsuper, rolbypassrls, (SELECT count(*) FROM proof.m206_rows)
            FROM pg_roles WHERE rolname=current_user;
            ROLLBACK;
            SELECT count(*) FROM pg_roles WHERE rolname='m206_bypass_control';
        """, database=self.cluster.name).splitlines()
        self.assertEqual(observed, ["postgres|t|2", "m206_bypass_control|f|t|2", "0"])
        emit("rls_catalog_and_bypass", policy=policy[1], roles=flags, forced_owner_rows=0, owner_rows=2,
             superuser_rows=2, bypass_role_rows=2, control_role_removed=True)

    def test_restricted_role_cannot_disable_policy_switch_role_or_truncate(self):
        with self.cluster.connect(RUNNER) as db:
            for statement in (
                "ALTER TABLE proof.m206_rows DISABLE ROW LEVEL SECURITY",
                "DROP POLICY m206_rows_context ON proof.m206_rows",
                "TRUNCATE proof.m206_rows",
                f"SET ROLE {MIGRATOR}",
            ):
                with self.subTest(statement=statement), self.assertRaises(errors.InsufficientPrivilege) as caught:
                    db.execute(statement)
                self.assertEqual(caught.exception.sqlstate, "42501")
            self.assertEqual(visible(db), [])
        emit("restricted_role", denied_sqlstate="42501", denied=["alter_rls", "drop_policy", "truncate", "set_role"])

    def test_one_backend_context_resets_after_commit_error_timeout_and_savepoint(self):
        with self.cluster.connect(RUNNER) as db:
            pid = db.execute("SELECT pg_backend_pid()").fetchone()[0]

            def reset():
                self.assertEqual(db.execute("""
                    SELECT pg_backend_pid(), NULLIF(current_setting('globiq.fixture_tenant', true), '')
                """).fetchone(), (pid, None))
                self.assertEqual(visible(db), [])

            for tenant in (TENANT_A, TENANT_B):
                with db.transaction():
                    set_context(db, tenant)
                    self.assertEqual(visible(db), [(tenant,)])
                reset()

            with self.assertRaises(errors.DivisionByZero) as failed, db.transaction():
                set_context(db, TENANT_A)
                db.execute("SELECT set_config('globiq.fixture_tenant', (1 / 0)::text, true)")
            self.assertEqual(failed.exception.sqlstate, "22012")
            reset()

            with self.assertRaises(errors.QueryCanceled) as timed_out, db.transaction():
                set_context(db, TENANT_B)
                db.execute("SET LOCAL statement_timeout='75ms'")
                db.execute("SELECT pg_sleep(1)")
            self.assertEqual(timed_out.exception.sqlstate, "57014")
            reset()

            with db.transaction():
                set_context(db, TENANT_A)
                with self.assertRaises(errors.InvalidTextRepresentation), db.transaction():
                    set_context(db, TENANT_B)
                    self.assertEqual(visible(db), [(TENANT_B,)])
                    db.execute("SELECT 'invalid_context_step'::integer")
                self.assertEqual(visible(db), [(TENANT_A,)])
                with db.transaction():
                    set_context(db, TENANT_B)
                self.assertEqual(visible(db), [(TENANT_B,)])
            reset()
        emit("postgres_connection_reuse", backend_pid=pid, context_reset=True,
             sqlstates=["22012", "57014", "22P02"], application_pool="NOT_RUN")

    def test_runtime_can_set_fixture_tenant_and_session_scope_persists(self):
        with self.cluster.connect(RUNNER) as db:
            pid = db.execute("SELECT pg_backend_pid()").fetchone()[0]
            self.assertEqual(visible(db), [])
            # Same authenticated DB role can freely choose either synthetic scope.
            with db.transaction():
                set_context(db, TENANT_A)
                self.assertEqual(visible(db), [(TENANT_A,)])
                set_context(db, TENANT_B)
                self.assertEqual(db.execute("SELECT session_user, current_user").fetchone(), (RUNNER, RUNNER))
                self.assertEqual(visible(db), [(TENANT_B,)])
            self.assertEqual(visible(db), [])
            try:
                set_context(db, TENANT_A, local=False)
                with db.transaction():
                    set_context(db, TENANT_B)
                    self.assertEqual(visible(db), [(TENANT_B,)])
                self.assertEqual(db.execute("SELECT pg_backend_pid()").fetchone()[0], pid)
                self.assertEqual(visible(db), [(TENANT_A,)])
            finally:
                db.execute("RESET globiq.fixture_tenant")
            self.assertEqual(visible(db), [])
        emit("guc_negative_control", backend_pid=pid, restricted_role_can_set_tenant=True,
             session_setting_survives_other_transaction=True, trusted_identity=False)
