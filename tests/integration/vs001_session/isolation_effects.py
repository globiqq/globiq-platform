"""Tenant isolation on a real PostgreSQL: RLS-01 to RLS-08 of IC-EP04-065 (VS-001 GO 2).

Not a runner. developer_postgres.py hosts these classes: a developer check of one machine, not product evidence.
There the application's connection is a real login without any attribute, and a restricted role owns the tables.
In hosted CI wp_m2_03 hosts TenantEffects and PooledEffects, and wp_m3_02/shared_run.py hosts IsolationEffects without
the exercises of LOCAL_ONLY, which run with developer_postgres.py only.
"""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import hashlib
from io import StringIO
import json
import logging
import secrets
from unittest import mock
from uuid import UUID, uuid4

from django.conf import settings
from django.core.management import call_command
from django.db import DatabaseError, connection, connections, transaction
from django.test import override_settings
import psycopg
from psycopg import sql

from globiq.config.database import POOL, pooled
from globiq.platform.authorization import case_authority, extraction_worker_authority as workers, trusted_context
from globiq.platform.identity import tenancy
from globiq.platform.identity.membership.errors import AuthorityUnavailable, Denied
from globiq.platform.identity.membership.models import Membership
from globiq.platform.identity.membership.services import locked_org

from membership_effects import Workspace
from trade_effects import API, TradeEffects

RLS = sorted(name for name, kind in tenancy.TABLES.items() if kind is tenancy.Table.TENANT)
MODELS = ("identity_admingrant", "identity_invitation", "identity_membership", "identity_membershipevent",
          "identity_organization")
ACTOR = tenancy.Basis.ACTOR


class Looks:
    # What the owner sees, and what the application sees.

    def one(self, statement, *params):
        with self.owner() as owner:
            return owner.execute(statement, params or None).fetchone()[0]

    @staticmethod
    def seen(table):
        with connection.cursor() as cursor:
            cursor.execute(f"SELECT count(*) FROM {table}")
            return cursor.fetchone()[0]

    @staticmethod
    def run_sql(statement, *params):
        with connection.cursor() as cursor:
            cursor.execute(statement, params or None)
            return cursor.fetchall() if cursor.description else cursor.rowcount

    def assertRefusedSql(self, statement, *params, states=("42501",)):
        with self.assertRaises(DatabaseError) as caught, transaction.atomic():
            self.run_sql(statement, *params)
        self.assertIn(caught.exception.__cause__.sqlstate, states, statement)

    def assertNothingSeen(self, tables=RLS):
        for table in tables:
            self.assertEqual(self.seen(table), 0, table)

    @classmethod
    def elsewhere(cls, statement, *params):
        """On another connection of the same login. PostgreSQL lets it cancel and end only its own backends."""
        try:
            return cls.run_sql(statement, *params)
        finally:
            connections.close_all()


class TwoCompanies(Looks, Workspace):
    """Made through the membership commands only."""

    def setUp(self):
        super().setUp()
        self.admin, self.neighbour, self.worker = self.client(self.a), self.client(self.b), self.client(self.member)
        self.org, self.other_org = self.company(self.admin), self.company(self.neighbour, "fictional-b")
        self.member_id = self.join(self.admin, self.org, self.worker, self.member, "CONTRIBUTOR")
        self.ticket(self.neighbour, self.other_org, self.a)

    @staticmethod
    def place(table):
        return {"identity_organization": "id", "identity_admingrant": "(SELECT organization_id FROM "
                "identity_membership m WHERE m.id = membership_id)"}.get(table, "organization_id")

    def count(self, table):
        return {org: self.one(f"SELECT count(*) FROM {table} WHERE {self.place(table)} = %s", org)
                for org in (self.org, self.other_org)}


