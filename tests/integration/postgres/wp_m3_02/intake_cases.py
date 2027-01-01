"""Authorized fixture-backed O12/O13 and fail-closed PostgreSQL paths."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import timedelta
import json
import secrets
from threading import Event
from time import monotonic, sleep
import unittest
from unittest.mock import patch
from uuid import UUID, uuid4

from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from django.db import DatabaseError, IntegrityError, OperationalError, connection, connections, transaction
from django.test import Client, override_settings
from django.utils import timezone

from globiq.capabilities.trade_execution.cases.models import TradeCase
from globiq.capabilities.trade_execution.documents import services
from globiq.capabilities.trade_execution.documents.models import Document, DocumentGrant, DocumentVersion, Family, UploadIntent
from globiq.capabilities.trade_execution.documents.staging import FIXTURES
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
from globiq.platform.authorization import case_authority, document_authority as rights
from globiq.platform.identity.membership.models import AdminGrant, Membership, Organization, Role
from globiq.platform.identity.membership.services import Denied
from globiq.platform.identity.models import AccountSecurity
from globiq.platform.identity.services import revoke_all
from sign_in_fixture import enrolled
from wp_m2_01 import RUNNER

BASE = "/api/v1/"
RECONCILE = {"HTTP_IDEMPOTENCY_RECONCILE": "true"}
LOGIN_VALUE = secrets.token_urlsafe(24)


def seed():
    encoded = make_password(LOGIN_VALUE)
    fixtures = {}
    for i, name in enumerate(unittest.defaultTestLoader.getTestCaseNames(IntakeCases)):
        org = Organization.objects.create(slug=f"synthetic-intake-{i}", name="Fictional Intake")
        foreign_org = Organization.objects.create(slug=f"synthetic-foreign-intake-{i}", name="Fictional Neighbor")
        case = TradeCase.objects.create(organization=org, title="Fictional Cedar Run")
        sibling = TradeCase.objects.create(organization=org, title="Fictional Harbor Run")
        foreign = TradeCase.objects.create(organization=foreign_org, title="Fictional Orchard Run")
        actors = {}
        for actor, role in (
            ("owner", Role.CONTRIBUTOR), ("reviewer", Role.REVIEWER), ("viewer", Role.VIEWER),
            ("admin", None), ("foreign", Role.CONTRIBUTOR),
        ):
            user = get_user_model().objects.create(username=f"synthetic-intake-{i}-{actor}", password=encoded)
            AccountSecurity.objects.create(user=user)
            membership = Membership.objects.create(
                organization=foreign_org if actor == "foreign" else org, user=user, status="ACTIVE", role=role,
            )
            if actor == "admin":
                AdminGrant.objects.create(membership=membership)
            actors[actor] = membership
        fixtures[name] = (case, sibling, foreign, actors)
    return fixtures


class IntakeCases(unittest.TestCase):
    def setUp(self):
        self.case, self.sibling, self.foreign, self.actors = self.fixtures[self._testMethodName]
        self.client = self.login("owner")

    def csrf(self, client):
        return client.get("/auth/csrf/", secure=True).json()["csrfToken"]

    def login(self, actor):
        client = Client(enforce_csrf_checks=True)
        response = client.post(
            "/auth/login/", {"email": enrolled(self.actors[actor].user.username), "password": LOGIN_VALUE},
            secure=True, content_type="application/json", HTTP_ORIGIN="https://testserver",
            HTTP_X_CSRFTOKEN=self.csrf(client),
        )
        self.assertEqual(response.status_code, 204)
        return client

    def post(self, path, body, *, client=None, key=None, csrf=None, **headers):
        client = client or self.client
        return client.post(BASE + path, body, secure=True, content_type="application/json",
                           HTTP_ORIGIN="https://testserver", HTTP_X_CSRFTOKEN=csrf or self.csrf(client),
                           HTTP_IDEMPOTENCY_KEY=key if key is not None else str(uuid4()), **headers)

    def start(self, fixture="IV-01", *, case=None, family=None, extra=None, **options):
        body = {"fixture_id": fixture, "family": family or FIXTURES[fixture].family, **(extra or {})}
        return self.post(f"trade-cases/{(case or self.case).pk}/document-uploads", body, **options)

    def finish(self, upload, **options):
        return self.post(f"document-uploads/{upload}/commit", {}, **options)

    @contextmanager
    def custodian(self, role=rights.CUSTODIAN):
        with transaction.atomic(using="custody"):
            with connections["custody"].cursor() as cursor:
                cursor.execute(f"SET LOCAL ROLE {role}")
            yield

    def case_read(self, case=None, actor="owner"):
        case = case or self.case
        with self.custodian(case_authority.CUSTODIAN):
            case_authority.provision(
                organization_id=case.organization_id, action=case_authority.READ,
                recipient_id=self.actors[actor].pk, case_id=case.pk,
                expires_at=timezone.now() + timedelta(minutes=15), using="custody",
            )

    def grant(self, fixture="IV-01", action=rights.UPLOAD, *, case=None, actor="owner", revoke=False, expires=None):
        case = case or self.case
        with self.custodian():
            return rights.provision(
                organization_id=case.organization_id, case_id=case.pk, membership_id=self.actors[actor].pk,
                action=action, fixture_id=fixture, expires_at=expires or timezone.now() + timedelta(minutes=15),
                revoke=revoke, using="custody",
            )

    def allow(self, fixture="IV-01", case=None, actor="owner"):
        self.case_read(case, actor)
        for action in (rights.UPLOAD, rights.STORE, rights.COMMIT):
            self.grant(fixture, action, case=case, actor=actor)

    def opened(self, fixture="IV-01", **kwargs):
        response = self.start(fixture, **kwargs)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(set(response.json()), {"upload_intent_id"})
        self.assertNotIn("Location", response)
        return UUID(response.json()["upload_intent_id"])

    def counts(self):
        return tuple(m.objects.count() for m in (Document, UploadIntent, DocumentVersion, AuditDecisionRecord,
                                                 CommittedIntent))

    def test_exact_invoice_packing_and_invoice_v2_versions_and_observed_maker(self):
        self.allow()
        self.allow("PV-01")
        # Include the final case-grant revision in each newly issued intent.
        one, packing = self.opened(), self.opened("PV-01")
        for upload in (one, packing):
            response = self.finish(upload)
            self.assertEqual((response.status_code, response.content), (204, b""))
            self.assertNotIn("Location", response)
        original = DocumentVersion.objects.select_related("document").get(intent_id=one)
        self.allow("IV-02")
        two = self.opened("IV-02", extra={"document_id": str(original.document_id), "expected_version": 1})
        self.assertEqual(self.finish(two).status_code, 204)
        for upload, fixture in ((one, "IV-01"), (packing, "PV-01"), (two, "IV-02")):
            version = DocumentVersion.objects.select_related("document").get(intent_id=upload)
            model = FIXTURES[fixture]
            self.assertEqual((version.document.family, version.number, version.digest, version.byte_count),
                             (model.family, model.number, model.digest, model.byte_count))
            self.assertEqual((version.case_id, version.organization_id), (self.case.pk, self.case.organization_id))
            self.assertNotIn(upload, (version.pk, version.document_id))
            self.assertEqual(version.pk, UploadIntent.objects.get(pk=upload).version_id)
            self.assertEqual((version.maker_actor_id, version.maker_membership_id),
                             (self.actors["owner"].user_id, self.actors["owner"].pk))
            receipt = CommittedIntent.objects.select_related("audit").get(effect_id=version.pk)
            from sign_in_fixture import assert_trade_evidence
            assert_trade_evidence(self, upload, "document.upload", "O12", "initiate_document_upload")
            assert_trade_evidence(self, version.pk, "document.version.commit", "O13", "commit_document_version")
            self.assertEqual((receipt.audit.decision, receipt.audit.resource_id), ("APPLIED", version.pk))
            grant = DocumentGrant.objects.get(organization_id=version.organization_id, revision=version.commit_revision)
            self.assertEqual((grant.fixture_id, grant.action), (fixture, rights.COMMIT))
        second = DocumentVersion.objects.get(intent_id=two)
        original.refresh_from_db()
        self.assertNotEqual(original.pk, second.pk)
        self.assertEqual(original.document_id, second.document_id)
        self.assertEqual(original.digest, FIXTURES["IV-01"].digest)
        self.assertNotEqual(original.commit_revision, second.commit_revision)
        self.assertNotIn("review_approved", second.__dict__)

    def test_case_read_is_not_upload_store_or_commit_authority(self):
        before = self.counts()
        self.case_read()
        self.assertEqual(self.start().status_code, 404)
        self.grant()
        self.assertEqual(self.start().status_code, 404)
        self.assertEqual(self.counts(), before)
        self.grant(action=rights.STORE)
        upload = self.opened()
        after = self.counts()
        self.assertEqual(self.finish(upload).status_code, 404)
        self.assertEqual(self.counts(), after)
        self.grant(action=rights.COMMIT)
        self.assertEqual(self.finish(upload).status_code, 204)

    def test_session_membership_and_operational_role_fail_closed(self):
        self.allow()
        self.assertEqual(self.start(client=Client()).status_code, 401)
        for name in ("viewer", "admin", "reviewer"):
            self.assertEqual(self.start(client=self.login(name)).status_code, 404)
        actor = self.actors["owner"]
        for state in ("SUSPENDED", "REMOVED"):
            Membership.objects.using("custody").filter(pk=actor.pk).update(status=state)
            self.assertEqual(self.start().status_code, 404)
        revoke_all(actor.user_id)
        self.assertEqual(self.start().status_code, 401)

    def test_wrong_family_path_digest_unsupported_and_foreign_scope_rejected(self):
        self.allow()
        before = self.counts()
        for extra in ({"digest": FIXTURES["IV-01"].digest}, {"path": "IV-01.content.json"}, {"object_ref": "alias"}):
            self.assertEqual(self.start(extra=extra).status_code, 400)
        self.assertEqual(self.start(family=Family.PACKING).status_code, 404)
        self.assertEqual(self.start("IV-99", family=Family.INVOICE).status_code, 404)
        foreign = self.start(case=self.foreign)
        hidden = self.start(case=self.sibling)
        self.assertEqual((foreign.status_code, foreign.content), (hidden.status_code, hidden.content))
        self.assertEqual(foreign.status_code, 404)
        self.assertEqual(self.counts(), before)
        our_upload = self.opened()
        neighbor = self.login("foreign")
        absent = self.finish(uuid4(), client=neighbor)
        denied = self.finish(our_upload, client=neighbor, HTTP_X_TENANT_ID=str(self.case.organization_id))
        self.assertEqual((denied.status_code, denied.content), (absent.status_code, absent.content))
        self.assertEqual(denied.status_code, 404)
        self.assertEqual(self.finish(our_upload).status_code, 204)
        self.allow("IV-02", case=self.sibling)
        document_id = DocumentVersion.objects.get(intent_id=our_upload).document_id
        self.assertEqual(self.start("IV-02", case=self.sibling,
                                    extra={"document_id": str(document_id), "expected_version": 1}).status_code, 404)

    def test_expired_forged_and_revoked_document_grants_reject_replay(self):
        self.allow()
        first = self.grant(expires=timezone.now() + timedelta(minutes=1))
        with patch.object(timezone, "now", return_value=timezone.now() + timedelta(minutes=2)):
            self.assertEqual(self.start().status_code, 404)
        forged = DocumentGrant.objects.get(pk=first)
        forged.pk = None
        forged.revision += 1
        forged.expires_at += timedelta(minutes=4)
        with self.custodian():
            forged.save(using="custody", force_insert=True)
        self.assertEqual(self.start().status_code, 404)
        self.grant()
        upload = self.opened()
        key = str(uuid4())
        self.assertEqual(self.finish(upload, key=key).status_code, 204)
        before = self.counts()
        self.grant(action=rights.COMMIT, revoke=True)
        self.assertEqual(self.finish(upload, key=key, **RECONCILE).status_code, 404)
        self.assertEqual(self.counts(), before)

    def test_actual_bytes_are_verified_at_start_and_commit(self):
        self.allow()
        with override_settings(DOCUMENT_FIXTURE_ROOT=""):
            self.assertEqual(self.start().status_code, 503)
        upload = self.opened()
        before = self.counts()
        path = self.root / "IV-01.content.json"
        original = path.read_bytes()

        def replace(data):
            path.chmod(0o600)
            path.write_bytes(data)
            path.chmod(0o400)

        try:
            replace(bytes([original[0] ^ 1]) + original[1:])
            self.assertEqual(self.start().status_code, 503)
            self.assertEqual(self.finish(upload).status_code, 503)
            self.assertEqual(self.counts(), before)
        finally:
            replace(original)
        self.assertEqual(self.finish(upload).status_code, 204)

    def test_same_key_conflicts_stale_revision_and_single_intent_consumption(self):
        self.allow()
        self.allow("PV-01")
        key = str(uuid4())
        upload = self.opened(key=key)
        repeat = self.start(key=key)
        self.assertEqual((repeat.status_code, repeat.json()), (200, {"upload_intent_id": str(upload)}))
        self.assertEqual(self.start("PV-01", key=key).status_code, 409)
        commit_key = str(uuid4())
        self.assertEqual(self.finish(upload, key=commit_key).status_code, 204)
        self.assertEqual(self.finish(upload, key=commit_key, **RECONCILE).status_code, 204)
        self.assertEqual(self.finish(upload).status_code, 409)
        self.allow("IV-02")
        target = {"document_id": str(DocumentVersion.objects.get(intent_id=upload).document_id), "expected_version": 1}
        first, stale = self.opened("IV-02", extra=target), self.opened("IV-02", extra=target)
        key_v2 = str(uuid4())
        self.assertEqual(self.finish(first, key=key_v2).status_code, 204)
        before = self.counts()
        self.assertEqual(self.finish(stale, key=key_v2).status_code, 409)
        self.assertEqual(self.finish(stale).status_code, 409)
        self.assertEqual(self.counts(), before)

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

    def worker(self, run, announce):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT pg_backend_pid()")
                announce(cursor.fetchone()[0])
            return run()
        finally:
            connections.close_all()

    def test_concurrent_duplicate_commits_one_version_audit_and_receipt(self):
        self.allow()
        upload = self.opened()
        before = self.counts()
        key = str(uuid4())
        peer = self.login("owner")
        csrf_a, csrf_b = self.csrf(self.client), self.csrf(peer)
        entered, release, ready = Event(), Event(), Event()
        pids = {}
        original = services.record_applied

        def pause(*args):
            receipt = original(*args)
            entered.set()
            if not release.wait(10):
                self.fail("First transaction was not released")
            return receipt

        def announce(name, process):
            pids[name] = process
            if name == "b":
                ready.set()

        with patch.object(services, "record_applied", side_effect=pause) as writer:
            with ThreadPoolExecutor(max_workers=2) as pool:
                a = pool.submit(self.worker, lambda: self.finish(upload, key=key, csrf=csrf_a),
                                lambda p: announce("a", p))
                try:
                    self.assertTrue(entered.wait(6))
                    b = pool.submit(self.worker, lambda: self.finish(upload, client=peer, key=key, csrf=csrf_b),
                                    lambda p: announce("b", p))
                    self.assertTrue(ready.wait(5))
                    self.wait_for_blocker(connection, pids["b"], pids["a"], b)
                finally:
                    release.set()
                self.assertEqual([a.result(timeout=9).status_code, b.result(timeout=9).status_code], [204, 204])
            self.assertEqual(writer.call_count, 1)
        self.assertEqual(self.counts(), tuple(n + d for n, d in zip(before, (1, 0, 1, 1, 1))))
        print(json.dumps({"case": "duplicate_commit", "backend_pids": pids, "versions_committed": 1}), flush=True)

    def test_grant_revocation_commits_while_protected_commit_waits(self):
        self.allow()
        upload = self.opened()
        before = self.counts()
        ready, waiting = Event(), []

        def announce(process):
            waiting.append(process)
            ready.set()

        with ThreadPoolExecutor(max_workers=1) as pool:
            with self.custodian():
                self.grant(action=rights.STORE, revoke=True)
                db = connections["custody"]
                with db.cursor() as cursor:
                    cursor.execute("SELECT pg_backend_pid()")
                    holder = cursor.fetchone()[0]
                csrf = self.csrf(self.client)
                future = pool.submit(self.worker, lambda: self.finish(upload, csrf=csrf), announce)
                self.assertTrue(ready.wait(5))
                self.wait_for_blocker(db, waiting[0], holder, future)
            self.assertEqual(future.result(timeout=9).status_code, 404)
        self.assertEqual(self.counts(), before)
        print(json.dumps({"case": "revoked_during_commit", "holder": holder, "waiter": waiting[0],
                          "status": 404, "versions_committed": 0}), flush=True)

    def test_case_audit_receipt_failure_and_lost_acknowledgement(self):
        self.allow()
        upload = self.opened()
        before = self.counts()
        for table in ("identity_document", "identity_documentversion", "identity_auditdecisionrecord",
                      "identity_committedintent"):
            self.cluster.verify_receipt(self.cluster.receipt)
            self.cluster.admin(f"REVOKE INSERT ON proof.{table} FROM {RUNNER}", database=self.cluster.name)
            try:
                self.assertEqual(self.finish(upload).status_code, 503)
                self.assertEqual(self.counts(), before)
            finally:
                self.cluster.admin(f"GRANT INSERT ON proof.{table} TO {RUNNER}", database=self.cluster.name)
        key = str(uuid4())
        self.assertEqual(self.finish(upload, key=key, **RECONCILE).status_code, 503)
        csrf = self.csrf(self.client)
        commit = connection.commit

        def lost_acknowledgement():
            commit()
            raise OperationalError("Synthetic lost commit acknowledgement")

        with patch.object(connection, "commit", side_effect=lost_acknowledgement):
            self.assertEqual(self.finish(upload, key=key, csrf=csrf).status_code, 503)
        connection.close()
        after = tuple(n + d for n, d in zip(before, (1, 0, 1, 1, 1)))
        self.assertEqual(self.counts(), after)
        self.assertEqual(self.finish(upload, key=key, **RECONCILE).status_code, 204)
        self.assertEqual(self.counts(), after)

    def test_database_immutability_tenant_fk_and_runtime_grant_denial(self):
        self.allow()
        upload = self.opened()
        self.assertEqual(self.finish(upload).status_code, 204)
        before = self.counts()
        version = DocumentVersion.objects.get(intent_id=upload)
        for sql in (
            f"UPDATE proof.identity_documentversion SET digest='changed' WHERE id='{version.pk}'",
            f"DELETE FROM proof.identity_documentversion WHERE id='{version.pk}'",
            "TRUNCATE proof.identity_documentversion",
            "UPDATE proof.identity_uploadintent SET digest='changed' WHERE false",
            "UPDATE proof.identity_document SET family='PACKING_LIST' WHERE false",
            "INSERT INTO proof.identity_documentgrant SELECT * FROM proof.identity_documentgrant WHERE false",
            "UPDATE proof.identity_documentgrant SET revoked=true WHERE false",
            "DELETE FROM proof.identity_documentgrant WHERE false",
            f"SET ROLE {rights.CUSTODIAN}",
        ):
            with self.assertRaises(DatabaseError) as caught, transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(sql)
            self.assertEqual(caught.exception.__cause__.sqlstate, "42501")
        with self.assertRaises(Denied):
            rights.provision(
                organization_id=self.case.organization_id, case_id=self.case.pk,
                membership_id=self.actors["owner"].pk, action=rights.COMMIT,
                fixture_id="IV-01", expires_at=timezone.now() + timedelta(minutes=10),
            )
        with self.assertRaises(IntegrityError) as caught, transaction.atomic():
            Document.objects.create(organization_id=self.foreign.organization_id, case_id=self.case.pk,
                                    family=Family.INVOICE)
        self.assertEqual((caught.exception.__cause__.sqlstate, caught.exception.__cause__.diag.constraint_name),
                         ("23503", "document_case_scope_fk"))
        self.assertEqual(self.counts(), before)
        self.assertEqual(DocumentVersion.objects.get(intent_id=upload).digest, FIXTURES["IV-01"].digest)
