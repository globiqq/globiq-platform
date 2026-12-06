"""Hosted, disposable PostgreSQL proof of the O18 commit boundary."""

from contextlib import contextmanager
from dataclasses import asdict
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from struct import unpack
from threading import enumerate as threads
from time import monotonic, sleep
from unittest.mock import patch

from django.db import InterfaceError, OperationalError, connection

from globiq.capabilities.trade_execution.documents import extraction, extraction_jobs as jobs, mock_extractor
from globiq.capabilities.trade_execution.documents.extraction_job_models import ExtractionJob, ExtractionWorkerGrant
from globiq.capabilities.trade_execution.documents.extraction_models import ExtractionAttempt, FieldCandidate
from globiq.capabilities.trade_execution.documents.models import DocumentVersion, UploadIntent
from globiq.capabilities.trade_execution.documents.review_models import CorrectionProposal, ReviewEvent
from globiq.platform.audit.intents import Intent, IntentConflict
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent, ExtractionExecutionEvidence
from globiq.platform.audit.services import Unavailable
from worker_cases import WorkerCases
from worker_transport import EXECUTOR


SOURCE = "1302f028f0fca6467d082422ae2e7e13f390b2227548bc1017059da438e87b26"
RELAY_PATH = Path(__file__).resolve().parents[1] / "wp_m4_06/commit_relay.py"
RELAY_SHA256 = "49bbe25f81103e88a10a0e83a240bc28d37cc4c77d141aee0bcef7d36cafda5c"
METHODS = (
    "test_o18_reconciles_committed_result_after_commit_ack_loss",
    "test_o18_recovers_after_unforwarded_commit_and_qualified_reclaim",
)


def verified_relay():
    if sha256(RELAY_PATH.read_bytes()).hexdigest() != RELAY_SHA256:
        raise AssertionError("O18 fault relay raw-byte pin mismatch")
    spec = spec_from_file_location("wp_m5_02_commit_relay", RELAY_PATH)
    relay = module_from_spec(spec)
    spec.loader.exec_module(relay)
    return relay