class TenantEffects(TwoCompanies):
    def setUp(self):
        super().setUp()
        for org in (self.org, self.other_org):
            columns, values = self.rows_for(org, "seed")["identity_rightsversion"]
            self.sql(f"INSERT INTO identity_rightsversion ({columns}) VALUES ({', '.join(['%s'] * len(values))})", *values)
        self.owned = {table: self.count(table) for table in RLS}

    @contextmanager
    def readable(self, tables=RLS):
        """More rights than the application has, so that only the policies are left to refuse."""
        names = ", ".join(tables)
        self.sql(f"GRANT SELECT, INSERT, UPDATE, DELETE ON {names} TO {self.RUNTIME}")
        try:
            yield
        finally:
            self.sql(f"REVOKE ALL ON {names} FROM {self.RUNTIME}")
            self.sql(f"REVOKE UPDATE (status, role, revision) ON identity_membership FROM {self.RUNTIME}")
            self.sql(f"REVOKE UPDATE (closed_at) ON identity_invitation FROM {self.RUNTIME}")
            self.sql(self.PROTECTED_GRANTS)

    # RLS-01

    def test_the_catalog_protects_five_models_and_every_table_has_a_class(self):
        with self.owner() as owner:
            flags = {name: (on, forced, owner_name) for name, on, forced, owner_name in owner.execute(
                "SELECT relname, relrowsecurity, relforcerowsecurity, pg_get_userbyid(relowner) FROM pg_class "
                "WHERE relnamespace=current_schema()::regnamespace AND relkind='r'").fetchall()}
            self.assertEqual({name for name, flag in flags.items() if flag[:2] == (True, True)}, set(RLS))
            self.assertLessEqual(set(MODELS), set(RLS))
            private = {name for name in flags if name.startswith("identity_") or name == "auth_user"}
            self.assertEqual(private, set(tenancy.TABLES))
            for name in private:
                self.assertNotEqual(flags[name][2], self.RUNTIME)
            closed = [name for name, kind in tenancy.TABLES.items() if kind is tenancy.Table.CLOSED]
            for name in closed:
                self.assertFalse(self.one("SELECT has_table_privilege(%s, %s, 'SELECT,INSERT,UPDATE,DELETE,TRUNCATE')",
                                          self.RUNTIME, name))
            for name in RLS:
                self.assertFalse(self.one("SELECT has_table_privilege(%s, %s, 'DELETE,TRUNCATE')", self.RUNTIME, name))
                kinds = owner.execute("SELECT polname, polpermissive, polroles::text FROM pg_policy WHERE polrelid=%s::regclass",
                                      [name]).fetchall()
                self.assertEqual([row[0] for row in kinds if not row[1]], ["tenant_boundary"])
                self.assertEqual({row[2] for row in kinds}, {"{0}"})  # Every role, also the owner.
                self.assertNotIn("permitted_delete", [row[0] for row in kinds])
            attributes = owner.execute("SELECT rolsuper, rolbypassrls, rolcreaterole, rolcreatedb, rolreplication "
                                       "FROM pg_roles WHERE rolname IN (%s, %s)",
                                       [self.RUNTIME, tenancy.RESOLVER]).fetchall()
            self.assertEqual(attributes, [(False,) * 5] * 2)
            self.assertEqual(owner.execute("SELECT count(*) FROM pg_auth_members WHERE %s::regrole IN (roleid, member) "
                                           "OR %s::regrole IN (roleid, member)",
                                           [self.RUNTIME, tenancy.RESOLVER]).fetchone()[0], 0)

    # RLS-02 and RLS-03

    def rows_for(self, org, tag):
        """One new row of a company in each table: columns and values, for the application to insert."""
        with self.owner() as owner:
            [member, user] = owner.execute(
                "SELECT m.id, m.user_id FROM identity_membership m JOIN identity_admingrant g ON g.membership_id=m.id "
                "WHERE m.organization_id=%s", [org]).fetchone()
            bare = owner.execute("SELECT m.id FROM identity_membership m LEFT JOIN identity_admingrant g ON "
                                 "g.membership_id=m.id WHERE m.organization_id=%s AND g.membership_id IS NULL",
                                 [org]).fetchone()
        return {
            "identity_organization": ("id, name, slug", (org if tag == "same" else str(uuid4()), "Fictional", tag)),
            "identity_membership": ("id, organization_id, user_id, status, role, revision",
                                    (uuid4(), org, user, "REMOVED", "VIEWER", 1)),
            "identity_admingrant": ("membership_id", (bare[0] if bare else member,)),
            "identity_invitation": ("id, issuer_id, organization_id, recipient_id, role, digest, expires_at, closed_at",
                                    (uuid4(), member, org, self.b, "VIEWER", secrets.token_hex(32),
                                     "2030-01-01T00:00:00Z", "2029-01-01T00:00:00Z")),
            "identity_membershipevent": ("organization_id, actor_id, action, target, before, after, occurred_at",
                                         (org, user, "SYNTHETIC", member, "{}", "{}", "2030-01-01T00:00:00Z")),
            "identity_rightsversion": (
                "id, organization_id, resource_id, action, purpose, source, source_reference, revision, effective_from, "
                "effective_until", (uuid4(), org, uuid4(), "case.create", "x", "x", secrets.token_hex(8), 1,
                                    "2030-01-01T00:00:00Z", "2031-01-01T00:00:00Z")),
            "identity_membershipversion": (
                "id, sequence, membership_id, organization_id, user_id, revision, role, status, admin_grant, effective_from",
                (uuid4(), secrets.randbelow(10**9) + 10**9, member, org, user, 1, "VIEWER", "ACTIVE", False,
                 "2030-01-01T00:00:00Z")),
        }

    def insert(self, table, row):
        columns, values = row
        return self.run_sql(f"INSERT INTO {table} ({columns}) VALUES ({', '.join(['%s'] * len(values))})", *values)

    def assertForeignEvidenceRefused(self):
        """The policy is checked before the other columns, so a missing value would show another state."""
        self.assertRefusedSql("INSERT INTO identity_authorizationevidence (id, organization_id) VALUES (%s, %s)",
                              uuid4(), self.other_org)
        self.assertRefusedSql("INSERT INTO identity_authorizationevidence (id, organization_id) VALUES (%s, %s)",
                              uuid4(), self.org, states=("23502",))

    def commands(self):
        """Each command on each table, in one company, about the rows of both."""
        for table in RLS:
            place, own, foreign = self.place(table), self.owned[table][self.org], self.owned[table][self.other_org]
            self.assertGreater(self.owned[table][self.org], 0, table)
            self.assertGreater(foreign, 0, table)
            with self.subTest(table=table):
                self.assertEqual(self.seen(table), own)
                self.assertEqual(self.run_sql(f"SELECT count(*) FROM {table} WHERE {place} = %s", self.other_org), [(0,)])
                if table != "identity_organization":
                    # A list with a join, and an id that the caller already knows.
                    with self.owner() as owner:
                        key = "membership_id" if table == "identity_admingrant" else "id"
                        known = [row[0] for row in owner.execute(f"SELECT {key} FROM {table} WHERE {place}=%s",
                                                                 [self.other_org]).fetchall()]
                    self.assertEqual(self.run_sql(f"SELECT count(*) FROM {table} WHERE {key} = ANY(%s)", known), [(0,)])
                yield table

    def test_each_command_on_each_table_stays_in_the_proven_company(self):
        before = {table: self.owned[table][self.other_org] for table in RLS}
        with self.readable(), transaction.atomic():
            tenancy.enter(self.org, ACTOR)
            own, foreign = self.rows_for(self.org, "same"), self.rows_for(self.other_org, "foreign-row")
            for table in self.commands():
                target = "revoked_at=NULL" if table == "identity_admingrant" else (
                    "name='x'" if table == "identity_organization" else f"{self.place(table)}={self.place(table)}")
                foreign_rows = f"{self.place(table)} = '{self.other_org}'"
                for statement in (f"UPDATE {table} SET {target} WHERE {foreign_rows}",
                                  f"DELETE FROM {table} WHERE {foreign_rows}", f"DELETE FROM {table}"):
                    with transaction.atomic():
                        self.assertEqual(self.run_sql(statement), 0, statement)
                if table in foreign:
                    with self.assertRaises(DatabaseError) as caught, transaction.atomic():
                        self.insert(table, foreign[table])
                    self.assertEqual(caught.exception.__cause__.sqlstate, "42501", table)
                if table in own and table != "identity_organization":
                    with transaction.atomic():
                        self.assertEqual(self.insert(table, own[table]), 1)
                        transaction.set_rollback(True)  # Its trigger also kept a version.
            self.assertForeignEvidenceRefused()
            for table in ("identity_membership", "identity_invitation"):  # Move an own row away.
                self.assertRefusedSql(f"UPDATE {table} SET organization_id=%s", self.other_org)
            # A new company, a second time under the same id, and a grant for a foreign membership.
            self.assertRefusedSql("INSERT INTO identity_organization (id, name, slug) VALUES (%s, 'x', 'again')",
                                  self.org, states=("23505",))
            transaction.set_rollback(True)
        self.assertEqual({table: self.count(table)[self.other_org] for table in RLS}, before)
        self.assertEqual({table: self.count(table)[self.org] for table in RLS},
                         {table: self.owned[table][self.org] for table in RLS})

    def test_a_broad_permissive_policy_opens_nothing(self):
        for table in RLS:
            self.sql(f"CREATE POLICY temporary_broad ON {table} USING (true) WITH CHECK (true)")
        try:
            with self.readable():
                self.assertNothingSeen()
                with transaction.atomic():
                    tenancy.enter(self.org, ACTOR)
                    foreign = self.rows_for(self.other_org, "foreign-row")
                    for table in self.commands():
                        with transaction.atomic():
                            foreign_rows = f"{self.place(table)} = '{self.other_org}'"
                            self.assertEqual(self.run_sql(f"DELETE FROM {table} WHERE {foreign_rows}"), 0)
                        if table in foreign:
                            self.assertRefusedSql(f"INSERT INTO {table} ({foreign[table][0]}) VALUES ("
                                                  f"{', '.join(['%s'] * len(foreign[table][1]))})", *foreign[table][1])
                    self.assertForeignEvidenceRefused()
                    transaction.set_rollback(True)
        finally:
            for table in RLS:
                self.sql(f"DROP POLICY temporary_broad ON {table}")

    def test_without_a_proof_nothing_is_seen_or_written(self):
        with self.readable():
            self.assertNothingSeen()  # Each statement alone.
            with transaction.atomic():
                self.assertNothingSeen()
                own = self.rows_for(self.org, "without-proof")
                for table, (columns, values) in own.items():
                    self.assertRefusedSql(f"INSERT INTO {table} ({columns}) VALUES ({', '.join(['%s'] * len(values))})",
                                          *values)
                for table in RLS:
                    self.assertEqual(self.run_sql(f"DELETE FROM {table}"), 0)

    # RLS-04

    def proof(self, kind="tenant"):
        return self.run_sql(f"SELECT current_setting('globiq.{kind}_proof', true)")[0][0]

    def offer(self, proof, kind="tenant", local=True):
        self.run_sql("SELECT set_config(%s, %s, %s)", f"globiq.{kind}_proof", proof, local)

    def test_a_forged_changed_expired_or_replayed_proof_shows_nothing(self):
        with transaction.atomic():
            tenancy.enter(self.org, ACTOR)
            valid = self.proof()
            self.assertEqual(self.seen("identity_organization"), 1)
            version, kind, tenant, backend, xid, expiry, mac = valid.split("|")
            wrong = {
                "a plain company": self.other_org, "empty": "", "no signature": "|".join((version, kind, self.other_org, backend, xid, expiry)),
                "another company": "|".join((version, kind, self.other_org, backend, xid, expiry, mac)),
                "another expiry": "|".join((version, kind, tenant, backend, xid, str(int(expiry) + 3600), mac)),
                "another connection": "|".join((version, kind, tenant, str(int(backend) + 1), xid, expiry, mac)),
                "another transaction": "|".join((version, kind, tenant, backend, str(int(xid) + 1), expiry, mac)),
                "another kind": "|".join((version, "actor", tenant, backend, xid, expiry, mac)),
                "another signature": valid[:-1] + ("0" if valid[-1] != "0" else "1"),
                "upper case": valid.upper(), "more text": valid + "|x", "a list": f"{valid},{valid}",
            }
            for name, value in wrong.items():
                with self.subTest(proof=name):
                    self.offer(value)
                    self.assertNothingSeen(("identity_organization", "identity_membership", "identity_invitation"))
            self.offer(valid)
            self.assertEqual(self.seen("identity_organization"), 1)  # The control.
        with transaction.atomic():  # The next transaction of the same connection.
            self.assertIn(self.proof(), (None, ""))
            self.offer(valid)
            self.run_sql("SELECT pg_current_xact_id()")
            self.assertNothingSeen(("identity_organization", "identity_membership"))
        self.offer(valid, local=False)  # A setting that stays with the connection.
        try:
            self.assertNothingSeen(("identity_organization", "identity_membership"))
        finally:
            self.offer("", local=False)
        with transaction.atomic(), mock.patch.object(tenancy, "LIFETIME_SECONDS", 1):
            tenancy.enter(self.org, ACTOR)
            self.assertEqual(self.seen("identity_organization"), 1)
            self.run_sql("SELECT pg_sleep(1.1)")
            self.assertNothingSeen(("identity_organization", "identity_membership"))
        plain = self.context(self.worker).content
        hinted = self.context(self.worker, f"?organization={self.other_org}", HTTP_X_TENANT_ID=self.other_org)
        self.assertEqual(hinted.content, plain)

    def test_a_missing_or_different_key_is_an_outage_and_not_an_empty_company(self):
        broken = {"": 503, "short": 503, secrets.token_urlsafe(48): 503}
        for key, status in broken.items():
            with self.subTest(length=len(key)), override_settings(TENANT_PROOF_KEY=key):
                self.assertEqual(self.context(self.worker).status_code, status)
                with self.assertRaises(AuthorityUnavailable), transaction.atomic():
                    tenancy.enter(self.org, ACTOR)
        with self.assertRaises(AuthorityUnavailable):
            tenancy.enter(self.org, ACTOR)  # No transaction.
        self.assertEqual(self.context(self.worker).status_code, 200)

    # RLS-05

    def test_the_application_role_cannot_reach_the_key_or_weaken_the_protection(self):
        for statement in (
            "SELECT * FROM identity_tenantproofkey", "INSERT INTO identity_tenantproofkey VALUES (true, ''::bytea, ''::bytea)",
            "UPDATE identity_tenantproofkey SET inner_pad=outer_pad", "DELETE FROM identity_tenantproofkey",
            "CREATE OR REPLACE FUNCTION globiq_tenant() RETURNS uuid LANGUAGE sql AS 'SELECT NULL::uuid'",
            "ALTER FUNCTION globiq_proven(text) RESET ALL", "DROP FUNCTION globiq_tenant()",
            "CREATE VIEW stolen AS SELECT 1", "CREATE TABLE stolen (id int)",
            "CREATE FUNCTION stolen() RETURNS int LANGUAGE sql AS 'SELECT 1'",
            "ALTER TABLE identity_membership DISABLE ROW LEVEL SECURITY",
            "ALTER TABLE identity_membership NO FORCE ROW LEVEL SECURITY",
            "DROP POLICY tenant_boundary ON identity_membership",
            "CREATE POLICY mine ON identity_membership USING (true)",
            "ALTER TABLE identity_membership DISABLE TRIGGER ALL",
            "TRUNCATE identity_membershipevent", "SET ROLE globiq_actor_resolver", f"SET ROLE {settings.DATABASES['custody']['USER']}",
            f"SET SESSION AUTHORIZATION {settings.DATABASES['custody']['USER']}",
            "ALTER ROLE CURRENT_USER BYPASSRLS", "SET session_replication_role = replica",
        ):
            with self.subTest(statement=statement):
                self.assertRefusedSql(statement)
        # PostgreSQL offers a switch that turns a filtered row into an error. It must not turn a policy off.
        with self.assertRaises(DatabaseError), transaction.atomic():
            self.run_sql("SET LOCAL row_security = off")
            self.seen("identity_membership")
        with self.owner() as owner:
            for name, config, schema in owner.execute(
                    "SELECT proname, proconfig, current_schema() FROM pg_proc WHERE pronamespace=current_schema()::regnamespace "
                    "AND (prosecdef OR proname LIKE 'globiq_%%')").fetchall():
                self.assertEqual(config, [f"search_path=pg_catalog, {schema}, pg_temp"], name)

    def test_neither_the_proof_nor_the_key_is_logged(self):
        records = []

        class Keep(logging.Handler):
            def emit(self, record):
                records.append(f"{record.getMessage()} {record.args} {record.exc_info}")

        root, keep = logging.getLogger(), Keep(level=0)
        level = root.level
        root.addHandler(keep)
        root.setLevel(0)
        try:
            with transaction.atomic():
                tenancy.enter(self.org, ACTOR)
                proof = self.proof()
            with override_settings(TENANT_PROOF_KEY=secrets.token_urlsafe(48)):
                self.context(self.worker)
            self.worker.get(f"{API}trade-cases/{uuid4()}", secure=True)
        finally:
            root.removeHandler(keep)
            root.setLevel(level)
        text = "\n".join(records)
        for secret in (proof, proof.split("|")[-1], settings.TENANT_PROOF_KEY, "v1|tenant", "v1|actor"):
            self.assertNotIn(secret, text)

    # RLS-06

    def test_a_reused_connection_starts_without_a_company(self):
        def backend():
            return self.run_sql("SELECT pg_backend_pid()")[0][0]

        def fresh():
            self.assertNothingSeen(("identity_organization", "identity_membership"))
            with transaction.atomic():
                self.assertNothingSeen(("identity_organization", "identity_membership"))
                tenancy.enter(self.org, ACTOR)
                self.assertEqual(self.run_sql("SELECT id FROM identity_organization"), [(UUID(self.org),)])

        def commit():
            with transaction.atomic():
                tenancy.enter(self.other_org, ACTOR)
                self.assertEqual(self.run_sql("SELECT id FROM identity_organization"), [(UUID(self.other_org),)])

        def rollback():
            with transaction.atomic():
                tenancy.enter(self.other_org, ACTOR)
                transaction.set_rollback(True)

        def cancelled():
            with self.assertRaises(DatabaseError), transaction.atomic():
                tenancy.enter(self.other_org, ACTOR)
                own = backend()
                with ThreadPoolExecutor(1) as pool:
                    pool.submit(self.elsewhere, "SELECT pg_sleep(0.3), pg_cancel_backend(%s)", own)
                    self.run_sql("SELECT pg_sleep(5)")

        def timeout():
            with self.assertRaises(DatabaseError), transaction.atomic():
                tenancy.enter(self.other_org, ACTOR)
                self.run_sql("SET LOCAL statement_timeout = 50")
                self.run_sql("SELECT pg_sleep(5)")

        def savepoint():
            with transaction.atomic():
                tenancy.enter(self.org, ACTOR)
                with transaction.atomic():
                    tenancy.enter(self.other_org, ACTOR)
                    transaction.set_rollback(True)
                self.assertEqual(self.run_sql("SELECT id FROM identity_organization"), [(UUID(self.org),)])
            with transaction.atomic():
                with transaction.atomic():
                    tenancy.enter(self.other_org, ACTOR)
                    transaction.set_rollback(True)
                self.assertNothingSeen(("identity_organization", "identity_membership"))

        same = backend()
        for ending in (commit, rollback, cancelled, timeout, savepoint):
            with self.subTest(ending=ending.__name__):
                ending()
                self.assertEqual(backend(), same)
                fresh()
        own = backend()
        with ThreadPoolExecutor(1) as pool:
            pool.submit(self.elsewhere, "SELECT pg_terminate_backend(%s)", own).result()
        with self.assertRaises(DatabaseError):
            backend()
        connection.close()
        self.assertNotEqual(backend(), own)
        fresh()

    def test_two_companies_at_once_on_a_few_reused_connections(self):
        people = {"worker": (self.worker, self.org), "neighbour": (self.neighbour, self.other_org)}

        def work(name):
            """Many alternating requests of both companies on this thread's one connection."""
            answers, backends = [], set()
            try:
                for turn in range(30):
                    client, org = people[("worker", "neighbour")[(turn + name) % 2]]
                    request = client.get("/auth/session/", secure=True).wsgi_request
                    context = trusted_context.TrustedContext(request)
                    with transaction.atomic():
                        actor = context.resolve(trusted_context.Phase.INITIAL, requires_qualified_person=False).actor
                        tenancy.enter(actor.organization_id, ACTOR)
                        rows = self.run_sql("SELECT DISTINCT organization_id::text FROM identity_membership")
                        backends.add(self.run_sql("SELECT pg_backend_pid()")[0][0])
                        transaction.set_rollback(turn % 3 == 0)
                    answers.append((rows == [(org,)], str(actor.organization_id) == org))
                return answers, backends
            finally:
                connections.close_all()

        with ThreadPoolExecutor(4) as pool:
            results = list(pool.map(work, range(4)))
        self.assertTrue(all(answer == (True, True) for answers, _ in results for answer in answers))
        self.assertEqual([len(backends) for _, backends in results], [1] * 4)

    # RLS-07

    def test_the_resolver_answers_only_the_proven_person(self):
        with transaction.atomic():
            for question in ("globiq_own_memberships()", "globiq_has_membership()", "globiq_own_invitation('x')"):
                self.assertRefusedSql(f"SELECT {question}")  # Nobody is proven.
            tenancy.prove_actor(self.member)
            [[own]] = self.run_sql("SELECT globiq_own_memberships()")
            own = json.loads(own) if isinstance(own, str) else own
            self.assertEqual([(row["id"], row["organization_id"]) for row in own], [(self.member_id, self.org)])
            self.assertEqual(set(own[0]), {"id", "organization_id", "organization_name", "role", "revision", "admin_grant"})
            self.assertNothingSeen(("identity_organization", "identity_membership"))  # The proof opens no table.
            other = self.proof("actor").replace(f"|{self.member}|", f"|{self.b}|", 1)
            self.offer(other, "actor")
            self.assertRefusedSql("SELECT globiq_own_memberships()")
        digest = self.one("SELECT digest FROM identity_invitation WHERE recipient_id=%s AND closed_at IS NULL", self.a)
        with transaction.atomic():
            self.assertEqual(tenancy.invited_to(self.a, digest), UUID(self.other_org))
            self.assertIsNone(tenancy.invited_to(self.member, digest))  # The secret of another person.
            self.assertIsNone(tenancy.invited_to(self.a, "0" * 64))
        for role_change in ("SET ROLE globiq_actor_resolver", "SET LOCAL ROLE globiq_actor_resolver"):
            self.assertRefusedSql(role_change)

    # RLS-08

    def test_foreign_and_missing_members_look_the_same(self):
        foreign = self.one("SELECT id FROM identity_membership WHERE organization_id=%s", self.other_org)
        changes = [self.change(self.admin, self.org, pk, "role", revision=1, role="REVIEWER") for pk in (foreign, uuid4())]
        changes += [self.change(self.admin, org, self.member_id, "role", revision=1, role="REVIEWER")
                    for org in (self.other_org, uuid4())]
        self.assertEqual({(reply.status_code, reply.content) for reply in changes}, {(404, changes[0].content)})

    # The composite key.

    def test_an_issuer_of_another_company_is_refused_for_everyone(self):
        foreign = self.one("SELECT id FROM identity_membership WHERE organization_id=%s", self.other_org)
        with self.owner() as owner, self.assertRaises(psycopg.errors.ForeignKeyViolation) as caught:
            owner.execute("INSERT INTO identity_invitation (id, issuer_id, organization_id, recipient_id, role, digest, "
                          "expires_at) VALUES (gen_random_uuid(), %s, %s, %s, 'VIEWER', 'x', clock_timestamp())",
                          [foreign, self.org, self.b])
        self.assertEqual(caught.exception.diag.constraint_name, "invitation_issuer_scope")

    # The worker path of WP-M5-02: its guards stay, and its company is its own only.


