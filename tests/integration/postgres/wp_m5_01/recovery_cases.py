"""Genuine commit faults around the existing managed seal and publication commands."""

from contextlib import contextmanager, nullcontext
import hashlib
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from struct import unpack
from threading import enumerate as threads
from types import SimpleNamespace
from time import monotonic, sleep
import unittest
from unittest.mock import patch
from uuid import uuid4

from django.db import InterfaceError, OperationalError, connection, connections

from globiq.capabilities.trade_execution.cases.services import UnresolvedIntent
from globiq.capabilities.trade_execution.documents import evidence_read, services, storage_lifecycle
from globiq.capabilities.trade_execution.documents.models import Document, DocumentVersion, UploadIntent
from globiq.capabilities.trade_execution.documents.private_source import CustodyUnavailable
from globiq.platform.audit.intents import canonical_digest, intent_key_digest
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
from globiq.platform.authorization import document_authority
from globiq.platform.identity.membership.services import Denied
from storage_cases import StorageCases
from wp_m2_01 import MIGRATOR, RUNNER

spec = spec_from_file_location(
    "storage_commit_relay", Path(__file__).resolve().parents[1] / "wp_m4_06/commit_relay.py",
)
relay_module = module_from_spec(spec)
spec.loader.exec_module(relay_module)