class RecoveryCases(WorkerCases):
    """Reuse the existing setup and roles. The runner selects only METHODS."""

    def prepare(self):
        self.version, self.attempt = self.pending(version=self.storage.managed("IV-01"))
        data = (self.root / "IV-01.content.json").read_bytes()
        self.assertEqual((len(data), sha256(data).hexdigest()), (2255, SOURCE))
        self.assertEqual((self.version.number, self.version.fixture_id, self.version.digest), (1, "IV-01", SOURCE))
        self.scope = {
            name: getattr(self.version, name) for name in ("organization_id", "case_id", "document_id")
        } | {"version_id": self.version.pk}
        fields = json.loads(data)["fields"]
        self.expected = [
            asdict(mock_extractor.Candidate(
                key, fields[key]["state"], fields[key]["raw_value"],
                fields[key]["normalized_value"], fields[key]["uom"], "",
                "UNAVAILABLE", "FICTIONAL_FIXTURE_NO_SOURCE_PDF",
            ))
            for key in mock_extractor.FIELD_KEYS
        ]
        self.result_digest = sha256(json.dumps(self.expected, separators=(",", ":")).encode()).hexdigest()
        self.origin = CommittedIntent.objects.select_related("audit").get(
            audit__operation=extraction.QUEUED_REQUEST, audit__resource_id=self.attempt,
        )
        owner = self.source.actors["owner"]
        self.assertEqual(
            (self.origin.actor_id, self.origin.audit.actor_id, self.origin.audit.membership_id,
             self.origin.audit.organization_id, self.origin.audit.purpose, self.origin.effect_id),
            (owner.user_id, owner.user_id, owner.pk, self.version.organization_id, jobs.PURPOSE.lower(), self.attempt),
        )
        self.service_revision = ExtractionWorkerGrant.objects.using("custody").get(
            job_id=self.attempt, worker=self.service, action=jobs.PROCESSING_ACTIONS[-1],
        ).revision
        lease = self.claim()
        self.assertIsNotNone(lease)
        self.assertEqual((lease.job_id, lease.generation), (self.attempt, 1))
        before = self.snapshot()
        self.assert_pending(before, lease)
        self.assertEqual((before["corrections"], before["reviews"]), ([], []))
        return lease, before

    def snapshot(self):
        def rows(model, *, using="default", **filters):
            return list(model.objects.using(using).filter(**filters).order_by("pk").values())

        source = self.storage.path(self.version.intent_id)
        stat = source.stat()
        content = source.read_bytes()
        self.assertEqual((len(content), sha256(content).hexdigest()), (2255, SOURCE))
        self.assertTrue(content == (self.root / "IV-01.content.json").read_bytes(), "Qualified source bytes changed")
        audits = rows(AuditDecisionRecord, operation=jobs.RESULT, resource_id=self.attempt)
        receipts = rows(CommittedIntent, audit__operation=jobs.RESULT, effect_id=self.attempt)
        evidence = rows(ExtractionExecutionEvidence, using="custody", origin_receipt_id=self.origin.pk)
        return {
            "job": ExtractionJob.objects.filter(pk=self.attempt).values().get(),
            "attempt": ExtractionAttempt.objects.filter(pk=self.attempt).values().get(),
            "candidates": rows(FieldCandidate, attempt_id=self.attempt),
            "audits": audits, "receipts": receipts, "evidence": evidence,
            "origin": rows(CommittedIntent, effect_id=self.attempt, audit__operation=extraction.QUEUED_REQUEST),
            "origin_audit": rows(AuditDecisionRecord, resource_id=self.attempt, operation=extraction.QUEUED_REQUEST),
            "other_audits": list(AuditDecisionRecord.objects.filter(resource_id=self.attempt)
                                 .exclude(operation=jobs.RESULT).order_by("pk").values()),
            "version": rows(DocumentVersion, pk=self.version.pk),
            "upload": rows(UploadIntent, pk=self.version.intent_id),
            "custody_audit": rows(AuditDecisionRecord, resource_id__in=(self.version.pk, self.version.intent_id)),
            "object": (stat.st_dev, stat.st_ino, stat.st_mode, stat.st_uid, stat.st_nlink,
                       stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns),
            "corrections": rows(CorrectionProposal, using="custody", version_id=self.version.pk),
            "reviews": rows(ReviewEvent, using="custody", version_id=self.version.pk),
        }

    def expected_intent(self, lease):
        return Intent.bind_extraction_result(
            key=str(self.attempt), actor_id=self.service.audit_actor_id,
            organization_id=self.version.organization_id, origin_receipt_id=self.origin.pk,
            generation=lease.generation, purpose=jobs.PURPOSE.lower(), resource_id=self.attempt,
            resource_revision=1, schema_version=1,
            fields=(self.version.pk, lease.generation, *unpack("!8I", bytes.fromhex(SOURCE)),
                    *unpack("!8I", bytes.fromhex(self.result_digest))),
        )

    def assert_pending(self, snapshot, lease):
        job, attempt = snapshot["job"], snapshot["attempt"]
        self.assertEqual((job["state"], job["lease_owner"], job["generation"], job["receipt_id"], job["failure"]),
                         ("LEASED", lease.owner, lease.generation, None, ""))
        self.assertEqual((attempt["state"], attempt["revision"], attempt["digest"], attempt["result_digest"]),
                         ("REQUESTED", 1, SOURCE, ""))
        for key in ("candidates", "audits", "receipts", "evidence"):
            self.assertEqual(snapshot[key], [], key)

    def assert_completed(self, before, after, lease):
        job, attempt = after["job"], after["attempt"]
        for key in ("origin", "origin_audit", "other_audits", "version", "upload", "custody_audit",
                    "object", "corrections", "reviews"):
            self.assertTrue(before[key] == after[key], f"Historical {key} changed")
        self.assertEqual(after["job"], before["job"] | {"state": "COMPLETED", "receipt_id": job["receipt_id"]})
        self.assertEqual((attempt["state"], attempt["revision"], attempt["digest"], attempt["result_digest"],
                          attempt["source_state"], attempt["failure_code"]), ("COMPLETED", 2, SOURCE,
                                                                              self.result_digest, "VERIFIED", ""))
        self.assertEqual(after["attempt"], before["attempt"] | {
            key: attempt[key] for key in ("state", "revision", "result_digest", "result_grant_id", "source_state")
        })
        for row in (job, attempt, *after["candidates"]):
            self.assertEqual({key: row[key] for key in self.scope}, self.scope)
        self.assertEqual((job["attempt_id"], attempt["id"]), (self.attempt, self.attempt))
        actual = {row["field_key"]: row for row in after["candidates"]}
        self.assertEqual(len(after["candidates"]), 12)
        self.assertEqual(set(actual), {field["field_key"] for field in self.expected})
        self.assertEqual(len({row["id"] for row in actual.values()}), 12)
        for field in self.expected:
            row = actual[field["field_key"]]
            self.assertEqual(row["attempt_id"], self.attempt)
            self.assertTrue(all(row[key] == value for key, value in field.items()), "Candidate envelope differs")
        self.assertEqual(tuple(len(after[key]) for key in ("audits", "receipts", "evidence")), (1, 1, 1))
        audit, receipt, evidence = (after[key][0] for key in ("audits", "receipts", "evidence"))
        expected_audit = {
            "actor_id": self.service.audit_actor_id, "membership_id": None, "membership_revision": None,
            "organization_id": self.version.organization_id, "resource_id": self.attempt,
            "operation": jobs.RESULT, "purpose": jobs.PURPOSE.lower(), "decision": "APPLIED",
            "resource_revision": 1, "before_revision": 1, "after_revision": 2,
            "policy_revision": self.service_revision,
        }
        self.assertEqual({key: audit[key] for key in expected_audit}, expected_audit)
        intent = self.expected_intent(lease)
        self.assertEqual(receipt, {"audit_id": audit["id"], "actor_id": intent.actor_id,
                                  "effect_id": self.attempt, "key_digest": intent.key_digest,
                                  "payload_digest": intent.payload_digest})
        self.assertEqual(evidence, {"audit_id": audit["id"], "origin_receipt_id": self.origin.pk,
                                   "generation": lease.generation})
        self.assertEqual(job["receipt_id"], audit["id"])
        print(json.dumps({"case": self._testMethodName, "candidates": 12, "o18_audits": 1,
                          "o18_receipts": 1, "execution_evidence": 1, "generation": lease.generation,
                          "attempt_revision": 2, "exact_attribution": True, "source_unchanged": True}), flush=True)

    def fault(self, lease, *, forwarded):
        module = self.relay_module
        cluster = self.cluster
        cluster.verify_receipt(cluster.receipt)
        port, server = cluster.endpoint()
        self.assertEqual((self.executor_db["HOST"], int(self.executor_db["PORT"]), self.executor_db["NAME"]),
                         ("127.0.0.1", port, cluster.name))
        mode = module.COMMITTED_UNACKNOWLEDGED if forwarded else module.DROPPED_BEFORE_SERVER
        expected_events = ("COMMIT_RECEIVED_FROM_CLIENT",) + (
            ("COMMIT_FORWARDED_TO_SERVER", "SERVER_REPLY_WITHHELD_FROM_CLIENT") if forwarded else
            ("COMMIT_NOT_FORWARDED_AND_CONNECTIONS_CLOSED",)
        )
        original = jobs.record_applied
        prior_threads = set(threads())
        relay = module.CommitRelay(port)
        config = self.executor_db | {"PORT": str(relay.port)}
        observed = []

        def arm_after_receipt(intent, decision):
            receipt = original(intent, decision)
            self.assertEqual(intent, self.expected_intent(lease))
            self.assertEqual(decision.effect_id, self.attempt)
            self.assertTrue(connection.in_atomic_block)
            self.assertEqual(connection.connection.info.port, relay.port)
            self.assertEqual(identity(), expected_identity)
            self.assertEqual(observed, [], "Fault armed more than once")
            self.assertEqual(relay.observed(), ())
            observed.append(expected_identity[3])
            relay.arm(mode)
            return receipt

        def identity():
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT current_database(), current_user, session_user, pg_backend_pid(), "
                    "host(inet_server_addr()), host(inet_client_addr()), current_setting('server_version_num')"
                )
                return cursor.fetchone()

        try:
            with self.connection_as(config=config):
                expected_identity = identity()
                db, role, login, pid, address, client, version = expected_identity
                self.assertEqual((db, role, login, address, client, version),
                                 (cluster.name, EXECUTOR, config["USER"], server, cluster.gateway, "170011"))
                self.assertNotEqual(config["USER"], self.database["USER"])
                with patch.object(jobs, "record_applied", side_effect=arm_after_receipt):
                    with self.assertRaises((OperationalError, InterfaceError)) as caught:
                        jobs.execute(lease)
            self.assertEqual(observed, [pid])
            deadline = monotonic() + 5
            while relay.observed() != expected_events and monotonic() < deadline:
                sleep(0.02)
            self.assertEqual(relay.observed(), expected_events)
        finally:
            relay.disarm()
            relay.close()
            deadline = monotonic() + 5
            for thread in set(threads()) - prior_threads:
                if thread.name.endswith(("(_upstream)", "(_downstream)", "(_accept)")):
                    thread.join(timeout=max(0, deadline - monotonic()))
                    self.assertFalse(thread.is_alive(), "Commit relay thread did not stop")
        deadline = monotonic() + 15
        while cluster.admin(f"SELECT count(*) FROM pg_stat_activity WHERE pid={int(pid)} "
                            "AND datname=current_database()", database=cluster.name) != "0":
            self.assertLess(monotonic(), deadline, "Fault target backend did not settle")
            sleep(0.1)
        self.assertEqual(connection.settings_dict["NAME"], cluster.name)
        self.assertEqual(int(connection.settings_dict["PORT"]), port)
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_backend_pid()")
            observer_pid = cursor.fetchone()[0]
        self.assertNotEqual(observer_pid, pid)
        cause = caught.exception.__cause__
        self.assertIsNotNone(cause, "Missing database driver exception")
        print(json.dumps({"case": self._testMethodName, "mode": mode, "role": role, "fault_backend_pid": pid,
                          "observer_pid": observer_pid, "settled": True, "events": expected_events,
                          "exception": type(caught.exception).__name__, "cause": type(cause).__name__,
                          "sqlstate": getattr(cause, "sqlstate", None)}), flush=True)

    @contextmanager
    def missing_execution_evidence(self, committed, generation):
        manager = ExtractionExecutionEvidence.objects
        original = manager.filter
        audit_id = committed["audits"][0]["id"]

        def exact_miss(*args, **kwargs):
            if not args and kwargs == {"pk": audit_id, "origin_receipt": self.origin, "generation": generation}:
                return original(*args, **kwargs).none()
            return original(*args, **kwargs)

        with patch.object(manager, "filter", side_effect=exact_miss):
            yield

    def require_inconsistent(self):
        try:
            outcome = jobs.reconcile(self.attempt)
        except Unavailable as error:
            self.assertEqual(str(error), "Inconsistent extraction terminal evidence")
            return
        self.fail(f"M01 inconsistent terminal evidence returned {outcome}")

    def test_o18_reconciles_committed_result_after_commit_ack_loss(self):
        lease, before = self.prepare()
        self.fault(lease, forwarded=True)
        committed = self.snapshot()
        self.assert_completed(before, committed, lease)
        with self.connection_as(), patch.object(mock_extractor, "extract", wraps=mock_extractor.extract) as producer:
            self.assertEqual(jobs.reconcile(self.attempt), "COMPLETED")
            with self.missing_execution_evidence(committed, lease.generation):
                self.require_inconsistent()
        self.assertTrue(self.snapshot() == committed, "M01 read seam changed persisted evidence")
        with self.connection_as(), patch.object(mock_extractor, "extract", wraps=mock_extractor.extract) as mutation_producer:
            with self.missing_execution_evidence(committed, lease.generation):
                with patch.object(jobs, "_verify_completed") as bypass:
                    with self.assertRaisesRegex(AssertionError, "^M01 inconsistent terminal evidence returned COMPLETED$"):
                        self.require_inconsistent()
                    bypass.assert_called_once()
                self.require_inconsistent()
            self.assertEqual(jobs.reconcile(self.attempt), "COMPLETED")
        producer.assert_not_called()
        mutation_producer.assert_not_called()
        self.assertTrue(self.snapshot() == committed, "Reconciliation or M01 changed persisted evidence")
        print(json.dumps({"case": self._testMethodName, "reconciliation": "COMPLETED", "producer_invocations": 0,
                          "duplicate_effect": False, "mutation": "M01", "detected": True, "restored": True}), flush=True)

    def test_o18_recovers_after_unforwarded_commit_and_qualified_reclaim(self):
        lease, before = self.prepare()
        self.fault(lease, forwarded=False)
        rolled_back = self.snapshot()
        self.assert_pending(rolled_back, lease)
        self.assertTrue(rolled_back == before, "Unforwarded result changed the claimed snapshot")
        with self.connection_as():
            self.assertEqual(jobs.reconcile(self.attempt), "LEASED")
        self.assertTrue(self.snapshot() == before, "Reconciliation changed the uncommitted snapshot")
        lease_seconds, backoff, limit = jobs._policy()
        job = before["job"]
        self.assertEqual((job["available_at"] - job["lease_until"]).total_seconds(), backoff)
        deadline = monotonic() + lease_seconds + backoff + 10
        while jobs._now() < max(job["lease_until"], job["available_at"]):
            self.assertLess(monotonic(), deadline, "Original lease never became eligible")
            sleep(0.1)
        replacement = self.claim()
        self.assertIsNotNone(replacement)
        self.assertEqual((replacement.job_id, replacement.generation), (self.attempt, lease.generation + 1))
        self.assertNotEqual(replacement.owner, lease.owner)
        self.assertLessEqual(replacement.generation, limit)
        reclaimed = self.snapshot()
        self.assert_pending(reclaimed, replacement)
        with self.connection_as():
            current_input = jobs.read_input(replacement)
            envelope = tuple(mock_extractor.Candidate(**field) for field in self.expected)
            with self.assertRaisesRegex(IntentConflict, "^Extraction lease lost$"):
                jobs.accept(lease, current_input, envelope)
        self.assertTrue(self.snapshot() == reclaimed, "Stale generation changed persisted evidence")
        with self.connection_as(), patch.object(mock_extractor, "extract", wraps=mock_extractor.extract) as producer:
            jobs.execute(replacement)
            producer.assert_called_once()
        self.assert_completed(reclaimed, self.snapshot(), replacement)
        print(json.dumps({"case": self._testMethodName, "before_reclaim_o18_effects": 0,
                          "original_generation": lease.generation, "new_generation": replacement.generation,
                          "reconciliation": "LEASED", "stale_generation": "IntentConflict",
                          "lease_seconds": lease_seconds, "backoff_seconds": backoff, "attempt_limit": limit}), flush=True)