class PooledEffects(TwoCompanies):
    """RLS-06 on Django's native pool, with the settings of the product. Each borrower is another thread."""

    COMPANIES = "SELECT id::text FROM identity_organization"

    def setUp(self):
        super().setUp()
        connection.close()
        kept = {**connection.settings_dict}
        connection.settings_dict.update(pooled(connection.settings_dict))

        def restore():
            connection.close()
            connection.close_pool()
            connection.settings_dict.clear()
            connection.settings_dict.update(kept)

        self.addCleanup(restore)

    def limit(self, **options):
        """A smaller pool. The other settings stay those of the product."""
        connection.close()
        connection.close_pool()
        connection.settings_dict["OPTIONS"]["pool"].update(options)

    def borrow(self, work, *args):
        """Run `work` as one request does: on a connection of the pool, which goes back at the end."""
        def run():
            try:
                return work(*args)
            finally:
                connections.close_all()

        with ThreadPoolExecutor(1) as thread:
            return thread.submit(run).result()

    def backend(self):
        """The server process, after proof that this is the application's role and a pooled connection."""
        role, session, pid = self.run_sql("SELECT current_user, session_user, pg_backend_pid()")[0]
        self.assertEqual((role, session), (self.RUNTIME, self.RUNTIME))
        self.assertIsNotNone(connection.connection._pool)
        return pid

    def direct(self, statement, *params):
        """The same login outside the pool. PostgreSQL lets it cancel and end only its own backends."""
        with psycopg.connect(**connection.get_connection_params(), autocommit=True) as other:
            return other.execute(statement, params).fetchone()[0]

    def fresh(self, org):
        """What the next borrower finds: no company, and then only its own."""
        pid = self.backend()
        self.assertNothingSeen(("identity_organization", "identity_membership"))
        self.assertIn(self.run_sql("SELECT current_setting('globiq.tenant_proof', true)")[0][0], (None, ""))
        with transaction.atomic():
            self.assertNothingSeen(("identity_organization", "identity_membership"))
            tenancy.enter(org, ACTOR)
            self.assertEqual(self.run_sql(self.COMPANIES), [(org,)])
        return pid

    def test_the_next_borrower_of_the_same_connection_finds_no_company(self):
        def work(ending):
            pid = self.backend()
            if ending == "abandoned":
                transaction.atomic().__enter__()
                tenancy.enter(self.other_org, ACTOR)
                self.assertEqual(self.run_sql(self.COMPANIES), [(self.other_org,)])
                return pid  # The transaction is still open when the connection goes back.
            with transaction.atomic():
                tenancy.enter(self.other_org, ACTOR)
                self.assertEqual(self.run_sql(self.COMPANIES), [(self.other_org,)])
                if ending == "rollback":
                    transaction.set_rollback(True)
                elif ending == "savepoint":
                    with transaction.atomic():
                        tenancy.enter(self.org, ACTOR)
                        self.assertEqual(self.run_sql(self.COMPANIES), [(self.org,)])
                        transaction.set_rollback(True)
                    self.assertEqual(self.run_sql(self.COMPANIES), [(self.other_org,)])
                elif ending == "timeout":
                    self.run_sql("SET LOCAL statement_timeout = 50")
                    self.run_sql("SELECT pg_sleep(5)")
                elif ending == "cancelled":
                    with ThreadPoolExecutor(1) as other:
                        other.submit(self.direct, "SELECT pg_cancel_backend(%s) FROM pg_sleep(0.3)", pid)
                        self.run_sql("SELECT pg_sleep(5)")
            return pid

        self.limit(max_size=1)
        first = self.borrow(self.fresh, self.org)
        for ending in ("commit", "rollback", "savepoint", "cancelled", "timeout", "abandoned"):
            with self.subTest(ending=ending):
                if ending in ("cancelled", "timeout"):
                    with self.assertRaises(DatabaseError) as failure:
                        self.borrow(work, ending)
                    self.assertEqual(failure.exception.__cause__.sqlstate, "57014")
                else:
                    self.assertEqual(self.borrow(work, ending), first)
                self.assertEqual(self.borrow(self.fresh, self.org), first)

    def test_a_proof_of_the_last_borrower_opens_nothing(self):
        def leave(local):
            with transaction.atomic():
                tenancy.enter(self.other_org, ACTOR)
                proof = self.run_sql("SELECT current_setting('globiq.tenant_proof')")[0][0]
                self.run_sql("SELECT set_config('globiq.tenant_proof', %s, %s)", proof, local)
                self.assertEqual(self.run_sql(self.COMPANIES), [(self.other_org,)])
            return self.backend(), proof

        def replay(proof):
            pid = self.backend()
            self.assertNothingSeen()  # Also when the last borrower left it in the session.
            for local in (True, False):
                with transaction.atomic():
                    self.run_sql("SELECT set_config('globiq.tenant_proof', %s, %s)", proof, local)
                    self.assertNothingSeen()
            with transaction.atomic():
                tenancy.enter(self.org, ACTOR)
                self.assertEqual(self.run_sql(self.COMPANIES), [(self.org,)])
            return pid

        self.limit(max_size=1)
        with self.owner() as owner:
            readable = [name for name in RLS if owner.execute(
                "SELECT NOT has_table_privilege(%s, %s, 'SELECT')", [self.RUNTIME, name]).fetchone()[0]]
        for table in readable:
            self.sql(f"GRANT SELECT ON {table} TO {self.RUNTIME}")
            self.addCleanup(self.sql, f"REVOKE SELECT ON {table} FROM {self.RUNTIME}")
        for local in (True, False):
            with self.subTest(local=local):
                pid, proof = self.borrow(leave, local)
                self.assertEqual(self.borrow(replay, proof), pid)

    def test_a_connection_that_the_server_ended_is_replaced(self):
        def ended_while_borrowed():
            pid = self.backend()
            with transaction.atomic():
                tenancy.enter(self.other_org, ACTOR)
                self.direct("SELECT pg_terminate_backend(%s, 5000)", pid)
                self.run_sql("SELECT 1")

        self.limit(max_size=1)
        first = self.borrow(self.fresh, self.other_org)
        self.assertTrue(self.direct("SELECT pg_terminate_backend(%s, 5000)", first))  # Idle in the pool.
        try:
            second = self.borrow(self.fresh, self.org)
        except DatabaseError:
            self.fail("A borrower received the connection that the server had ended")
        self.assertNotEqual(second, first)
        with self.assertRaises(DatabaseError):
            self.borrow(ended_while_borrowed)
        third = self.borrow(self.fresh, self.org)
        self.assertNotIn(third, (first, second))
        self.assertEqual(self.borrow(self.fresh, self.other_org), third)

    def test_two_companies_at_once_share_two_connections(self):
        people = (self.worker, self.org), (self.neighbour, self.other_org)
        self.limit(max_size=2)

        def request(turn):
            client, org = people[turn % 2]
            resolved = trusted_context.TrustedContext(client.get("/auth/session/", secure=True).wsgi_request)
            with transaction.atomic():
                actor = resolved.resolve(trusted_context.Phase.INITIAL, requires_qualified_person=False).actor
                tenancy.enter(actor.organization_id, ACTOR)
                rows = self.run_sql("SELECT DISTINCT organization_id::text FROM identity_membership")
                pid = self.backend()
                transaction.set_rollback(turn % 3 == 0)
            return org, str(actor.organization_id) == org and rows == [(org,)], pid

        with ThreadPoolExecutor(6) as crowd:
            answers = list(crowd.map(lambda turn: self.borrow(request, turn), range(60)))
        self.assertEqual([right for _, right, _ in answers], [True] * 60)
        served = {org: {pid for company, _, pid in answers if company == org} for org in (self.org, self.other_org)}
        self.assertLessEqual(len(served[self.org] | served[self.other_org]), 2)
        self.assertTrue(served[self.org] & served[self.other_org])  # At least one connection served both.

    def test_a_full_pool_is_an_outage_and_ends_with_the_other_request(self):
        self.limit(max_size=1, timeout=0.3)

        def session():
            return self.worker.get("/auth/session/", secure=True).status_code

        with transaction.atomic():
            self.backend()
            self.assertEqual(self.borrow(session), 503)
        connection.close()
        self.assertEqual(self.borrow(session), 200)

    def test_the_pool_has_the_bounds_of_the_product(self):
        self.backend()
        self.assertEqual((connection.pool.min_size, connection.pool.max_size, connection.pool.timeout),
                         (POOL["min_size"], POOL["max_size"], POOL["timeout"]))
        self.assertEqual((connection.settings_dict["CONN_MAX_AGE"], connection.settings_dict["CONN_HEALTH_CHECKS"]),
                         (0, True))
        self.assertLessEqual(POOL["max_size"], 8)


