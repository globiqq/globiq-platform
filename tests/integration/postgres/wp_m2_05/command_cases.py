"""Exercise the actual audit and receipt stores with a first-party synthetic command."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import io
from threading import Event
from time import monotonic, sleep
import unittest
from unittest.mock import patch
from uuid import uuid4

from django.db import DatabaseError, IntegrityError, OperationalError, connection, connections, transaction
from django.test import Client

from globiq.platform.audit.intents import Intent, IntentConflict
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
from globiq.platform.audit.services import Unavailable, locked_receipt
from globiq.platform.identity.services import revoke_all
from sign_in_fixture import enrolled
from wp_m2_01 import RUNNER

import fixture_command
from fixture_command import CREDENTIAL, DATA, FOREIGN, FOREIGN_ORG, ORG, RESOURCE, SECOND, FixtureCommand, Reply

AUDIT = "identity_auditdecisionrecord"
INTENT = "identity_committedintent"
EFFECT = "wp_m2_05_effect"


class CommandCases(unittest.TestCase):
    def setUp(self):
        self.command = FixtureCommand()
        self.key = str(uuid4())
        self.payload = {"resource_id": RESOURCE, "revision": DATA["revision"], "increment": DATA["increment"]}
        self.sql("""
            UPDATE proof.wp_m2_05_resource SET revision=%s, policy_revision=%s,
                value=0, allowed_effect=true, allowed_disclosure=true
        """, (DATA["revision"], DATA["policy_revision"]))
        self.request = self.session("actor")

    def session(self, actor):
        client = Client(enforce_csrf_checks=True)
        csrf = client.get("/auth/csrf/", secure=True).json()["csrfToken"]
        login = client.post(
            "/auth/login/", {"email": enrolled(f"synthetic-m205-{actor}"), "password": CREDENTIAL},
            content_type="application/json", secure=True, HTTP_ORIGIN="https://testserver",
            HTTP_X_CSRFTOKEN=csrf,
        )
        self.assertEqual(login.status_code, 204)
        response = client.get("/auth/session/", secure=True)
        self.assertEqual(response.json(), {"userId": self.actors[actor][0]})
        return response.wsgi_request

    def sql(self, sql, params=()):
        with connection.cursor() as cursor:
            cursor.execute(sql, params)
            if cursor.description is not None:
                return cursor.fetchone()

    def admin(self, statement):
        self.cluster.verify_receipt(self.cluster.receipt)
        self.cluster.admin(statement, database=self.cluster.name)

    def evidence(self):
        state = self.sql("SELECT revision, value FROM proof.wp_m2_05_resource WHERE id=%s", (RESOURCE,))
        (effects,) = self.sql("SELECT count(*) FROM proof.wp_m2_05_effect")
        return state, (effects, AuditDecisionRecord.objects.count(), CommittedIntent.objects.count())

    def submit(self, **changes):
        return self.command.submit(self.request, self.key, {**self.payload, **changes})

    def reconcile(self):
        return self.command.reconcile(self.request, self.key, self.payload)

    def bound_intent(self, **changes):
        actor, member = self.actors["actor"]
        return Intent.bind(**{
            "key": self.key, "actor_id": actor, "membership_id": member, "organization_id": ORG,
            "operation": "synthetic_increment", "purpose": "synthetic_proof", "resource_id": RESOURCE,
            "resource_revision": self.payload["revision"], "schema_version": 1,
            "fields": (self.payload["increment"],), **changes,
        })

    def test_first_replay_and_new_intent_commit_only_their_own_evidence(self):
        _, counts = self.evidence()
        result = self.submit()
        self.assertEqual(result.status, "COMMITTED")
        self.assertIsNotNone(result.effect_id)
        first = self.evidence()
        self.assertEqual(first, ((2, DATA["increment"]), tuple(n + 1 for n in counts)))
        reordered = {key: self.payload[key] for key in reversed(self.payload)}
        self.assertEqual(self.command.submit(self.request, self.key, reordered), result)
        self.assertEqual(self.evidence(), first)
        second = self.command.submit(self.request, str(uuid4()), {**self.payload, "revision": 2})
        self.assertEqual(second.status, "COMMITTED")
        self.assertNotEqual(second.effect_id, result.effect_id)
        self.assertEqual(self.evidence(), ((3, 2 * DATA["increment"]), tuple(n + 2 for n in counts)))
        receipt = CommittedIntent.objects.select_related("audit").get(effect_id=result.effect_id)
        audit = receipt.audit
        self.assertEqual((audit.actor_id, audit.membership_id), self.actors["actor"])
        self.assertEqual((audit.organization_id, audit.resource_id, audit.decision), (ORG, RESOURCE, "APPLIED"))
        self.assertEqual((audit.before_revision, audit.after_revision, audit.policy_revision), (1, 2, 1))
        self.assertEqual((audit.operation, audit.purpose), ("synthetic_increment", "synthetic_proof"))
        self.assertIsNotNone(audit.correlation_id)
        self.assertIsNotNone(audit.recorded_at)

    def test_changed_payload_revision_resource_and_namespace_binding_conflict(self):
        self.assertEqual(self.submit().status, "COMMITTED")
        first = self.evidence()
        self.assertEqual(self.submit(increment=3), Reply("CONFLICT"))
        self.assertEqual(self.submit(revision=2), Reply("CONFLICT"))
        self.assertEqual(self.submit(resource_id=SECOND), Reply("CONFLICT"))
        for scope in ({"operation": "other_action"}, {"purpose": "other_purpose"},
                      {"organization_id": FOREIGN_ORG}, {"schema_version": 2}, {"membership_id": uuid4()}):
            with self.subTest(scope=next(iter(scope))):
                with self.assertRaises(IntentConflict), transaction.atomic():
                    locked_receipt(self.bound_intent(**scope))
        self.assertEqual(self.evidence(), first)

    def test_cross_actor_and_tenant_key_reuse_cannot_disclose_first_effect(self):
        own = self.submit()
        self.assertEqual(own.status, "COMMITTED")
        peer, outsider = self.session("peer"), self.session("foreign")
        self.assertEqual(self.command.reconcile(peer, self.key, self.payload), Reply("NO_COMMITTED_RESULT"))
        self.assertEqual(self.command.reconcile(outsider, self.key, self.payload), Reply("DENIED"))
        self.assertEqual(self.submit(resource_id=FOREIGN), Reply("DENIED"))
        foreign_payload = {**self.payload, "resource_id": FOREIGN}
        self.assertEqual(self.command.reconcile(outsider, self.key, foreign_payload), Reply("NO_COMMITTED_RESULT"))
        foreign = self.command.submit(outsider, self.key, foreign_payload)
        self.assertEqual(foreign.status, "COMMITTED")
        self.assertNotEqual(own.effect_id, foreign.effect_id)
        self.assertEqual(self.reconcile(), own)

    def test_concurrent_identical_submissions_share_one_commit(self):
        entered, release, follower_ready = Event(), Event(), Event()
        pids = {}
        first_request, second_request = self.request, self.session("actor")
        original = fixture_command._apply
        before = self.evidence()[1]

        def pause_effect(*args):
            effect = original(*args)
            entered.set()
            if not release.wait(8):
                raise AssertionError("Concurrent proof failed to release writer")
            return effect

        def submit(label, request):
            try:
                pids[label] = self.sql("SELECT pg_backend_pid()")[0]
                if label == "second":
                    follower_ready.set()
                return self.command.submit(request, self.key, self.payload)
            finally:
                connections.close_all()

        with patch.object(fixture_command, "_apply", side_effect=pause_effect) as apply:
            with ThreadPoolExecutor(max_workers=2) as pool:
                first = pool.submit(submit, "first", first_request)
                try:
                    self.assertTrue(entered.wait(7), "First command did not reach its database effect")
                    second = pool.submit(submit, "second", second_request)
                    self.assertTrue(follower_ready.wait(5), "Second connection was not opened")
                    self.assertNotEqual(pids["first"], pids["second"])
                    deadline = monotonic() + 5
                    while monotonic() < deadline and not second.done():
                        if pids["first"] in self.sql("SELECT pg_blocking_pids(%s)", (pids["second"],))[0]:
                            break
                        sleep(0.01)
                    else:
                        self.fail("Second submission did not wait on the first PostgreSQL transaction")
                finally:
                    release.set()
                result = first.result(timeout=8)
                self.assertEqual(result.status, "COMMITTED")
                self.assertEqual(second.result(timeout=8), result)
            self.assertEqual(apply.call_count, 1)
        self.assertEqual(self.evidence(), ((2, DATA["increment"]), tuple(n + 1 for n in before)))

    def test_unknown_commit_after_actual_commit_is_reconciled_without_effect(self):
        before = self.evidence()[1]
        commit = connection.commit

        def committed_without_acknowledgement():
            commit()
            raise OperationalError("Synthetic lost commit acknowledgement")

        with patch.object(connection, "commit", side_effect=committed_without_acknowledgement):
            self.assertEqual(self.submit(), Reply("UNKNOWN"))
        connection.close()
        durable = CommittedIntent.objects.get(key_digest=self.bound_intent().key_digest)
        original_state = self.evidence()
        self.assertEqual(original_state, ((2, DATA["increment"]), tuple(n + 1 for n in before)))
        self.assertEqual(self.reconcile(), Reply("COMMITTED", durable.effect_id))
        self.assertEqual(self.evidence(), original_state)

    def test_revoked_session_cannot_reconcile_or_repeat(self):
        self.assertEqual(self.submit().status, "COMMITTED")
        before = self.evidence()
        revoke_all(self.actors["actor"][0])
        self.assertEqual(self.reconcile(), Reply("DENIED"))
        self.assertEqual(self.submit(), Reply("DENIED"))
        self.assertEqual(self.evidence(), before)

    def test_suspended_stale_and_withdrawn_rights_block_replay(self):
        result = self.submit()
        self.assertEqual(result.status, "COMMITTED")
        counts = self.evidence()[1]
        actor = self.actors["actor"][0]
        self.admin(f"UPDATE proof.identity_membership SET status='SUSPENDED' WHERE user_id={actor}")
        try:
            self.assertEqual(self.reconcile(), Reply("DENIED"))
        finally:
            self.admin(f"UPDATE proof.identity_membership SET status='ACTIVE' WHERE user_id={actor}")
        self.admin(f"UPDATE proof.identity_membership SET revision=2 WHERE user_id={actor}")
        try:
            self.assertEqual(self.reconcile(), Reply("DENIED"))
        finally:
            self.admin(f"UPDATE proof.identity_membership SET revision=1 WHERE user_id={actor}")
        for field, value, restore in (
            ("allowed_disclosure", False, True), ("allowed_effect", False, True),
            ("revision", 3, 2), ("policy_revision", 2, 1),
        ):
            with self.subTest(field=field):
                self.sql(f"UPDATE proof.wp_m2_05_resource SET {field}=%s WHERE id=%s", (value, RESOURCE))
                self.assertEqual(self.reconcile(), Reply("DENIED"))
                self.assertEqual(self.submit(), Reply("DENIED"))
                self.sql(f"UPDATE proof.wp_m2_05_resource SET {field}=%s WHERE id=%s", (restore, RESOURCE))
        self.assertEqual(self.reconcile(), result)
        self.assertEqual(self.evidence()[1], counts)

    @contextmanager
    def without_insert(self, table):
        self.admin(f"REVOKE INSERT ON proof.{table} FROM {RUNNER}")
        try:
            yield
        finally:
            self.admin(f"GRANT INSERT ON proof.{table} TO {RUNNER}")

    def test_effect_audit_and_receipt_insert_failures_roll_back_everything(self):
        before = self.evidence()
        for table in (EFFECT, AUDIT, INTENT):
            with self.subTest(failed_insert=table), self.without_insert(table):
                self.assertEqual(self.submit(), Reply("UNAVAILABLE"))
                self.assertEqual(self.evidence(), before)
                self.assertEqual(self.reconcile(), Reply("NO_COMMITTED_RESULT"))
        self.assertEqual(self.submit().status, "COMMITTED")
        self.assertEqual(self.evidence()[1], tuple(n + 1 for n in before[1]))

    def test_missing_and_in_progress_receipts_cannot_become_success(self):
        before = self.evidence()
        self.assertEqual(self.reconcile(), Reply("NO_COMMITTED_RESULT"))
        intent = self.bound_intent()
        with transaction.atomic():
            self.assertIsNone(locked_receipt(intent))

            def competing_reconciliation():
                try:
                    self.sql("SET lock_timeout = '150ms'")
                    return self.reconcile()
                finally:
                    connections.close_all()

            with ThreadPoolExecutor(max_workers=1) as pool:
                result = pool.submit(competing_reconciliation).result(timeout=6)
                self.assertEqual(result, Reply("UNKNOWN"))
        self.assertEqual(self.reconcile(), Reply("NO_COMMITTED_RESULT"))
        self.assertEqual(self.evidence(), before)

    def test_runtime_cannot_update_delete_or_truncate_committed_evidence(self):
        self.assertEqual(self.submit().status, "COMMITTED")
        before = self.evidence()
        for table in (AUDIT, INTENT):
            column = "decision" if table == AUDIT else "key_digest"
            for sql in (f"UPDATE proof.{table} SET {column}={column}",
                        f"DELETE FROM proof.{table}", f"TRUNCATE proof.{table}"):
                with self.subTest(sql=sql):
                    with self.assertRaises(DatabaseError) as caught, transaction.atomic():
                        self.sql(sql)
                    self.assertEqual(caught.exception.__cause__.sqlstate, "42501")
        self.assertEqual(self.evidence(), before)

    def test_malformed_inputs_and_sensitive_payload_never_enter_audit_or_telemetry(self):
        marker = DATA["fictional_private_content"]
        before = self.evidence()
        invalid_examples = (
            ("x" * 200, self.payload), (marker, self.payload),
            (self.key, {**self.payload, "source": marker}),
            (self.key, {**self.payload, "increment": marker}),
            (self.key, {**self.payload, "revision": True}),
        )
        with patch("sys.stdout", new_callable=io.StringIO) as stdout, patch("sys.stderr", new_callable=io.StringIO) as stderr:
            for key, payload in invalid_examples:
                self.assertEqual(self.command.submit(self.request, key, payload), Reply("INVALID"))
            self.assertEqual(self.evidence(), before)
            result = self.submit()
        self.assertEqual(result.status, "COMMITTED")
        row = CommittedIntent.objects.get(effect_id=result.effect_id)
        captured = repr(row.audit.__dict__) + repr(row.__dict__) + stdout.getvalue() + stderr.getvalue() + repr(result)
        self.assertFalse(any(secret in captured for secret in (marker, self.key, CREDENTIAL)),
                         "Sensitive content entered audit or telemetry")

    def test_receipt_uniqueness_and_transaction_preconditions_are_enforced(self):
        with self.assertRaises(Unavailable):
            locked_receipt(self.bound_intent())
        result = self.submit()
        self.assertEqual(result.status, "COMMITTED")
        receipt = CommittedIntent.objects.get(effect_id=result.effect_id)
        audit = receipt.audit
        with self.assertRaises(IntegrityError) as caught, transaction.atomic():
            duplicate = AuditDecisionRecord.objects.create(
                actor_id=audit.actor_id, membership_id=audit.membership_id, organization_id=audit.organization_id,
                operation=audit.operation, purpose=audit.purpose, resource_id=audit.resource_id,
                resource_revision=audit.resource_revision, decision=audit.decision,
                policy_revision=audit.policy_revision, membership_revision=audit.membership_revision,
                before_revision=audit.before_revision, after_revision=audit.after_revision,
                correlation_id=uuid4(),
            )
            CommittedIntent.objects.create(
                actor_id=receipt.actor_id, key_digest=receipt.key_digest, payload_digest=receipt.payload_digest,
                effect_id=uuid4(), audit=duplicate,
            )
        self.assertEqual(caught.exception.__cause__.diag.constraint_name, "committed_intent_actor_key_unique")
        self.assertFalse(AuditDecisionRecord.objects.filter(pk=duplicate.pk).exists())
