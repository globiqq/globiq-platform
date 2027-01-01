"""Distinct isolation proofs against migrated product state and existing ports."""

from concurrent.futures import ThreadPoolExecutor
import json
from threading import Event
from time import monotonic, sleep
import unittest
from unittest.mock import patch
from uuid import uuid4

from django.db import DatabaseError, connection, connections
from psycopg import errors

from authorization_cases import AuthorizationCases
from command_cases import CommandCases
from fixture_adapter import COMPARISON, FixtureOwner, reset_resource
import fixture_command
from fixture_command import FOREIGN, Reply
from globiq.platform.authorization.ports import Decision, Result
from globiq.platform.authorization.services import AuthorizationPort
from globiq.platform.identity import tenancy
from globiq.platform.identity.membership.models import Membership
from wp_m2_01 import MIGRATOR, RUNNER

ACTIVE_INDEX = "identity_one_active_membership"


def emit(case, **observed):
    print(json.dumps({"case": case, "evidence_class": "EXECUTED_PRODUCT", **observed}), flush=True)


def pid(db):
    return db.execute("SELECT pg_backend_pid()").fetchone()[0]


class ProductCases(unittest.TestCase):
    def wait_for_blocker(self, observer, waiter_pid, holder_pid, future):
        self.assertNotEqual(waiter_pid, holder_pid)
        until = monotonic() + 5
        while monotonic() < until and not future.done():
            blockers = observer.execute("SELECT pg_blocking_pids(%s)", (waiter_pid,)).fetchone()[0]
            if holder_pid in blockers:
                return {"waiter_pid": waiter_pid, "holder_pid": holder_pid}
            sleep(0.01)
        self.fail("Expected PostgreSQL blocking relationship was not observed")

    def locked_writer(self, write, read, *, keep_lock=False):
        ready = Event()
        waiter = []

        def announce(waiter_pid):
            waiter.append(waiter_pid)
            ready.set()

        with ThreadPoolExecutor(max_workers=1) as pool, self.cluster.connect(MIGRATOR) as writer:
            with writer.transaction():
                write(writer)
                future = pool.submit(read, announce)
                self.assertTrue(ready.wait(5), "Waiter did not reach PostgreSQL")
                observed = self.wait_for_blocker(writer, waiter[0], pid(writer), future)
                if keep_lock:
                    future.result(timeout=6)
            return future.result(timeout=9), observed

    def django_waiter(self, run, announce):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT pg_backend_pid()")
                announce(cursor.fetchone()[0])
            return run()
        finally:
            connections.close_all()

    def authorization(self):
        # Reuse the existing product-path harness without running its other cases twice.
        proof = AuthorizationCases()
        proof.actors = self.authorization_actors
        reset_resource(proof.actors)
        proof.members = dict(Membership.objects.using("custody").values_list("user_id", "id"))
        proof.port = AuthorizationPort(FixtureOwner())
        return proof

    def test_catalog_confirms_migrated_constraints_and_runner_privileges(self):
        with self.cluster.connect(RUNNER) as db:
            active = db.execute("""
                SELECT i.indisunique, i.indisvalid, pg_get_indexdef(i.indexrelid,1,true),
                       pg_get_expr(i.indpred,i.indrelid)
                FROM pg_index i WHERE i.indexrelid='proof.identity_one_active_membership'::regclass
            """).fetchone()
            self.assertEqual(active[:3], (True, True, "user_id"))
            self.assertIn("'ACTIVE'", active[3])
            rows = db.execute("""
                SELECT conrelid::regclass::text, confrelid::regclass::text, pg_get_constraintdef(oid), convalidated
                FROM pg_constraint
                WHERE contype='f' AND connamespace='proof'::regnamespace AND conrelid IN (
                    'proof.identity_accountsecurity'::regclass, 'proof.identity_membership'::regclass,
                    'proof.identity_committedintent'::regclass)
            """).fetchall()
            actual = {(table, parent): (definition, valid) for table, parent, definition, valid in rows}
            for table, parent, column in (
                ("identity_accountsecurity", "auth_user", "user_id"),
                ("identity_membership", "identity_organization", "organization_id"),
                ("identity_membership", "auth_user", "user_id"),
                ("identity_committedintent", "identity_auditdecisionrecord", "audit_id"),
            ):
                definition, valid = actual[(table, parent)]
                self.assertTrue(valid)
                self.assertTrue(definition.startswith(f"FOREIGN KEY ({column})"))
            protected = {name for name, on, forced in db.execute("""
                SELECT relname, relrowsecurity, relforcerowsecurity FROM pg_class
                WHERE relnamespace='proof'::regnamespace AND relkind='r' AND relname LIKE 'identity_%'
            """).fetchall() if on and forced}
            self.assertEqual(protected, {name for name, kind in tenancy.TABLES.items() if kind is tenancy.Table.TENANT})
            self.assertEqual(db.execute("SELECT count(*) FROM proof.identity_membership").fetchone(), (0,))
            privileges = db.execute("""
                SELECT has_schema_privilege('proof','CREATE'),
                       has_table_privilege('identity_membership','INSERT'),
                       has_column_privilege('auth_user','last_login','UPDATE'),
                       has_column_privilege('auth_user','password','UPDATE'),
                       has_table_privilege('identity_auditdecisionrecord','INSERT'),
                       has_table_privilege('identity_auditdecisionrecord','UPDATE,DELETE,TRUNCATE')
            """).fetchone()
            self.assertEqual(privileges, (False, False, True, False, True, False))
        emit("product_catalog", index=ACTIVE_INDEX, predicate=active[3],
             foreign_keys=rows, runner_privileges=privileges, product_rls_active=sorted(protected))

    def test_direct_activation_race_is_decided_by_the_product_partial_index(self):
        first, second = self.racing_memberships

        def activate(db, membership_id):
            return db.execute("UPDATE proof.identity_membership SET status='ACTIVE' WHERE id=%s", (membership_id,))

        def write(db):
            self.assertEqual(activate(db, first).rowcount, 1)

        def read(announce):
            with self.cluster.connect(MIGRATOR) as db:
                announce(pid(db))
                with self.assertRaises(errors.UniqueViolation) as caught:
                    activate(db, second)
                return caught.exception.sqlstate, caught.exception.diag.constraint_name

        (state, constraint), observed = self.locked_writer(write, read)
        self.assertEqual((state, constraint), ("23505", ACTIVE_INDEX))
        with self.cluster.connect(MIGRATOR) as db:  # Of two companies, so RUNNER cannot see both.
            rows = db.execute("""
                SELECT id, status FROM proof.identity_membership WHERE user_id=%s ORDER BY status
            """, (self.racing_user,)).fetchall()
        self.assertEqual(rows, [(first, "ACTIVE"), (second, "SUSPENDED")])
        emit("direct_product_activation_race", **observed, sqlstate=state, constraint=constraint,
             active_count=1, writer=MIGRATOR, surface="direct SQL on disposable product tables")

    def test_owner_revision_change_while_read_waits_blocks_stale_disclosure(self):
        proof = self.authorization()
        request = proof.authenticated_request("contributor")
        before = proof.effects()

        def write(db):
            db.execute("UPDATE proof.wp_m2_04_resource SET revision=2 WHERE id=%s", (COMPARISON,))

        result, observed = self.locked_writer(
            write, lambda announce: self.django_waiter(lambda: proof.detail(request), announce),
        )
        self.assertEqual(result, Result(Decision.DENY, "stale_revision"))
        self.assertEqual(proof.effects(), before)
        fresh = proof.detail(request, expected=proof.revisions("contributor", resource=2))
        self.assertEqual(fresh.decision, Decision.ALLOW)
        self.assertEqual(proof.effects(), tuple(n + 1 for n in before))
        emit("authorization_owner_revision_race", **observed, stale_result=result.reason, fresh_result="ALLOW",
             resource_owner="synthetic WP-M2-04 adapter")

    def test_owner_lock_timeout_fails_closed_without_protected_payload(self):
        proof = self.authorization()
        request = proof.authenticated_request("contributor")
        before = proof.effects()
        states = []

        def write(db):
            db.execute("SELECT id FROM proof.wp_m2_04_resource WHERE id=%s FOR UPDATE", (COMPARISON,))

        def record_state(execute, sql, params, many, context):
            try:
                return execute(sql, params, many, context)
            except DatabaseError as exc:
                states.append(exc.__cause__.sqlstate)
                raise

        def read():
            with connection.cursor() as cursor:
                cursor.execute("SET lock_timeout='1800ms'")
            with connection.execute_wrapper(record_state):
                return proof.detail(request)

        result, observed = self.locked_writer(
            write, lambda announce: self.django_waiter(read, announce), keep_lock=True,
        )
        self.assertEqual(states, ["55P03"])
        self.assertEqual(result, Result(Decision.UNKNOWN, "dependency_unavailable"))
        self.assertEqual(proof.effects(), before)
        self.assertEqual(proof.detail(request).decision, Decision.ALLOW)
        emit("authorization_owner_lock_timeout", **observed, sqlstate="55P03", decision="UNKNOWN",
             protected_payload_returned=False)

    def test_competing_new_intents_on_same_revision_commit_one_effect(self):
        harness = CommandCases()
        harness.actors = self.command_actors
        harness.setUp()
        first, second = harness.request, harness.session("actor")
        second_key = str(uuid4())
        before = harness.evidence()[1]
        original = fixture_command._apply
        entered, release, ready = Event(), Event(), Event()
        pids = {}

        def pause_after_write(*args):
            effect = original(*args)
            entered.set()
            if not release.wait(10):
                self.fail("Writer was not released")
            return effect

        def submit(label, request, key):
            def announce(process):
                pids[label] = process
                if label == "second":
                    ready.set()
            return self.django_waiter(lambda: harness.command.submit(request, key, harness.payload), announce)

        with patch.object(fixture_command, "_apply", side_effect=pause_after_write) as applied:
            with ThreadPoolExecutor(max_workers=2) as pool, self.cluster.connect(RUNNER) as observer:
                winner = pool.submit(submit, "first", first, harness.key)
                try:
                    self.assertTrue(entered.wait(6), "First transaction did not reach effect")
                    loser = pool.submit(submit, "second", second, second_key)
                    self.assertTrue(ready.wait(5), "Second transaction did not connect")
                    observed = self.wait_for_blocker(observer, pids["second"], pids["first"], loser)
                finally:
                    release.set()
                self.assertEqual(winner.result(timeout=9).status, "COMMITTED")
                self.assertEqual(loser.result(timeout=9), Reply("CONFLICT"))
            self.assertEqual(applied.call_count, 1)
        self.assertEqual(harness.evidence(), ((2, harness.payload["increment"]), tuple(n + 1 for n in before)))
        self.assertEqual(harness.sql("SELECT revision,value FROM proof.wp_m2_05_resource WHERE id=%s", (FOREIGN,)),
                         (1, 0))
        emit("cross_intent_revision_race", **observed, outcomes=["COMMITTED", "CONFLICT"],
             deltas={"effect": 1, "audit": 1, "receipt": 1}, unrelated_tenant_preserved=True,
             command="WP-M2-05 synthetic owner using product BE-M12")