class IsolationEffects(Looks, TradeEffects):
    """What needs a case, the worker, or an administrator. Inherits the companies of the trade exercises, not their tests."""

    # These need a superuser's connection, new login roles, temporary objects or the server log. No hosted role of the
    # product suites has them, and none gets a stronger right for a test.
    LOCAL_ONLY = ("test_preparing_the_isolation_never_writes_the_key_to_the_server_log",
                  "test_temporary_objects_of_the_application_open_nothing",
                  "test_a_restricted_owner_keeps_versions_of_the_proven_company_only",
                  "test_worker_custodian_can_lock_only_the_proven_company",
                  "test_the_worker_keeps_its_guards_and_sees_its_own_company_only")

    def administer(self, statement):
        """As the administrator of the cluster, who is the owner here. A hosted suite has another one."""
        self.sql(statement)

    def test_an_isolation_that_is_not_prepared_is_an_outage(self):
        # Not provisioned: the function has the restricted owner that a migration gives it.
        self.administer("ALTER FUNCTION globiq_own_memberships() OWNER TO " + self.SCHEMA_OWNER)
        try:
            self.assertEqual(self.context(self.worker).status_code, 503)
            self.assertEqual(self.worker.get(API + "trade-cases", secure=True).status_code, 503)
        finally:
            self.administer("ALTER FUNCTION globiq_own_memberships() OWNER TO " + tenancy.RESOLVER)
        self.assertEqual(self.context(self.worker).status_code, 200)

    def test_preparing_the_isolation_never_writes_the_key_to_the_server_log(self):
        """Also when the wrong role tries, when the preparation is refused, and when the server logs every statement."""
        key = hashlib.sha256(settings.TENANT_PROOF_KEY.encode()).digest().ljust(64, b"\0")
        pads = [bytes(byte ^ mask for byte in key).hex() for mask in (0x36, 0x5C)]
        start = self.SERVER_LOG.stat().st_size

        def prepare():
            call_command("provision_tenant_isolation", stdout=StringIO())

        with self.assertRaises(DatabaseError):  # The application.
            prepare()
        saved = dict(connection.settings_dict)
        connection.close()
        connection.settings_dict.update({name: settings.DATABASES["custody"][name] for name in ("USER", "PASSWORD")},
                                        OPTIONS={"options": "-c log_statement=all -c log_min_duration_statement=0"})
        try:
            self.sql(f"GRANT {tenancy.RESOLVER} TO {self.SCHEMA_OWNER}")
            try:
                with self.assertRaises(DatabaseError):
                    prepare()
            finally:
                self.sql(f"REVOKE {tenancy.RESOLVER} FROM {self.SCHEMA_OWNER}")
            prepare()
        finally:
            connection.close()
            connection.settings_dict.update(saved)
        with self.SERVER_LOG.open("rb") as log:
            log.seek(start)
            text = log.read().decode("utf-8", "replace")
        self.assertIn("must have no attributes and no members", text)  # This is the log of these attempts.
        self.assertIn(f"ALTER FUNCTION public.globiq_has_membership() OWNER TO {tenancy.RESOLVER}", text)
        self.assertNotIn("INSERT INTO public.identity_tenantproofkey", text)
        for secret in (*pads, settings.TENANT_PROOF_KEY):
            self.assertFalse(secret in text, "The key is in the server log")
        self.assertEqual(self.context(self.worker).status_code, 200)

    def test_temporary_objects_of_the_application_open_nothing(self):
        # A temporary view runs with the rights of the application.
        with transaction.atomic():
            self.run_sql("CREATE TEMP VIEW mine AS SELECT * FROM identity_membership")
            self.assertEqual(self.seen("mine"), 0)
            self.assertRefusedSql("CREATE TEMP VIEW pads AS SELECT * FROM identity_tenantproofkey; SELECT * FROM pads")
            # An object with the name of a real one, earlier in the search path, does not reach the verifier.
            self.run_sql("CREATE TEMP TABLE identity_tenantproofkey (singleton boolean, inner_pad bytea, outer_pad bytea)")
            self.run_sql("INSERT INTO pg_temp.identity_tenantproofkey VALUES (true, repeat('a', 64)::bytea, repeat('a', 64)::bytea)")
            tenancy.enter(self.org, ACTOR)
            self.assertEqual(self.seen("identity_organization"), 1)
            transaction.set_rollback(True)

    def test_foreign_and_missing_cases_look_the_same(self):
        self.allow_case(case_authority.CREATE)
        self.assertEqual(self.new_case().status_code, 201)
        with self.owner() as owner:
            [[case]] = owner.execute("SELECT id FROM identity_tradecase").fetchall()
        replies = [self.neighbour.get(f"{API}trade-cases/{pk}", secure=True) for pk in (case, uuid4())]
        self.assertEqual(replies[0].status_code, 404)
        self.assertEqual(replies[0].content, replies[1].content)
        self.assertEqual(sorted(name for name in replies[0].headers), sorted(name for name in replies[1].headers))
        self.assertNotIn(str(case), replies[0].content.decode())

    def test_a_restricted_owner_keeps_versions_of_the_proven_company_only(self):
        administrator = settings.DATABASES["custody"]["USER"]
        self.sql(f"ALTER FUNCTION keep_membership_version() OWNER TO {self.SCHEMA_OWNER}")
        try:
            reply = self.change(self.admin, self.org, self.member_id, "role", revision=1, role="REVIEWER")
            self.assertEqual(reply.status_code, 200)
            self.assertEqual(self.one("SELECT count(*) FROM identity_membershipversion WHERE membership_id=%s",
                                      self.member_id), 2)
            # Even the administrator cannot change a membership or a grant that no version would keep.
            for statement in ("UPDATE identity_membership SET revision=9", "UPDATE identity_admingrant SET revoked_at=now()"):
                with self.owner() as owner, self.assertRaises(psycopg.errors.InsufficientPrivilege):
                    owner.execute(statement)
        finally:
            self.sql(f"ALTER FUNCTION keep_membership_version() OWNER TO {administrator}")

    def test_a_membership_that_ends_during_the_wait_is_denied(self):
        def leave():
            self.sql("UPDATE identity_membership SET status='REMOVED' WHERE id=%s", self.member_id)

        self.allow_case(case_authority.CREATE)
        before = self.facts()
        [reply] = self.contend(lambda: self.org_lock(self.org), self.new_case, meanwhile=leave)
        self.assertEqual(reply.status_code, 404)
        self.assertEqual(self.facts(), before)

    def test_worker_custodian_can_lock_only_the_proven_company(self):
        role = workers.CUSTODIAN
        with self.owner() as owner:
            owner.execute(f"CREATE ROLE {role} NOLOGIN NOINHERIT NOBYPASSRLS")
            try:
                owner.execute(f"GRANT SELECT ON identity_organization TO {role}")
                owner.execute(f"GRANT SELECT (organization_id) ON identity_membership TO {role}")
                with transaction.atomic(using="custody"), connections["custody"].cursor() as cursor:
                    cursor.execute(f"SET LOCAL ROLE {role}")
                    cursor.execute("SELECT current_user, has_table_privilege('identity_membership','SELECT'), "
                                   "has_column_privilege('identity_membership','user_id','SELECT')")
                    self.assertEqual(cursor.fetchone(), (role, False, False))
                    with self.assertRaises(Denied):
                        locked_org(UUID(self.org), using="custody")
                    tenancy.enter(UUID(self.org), tenancy.Basis.CUSTODIAN, using="custody")
                    self.assertEqual(str(locked_org(UUID(self.org), using="custody").pk), self.org)
                    with self.assertRaises(Denied):
                        locked_org(UUID(self.other_org), using="custody")
            finally:
                owner.execute(f"DROP OWNED BY {role}; DROP ROLE {role}")

    def test_the_worker_keeps_its_guards_and_sees_its_own_company_only(self):
        login, secret = "globiq_local_executor_login", secrets.token_urlsafe(24)
        with self.owner() as owner:
            owner.execute(f"CREATE ROLE {workers.EXECUTOR_ROLE} NOLOGIN; CREATE ROLE {login} LOGIN NOINHERIT; "
                          f"GRANT {workers.EXECUTOR_ROLE} TO {login} WITH INHERIT FALSE, SET TRUE; "
                          f"GRANT SELECT ON identity_extractionworker, identity_membership, identity_organization, auth_user, "
                          f"identity_sessiongrant TO {workers.EXECUTOR_ROLE}")
            owner.execute(sql.SQL("ALTER ROLE {} PASSWORD {}").format(sql.Identifier(login), sql.Literal(secret)))
            actor = owner.execute("INSERT INTO auth_user (username, password, is_active, is_staff, is_superuser, "
                                  "first_name, last_name, email, date_joined) VALUES ('synthetic-worker', '!', false, "
                                  "false, false, '', '', '', now()) RETURNING id").fetchone()[0]
            owner.execute("INSERT INTO identity_extractionworker (organization_id, login_role, executor_login_role, "
                          "executor_principal, audit_actor_id, principal) VALUES (%s, 'x', %s, %s, %s, %s)",
                          [self.org, login, workers.EXECUTOR_PRINCIPAL, actor, workers.PRINCIPAL])
        saved = dict(connection.settings_dict)
        connection.close()
        connection.settings_dict.update(USER=login, PASSWORD=secret,
                                        OPTIONS={"options": f"-c role={workers.EXECUTOR_ROLE}"})
        try:
            with override_settings(EXTRACTION_WORKER_AUTHORITY_KEY=secrets.token_urlsafe(48)):
                with transaction.atomic():
                    self.assertEqual(str(workers.principal().organization_id), self.org)
                    self.assertEqual(str(locked_org(UUID(self.org)).pk), self.org)
                    self.assertEqual({str(pk) for pk in Membership.objects.values_list("organization_id", flat=True)},
                                     {self.org})
                    with self.assertRaises(Denied):
                        locked_org(UUID(self.other_org))
                # A membership in any company, also an ended one, still disqualifies the service account.
                self.sql("INSERT INTO identity_membership (id, organization_id, user_id, status, role, revision) VALUES "
                         "(gen_random_uuid(), %s, %s, 'REMOVED', 'VIEWER', 1)", self.other_org, actor)
                with self.assertRaises(Denied), transaction.atomic():
                    workers.principal()
        finally:
            connection.close()
            connection.settings_dict.update(saved)
            with self.owner() as owner:
                owner.execute("TRUNCATE identity_extractionworker CASCADE")
                owner.execute("DELETE FROM identity_membership WHERE user_id=%s", [actor])
                owner.execute("DELETE FROM auth_user WHERE id=%s", [actor])
                owner.execute(f"DROP OWNED BY {workers.EXECUTOR_ROLE}; DROP ROLE {login}; "
                              f"DROP ROLE {workers.EXECUTOR_ROLE}")


for name in [name for name in vars(TradeEffects) if name.startswith("test_")]:
    setattr(IsolationEffects, name, None)  # They run once, in their own class.
