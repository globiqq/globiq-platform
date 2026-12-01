"""PostgreSQL and Linux custody oracles through the managed production paths."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import timedelta
import hashlib
import json
from threading import Event
import unittest
from unittest.mock import patch
from uuid import uuid4

from django.db import DatabaseError, IntegrityError, connection, connections, transaction
from django.test import Client, override_settings
from django.urls import Resolver404, resolve
from django.utils import timezone

from globiq.capabilities.trade_execution.cases.services import UnresolvedIntent
from globiq.capabilities.trade_execution.documents import evidence_read, private_source, services, source_read
from globiq.capabilities.trade_execution.documents import storage_lifecycle
from globiq.capabilities.trade_execution.documents.models import DocumentVersion, EvidenceReadGrant, UploadIntent
from globiq.capabilities.trade_execution.documents.staging import FIXTURES, Family
from globiq.platform.audit.intents import IntentConflict
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
from globiq.platform.authorization import evidence_authority
from globiq.platform.identity.membership.models import Membership
from globiq.platform.identity.membership.services import Denied, locked_org
from globiq.platform.identity.services import revoke_all
from source_cases import SourceCases


class StorageCases(unittest.TestCase):
    def setUp(self):
        self.source = SourceCases()
        self.source.bind(self.fixtures[self._testMethodName])
        self.request = self.source.request()

    def path(self, upload):
        return self.staging / f"source-{upload.hex}.json"

    @contextmanager
    def storage_role(self):
        db = connections["default"]
        original = db.settings_dict
        db.close()
        db.settings_dict = dict(connections["custody"].settings_dict)
        try:
            with db.cursor() as cursor:
                cursor.execute("SELECT current_database(), current_setting('server_version_num')")
                self.assertEqual(cursor.fetchone(), (self.cluster.name, "170011"))
                cursor.execute("SET ROLE globiq_private_storage_custodian")
            yield
        finally:
            db.close()
            db.settings_dict = original

    def begin(self, fixture="IV-01", *, document=None, key=None):
        self.source.intake.allow(fixture)
        upload, first = storage_lifecycle.begin(
            self.request, case_id=self.source.case.pk, key=key or str(uuid4()), fixture_id=fixture,
            family=FIXTURES[fixture].family, document_id=document, expected=0 if document is None else 1,
        )
        self.assertTrue(first)
        return upload

    def seal(self, upload, *, key=None, **options):
        with self.storage_role():
            return storage_lifecycle.seal(self.request, upload_id=upload, key=key or str(uuid4()), **options)

    def reconcile(self, upload):
        with self.storage_role():
            return storage_lifecycle.reconcile(self.request, upload_id=upload)

    def commit(self, upload, *, key=None, **options):
        services.commit(self.request, upload_id=upload, key=key or str(uuid4()), **options)
        return DocumentVersion.objects.get(intent_id=upload)

    def managed(self, fixture="IV-01", *, document=None):
        upload = self.begin(fixture, document=document)
        self.seal(upload)
        return self.commit(upload)

    def grant(self, version, *, actor="owner", revoke=False, expiry=None):
        with self.source.intake.custodian(evidence_authority.CUSTODIAN):
            return evidence_authority.provision(
                **self.source.grant_args(version, actor, expiry), revoke=revoke, using="custody",
            )

    def read(self, version, *, request=None, **overrides):
        with evidence_read.open_evidence(request or self.request, **self.source.args(version, **overrides)) as evidence:
            self.assertTrue(connection.in_atomic_block)
            self.assertEqual(evidence.original_locator_status, "UNAVAILABLE")
            return evidence.content

    def test_exact_managed_seal_commit_and_v1_v2_evidence(self):
        first = self.begin()
        with self.assertRaises(private_source.CustodyUnavailable):
            self.commit(first)
        self.assertFalse(DocumentVersion.objects.filter(intent_id=first).exists())
        self.seal(first)
        self.assertEqual(self.reconcile(first), storage_lifecycle.Reconciliation.SEALED)
        # The pre-existing normal commit entry point enforces the seal.
        self.assertEqual(self.source.intake.finish(first).status_code, 204)
        old = DocumentVersion.objects.get(intent_id=first)
        newer = self.managed("IV-02", document=old.document_id)
        packing = self.managed("PV-01")
        for version in (old, newer, packing):
            with self.subTest(fixture=version.fixture_id):
                self.grant(version)
                data = self.read(version)
                self.assertEqual((hashlib.sha256(data).hexdigest(), len(data)), (version.digest, version.byte_count))
                self.assertEqual(data, self.path(version.intent_id).read_bytes())
                self.assertEqual(self.path(version.intent_id).stat().st_mode & 0o777, 0o400)
                receipts = CommittedIntent.objects.filter(
                    audit__resource_id__in=(version.pk, version.intent_id),
                ).values_list("audit__operation", flat=True)
                self.assertCountEqual(receipts, ["initiate_document_upload", "seal_private_source",
                                                 "commit_document_version"])
        self.assertEqual(old.document_id, newer.document_id)
        self.assertNotEqual(old.digest, newer.digest)
        self.assertEqual(self.path(first).read_bytes(), self.read(old))

    def test_legacy_and_managed_modes_conflict_for_same_intent(self):
        key = str(uuid4())
        upload = self.begin(key=key)
        before = self.path(upload).exists()
        response = self.source.intake.start("IV-01", key=key)
        self.assertEqual(response.status_code, 409)
        self.assertFalse(before or self.path(upload).exists())
        legacy = self.source.make_version()
        with self.assertRaises(Denied):
            self.grant(legacy)
        with self.assertRaises(Denied):
            storage_lifecycle.begin(self.request, case_id=self.source.case.pk, key=str(uuid4()),
                                    fixture_id="IV-05", family=Family.INVOICE)
        with self.assertRaises(Denied):
            storage_lifecycle.begin(self.request, case_id=self.source.case.pk, key=str(uuid4()),
                                    fixture_id="IV-01", family=Family.PACKING)

    def test_independent_evidence_authority_and_no_public_route(self):
        version = self.managed()
        self.source.grant(version)
        with self.assertRaises(Denied):
            self.read(version)
        self.grant(version)
        self.assertEqual(self.read(version), self.source.read(self.request, version))
        with self.assertRaises(Resolver404):
            resolve(f"/api/v1/evidence/{version.pk}/content")
        with self.assertRaises(TypeError):
            self.read(version, page=1)

    def test_foreign_or_wrong_exact_scope_is_neutral_and_never_opens_bytes(self):
        version = self.managed()
        foreign = self.source.make_version(case=self.source.foreign, actor="foreign")
        self.grant(version)
        with patch.object(evidence_read, "read_committed") as reader:
            for target, args in ((foreign, {}), (version, {"case_id": self.source.sibling.pk}),
                                 (version, {"document_id": uuid4()}), (version, {"version_id": uuid4()})):
                with self.assertRaises(Denied) as error:
                    self.read(target, **args)
                self.assertEqual(error.exception.args, ())
            reader.assert_not_called()

    def test_membership_session_and_expired_forged_or_revoked_grants_deny(self):
        version = self.managed()
        expiry = timezone.now() + timedelta(minutes=1)
        first = self.grant(version, expiry=expiry)
        with patch.object(timezone, "now", return_value=expiry), self.assertRaises(Denied):
            self.read(version)
        forged = EvidenceReadGrant.objects.get(pk=first)
        forged.pk = None
        forged.revision += 1
        forged.expires_at += timedelta(minutes=10)
        with self.source.intake.custodian(evidence_authority.CUSTODIAN):
            forged.save(using="custody", force_insert=True)
        with self.assertRaises(Denied):
            self.read(version)
        self.grant(version)
        anonymous = Client().get("/auth/session/", secure=True).wsgi_request
        for request in (anonymous, self.source.request("viewer"), self.source.request("admin")):
            with self.assertRaises(Denied):
                self.read(version, request=request)
        actor = self.source.actors["owner"]
        membership = Membership.objects.using("custody").filter(pk=actor.pk)
        membership.update(status="SUSPENDED")
        with self.assertRaises(Denied):
            self.read(version)
        membership.update(status="ACTIVE")
        self.grant(version, revoke=True)
        with self.assertRaises(Denied):
            self.read(version)
        self.grant(version)
        revoke_all(actor.user_id)
        with self.assertRaises(Denied):
            self.read(version)

    def test_expiry_after_byte_verification_prevents_handoff(self):
        version = self.managed()
        expiry = timezone.now() + timedelta(minutes=1)
        grant = EvidenceReadGrant.objects.get(pk=self.grant(version, expiry=expiry))
        read = evidence_read.read_committed
        with patch.object(timezone, "now", return_value=grant.effective_at) as clock:
            def expire(*args):
                data = read(*args)
                clock.return_value = expiry
                return data

            with patch.object(evidence_read, "read_committed", side_effect=expire) as reader:
                with self.assertRaises(Denied):
                    self.read(version)
                reader.assert_called_once()

    def test_revocation_commits_before_waiting_evidence_reader_can_probe(self):
        version = self.managed()
        self.grant(version)
        pending, pids = Event(), []

        def waiting():
            try:
                pids.append(self.source.pid(connection))
                pending.set()
                with self.assertRaises(Denied):
                    self.read(version)
            finally:
                connections.close_all()

        db = connections["custody"]
        with patch.object(evidence_read, "read_committed") as reader, ThreadPoolExecutor(max_workers=1) as pool:
            with self.source.intake.custodian(evidence_authority.CUSTODIAN):
                self.grant(version, revoke=True)
                holder = self.source.pid(db)
                future = pool.submit(waiting)
                self.assertTrue(pending.wait(5))
                self.source.wait_for_blocker(db, pids[0], holder, future)
            future.result(9)
            reader.assert_not_called()
        print(json.dumps({"case": "evidence_revocation_first", "holder": holder, "waiter": pids[0],
                          "source_opened": False}), flush=True)

    def test_unapproved_upload_and_orphan_remain_private_and_undeleted(self):
        orphan = uuid4()
        self.path(orphan).write_bytes((self.root / "IV-01.content.json").read_bytes())
        self.path(orphan).chmod(0o400)
        before = self.path(orphan).stat().st_ino
        self.assertEqual(self.reconcile(orphan), storage_lifecycle.Reconciliation.QUARANTINED)
        with self.assertRaises(Denied):
            self.seal(orphan)
        with self.assertRaises(Denied):
            self.commit(orphan)
        with self.assertRaises(Denied):
            self.seal("../IV-01.content.json")
        self.assertEqual(self.path(orphan).stat().st_ino, before)
        upload = self.begin()
        foreign = self.source.request("foreign")
        with self.storage_role(), self.assertRaises(Denied):
            storage_lifecycle.seal(foreign, upload_id=upload, key=str(uuid4()))
        self.assertFalse(self.path(upload).exists())

    def test_interrupted_write_is_quarantined_and_cannot_be_overwritten(self):
        upload = self.begin()
        write = private_source.os.write
        partial = self.path(upload)

        def interrupt(fd, data):
            write(fd, data[:13])
            raise OSError("simulated interrupted write")

        with patch.object(private_source.os, "write", side_effect=interrupt):
            with self.assertRaises(private_source.CustodyUnavailable):
                self.seal(upload)
        self.assertEqual((partial.stat().st_size, partial.stat().st_mode & 0o777), (13, 0o600))
        self.assertEqual(self.reconcile(upload), storage_lifecycle.Reconciliation.QUARANTINED)
        for attempt in (self.seal, self.commit):
            with self.assertRaises(private_source.CustodyUnavailable):
                attempt(upload)
        self.assertEqual(partial.stat().st_size, 13)
        self.assertFalse(DocumentVersion.objects.filter(intent_id=upload).exists())

    def test_symlink_hard_link_swap_truncation_corruption_and_replacement(self):
        approved = (self.root / "IV-01.content.json").read_bytes()
        for kind in ("symlink", "hardlink", "swapped", "truncated", "corrupt", "identical_replacement", "missing"):
            with self.subTest(kind=kind):
                version = self.managed()
                self.grant(version)
                target = self.path(version.intent_id)
                original = target.with_suffix(f".{kind}.parked")
                target.rename(original)
                if kind == "symlink":
                    target.symlink_to(original)
                elif kind == "hardlink":
                    target.hardlink_to(original)
                elif kind != "missing":
                    data = {"swapped": (self.root / "PV-01.content.json").read_bytes(),
                            "truncated": approved[:-1], "corrupt": b"x" + approved[1:],
                            "identical_replacement": approved}[kind]
                    target.write_bytes(data)
                    target.chmod(0o400)
                with self.assertRaises(private_source.CustodyUnavailable):
                    self.read(version)
                with self.assertRaises(private_source.CustodyUnavailable):
                    self.source.grant(version)
                    self.source.read(self.request, version)
                self.assertEqual(self.reconcile(version.intent_id), storage_lifecycle.Reconciliation.UNAVAILABLE)
                self.assertTrue(original.exists())
        link = self.staging / "alias"
        link.symlink_to(self.staging, target_is_directory=True)
        with override_settings(PRIVATE_STORAGE_ROOT=str(link)):
            upload = self.begin()
            with self.assertRaises(private_source.CustodyUnavailable):
                self.seal(upload)

    @contextmanager
    def block_write(self, table):
        with connections["custody"].cursor() as cursor:
            cursor.execute(f"ALTER TABLE {table} ADD CONSTRAINT storage_test_failure CHECK (false) NOT VALID")
        try:
            yield
        finally:
            with connections["custody"].cursor() as cursor:
                cursor.execute(f"ALTER TABLE {table} DROP CONSTRAINT storage_test_failure")

    def test_seal_commit_divergence_audit_rollback_and_unknown_reconciliation(self):
        upload, stage_key, commit_key = self.begin(), str(uuid4()), str(uuid4())
        with self.block_write("identity_committedintent"), self.assertRaises(IntegrityError):
            self.seal(upload, key=stage_key)
        sealed = self.path(upload)
        state = sealed.stat()
        self.assertEqual(self.reconcile(upload), storage_lifecycle.Reconciliation.QUARANTINED)
        self.assertFalse(AuditDecisionRecord.objects.filter(resource_id=upload, operation=storage_lifecycle.SEAL).exists())
        with self.assertRaises(UnresolvedIntent):
            self.seal(upload, key=stage_key, reconcile_only=True)
        with self.assertRaises(private_source.CustodyUnavailable):
            self.commit(upload, key=commit_key)
        self.seal(upload, key=stage_key)
        self.seal(upload, key=stage_key, reconcile_only=True)
        with self.assertRaises(IntentConflict):
            self.seal(upload)
        for table in ("identity_auditdecisionrecord", "identity_committedintent"):
            with self.subTest(table=table), self.block_write(table), self.assertRaises(IntegrityError):
                self.commit(upload, key=commit_key)
            self.assertFalse(DocumentVersion.objects.filter(intent_id=upload).exists())
            self.assertEqual(self.reconcile(upload), storage_lifecycle.Reconciliation.SEALED)
        with self.assertRaises(UnresolvedIntent):
            self.commit(upload, key=commit_key, reconcile_only=True)
        version = self.commit(upload, key=commit_key)
        self.assertEqual(self.commit(upload, key=commit_key, reconcile_only=True).pk, version.pk)
        self.assertEqual(self.reconcile(upload), storage_lifecycle.Reconciliation.COMMITTED)
        self.assertEqual(sealed.stat().st_ino, state.st_ino)
        self.assertEqual(CommittedIntent.objects.filter(effect_id=version.pk).count(), 1)
        with self.assertRaises(IntentConflict):
            self.commit(upload)
        print("Seal/commit failures preserved sealed bytes, rolled back DB effects and required explicit reconciliation",
              flush=True)

    def test_concurrent_duplicate_commit_serializes_one_receipt(self):
        upload = self.begin()
        self.seal(upload)
        key, pending, pid = str(uuid4()), Event(), []

        def waiting():
            try:
                pid.append(self.source.pid(connection))
                pending.set()
                return self.commit(upload, key=key).pk
            finally:
                connections.close_all()

        db = connections["custody"]
        with ThreadPoolExecutor(max_workers=1) as pool:
            with transaction.atomic(using="custody"):
                locked_org(self.source.case.organization_id, using="custody")
                holder = self.source.pid(db)
                future = pool.submit(waiting)
                self.assertTrue(pending.wait(5))
                self.source.wait_for_blocker(db, pid[0], holder, future)
            current = self.commit(upload, key=key)
            self.assertEqual(current.pk, future.result(9))
        self.assertEqual(CommittedIntent.objects.filter(effect_id=current.pk).count(), 1)
        self.assertEqual(DocumentVersion.objects.filter(intent_id=upload).count(), 1)
        print(json.dumps({"case": "duplicate_managed_commit", "holder": holder, "waiter": pid[0],
                          "versions": 1, "receipts": 1}), flush=True)

    def test_runtime_privilege_restrictions_and_exact_grant_constraints(self):
        upload = self.begin()
        with self.assertRaises(Denied):
            storage_lifecycle.seal(self.request, upload_id=upload, key=str(uuid4()))
        with self.assertRaises(Denied):
            storage_lifecycle.reconcile(self.request, upload_id=upload)
        self.seal(upload)
        seal_audit = AuditDecisionRecord.objects.get(resource_id=upload, operation=storage_lifecycle.SEAL)
        seal_audit.pk = uuid4()
        with self.assertRaises(DatabaseError) as forbidden:
            with transaction.atomic():
                seal_audit.save(force_insert=True)
        self.assertEqual(forbidden.exception.__cause__.sqlstate, "42501")
        version = self.commit(upload)
        grant = self.grant(version)
        with self.assertRaises(Denied):
            evidence_authority.provision(**self.source.grant_args(version))
        for statement in (
            "SET ROLE globiq_private_storage_custodian", "SET ROLE globiq_evidence_custodian",
            "INSERT INTO identity_evidencereadgrant SELECT * FROM identity_evidencereadgrant WHERE false",
            "UPDATE identity_evidencereadgrant SET revoked=true", "DELETE FROM identity_evidencereadgrant",
            "TRUNCATE identity_evidencereadgrant", "UPDATE identity_documentversion SET digest='forged'",
            "UPDATE identity_uploadintent SET digest='forged'",
        ):
            with self.subTest(statement=statement), self.assertRaises(DatabaseError) as denied:
                with transaction.atomic(), connection.cursor() as cursor:
                    cursor.execute(statement)
            self.assertEqual(denied.exception.__cause__.sqlstate, "42501")
        invalid = EvidenceReadGrant.objects.get(pk=grant)
        invalid.pk, invalid.revision, invalid.digest = None, invalid.revision + 1, FIXTURES["PV-01"].digest
        with self.assertRaises(IntegrityError) as bad:
            with self.source.intake.custodian(evidence_authority.CUSTODIAN):
                invalid.save(using="custody", force_insert=True)
        self.assertEqual((bad.exception.__cause__.sqlstate, bad.exception.__cause__.diag.constraint_name),
                         ("23503", "evidence_read_version_fk"))
        self.assertTrue(self.read(version))
        print("Custodian switching and immutable state DML denied 42501; wrong digest FK rejected 23503", flush=True)
