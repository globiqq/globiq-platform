"""Product tests for exact private source reads and restricted authority."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import timedelta
import hashlib
import json
from tempfile import TemporaryDirectory
from pathlib import Path
from threading import Event
from time import monotonic, sleep
import unittest
from unittest.mock import patch
from uuid import uuid4

from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from django.db import DatabaseError, IntegrityError, connection, connections, transaction
from django.test import Client, override_settings
from django.urls import Resolver404, resolve
from django.utils import timezone

from globiq.capabilities.trade_execution.cases.models import TradeCase
from globiq.capabilities.trade_execution.documents import private_source, source_read
from globiq.capabilities.trade_execution.documents.models import DocumentReadGrant, DocumentVersion, UploadIntent
from globiq.capabilities.trade_execution.documents.staging import CustodyUnavailable, FIXTURES
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
from globiq.platform.authorization import case_authority, document_read_authority as rights
from globiq.platform.identity.membership.models import AdminGrant, Membership, Organization, Role
from globiq.platform.identity.membership.services import Denied
from globiq.platform.identity.models import AccountSecurity
from globiq.platform.identity.services import revoke_all
from intake_cases import IntakeCases, LOGIN_VALUE
from wp_m2_01 import RUNNER


def seed(case_names=None):
    fixtures = {}
    encoded = make_password(LOGIN_VALUE)
    if case_names is None:
        case_names = unittest.defaultTestLoader.getTestCaseNames(SourceCases)
    for i, name in enumerate([*case_names, "migration"]):
        org = Organization.objects.create(slug=f"synthetic-source-{i}", name="Fictional Source Tenant")
        foreign_org = Organization.objects.create(slug=f"synthetic-source-neighbor-{i}", name="Fictional Neighbor")
        case = TradeCase.objects.create(organization=org, title="Fictional Cedar Run")
        sibling = TradeCase.objects.create(organization=org, title="Fictional Harbor Run")
        foreign = TradeCase.objects.create(organization=foreign_org, title="Fictional Orchard Run")
        actors = {}
        for label, role in (
            ("owner", Role.CONTRIBUTOR), ("reviewer", Role.REVIEWER), ("viewer", Role.VIEWER),
            ("admin", None), ("foreign", Role.CONTRIBUTOR),
        ):
            user = get_user_model().objects.create(username=f"synthetic-source-{i}-{label}", password=encoded)
            AccountSecurity.objects.create(user=user)
            membership = Membership.objects.create(
                organization=foreign_org if label == "foreign" else org, user=user, status="ACTIVE", role=role,
            )
            if label == "admin":
                AdminGrant.objects.create(membership=membership)
            actors[label] = membership
        fixtures[name] = (case, sibling, foreign, actors)
    return fixtures


class SourceCases(unittest.TestCase):
    def setUp(self):
        self.bind(self.fixtures[self._testMethodName])

    def bind(self, fixtures):
        self.case, self.sibling, self.foreign, self.actors = fixtures
        self.intake = IntakeCases()
        self.intake.case, self.intake.sibling, self.intake.foreign, self.intake.actors = fixtures
        self.intake.client = self.intake.login("owner")

    def make_version(self, fixture="IV-01", *, case=None, actor="owner", document=None):
        case = case or self.case
        client = self.intake.client if actor == "owner" else self.intake.login(actor)
        self.intake.allow(fixture, case=case, actor=actor)
        extra = None if document is None else {"document_id": str(document), "expected_version": 1}
        upload = self.intake.opened(fixture, case=case, client=client, extra=extra)
        self.assertEqual(self.intake.finish(upload, client=client).status_code, 204)
        return DocumentVersion.objects.get(intent_id=upload)

    def request(self, actor="owner"):
        client = self.intake.client if actor == "owner" else self.intake.login(actor)
        response = client.get("/auth/session/", secure=True)
        self.assertEqual(response.status_code, 200)
        return response.wsgi_request

    def args(self, version, **overrides):
        return {"case_id": version.case_id, "document_id": version.document_id,
                "version_id": version.pk, **overrides}

    def read(self, request, version, **overrides):
        with source_read.open_verified_source(request, **self.args(version, **overrides)) as data:
            self.assertTrue(connection.in_atomic_block)
            return data

    def grant_args(self, version, actor="owner", expires=None):
        return {
            **self.args(version), "organization_id": version.organization_id,
            "membership_id": self.actors[actor].pk,
            "expires_at": expires or timezone.now() + timedelta(minutes=15),
        }

    def grant(self, version, actor="owner", *, expires=None, revoke=False):
        with self.intake.custodian(rights.CUSTODIAN):
            return rights.provision(**self.grant_args(version, actor, expires), revoke=revoke, using="custody")

    def assert_denied(self, request, version, **overrides):
        with self.assertRaises(Denied) as denied:
            self.read(request, version, **overrides)
        self.assertEqual(denied.exception.args, ())

    def assert_exact(self, data, fixture):
        expected = (self.fixture_dir / f"{fixture}.content.json").read_bytes()
        self.assertEqual(len(data), FIXTURES[fixture].byte_count)
        self.assertEqual(hashlib.sha256(data).hexdigest(), FIXTURES[fixture].digest)
        self.assertTrue(data == expected, "Buffer differed from verified fixture")

    def historical(self):
        return tuple(list(model.objects.order_by("pk").values()) for model in (
            DocumentVersion, UploadIntent, AuditDecisionRecord, CommittedIntent, DocumentReadGrant,
        ))

    def test_contributor_reads_exact_invoice_packing_and_v2_without_historical_mutation(self):
        invoice = self.make_version()
        packing = self.make_version("PV-01")
        second = self.make_version("IV-02", document=invoice.document_id)
        for version in (invoice, packing, second):
            self.grant(version)
        request = self.request()
        before = self.historical()
        for version, fixture in ((invoice, "IV-01"), (packing, "PV-01"), (second, "IV-02")):
            with self.subTest(fixture=fixture):
                self.assert_exact(self.read(request, version), fixture)
        self.assertEqual(self.historical(), before)
        self.assertNotEqual(invoice.pk, second.pk)
        self.assertEqual(invoice.document_id, second.document_id)
        self.assertEqual(invoice.maker_actor_id, self.actors["owner"].user_id)
        self.assertEqual(second.maker_membership_id, self.actors["owner"].pk)

    def test_reviewer_requires_case_and_independent_grant_for_each_version(self):
        first = self.make_version()
        second = self.make_version("IV-02", document=first.document_id)
        reviewer = self.request("reviewer")
        self.grant(first, "reviewer")
        self.assert_denied(reviewer, first)
        with self.intake.custodian(case_authority.CUSTODIAN):
            case_authority.provision(
                organization_id=first.organization_id, action=case_authority.READ, recipient_id=None,
                case_id=first.case_id, expires_at=timezone.now() + timedelta(minutes=15), using="custody",
            )
        self.assert_exact(self.read(reviewer, first), "IV-01")
        self.assert_denied(reviewer, second)
        self.grant(second, "reviewer")
        self.assert_exact(self.read(reviewer, second), "IV-02")

    def test_session_active_membership_and_roles_are_enforced(self):
        version = self.make_version()
        self.grant(version)
        request = self.request()
        unauthenticated = Client().get("/auth/session/", secure=True).wsgi_request
        self.assert_denied(unauthenticated, version)
        for role in ("viewer", "admin"):
            self.assert_denied(self.request(role), version)
            with self.assertRaises(Denied):
                self.grant(version, role)
        member = self.actors["owner"]
        for status in ("SUSPENDED", "REMOVED"):
            Membership.objects.using("custody").filter(pk=member.pk).update(status=status)
            self.assert_denied(request, version)
        Membership.objects.using("custody").filter(pk=member.pk).update(status="ACTIVE")
        revoke_all(member.user_id)
        self.assert_denied(request, version)

    def test_intake_case_only_expired_forged_and_revoked_grants_supply_no_read(self):
        version = self.make_version()
        request = self.request()
        self.assert_denied(request, version)
        first = self.grant(version, expires=timezone.now() + timedelta(minutes=1))
        with patch.object(timezone, "now", return_value=timezone.now() + timedelta(minutes=2)):
            self.assert_denied(request, version)
        forged = DocumentReadGrant.objects.get(pk=first)
        forged.pk = None
        forged.revision += 1
        forged.expires_at += timedelta(minutes=5)
        with self.intake.custodian(rights.CUSTODIAN):
            forged.save(using="custody", force_insert=True)
        self.assert_denied(request, version)
        self.grant(version)
        self.assert_exact(self.read(request, version), "IV-01")
        verified = source_read.read_verified
        now = timezone.now()
        expires = now + timedelta(minutes=1)
        expiring = DocumentReadGrant.objects.get(pk=self.grant(version, expires=expires))
        with patch.object(timezone, "now", return_value=expiring.effective_at) as clock:
            def advance_after_read(*args):
                buffer = verified(*args)
                clock.return_value = expires + timedelta(seconds=1)
                return buffer

            with patch.object(source_read, "read_verified", side_effect=advance_after_read) as reader:
                self.assert_denied(request, version)
                reader.assert_called_once()
        self.grant(version, revoke=True)
        self.assert_denied(request, version)

    def test_scope_denials_are_indistinguishable_and_do_not_open_files(self):
        version = self.make_version()
        foreign = self.make_version(case=self.foreign, actor="foreign")
        hidden = self.make_version(case=self.sibling)
        self.grant(version)
        request = self.request()
        with patch.object(source_read, "read_verified", wraps=source_read.read_verified) as reader:
            self.assert_denied(request, version, version_id=uuid4())
            self.assert_denied(request, version, case_id=self.sibling.pk)
            self.assert_denied(request, version, document_id=hidden.document_id)
            self.assert_denied(request, version, version_id=hidden.pk)
            self.assert_denied(request, hidden)
            self.assert_denied(request, foreign)
            self.assert_denied(self.request("foreign"), version)
            reader.assert_not_called()

    @contextmanager
    def substitute(self, installer):
        path = self.root / "IV-01.content.json"
        self.root.chmod(0o700)
        original = path.read_bytes()
        path.unlink()
        try:
            installer(path)
            self.root.chmod(0o500)
            yield
        finally:
            self.root.chmod(0o700)
            if path.is_symlink() or path.exists():
                path.unlink()
            path.write_bytes(original)
            path.chmod(0o400)
            self.root.chmod(0o500)

    def replace_bytes(self, path, data, mode=0o400):
        path.write_bytes(data)
        path.chmod(mode)

    def test_missing_unreadable_wrong_size_corrupted_and_other_fixture_are_unavailable(self):
        version = self.make_version()
        self.grant(version)
        request = self.request()
        original = (self.fixture_dir / "IV-01.content.json").read_bytes()
        other = (self.fixture_dir / "PV-01.content.json").read_bytes()
        before = self.historical()
        for installer in (
            lambda path: None,
            lambda path: self.replace_bytes(path, original, 0o000),
            lambda path: self.replace_bytes(path, original[:-1]),
            lambda path: self.replace_bytes(path, original + b" "),
            lambda path: self.replace_bytes(path, b"?" + original[1:]),
            lambda path: self.replace_bytes(path, other),
        ):
            with self.substitute(installer), self.assertRaises(CustodyUnavailable) as unavailable:
                self.read(request, version)
            self.assertEqual(unavailable.exception.args, ())
        self.assertEqual(self.historical(), before)
        self.assert_exact(self.read(request, version), "IV-01")

    def test_symlink_traversal_and_replacement_during_descriptor_read_are_rejected(self):
        version = self.make_version()
        self.grant(version)
        request = self.request()
        self.assert_denied(request, version, version_id="../IV-01.content.json")
        with self.substitute(lambda path: path.symlink_to(self.fixture_dir / path.name)), \
                self.assertRaises(CustodyUnavailable):
            self.read(request, version)
        with TemporaryDirectory() as temp:
            alias = Path(temp) / "alias"
            alias.symlink_to(self.root, target_is_directory=True)
            with override_settings(DOCUMENT_FIXTURE_ROOT=str(alias)), self.assertRaises(CustodyUnavailable):
                self.read(request, version)
        exact = private_source._read_exact
        path = self.root / "IV-01.content.json"
        parked = self.root / "fixture-before-replacement"
        original = path.read_bytes()

        def replace_after_open(fd, size):
            self.root.chmod(0o700)
            path.rename(parked)
            self.replace_bytes(path, original)
            self.root.chmod(0o500)
            return exact(fd, size)

        try:
            with patch.object(private_source, "_read_exact", side_effect=replace_after_open), \
                    self.assertRaises(CustodyUnavailable):
                self.read(request, version)
        finally:
            self.root.chmod(0o700)
            if parked.exists():
                path.unlink()
                parked.rename(path)
            self.root.chmod(0o500)
        self.assert_exact(self.read(request, version), "IV-01")

    def wait_for_blocker(self, observer, waiter, holder, future):
        self.assertNotEqual(waiter, holder)
        end = monotonic() + 5
        with observer.cursor() as cursor:
            while monotonic() < end and not future.done():
                cursor.execute("SELECT pg_blocking_pids(%s)", (waiter,))
                if holder in cursor.fetchone()[0]:
                    return
                sleep(0.01)
        self.fail("PostgreSQL lock wait was not observed")

    def pid(self, db):
        with db.cursor() as cursor:
            cursor.execute("SELECT pg_backend_pid()")
            return cursor.fetchone()[0]

    def test_revocation_wins_before_waiting_read_and_prevents_file_access(self):
        version = self.make_version()
        self.grant(version)
        request = self.request()
        ready, waiting = Event(), []

        def read():
            try:
                waiting.append(self.pid(connection))
                ready.set()
                self.assert_denied(request, version)
            finally:
                connections.close_all()

        with patch.object(source_read, "read_verified", wraps=source_read.read_verified) as reader:
            with ThreadPoolExecutor(max_workers=1) as pool:
                with self.intake.custodian(rights.CUSTODIAN):
                    self.grant(version, revoke=True)
                    db = connections["custody"]
                    holder = self.pid(db)
                    future = pool.submit(read)
                    self.assertTrue(ready.wait(5))
                    self.wait_for_blocker(db, waiting[0], holder, future)
                future.result(timeout=9)
            reader.assert_not_called()
        print(json.dumps({"case": "revocation_first", "holder": holder, "waiter": waiting[0],
                          "bytes_opened": False}), flush=True)

    def test_handoff_keeps_revocation_blocked_until_internal_consumer_finishes(self):
        version = self.make_version()
        self.grant(version)
        request = self.request()
        ready, waiting = Event(), []

        def revoke():
            try:
                db = connections["custody"]
                waiting.append(self.pid(db))
                ready.set()
                self.grant(version, revoke=True)
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=1) as pool:
            with source_read.open_verified_source(request, **self.args(version)) as data:
                holder = self.pid(connection)
                future = pool.submit(revoke)
                self.assertTrue(ready.wait(5))
                self.wait_for_blocker(connection, waiting[0], holder, future)
                self.assert_exact(data, "IV-01")
            future.result(timeout=9)
        self.assert_denied(request, version)
        print(json.dumps({"case": "read_handoff_first", "holder": holder, "waiter": waiting[0],
                          "revoke_waited_until_handoff_exit": True}), flush=True)

    def test_runtime_privileges_scope_constraint_and_db_unavailable(self):
        version = self.make_version()
        grant_id = self.grant(version)
        request = self.request()
        before = self.historical()
        with self.assertRaises(Denied):
            rights.provision(**self.grant_args(version))
        for statement in (
            "INSERT INTO proof.identity_documentreadgrant SELECT * FROM proof.identity_documentreadgrant WHERE false",
            f"UPDATE proof.identity_documentreadgrant SET revoked=true WHERE id={grant_id}",
            f"DELETE FROM proof.identity_documentreadgrant WHERE id={grant_id}",
            "TRUNCATE proof.identity_documentreadgrant",
            f"UPDATE proof.identity_documentversion SET digest='changed' WHERE id='{version.pk}'",
            f"SET ROLE {rights.CUSTODIAN}",
        ):
            with self.assertRaises(DatabaseError) as denied, transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(statement)
            self.assertEqual(denied.exception.__cause__.sqlstate, "42501")

        cross_scope = DocumentReadGrant.objects.get(pk=grant_id)
        cross_scope.pk = None
        cross_scope.organization_id = self.foreign.organization_id
        with self.assertRaises(IntegrityError) as invalid, self.intake.custodian(rights.CUSTODIAN):
            cross_scope.save(using="custody", force_insert=True)
        self.assertEqual((invalid.exception.__cause__.sqlstate, invalid.exception.__cause__.diag.constraint_name),
                         ("23503", "doc_read_version_scope_fk"))

        self.cluster.verify_receipt(self.cluster.receipt)
        self.cluster.admin(f"REVOKE SELECT ON proof.identity_documentreadgrant FROM {RUNNER}",
                           database=self.cluster.name)
        try:
            with self.assertRaises(CustodyUnavailable) as unavailable:
                self.read(request, version)
            self.assertEqual(unavailable.exception.args, ())
        finally:
            self.cluster.admin(f"GRANT SELECT ON proof.identity_documentreadgrant TO {RUNNER}",
                               database=self.cluster.name)
        with connection.cursor() as cursor:
            cursor.execute("SET SESSION CHARACTERISTICS AS TRANSACTION ISOLATION LEVEL REPEATABLE READ")
        try:
            with self.assertRaises(CustodyUnavailable):
                self.read(request, version)
        finally:
            with connection.cursor() as cursor:
                cursor.execute("SET SESSION CHARACTERISTICS AS TRANSACTION ISOLATION LEVEL READ COMMITTED")
        self.assertEqual(self.historical(), before)

    def test_synthetic_gate_and_closed_http_surface(self):
        version = self.make_version()
        self.grant(version)
        request = self.request()
        for settings in ({"SYNTHETIC_ORG_BOOTSTRAP": False}, {"DOCUMENT_READ_AUTHORITY_KEY": ""}):
            with override_settings(**settings):
                self.assert_denied(request, version)
        for candidate in (f"/api/v1/document-versions/{version.pk}", f"/api/v1/evidence/{uuid4()}"):
            with self.assertRaises(Resolver404):
                resolve(candidate)
