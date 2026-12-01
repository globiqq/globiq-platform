"""Actual PostgreSQL authorization, fencing and process-restart oracles."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import replace
from datetime import timedelta
import json
import os
from pathlib import Path
import select
import subprocess
import sys
from threading import Barrier, Event
from time import sleep
import unittest
from unittest.mock import patch
from uuid import UUID, uuid4

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import DatabaseError, IntegrityError, connection, connections, transaction
from django.test import override_settings
from django.urls import Resolver404, resolve
from django.utils import timezone

from globiq.capabilities.trade_execution.documents import extraction, extraction_jobs as jobs
from globiq.capabilities.trade_execution.documents import mock_extractor, services, storage_lifecycle
from globiq.capabilities.trade_execution.documents.extraction_job_models import ExtractionJob, ExtractionWorker
from globiq.capabilities.trade_execution.documents.extraction_models import (
    CANDIDATES, PROCESSING_ACTIONS, REQUEST, SOURCE, STATUS, STORE, SUBMIT, FieldCandidate,
)
from globiq.capabilities.trade_execution.documents.models import DocumentVersion
from globiq.capabilities.trade_execution.documents.staging import FIXTURES, CustodyUnavailable
from globiq.platform.audit.intents import IntentConflict
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
from globiq.platform.audit.services import Unavailable
from globiq.platform.authorization import extraction_authority, extraction_worker_authority
from globiq.platform.identity.membership.models import Membership
from globiq.platform.identity.membership.services import Denied
from globiq.platform.identity.models import AccountSecurity, SessionGrant
from globiq.platform.identity.services import revoke_all, session_digest
from storage_cases import StorageCases
from worker_transport import CUSTODIAN, WORKER


class WorkerCases(unittest.TestCase):
    def setUp(self):
        self.storage = StorageCases()
        self.storage.cluster, self.storage.root, self.storage.staging = self.cluster, self.root, self.staging
        self.storage.fixtures = {"runTest": self.fixtures[self._testMethodName]}
        self.storage.setUp()
        self.source, self.request = self.storage.source, self.storage.request
        self.database = self.worker_db.login()
        anchor = get_user_model().objects.using("custody").create(
            username=f"synthetic-audit-{uuid4().hex}", password="!", is_active=False,
        )
        with self.source.intake.custodian(CUSTODIAN):
            self.service = ExtractionWorker.objects.using("custody").create(
                organization_id=self.source.case.organization_id, login_role=self.database["USER"], audit_actor=anchor,
            )

    @contextmanager
    def worker(self):
        db = connections["default"]
        original = db.settings_dict
        db.close()
        db.settings_dict = {**original, **self.database}
        try:
            with db.cursor() as cursor:
                cursor.execute("SELECT current_database(), session_user, current_setting('server_version_num')")
                self.assertEqual(cursor.fetchone(), (self.cluster.name, self.database["USER"], "170011"))
                cursor.execute("SET ROLE globiq_extraction_worker")
            yield db
        finally:
            db.close()
            db.settings_dict = original

    def human(self, version, action, *, attempt=None, revoke=False, actor="owner", fields=None):
        with self.source.intake.custodian(extraction_authority.CUSTODIAN):
            return extraction_authority.provision(
                **self.source.grant_args(version, actor), action=action, attempt_id=attempt, revoke=revoke,
                fields=fields, using="custody",
            )

    def grant(self, version, attempt, action, *, revoke=False, expires=None):
        with self.source.intake.custodian(CUSTODIAN):
            return extraction_worker_authority.provision(
                job_id=attempt, organization_id=version.organization_id, action=action,
                expires_at=expires or timezone.now() + timedelta(minutes=15), revoke=revoke, using="custody",
            )

    def setup_request(self, version, actor="owner"):
        for action in (REQUEST, SOURCE, STATUS):
            self.human(version, action, actor=actor)

    def enqueue(self, version, *, key=None, request=None, **options):
        return jobs.enqueue(request or self.request, **self.source.args(version), key=key or str(uuid4()), **options)

    def pending(self, *, allowed=True, version=None):
        version = version or self.storage.managed()
        self.setup_request(version)
        attempt = UUID(self.enqueue(version)["attempt_id"])
        for action in PROCESSING_ACTIONS:
            self.human(version, action, attempt=attempt)
            if allowed:
                self.grant(version, attempt, action)
        return version, attempt

    @staticmethod
    def candidates(source):
        return mock_extractor.extract(
            source.data, fixture_id=source.fixture_id, family=source.family, profile=source.profile,
        )

    @contextmanager
    def block_insert(self, table):
        with connections["custody"].cursor() as cursor:
            cursor.execute(f"ALTER TABLE {table} ADD CONSTRAINT worker_test_failure CHECK (false) NOT VALID")
        try:
            yield
        finally:
            with connections["custody"].cursor() as cursor:
                cursor.execute(f"ALTER TABLE {table} DROP CONSTRAINT worker_test_failure")

    def test_atomic_enqueue_and_synchronous_mode_cannot_consume_it(self):
        version = self.storage.managed()
        self.setup_request(version)
        key = str(uuid4())
        for table in ("identity_extractionjob", "identity_auditdecisionrecord", "identity_committedintent"):
            with self.subTest(table=table), self.block_insert(table), self.assertRaises(Unavailable):
                self.enqueue(version, key=key)
            self.assertFalse(ExtractionJob.objects.filter(version_id=version.pk).exists())
        status = self.enqueue(version, key=key)
        self.assertEqual(self.enqueue(version, key=key, reconcile_only=True), status)
        attempt = UUID(status["attempt_id"])
        self.assertEqual(ExtractionJob.objects.get(pk=attempt).state, "READY")
        self.assertEqual(CommittedIntent.objects.filter(effect_id=attempt).count(), 1)
        for action in PROCESSING_ACTIONS:
            self.human(version, action, attempt=attempt)
        with self.assertRaises(Denied):
            extraction.process(self.request, **self.source.args(version), attempt_id=attempt,
                               expected_revision=1, key=str(uuid4()))
        with self.assertRaises(IntentConflict):
            extraction.request_extraction(self.request, **self.source.args(version), key=key)
        legacy = self.source.make_version()
        self.setup_request(legacy)
        with self.assertRaises(Denied):
            self.enqueue(legacy)

    def test_managed_v1_v2_and_packing_complete_outside_locks_with_current_o17_o19(self):
        invoice = self.storage.managed()
        for version in (invoice, self.storage.managed("IV-02", document=invoice.document_id),
                        self.storage.managed("PV-01")):
            version, attempt = self.pending(version=version)
            self.human(version, CANDIDATES, fields=["quantity"])
            extract = mock_extractor.extract

            def verify_unlocked(*args, **kwargs):
                self.assertFalse(connection.in_atomic_block)
                self.assertTrue(connection.get_autocommit())
                return extract(*args, **kwargs)

            with self.worker():
                lease = jobs.claim()
                with patch.object(mock_extractor, "extract", side_effect=verify_unlocked) as producer:
                    jobs.execute(lease)
                    producer.assert_called_once()
                self.assertEqual(jobs.reconcile(attempt), "COMPLETED")
                self.assertIsNone(jobs.claim())
            status = extraction.attempt_status(self.request, **self.source.args(version), attempt_id=attempt)
            self.assertEqual((status["state"], status["revision"]), ("COMPLETED", 2))
            candidates = extraction.field_candidates(self.request, **self.source.args(version), attempt_id=attempt)
            self.assertEqual([field["field_key"] for field in candidates], ["quantity"])
            self.assertNotIn("raw_value", candidates[0])
            stored = FieldCandidate.objects.filter(attempt_id=attempt)
            self.assertEqual(stored.count(), 12)
            self.assertEqual(set(stored.values_list("version_id", flat=True)), {version.pk})
            job = ExtractionJob.objects.select_related("receipt__audit").get(pk=attempt)
            self.assertEqual(job.receipt.audit.actor_id, self.service.audit_actor_id)
            self.assertEqual(job.receipt.audit.membership_id, self.source.actors["owner"].pk)
        self.assertNotIn("identity_reviewevent", connection.introspection.table_names())

    def test_origin_revocation_expiry_suspension_and_account_lock_quarantine(self):
        owner = self.source.actors["owner"]
        for mode in ("suspended", "locked", "expired", "revoked"):
            with self.subTest(mode=mode):
                _, attempt = self.pending()
                member = Membership.objects.using("custody").filter(pk=owner.pk)
                account = AccountSecurity.objects.using("custody").filter(user_id=owner.user_id)
                session = SessionGrant.objects.using("custody").get(pk=session_digest(self.request))
                if mode == "suspended":
                    member.update(status="SUSPENDED")
                elif mode == "locked":
                    account.update(locked=True)
                elif mode == "expired":
                    SessionGrant.objects.using("custody").filter(pk=session.pk).update(expires_at=timezone.now())
                else:
                    revoke_all(owner.user_id)
                with self.worker(), patch.object(mock_extractor, "extract") as producer:
                    jobs.execute(jobs.claim())
                    producer.assert_not_called()
                    self.assertEqual(jobs.reconcile(attempt), "QUARANTINED")
                    self.assertIsNone(jobs.claim())
                self.assertFalse(FieldCandidate.objects.filter(attempt_id=attempt).exists())
                member.update(status="ACTIVE")
                account.update(locked=False)
                if mode in ("expired", "revoked"):
                    self.source.intake.client = self.source.intake.login("owner")
                    self.storage.request = self.request = self.source.request()
                    self.assertNotEqual(session_digest(self.request), session.pk)
                    with self.worker():
                        self.assertIsNone(jobs.claim())
                        self.assertEqual(jobs.reconcile(attempt), "QUARANTINED")

    def test_missing_or_revoked_worker_scope_and_human_rights_fail_closed(self):
        for target in ("missing", "expired", "worker-revoked", "human-revoked"):
            with self.subTest(target=target):
                version, attempt = self.pending(allowed=target != "missing")
                if target == "expired":
                    self.grant(version, attempt, SOURCE, expires=timezone.now() + timedelta(milliseconds=250))
                    sleep(0.3)
                elif target == "worker-revoked":
                    self.grant(version, attempt, STORE, revoke=True)
                elif target == "human-revoked":
                    self.human(version, SUBMIT, attempt=attempt, revoke=True)
                with self.worker(), patch.object(jobs, "_read_input") as source:
                    jobs.execute(jobs.claim())
                    self.assertEqual(jobs.reconcile(attempt), "QUARANTINED")
                    source.assert_not_called()

    def test_service_identity_and_tenant_access_are_connection_bound(self):
        _, attempt = self.pending()
        for call in (jobs.claim, lambda: jobs.reconcile(attempt), lambda: jobs.read_input(self.request)):
            with self.assertRaises(Denied):
                call()
        with self.assertRaises(DatabaseError):
            with transaction.atomic(), connection.cursor() as cursor:
                cursor.execute("SET ROLE globiq_extraction_worker")
        self.source.intake.allow(case=self.source.foreign, actor="foreign")
        foreign = self.source.request("foreign")
        upload, _ = storage_lifecycle.begin(
            foreign, case_id=self.source.foreign.pk, key=str(uuid4()), fixture_id="IV-01",
            family=FIXTURES["IV-01"].family,
        )
        with self.storage.storage_role():
            storage_lifecycle.seal(foreign, upload_id=upload, key=str(uuid4()))
        services.commit(foreign, upload_id=upload, key=str(uuid4()))
        version = DocumentVersion.objects.get(intent_id=upload)
        self.setup_request(version, "foreign")
        foreign_id = UUID(self.enqueue(version, request=foreign)["attempt_id"])
        with self.worker() as db:
            with self.assertRaises(Denied):
                jobs.reconcile(foreign_id)
            self.assertFalse(ExtractionJob.objects.filter(pk=foreign_id).exists())
            self.assertEqual(jobs.claim().job_id, attempt)
            self.assertIsNone(jobs.claim())
            for statement in ("SET ROLE globiq_extraction_worker_custodian",
                              "UPDATE identity_extractionworkergrant SET revoked=true",
                              "INSERT INTO identity_extractionworker SELECT * FROM identity_extractionworker WHERE false",
                              "DELETE FROM identity_fieldcandidate"):
                with self.assertRaises(DatabaseError) as failure:
                    with transaction.atomic(), db.cursor() as cursor:
                        cursor.execute(statement)
                self.assertEqual(failure.exception.__cause__.sqlstate, "42501")
        with self.assertRaises(Resolver404):
            resolve("/api/v1/worker/extraction-results")

    def test_scope_envelope_mismatch_and_conflicting_duplicate_result(self):
        _, attempt = self.pending()
        with self.worker():
            lease = jobs.claim()
            source = jobs.read_input(lease)
            result = self.candidates(source)
            for changes in ({"version_id": uuid4()}, {"digest": "0" * 64}, {"producer": "forged"},
                            {"profile": "forged"}):
                with self.subTest(changes=changes), self.assertRaises(IntentConflict):
                    jobs.accept(lease, replace(source, **changes), result)
            for false in (replace(lease, job_id=uuid4()), replace(lease, owner=uuid4())):
                with self.assertRaises((Denied, IntentConflict)):
                    jobs.accept(false, source, result)
            altered = (replace(result[0], normalized_value="Conflicting synthetic result"), *result[1:])
            with self.assertRaises(mock_extractor.InvalidResult):
                jobs.accept(lease, source, altered)
            jobs.accept(lease, source, result)
            jobs.accept(lease, source, result)
            with self.assertRaises(IntentConflict):
                jobs.accept(lease, source, altered)
        self.assertEqual(FieldCandidate.objects.filter(attempt_id=attempt).count(), 12)
        self.assertEqual(CommittedIntent.objects.filter(effect_id=attempt).count(), 2)

    def test_two_connections_claim_once_and_duplicate_result_is_fenced(self):
        _, attempt = self.pending()
        start = Barrier(2)

        def claim():
            with self.worker() as db:
                pid = self.source.pid(db)
                start.wait(timeout=5)
                return pid, jobs.claim()

        with ThreadPoolExecutor(max_workers=2) as pool:
            first, second = pool.submit(claim), pool.submit(claim)
            claims = (first.result(9), second.result(9))
        self.assertNotEqual(claims[0][0], claims[1][0])
        leases = [lease for _, lease in claims if lease is not None]
        self.assertEqual(len(leases), 1)
        lease = leases[0]
        with self.worker():
            source = jobs.read_input(lease)
        result = self.candidates(source)
        start = Barrier(2)

        def finish():
            with self.worker() as db:
                start.wait(timeout=5)
                jobs.accept(lease, source, result)
                return self.source.pid(db)

        with ThreadPoolExecutor(max_workers=2) as pool:
            one, two = pool.submit(finish), pool.submit(finish)
            self.assertNotEqual(one.result(9), two.result(9))
        self.assertEqual(FieldCandidate.objects.filter(attempt_id=attempt).count(), 12)
        self.assertEqual(CommittedIntent.objects.filter(effect_id=attempt).count(), 2)
        print(json.dumps({"case": "independent_claim_race", "pids": [pid for pid, _ in claims],
                          "leases": 1, "terminal_receipts": 1}), flush=True)

    @override_settings(EXTRACTION_WORKER_LEASE_SECONDS=1, EXTRACTION_WORKER_MAX_ATTEMPTS=2)
    def test_expired_generation_cannot_commit_and_recovery_budget_is_bounded(self):
        _, attempt = self.pending()
        with self.worker():
            first = jobs.claim()
            source = jobs.read_input(first)
        result = self.candidates(source)
        sleep(2.1)
        with self.worker():
            second = jobs.claim()
            self.assertEqual(second.generation, first.generation + 1)
            with self.assertRaises(IntentConflict):
                jobs.accept(first, source, result)
        sleep(2.1)
        with self.worker():
            self.assertIsNone(jobs.claim())
            self.assertEqual(jobs.reconcile(attempt), "QUARANTINED")
        self.assertEqual(ExtractionJob.objects.get(pk=attempt).failure, "RETRY_LIMIT")
        self.assertFalse(FieldCandidate.objects.filter(attempt_id=attempt).exists())

    def test_source_replacement_or_missing_custody_never_commits(self):
        for mutate in ("missing", "byte-identical replacement"):
            version, attempt = self.pending()
            with self.worker():
                lease = jobs.claim()
                if mutate != "missing":
                    source = jobs.read_input(lease)
            path = self.storage.path(version.intent_id)
            original = path.with_suffix(".parked")
            path.rename(original)
            if mutate != "missing":
                path.write_bytes(original.read_bytes())
                path.chmod(0o400)
            with self.worker():
                if mutate != "missing":
                    with self.assertRaises(CustodyUnavailable):
                        jobs.accept(lease, source, self.candidates(source))
                jobs.execute(lease)
                self.assertEqual(jobs.reconcile(attempt), "QUARANTINED")
            self.assertFalse(FieldCandidate.objects.filter(attempt_id=attempt).exists())

    def test_grant_revocation_after_byte_access_prevents_result_effect(self):
        version, attempt = self.pending()
        with self.worker():
            lease = jobs.claim()
            source = jobs.read_input(lease)
        result = self.candidates(source)
        ready, pids = Event(), []

        def accept_waiting():
            with self.worker() as db:
                pids.append(self.source.pid(db))
                ready.set()
                with self.assertRaises(Denied):
                    jobs.accept(lease, source, result)

        db = connections["custody"]
        with ThreadPoolExecutor(max_workers=1) as pool:
            with self.source.intake.custodian(CUSTODIAN):
                self.grant(version, attempt, SUBMIT, revoke=True)
                holder = self.source.pid(db)
                future = pool.submit(accept_waiting)
                self.assertTrue(ready.wait(5))
                self.source.wait_for_blocker(db, pids[0], holder, future)
            future.result(9)
        with self.worker():
            jobs.execute(lease)
            self.assertEqual(jobs.reconcile(attempt), "QUARANTINED")
        self.assertFalse(FieldCandidate.objects.filter(attempt_id=attempt).exists())
        self.assertEqual(CommittedIntent.objects.filter(effect_id=attempt).count(), 1)
        print(json.dumps({"case": "worker_revocation_wins", "holder": holder, "waiter": pids[0],
                          "result_committed": False}), flush=True)

    def test_result_rollback_and_permanent_invalid_result(self):
        _, attempt = self.pending()
        with self.worker():
            lease = jobs.claim()
            source = jobs.read_input(lease)
        result = self.candidates(source)
        for table in ("identity_auditdecisionrecord", "identity_committedintent"):
            with self.block_insert(table), self.worker(), self.assertRaises(IntegrityError):
                jobs.accept(lease, source, result)
            self.assertFalse(FieldCandidate.objects.filter(attempt_id=attempt).exists())
            self.assertEqual(CommittedIntent.objects.filter(effect_id=attempt).count(), 1)
        with self.worker(), patch.object(mock_extractor, "extract", return_value=()):
            jobs.execute(lease)
            self.assertEqual(jobs.reconcile(attempt), "QUARANTINED")
            self.assertIsNone(jobs.claim())
        self.assertEqual(ExtractionJob.objects.get(pk=attempt).failure, "INVALID_RESULT")

    def child(self, attempt, phase, marker, *, kill=False, seconds=10):
        names = ("SECRET_KEY", "CASE_AUTHORITY_KEY", "CASE_MANIFEST_PATH", "DOCUMENT_FIXTURE_ROOT",
                 "PRIVATE_STORAGE_ROOT", "EXTRACTION_AUTHORITY_KEY", "EXTRACTION_WORKER_AUTHORITY_KEY")
        config = {"database": self.database, "job": str(attempt), "phase": phase,
                  "settings": {**{name: getattr(settings, name) for name in names},
                               "EXTRACTION_WORKER_LEASE_SECONDS": seconds}}
        env = {"PATH": os.environ.get("PATH", ""), "GLOBIQ_ENV": "ci-synthetic"}
        with subprocess.Popen([sys.executable, str(Path(__file__).with_name("worker_child.py"))],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              text=True, env=env) as process:
            try:
                process.stdin.write(json.dumps(config) + "\n")
                process.stdin.flush()
                self.assertTrue(select.select([process.stdout], [], [], 15)[0], "Worker checkpoint timed out")
                line = process.stdout.readline().strip()
                if not line:
                    process.wait(timeout=5)
                    self.fail(f"Worker failed before {marker}: {process.stderr.read()[-2000:]}")
                self.assertEqual(line, marker)
                if kill:
                    process.kill()
                    self.assertLess(process.wait(timeout=5), 0)
                else:
                    self.assertEqual(process.wait(timeout=5), 0)
                print(json.dumps({"case": "worker_process_checkpoint", "pid": process.pid, "phase": phase,
                                  "checkpoint": marker, "returncode": process.returncode}), flush=True)
                return process.pid
            finally:
                if process.poll() is None:
                    process.kill()
                    process.wait(timeout=5)

    def test_actual_worker_death_after_claim_and_after_commit_before_ack(self):
        _, first = self.pending()
        dead = self.child(first, "claim", "CLAIM_COMMITTED", kill=True, seconds=1)
        self.assertEqual(ExtractionJob.objects.get(pk=first).state, "LEASED")
        self.assertFalse(FieldCandidate.objects.filter(attempt_id=first).exists())
        sleep(2.1)
        replacement = self.child(first, "finish", "RESULT_COMMITTED")
        self.assertNotEqual(dead, replacement)
        self.assertEqual(ExtractionJob.objects.get(pk=first).generation, 2)
        _, second = self.pending()
        committed = self.child(second, "lost_ack", "RESULT_COMMITTED", kill=True)
        before = tuple(FieldCandidate.objects.filter(attempt_id=second).values_list("pk", flat=True))
        recovered = self.child(second, "reconcile", "COMPLETED")
        self.assertNotEqual(committed, recovered)
        self.assertEqual(tuple(FieldCandidate.objects.filter(attempt_id=second).values_list("pk", flat=True)), before)
        self.assertEqual(len(before), 12)
        self.assertEqual(CommittedIntent.objects.filter(effect_id=second).count(), 2)