class RecoveryCases(unittest.TestCase):
    def setUp(self):
        # Use the original fixture/provisioning helpers without inheriting its tests.
        self.storage = StorageCases()
        self.storage._testMethodName = getattr(self, "fixture_name", self._testMethodName)
        for name in ("cluster", "fixtures", "root", "staging"):
            setattr(self.storage, name, getattr(self, name))
        self.storage.setUp()
        self.upload = UploadIntent.objects.get(pk=self.storage.begin())
        self.content = (self.root / "IV-01.content.json").read_bytes()
        self.intake = self.records("initiate_document_upload", self.upload.pk)
        self.assertEqual(tuple(map(len, self.intake)), (1, 1))
        self.key = str(uuid4())

    def object_snapshot(self):
        path = self.storage.path(self.upload.pk)
        info = path.stat()
        data = path.read_bytes()
        self.assertEqual(data, self.content)
        self.assertEqual(hashlib.sha256(data).hexdigest(), self.upload.digest)
        self.assertEqual(info.st_size, self.upload.byte_count)
        stamp = (
            info.st_dev, info.st_ino, info.st_mode, info.st_uid, info.st_nlink,
            info.st_size, info.st_mtime_ns, info.st_ctime_ns,
        )
        return stamp, data

    def records(self, operation, resource_id):
        # Count audit and receipt separately, including a stray audit without a receipt.
        audits = AuditDecisionRecord.objects.filter(
            operation=operation, organization_id=self.upload.organization_id, resource_id=resource_id,
        )
        receipts = CommittedIntent.objects.filter(
            audit__operation=operation, audit__organization_id=self.upload.organization_id,
        ).filter(effect_id=resource_id)
        return list(audits.order_by("pk").values()), list(receipts.order_by("pk").values())

    def assert_command(self, operation, resource, key, payload=None):
        audits, receipts = self.records(operation, resource)
        keyed = list(CommittedIntent.objects.filter(
            actor_id=self.upload.actor_id, key_digest=intent_key_digest(key),
        ).values())
        if payload is None:
            self.assertEqual((audits, receipts, keyed), ([], [], []))
            return None
        self.assertEqual((len(audits), len(receipts)), (1, 1))
        self.assertEqual(receipts, keyed)
        audit, receipt = audits[0], receipts[0]
        audit_model = AuditDecisionRecord._meta
        self.assertEqual(
            (audit["actor_id"], audit["membership_id"], audit["organization_id"], audit["operation"],
             audit["purpose"], audit["resource_id"], audit["resource_revision"], audit["decision"],
             audit["membership_revision"]),
            (self.upload.actor_id, self.upload.membership_id, self.upload.organization_id, operation,
             document_authority.PURPOSE, resource, 1, "APPLIED", self.upload.membership_revision),
        )
        self.assertEqual((receipt["audit_id"], receipt["effect_id"], receipt["payload_digest"]),
                         (audit[audit_model.pk.attname], resource, payload))
        return audits, receipts

    def assert_publication(self, expected):
        documents = list(Document.objects.filter(
            case_id=self.upload.case_id,
        ).values_list("pk", "organization_id", "family"))
        versions = list(DocumentVersion.objects.filter(case_id=self.upload.case_id).values_list(
            "pk", "intent_id", "document_id", "organization_id", "number", "fixture_id", "digest",
            "byte_count", "maker_actor_id", "maker_membership_id",
        ))
        expected_document = [(self.upload.new_document_id, self.upload.organization_id, self.upload.family)]
        expected_version = [(
            self.upload.version_id, self.upload.pk, self.upload.new_document_id, self.upload.organization_id, 1,
            "IV-01", self.upload.digest, self.upload.byte_count, self.upload.actor_id, self.upload.membership_id,
        )]
        self.assertEqual(documents, expected_document if expected else [])
        self.assertEqual(versions, expected_version if expected else [])

    def assert_evidence_denied(self):
        with self.assertRaises(Denied, msg="Unqualified evidence was handed off"):
            with evidence_read.open_evidence(
                self.storage.request, case_id=self.upload.case_id, document_id=self.upload.new_document_id,
                version_id=self.upload.version_id,
            ):
                pass

    def seal_payload(self, snapshot):
        identity_words = unpack("!8I", hashlib.sha256(repr(snapshot[0]).encode("ascii")).digest())
        return canonical_digest(1, (
            self.upload.case_id, None, self.upload.version_id, 1,
            *unpack("!8I", bytes.fromhex(self.upload.digest)), self.upload.byte_count, *identity_words,
        ))

    @contextmanager
    def routed_seal_role(self):
        # The storage role helper copies custody settings before issuing SET ROLE.
        custody = connections["custody"]
        original_port = custody.settings_dict["PORT"]
        custody.settings_dict["PORT"] = connection.settings_dict["PORT"]
        try:
            with self.storage.storage_role():
                yield
        finally:
            custody.settings_dict["PORT"] = original_port

    def fault(self, module, operation, mode, command):
        cluster = self.cluster
        target_port, server_address = cluster.endpoint()
        cluster.verify_receipt(cluster.receipt)
        before = set(threads())
        relay = relay_module.CommitRelay(target_port)
        observed = {}
        original = module.record_applied

        def arm_after_receipt(intent, decision):
            receipt = original(intent, decision)
            self.assertEqual(intent.operation, operation)
            self.assertEqual(intent.key_digest, intent_key_digest(self.key))
            self.assertFalse(observed, "More than one commit fault was armed")
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT current_database(), current_user, session_user, pg_backend_pid(), "
                    "host(inet_server_addr()), host(inet_client_addr()), current_setting('server_version_num')"
                )
                db, role, login, pid, server, client, version = cursor.fetchone()
            is_seal = operation == storage_lifecycle.SEAL
            self.assertEqual((db, role, login, server, client, version), (
                cluster.name, storage_lifecycle.CUSTODIAN if is_seal else RUNNER,
                MIGRATOR if is_seal else RUNNER, server_address, cluster.gateway, "170011",
            ))
            self.assertTrue(connection.in_atomic_block)
            self.assertEqual(connection.connection.info.host, "127.0.0.1")
            self.assertEqual(connection.connection.info.port, relay.port)
            observed.update(pid=pid, role=role, snapshot=self.object_snapshot())
            relay.arm(mode)
            return receipt

        try:
            role_context = self.routed_seal_role() if module is storage_lifecycle else nullcontext()
            with relay_module.through(relay, connection), role_context:
                # storage_role builds a new connection from the custody alias.
                # Its PORT is routed by the caller before SET ROLE occurs.
                with patch.object(module, "record_applied", side_effect=arm_after_receipt):
                    with self.assertRaises((OperationalError, InterfaceError)) as caught:
                        command()
            expected = ("COMMIT_FORWARDED_TO_SERVER" if mode == relay_module.COMMITTED_UNACKNOWLEDGED
                        else "COMMIT_NOT_FORWARDED_AND_CONNECTIONS_CLOSED")
            events = relay.observed()
            self.assertEqual(events.count("COMMIT_RECEIVED_FROM_CLIENT"), 1)
            self.assertEqual(events.count(expected), 1)
        finally:
            relay.close()
            deadline = monotonic() + 5
            for worker in set(threads()) - before:
                if worker.name.endswith(("(_upstream)", "(_downstream)", "(_accept)")):
                    worker.join(timeout=max(0, deadline - monotonic()))
                    self.assertFalse(worker.is_alive(), "Commit relay worker did not stop")
        pid = observed["pid"]
        deadline = monotonic() + 15
        while cluster.admin(
            f"SELECT count(*) FROM pg_stat_activity WHERE pid={int(pid)} AND datname=current_database()",
            database=cluster.name,
        ) != "0":
            self.assertLess(monotonic(), deadline, "Faulted PostgreSQL backend did not settle")
            sleep(0.1)
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_backend_pid()")
            self.assertNotEqual(cursor.fetchone()[0], pid)
        print(json.dumps({
            "recovery_case": self._testMethodName, "role": observed["role"], "fault_backend_pid": pid,
            "client_exception": type(caught.exception).__name__, "settled": True, "relay_events": events,
        }), flush=True)
        self.assertEqual(self.object_snapshot(), observed["snapshot"])
        return observed["snapshot"]

    def seal_fault(self, mode, committed):
        seal = storage_lifecycle.SEAL
        snapshot = self.fault(
            storage_lifecycle, seal, mode,
            lambda: storage_lifecycle.seal(self.storage.request, upload_id=self.upload.pk, key=self.key),
        )
        payload = self.seal_payload(snapshot)
        sealed = self.assert_command(seal, self.upload.pk, self.key, payload if committed else None)
        self.assert_publication(False)
        state = storage_lifecycle.Reconciliation
        self.assertEqual(self.storage.reconcile(self.upload.pk), state.SEALED if committed else state.QUARANTINED)
        self.assert_evidence_denied()
        if committed:
            self.storage.seal(self.upload.pk, key=self.key, reconcile_only=True)
        else:
            with self.assertRaises(UnresolvedIntent, msg="Absent seal reconcile-only wrote an effect"):
                self.storage.seal(self.upload.pk, key=self.key, reconcile_only=True)
            self.assert_command(seal, self.upload.pk, self.key)
            with self.assertRaises(CustodyUnavailable, msg="Publication accepted an unqualified seal"):
                self.storage.commit(self.upload.pk)
            self.assert_publication(False)
            self.storage.seal(self.upload.pk, key=self.key)
        final = self.assert_command(seal, self.upload.pk, self.key, payload)
        if committed:
            self.assertEqual(final, sealed)
        self.assertEqual(self.intake, self.records("initiate_document_upload", self.upload.pk))
        self.assertEqual(snapshot, self.object_snapshot())
        self.assert_publication(False)
        self.outcome(committed, snapshot, seal=True)

    def publication_fault(self, mode, committed):
        seal_key = str(uuid4())
        self.storage.seal(self.upload.pk, key=seal_key)
        snapshot = self.object_snapshot()
        seal_payload = self.seal_payload(snapshot)
        seal = self.assert_command(storage_lifecycle.SEAL, self.upload.pk, seal_key, seal_payload)
        op = services.COMMIT_OPERATION
        payload = canonical_digest(1, (
            self.upload.case_id, self.upload.pk, None, 1, *unpack("!8I", bytes.fromhex(self.upload.digest)),
        ))
        self.assert_publication(False)
        self.assertEqual(snapshot, self.fault(
            services, op, mode, lambda: services.commit(self.storage.request, upload_id=self.upload.pk, key=self.key),
        ))
        prior = self.assert_command(op, self.upload.version_id, self.key, payload if committed else None)
        self.assert_publication(committed)
        state = storage_lifecycle.Reconciliation
        self.assertEqual(self.storage.reconcile(self.upload.pk), state.COMMITTED if committed else state.SEALED)
        self.assert_evidence_denied()
        if committed:
            version = self.storage.commit(self.upload.pk, key=self.key, reconcile_only=True)
            self.assertEqual(self.storage.commit(self.upload.pk, key=self.key).pk, version.pk)
            self.storage.grant(version)
            self.assertEqual(self.storage.read(version), self.content)
            self.storage.grant(version, revoke=True)
            self.assert_evidence_denied()
        else:
            with self.assertRaises(UnresolvedIntent, msg="Absent O13 reconcile-only wrote an effect"):
                self.storage.commit(self.upload.pk, key=self.key, reconcile_only=True)
            self.assert_command(op, self.upload.version_id, self.key)
            self.assert_publication(False)
            version = self.storage.commit(self.upload.pk, key=self.key)
        self.assertEqual(version.pk, self.upload.version_id)
        final = self.assert_command(op, version.pk, self.key, payload)
        if committed:
            self.assertEqual(final, prior)
        self.assertEqual(seal, self.assert_command(storage_lifecycle.SEAL, self.upload.pk, seal_key, seal_payload))
        self.assertEqual(self.intake, self.records("initiate_document_upload", self.upload.pk))
        self.assertEqual(snapshot, self.object_snapshot())
        self.assert_publication(True)
        self.outcome(committed, snapshot, seal=False)

    def outcome(self, committed, snapshot, *, seal):
        stamp, _ = snapshot
        print(json.dumps({
            "recovery_case": self._testMethodName, "server_committed": committed,
            "post_fault": {"documents": int(committed and not seal), "versions": int(committed and not seal),
                           "operation_audits": int(committed), "operation_receipts": int(committed)},
            "final": {"documents": int(not seal), "versions": int(not seal), "operation_audits": 1,
                      "operation_receipts": 1},
            "object_device": stamp[0], "object_inode": stamp[1], "object_size": stamp[5],
            "object_sha256": self.upload.digest, "identity_and_bytes_preserved": True,
            "original_intent_and_evidence_verified": True,
        }), flush=True)

    def test_f5_seal_lost_commit_acknowledgement(self):
        self.seal_fault(relay_module.COMMITTED_UNACKNOWLEDGED, True)

    def test_f6_seal_commit_not_forwarded(self):
        self.seal_fault(relay_module.DROPPED_BEFORE_SERVER, False)

    def test_f5_o13_lost_commit_acknowledgement(self):
        self.publication_fault(relay_module.COMMITTED_UNACKNOWLEDGED, True)

    def test_f6_o13_commit_not_forwarded(self):
        self.publication_fault(relay_module.DROPPED_BEFORE_SERVER, False)


MUTATIONS = (
    ("skip_qualified_seal", "test_f6_seal_commit_not_forwarded", services, "_verify_commit_source",
     lambda _upload: None, "Publication accepted an unqualified seal"),
    ("skip_current_evidence_authority", "test_f5_o13_lost_commit_acknowledgement",
     evidence_read.evidence_authority, "qualified", lambda *_args: SimpleNamespace(pk=1),
     "Unqualified evidence was handed off"),
)


def verify_mutations():
    for name, method, module, attribute, replacement, expected_failure in MUTATIONS:
        scenario = RecoveryCases(method)
        scenario.fixture_name = name
        result = unittest.TestResult()
        original = getattr(module, attribute)
        with patch.object(module, attribute, replacement):
            scenario.run(result)
        if getattr(module, attribute) is not original:
            raise AssertionError(f"Mutation {name} was not restored")
        if (result.testsRun != 1 or result.errors or result.skipped or len(result.failures) != 1
                or expected_failure not in result.failures[0][1]):
            raise AssertionError(f"Mutation {name} did not produce its targeted assertion failure: {result}")
        print(json.dumps({"mutation": name, "oracle": method, "result": "KILLED", "restored": True,
                          "assertion": expected_failure}), flush=True)
