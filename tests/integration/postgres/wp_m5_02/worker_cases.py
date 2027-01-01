"""Actual PostgreSQL authorization, fencing and process-restart oracles."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import replace
from datetime import timedelta
import json
import os
from pathlib import Path
import select
import shutil
import subprocess
import sys
import sysconfig
from tempfile import TemporaryDirectory
from threading import Barrier, Event
from time import sleep
import unittest
from unittest.mock import patch
from uuid import UUID, uuid4

import psycopg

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
    CANDIDATES, PROCESSING_ACTIONS, REQUEST, SOURCE, STATUS, STORE, SUBMIT, ExtractionAttempt, FieldCandidate,
)
from globiq.capabilities.trade_execution.documents.models import DocumentVersion
from globiq.capabilities.trade_execution.documents.staging import FIXTURES, CustodyUnavailable
from globiq.platform.audit.intents import IntentConflict
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent, ExtractionExecutionEvidence
from globiq.platform.audit.services import Unavailable
from globiq.platform.authorization import extraction_authority, extraction_worker_authority
from globiq.platform.identity.membership.models import Membership
from globiq.platform.identity.membership.services import Denied
from globiq.platform.identity.models import AccountSecurity, SessionGrant
from globiq.platform.identity.services import revoke_all, session_digest
from storage_cases import StorageCases
from worker_transport import CUSTODIAN, EXECUTOR, EXECUTOR_CUSTODIAN, WORKER


class WorkerCases(unittest.TestCase):
    def setUp(self):
        self.storage = StorageCases()
        self.storage.cluster, self.storage.root, self.storage.staging = self.cluster, self.root, self.staging
        self.storage.fixtures = {"runTest": self.fixtures[self._testMethodName]}
        self.storage.setUp()
        self.source, self.request = self.storage.source, self.storage.request
        self.database = self.worker_db.login(WORKER)
        self.executor_db = self.worker_db.login(EXECUTOR)
        self.service = self.bind_identity(self.source.case.organization_id, self.database, self.executor_db)

    def bind_identity(self, organization, dispatch, executor):
        anchor = get_user_model().objects.using("custody").create(
            username=f"synthetic-audit-{uuid4().hex}", password="!", is_active=False,
        )
        with self.source.intake.custodian(EXECUTOR_CUSTODIAN):
            return ExtractionWorker.objects.using("custody").create(
                organization_id=organization, login_role=dispatch["USER"],
                executor_login_role=executor["USER"], audit_actor=anchor,
            )

    @contextmanager
    def connection_as(self, role=EXECUTOR, *, config=None):
        config = config or (self.executor_db if role == EXECUTOR else self.database)
        db = connections["default"]
        original = db.settings_dict
        previous_role = getattr(db, 'synthetic_execution_role', None)
        if db.in_atomic_block:
            raise AssertionError('Cannot switch an active transaction')
        db.close()
        db.settings_dict = {**original, **config}
        try:
            with db.cursor() as cursor:
                cursor.execute("SELECT current_database(), session_user, current_setting('server_version_num')")
                self.assertEqual(cursor.fetchone(), (self.cluster.name, config["USER"], "170011"))
                cursor.execute(f"SET ROLE {role}")
            db.synthetic_execution_role = role
            yield db
        finally:
            db.close()
            db.settings_dict = original
            db.synthetic_execution_role = previous_role
            if previous_role is not None:
                with db.cursor() as cursor:
                    cursor.execute(f"SET ROLE {previous_role}")

    def claim(self):
        with self.connection_as(WORKER):
            return jobs.claim()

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

            with self.connection_as():
                lease = self.claim()
                with patch.object(mock_extractor, "extract", side_effect=verify_unlocked) as producer:
                    jobs.execute(lease)
                    producer.assert_called_once()
                self.assertEqual(jobs.reconcile(attempt), "COMPLETED")
                self.assertIsNone(self.claim())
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
            self.assertIsNone(job.receipt.audit.membership_id)
            self.assertIsNone(job.receipt.audit.membership_revision)
            evidence = ExtractionExecutionEvidence.objects.using("custody").get(pk=job.receipt_id)
            self.assertEqual(evidence.generation, job.generation)
            origin = evidence.origin_receipt
            self.assertEqual(origin.effect_id, attempt)
            self.assertEqual(origin.audit.operation, extraction.QUEUED_REQUEST)
            self.assertEqual(origin.actor_id, self.source.actors["owner"].user_id)
            self.assertEqual(origin.audit.membership_id, self.source.actors["owner"].pk)
        for table in ("identity_correctionproposal", "identity_reviewevent"):
            with self.connection_as(), connection.cursor() as cursor:
                cursor.execute("SELECT has_table_privilege(current_user, %s, 'INSERT')", (table,))
                self.assertEqual(cursor.fetchone(), (False,))
            with connections["custody"].cursor() as cursor:
                cursor.execute(f"SELECT count(*) FROM {table}")
                self.assertEqual(cursor.fetchone(), (0,))

    def test_origin_revocation_expiry_suspension_and_account_lock_quarantine(self):
        owner = self.source.actors["owner"]
        for mode in ("suspended", "locked", "expired", "revoked", "unbound"):
            with self.subTest(mode=mode):
                _, attempt = self.pending()
                member = Membership.objects.using("custody").filter(pk=owner.pk)
                account = AccountSecurity.objects.using("custody").filter(user_id=owner.user_id)
                session = SessionGrant.objects.using("custody").get(pk=session_digest(self.request))
                if mode == "suspended":
                    member.update(status="SUSPENDED")
                elif mode == "locked":
                    account.update(locked=True)
                elif mode == "unbound":
                    SessionGrant.objects.using("custody").filter(pk=session.pk).update(binding=None)
                elif mode == "expired":
                    SessionGrant.objects.using("custody").filter(pk=session.pk).update(expires_at=timezone.now())
                else:
                    revoke_all(owner.user_id)
                with self.connection_as(), patch.object(mock_extractor, "extract") as producer:
                    jobs.execute(self.claim())
                    producer.assert_not_called()
                    self.assertEqual(jobs.reconcile(attempt), "QUARANTINED")
                    self.assertIsNone(self.claim())
                self.assertFalse(FieldCandidate.objects.filter(attempt_id=attempt).exists())
                member.update(status="ACTIVE")
                account.update(locked=False)
                if mode in ("expired", "revoked", "unbound"):
                    self.source.intake.client = self.source.intake.login("owner")
                    self.storage.request = self.request = self.source.request()
                    self.assertNotEqual(session_digest(self.request), session.pk)
                    with self.connection_as():
                        self.assertIsNone(self.claim())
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
                with self.connection_as(), patch.object(jobs, "_read_input") as source:
                    jobs.execute(self.claim())
                    self.assertEqual(jobs.reconcile(attempt), "QUARANTINED")
                    source.assert_not_called()

    def test_service_identity_and_tenant_access_are_connection_bound(self):
        domestic, attempt = self.pending()
        with self.source.intake.custodian(CUSTODIAN), connections["custody"].cursor() as cursor:
            cursor.execute("SELECT attname FROM pg_attribute WHERE attrelid='proof.identity_membership'::regclass "
                           "AND attnum > 0 AND NOT attisdropped AND has_column_privilege(attrelid, attnum, 'SELECT')")
            self.assertEqual(cursor.fetchall(), [("organization_id",)])
        for call in (jobs.claim, lambda: jobs.reconcile(attempt), lambda: jobs.read_input(self.request)):
            with self.assertRaises(Denied):
                call()
        with self.assertRaises(DatabaseError):
            with transaction.atomic(), connection.cursor() as cursor:
                cursor.execute(f"SET ROLE {EXECUTOR}")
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
        foreign_dispatch, foreign_executor = self.worker_db.login(WORKER), self.worker_db.login(EXECUTOR)
        self.bind_identity(version.organization_id, foreign_dispatch, foreign_executor)
        with self.connection_as(WORKER, config=foreign_dispatch):
            foreign_lease = jobs.claim()
            self.assertEqual(foreign_lease.job_id, foreign_id)
        original = CommittedIntent.objects.select_related("audit").get(effect_id=attempt)
        with self.connection_as() as db:
            with self.assertRaises(Denied):
                jobs.reconcile(foreign_id)
        lease = self.claim()
        self.assertEqual(lease.job_id, attempt)
        self.assertIsNone(self.claim())
        with self.assertRaises(psycopg.OperationalError) as failure:
            psycopg.connect(**{
                **self.database["OPTIONS"], "dbname": self.database["NAME"], "host": self.database["HOST"],
                "port": self.database["PORT"], "user": self.executor_db["USER"],
                "password": self.database["PASSWORD"],
            })
        self.assertIn("password authentication failed", str(failure.exception))
        with self.connection_as(WORKER) as db:
            with db.cursor() as cursor:
                cursor.execute("SELECT attempt_id FROM identity_extractionjob WHERE attempt_id = %s", [foreign_id])
                self.assertIsNone(cursor.fetchone())
                cursor.execute("SELECT attempt_id FROM identity_extractionjob WHERE attempt_id = %s", [attempt])
                self.assertEqual(cursor.fetchone(), (attempt,))
            for table, column in (
                ("auth_user", "password"), ("pg_catalog.pg_authid", "rolpassword"),
                ("identity_accountsecurity", "locked"),
                ("identity_sessiongrant", "digest"), ("identity_membership", "id"),
                ("identity_casegrant", "id"), ("identity_document", "id"),
                ("identity_documentversion", "id"), ("identity_extractiongrant", "id"),
                ("identity_extractionworkergrant", "id"), ("identity_extractionjob", "session_ref"),
                ("identity_extractionworker", "executor_login_role"),
            ):
                self.sql_denied(db, f"SELECT {column} FROM {table}")
            for role in (EXECUTOR, EXECUTOR_CUSTODIAN, CUSTODIAN, self.executor_db["USER"]):
                self.sql_denied(db, f"SET ROLE {role}")
            self.sql_denied(db, "UPDATE identity_extractionworkergrant SET revoked=true")
            self.sql_denied(db, "DELETE FROM identity_fieldcandidate")
            self.sql_denied(db, "UPDATE identity_extractionattempt SET revision=2 WHERE id=%s", (attempt,))
            self.sql_denied(db, "UPDATE identity_extractionjob SET state='COMPLETED' WHERE attempt_id=%s", (attempt,))
            fabricated_id = uuid4()
            self.sql_denied(db, """
                INSERT INTO identity_auditdecisionrecord
                    (id, actor_id, membership_id, organization_id, operation, purpose, resource_id,
                     resource_revision, decision, policy_revision, membership_revision,
                     before_revision, after_revision, correlation_id, recorded_at)
                VALUES (%s, %s, NULL, %s, %s, %s, %s, 1, 'APPLIED', 1, NULL, 1, 2, %s, clock_timestamp())
            """, (fabricated_id, self.service.audit_actor_id, domestic.organization_id, jobs.RESULT,
                  original.audit.purpose, attempt, uuid4()))
            self.sql_denied(db, """
                INSERT INTO identity_committedintent (audit_id, actor_id, key_digest, payload_digest, effect_id)
                VALUES (%s, %s, %s, %s, %s)
            """, (fabricated_id, self.service.audit_actor_id, "0" * 64, "a" * 64, attempt))
            self.sql_denied(db, """
                INSERT INTO identity_extractionexecutionevidence (audit_id, origin_receipt_id, generation)
                VALUES (%s, %s, %s)
            """, (fabricated_id, original.pk, lease.generation))
            for target, source in ((attempt, domestic), (foreign_id, version)):
                self.candidate_denied(db, source, target)
            with self.assertRaises(Denied):
                jobs.execute(lease)
        with self.connection_as():
            with self.assertRaises(Denied):
                jobs.read_input(foreign_lease)
        self.assertFalse(AuditDecisionRecord.objects.filter(pk=fabricated_id).exists())
        for target in (attempt, foreign_id):
            self.assertEqual(ExtractionAttempt.objects.get(pk=target).state, "REQUESTED")
            self.assertFalse(FieldCandidate.objects.filter(attempt_id=target).exists())
            self.assertEqual(CommittedIntent.objects.filter(effect_id=target).count(), 1)
        print("Dispatch credential: foreign job invisible; protected reads, writes and role switches denied (42501)",
              flush=True)
        with self.assertRaises(Resolver404):
            resolve("/api/v1/worker/extraction-results")

    def sql_denied(self, db, statement, params=()):
        with self.assertRaises(DatabaseError) as failure:
            with transaction.atomic(), db.cursor() as cursor:
                cursor.execute(statement, params)
        self.assertEqual(failure.exception.__cause__.sqlstate, "42501")

    def candidate_denied(self, db, version, attempt):
        self.sql_denied(db, """
            INSERT INTO identity_fieldcandidate
                (id, organization_id, case_id, document_id, version_id, attempt_id, field_key,
                 value_state, raw_value, normalized_value, uom, value_reason, evidence_status, evidence_reason)
            VALUES (-1, %s, %s, %s, %s, %s, 'quantity', 'PRESENT', '1', '1'::jsonb, NULL, '',
                    'UNAVAILABLE', 'FICTIONAL_FIXTURE_NO_SOURCE_PDF')
        """, (version.organization_id, version.case_id, version.document_id, version.pk, attempt))

    def test_scope_envelope_mismatch_and_conflicting_duplicate_result(self):
        _, attempt = self.pending()
        with self.connection_as():
            lease = self.claim()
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
            with self.connection_as(WORKER) as db:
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
        with self.connection_as():
            source = jobs.read_input(lease)
        result = self.candidates(source)
        start = Barrier(2)

        def finish():
            with self.connection_as() as db:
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
        version, attempt = self.pending()
        with self.connection_as():
            first = self.claim()
            source = jobs.read_input(first)
        result = self.candidates(source)
        sleep(2.1)
        with self.connection_as(WORKER) as db:
            self.candidate_denied(db, version, attempt)
        with self.connection_as(), patch.object(jobs, "_read_input") as file_read:
            with self.assertRaises(IntentConflict):
                jobs.accept(first, source, result)
            file_read.assert_not_called()
        with self.connection_as():
            second = self.claim()
            self.assertEqual(second.generation, first.generation + 1)
            with self.assertRaises(IntentConflict):
                jobs.accept(first, source, result)
        sleep(2.1)
        with self.connection_as():
            self.assertIsNone(self.claim())
            self.assertEqual(jobs.reconcile(attempt), "QUARANTINED")
        self.assertEqual(ExtractionJob.objects.get(pk=attempt).failure, "RETRY_LIMIT")
        self.assertFalse(FieldCandidate.objects.filter(attempt_id=attempt).exists())

    def test_source_replacement_or_missing_custody_never_commits(self):
        for mutate in ("missing", "byte-identical replacement"):
            version, attempt = self.pending()
            with self.connection_as():
                lease = self.claim()
                if mutate != "missing":
                    source = jobs.read_input(lease)
            path = self.storage.path(version.intent_id)
            original = path.with_suffix(".parked")
            path.rename(original)
            if mutate != "missing":
                path.write_bytes(original.read_bytes())
                path.chmod(0o400)
            with self.connection_as():
                if mutate != "missing":
                    with self.assertRaises(CustodyUnavailable):
                        jobs.accept(lease, source, self.candidates(source))
                jobs.execute(lease)
                self.assertEqual(jobs.reconcile(attempt), "QUARANTINED")
            self.assertFalse(FieldCandidate.objects.filter(attempt_id=attempt).exists())

    def test_grant_revocation_after_byte_access_prevents_result_effect(self):
        version, attempt = self.pending()
        with self.connection_as():
            lease = self.claim()
            source = jobs.read_input(lease)
        result = self.candidates(source)
        ready, pids = Event(), []

        def accept_waiting():
            with self.connection_as() as db:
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
        with self.connection_as():
            jobs.execute(lease)
            self.assertEqual(jobs.reconcile(attempt), "QUARANTINED")
        self.assertFalse(FieldCandidate.objects.filter(attempt_id=attempt).exists())
        self.assertEqual(CommittedIntent.objects.filter(effect_id=attempt).count(), 1)
        print(json.dumps({"case": "worker_revocation_wins", "holder": holder, "waiter": pids[0],
                          "result_committed": False}), flush=True)

    def test_result_rollback_and_permanent_invalid_result(self):
        _, attempt = self.pending()
        with self.connection_as():
            lease = self.claim()
            source = jobs.read_input(lease)
        result = self.candidates(source)
        for table in ("identity_auditdecisionrecord", "identity_committedintent", "identity_extractionexecutionevidence"):
            with self.block_insert(table), self.connection_as(), self.assertRaises(IntegrityError):
                jobs.accept(lease, source, result)
            self.assertFalse(FieldCandidate.objects.filter(attempt_id=attempt).exists())
            self.assertFalse(AuditDecisionRecord.objects.filter(operation=jobs.RESULT, resource_id=attempt).exists())
            self.assertEqual(CommittedIntent.objects.filter(effect_id=attempt).count(), 1)
            current = ExtractionAttempt.objects.get(pk=attempt)
            self.assertEqual((current.state, current.revision), ("REQUESTED", 1))
            job = ExtractionJob.objects.get(pk=attempt)
            self.assertEqual((job.state, job.receipt_id), ("LEASED", None))
        with self.connection_as(), patch.object(mock_extractor, "extract", return_value=()):
            jobs.execute(lease)
            self.assertEqual(jobs.reconcile(attempt), "QUARANTINED")
            self.assertIsNone(self.claim())
        self.assertEqual(ExtractionJob.objects.get(pk=attempt).failure, "INVALID_RESULT")

    def child(self, attempt, phase, marker, *, kill=False, seconds=10, lease=None, dispatch_root=None):
        dispatch = phase == "claim"
        names = ("SECRET_KEY", "CASE_AUTHORITY_KEY", "CASE_MANIFEST_PATH", "DOCUMENT_FIXTURE_ROOT",
                 "PRIVATE_STORAGE_ROOT", "EXTRACTION_AUTHORITY_KEY", "EXTRACTION_WORKER_AUTHORITY_KEY")
        config = {
            "database": self.database if dispatch else self.executor_db, "job": str(attempt), "phase": phase,
            "settings": {"EXTRACTION_WORKER_LEASE_SECONDS": seconds},
        }
        if dispatch:
            config.update(supervisor=os.getpid(), hold=kill)
        else:
            # The trusted executor verifies its existing service principal inside RLS.
            # Never send this material to the unprivileged dispatch process.
            config["settings"].update({name: getattr(settings, name) for name in (*names, "TENANT_PROOF_KEY")})
        if lease:
            config["lease"] = {name: lease[name] for name in ("owner", "generation")}
        env = {"PATH": os.environ.get("PATH", ""), "GLOBIQ_ENV": "ci-synthetic"}
        cmd = [sys.executable, str(Path(__file__).with_name("worker_child.py"))]
        if dispatch:
            child = dispatch_root / "tests/integration/postgres/wp_m5_02/worker_child.py"
            cmd = ["/usr/bin/sudo", "-n", "-u", "nobody", "--", "/usr/bin/env", "-i",
                   "PATH=/usr/bin:/bin", "GLOBIQ_ENV=ci-synthetic", f"PYTHONPATH={dispatch_root / 'wheels'}",
                   str(Path(sys.executable).resolve()), str(child)]
        checkpoint = None
        with subprocess.Popen(cmd,
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              text=True, env=env, cwd=dispatch_root) as process:
            try:
                process.stdin.write(json.dumps(config) + "\n")
                process.stdin.flush()
                self.assertTrue(select.select([process.stdout], [], [], 15)[0], "Worker checkpoint timed out")
                line = process.stdout.readline().strip()
                if not line:
                    process.wait(timeout=5)
                    self.fail(f"Worker failed before {marker}: {process.stderr.read()[-2000:]}")
                checkpoint = json.loads(line)
                self.assertEqual(checkpoint["state"], marker)
                if dispatch:
                    self.assertEqual(checkpoint["uid"], 65534)
                else:
                    self.assertEqual(checkpoint["pid"], process.pid)
                if kill:
                    if dispatch:
                        process.stdin.write("kill\n")
                        process.stdin.flush()
                    else:
                        process.kill()
                    self.assertIn(process.wait(timeout=5), (-9, 137))
                else:
                    self.assertEqual(process.wait(timeout=5), 0)
                print(json.dumps({"case": "worker_process_checkpoint", "pid": checkpoint["pid"], "phase": phase,
                                  "checkpoint": marker, "returncode": process.returncode,
                                  "isolated_dispatch_uid": checkpoint.get("uid")}), flush=True)
                return checkpoint
            finally:
                if process.poll() is None:
                    process.stdin.close()
                    process.wait(timeout=5)

    def test_actual_worker_death_after_claim_and_after_commit_before_ack(self):
        # The runner's private home and venv stay inaccessible. Stage only
        # executable assets from this checkout and its already pinned wheels.
        with TemporaryDirectory(prefix="globiq-synthetic-dispatch-") as directory:
            root = Path(directory)
            root.chmod(0o755)
            here = Path(__file__).resolve()
            path = here.relative_to(here.parents[4]).with_name("worker_child.py")
            (root / path.parent).mkdir(parents=True)
            shutil.copy2(here.with_name("worker_child.py"), root / path)
            for source, target in ((here.parents[4] / "apps/api/src", root / "apps/api/src"),
                                   (Path(sysconfig.get_path("purelib")), root / "wheels")):
                shutil.copytree(source, target, ignore=shutil.ignore_patterns("__pycache__"))
            if os.environ.get("GLOBIQ_WP_M5_04_NAMESPACE_PROOF") == "1":
                from network_boundary import isolated_checkpoints
                isolated_checkpoints(self, root)
            else:
                self.crash_checkpoints(root)

    def crash_checkpoints(self, dispatch_root):
        _, first = self.pending()
        dead = self.child(first, "claim", "CLAIM_COMMITTED", kill=True, seconds=1, dispatch_root=dispatch_root)
        self.assertEqual(ExtractionJob.objects.get(pk=first).state, "LEASED")
        self.assertFalse(FieldCandidate.objects.filter(attempt_id=first).exists())
        sleep(2.1)
        recovered_claim = self.child(first, "claim", "CLAIM_COMMITTED", dispatch_root=dispatch_root)
        replacement = self.child(first, "finish", "RESULT_COMMITTED", lease=recovered_claim)
        self.assertNotEqual(dead["pid"], recovered_claim["pid"])
        self.assertNotEqual(recovered_claim["pid"], replacement["pid"])
        self.assertEqual(ExtractionJob.objects.get(pk=first).generation, 2)
        _, second = self.pending()
        claim = self.child(second, "claim", "CLAIM_COMMITTED", dispatch_root=dispatch_root)
        committed = self.child(second, "lost_ack", "RESULT_COMMITTED", kill=True, lease=claim)
        before = tuple(FieldCandidate.objects.filter(attempt_id=second).values_list("pk", flat=True))
        recovered = self.child(second, "reconcile", "COMPLETED")
        self.assertNotEqual(committed["pid"], recovered["pid"])
        self.assertEqual(tuple(FieldCandidate.objects.filter(attempt_id=second).values_list("pk", flat=True)), before)
        self.assertEqual(len(before), 12)
        self.assertEqual(CommittedIntent.objects.filter(effect_id=second).count(), 2)
