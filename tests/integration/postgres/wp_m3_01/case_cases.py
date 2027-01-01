"""P0 endpoint, qualification, transaction and concurrency evidence for O09–O11."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import timedelta
import json
import secrets
from threading import Event
from time import monotonic, sleep
import unittest
from unittest.mock import patch
from uuid import uuid4

from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from django.db import DatabaseError, IntegrityError, OperationalError, connection, connections, transaction
from django.test import Client, override_settings
from django.utils import timezone

from globiq.capabilities.trade_execution.cases import services
from globiq.capabilities.trade_execution.cases.models import CaseGrant, TradeCase
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
from globiq.platform.authorization import case_authority as authority
from globiq.platform.identity.membership.models import AdminGrant, Membership, Organization, Role
from globiq.platform.identity.membership.services import Denied
from globiq.platform.identity.models import AccountSecurity
from globiq.platform.identity.services import revoke_all
from sign_in_fixture import enrolled
from wp_m2_01 import RUNNER

URL = "/api/v1/trade-cases"
TITLES = ("Fictional Cedar Run", "Fictional Harbor Run", "Fictional Orchard Run", "Fictional River Run")
CREDENTIAL = secrets.token_urlsafe(24)
RECONCILE = {"HTTP_IDEMPOTENCY_RECONCILE": "true"}


def seed():
    encoded = make_password(CREDENTIAL)
    fixtures = {}
    for i, name in enumerate(unittest.defaultTestLoader.getTestCaseNames(CaseCases)):
        org = Organization.objects.create(slug=f"synthetic-case-{i}", name="Fictional Test Tenant")
        foreign = Organization.objects.create(slug=f"synthetic-case-foreign-{i}", name="Fictional Foreign Tenant")
        members = {}
        for suffix, role in (
            ("actor", Role.CONTRIBUTOR), ("peer", Role.CONTRIBUTOR), ("reviewer", Role.REVIEWER),
            ("viewer", Role.VIEWER), ("admin", None), ("foreign", Role.CONTRIBUTOR),
        ):
            user = get_user_model().objects.create(username=f"synthetic-case-{i}-{suffix}", password=encoded)
            AccountSecurity.objects.create(user=user)
            member = Membership.objects.create(
                user=user, organization=foreign if suffix == "foreign" else org, status="ACTIVE", role=role,
            )
            if suffix == "admin":
                AdminGrant.objects.create(membership=member)
            members[suffix] = member
        fixtures[name] = members
    return fixtures


class CaseCases(unittest.TestCase):
    def setUp(self):
        self.members = self.fixtures[self._testMethodName]
        self.key = str(uuid4())
        self.user = self.login("actor")

    def csrf(self, client):
        response = client.get("/auth/csrf/", secure=True)
        self.assertEqual(response.status_code, 200)
        return response.json()["csrfToken"]

    def login(self, actor):
        client = Client(enforce_csrf_checks=True)
        response = client.post(
            "/auth/login/", {"email": enrolled(self.members[actor].user.username), "password": CREDENTIAL},
            content_type="application/json", secure=True, HTTP_ORIGIN="https://testserver",
            HTTP_X_CSRFTOKEN=self.csrf(client),
        )
        self.assertEqual(response.status_code, 204)
        return client

    def post(self, client=None, *, title=TITLES[0], key=None, data=None, csrf=None, **headers):
        client = client or self.user
        return client.post(URL, data if data is not None else {"title": title}, content_type="application/json",
                           secure=True, HTTP_ORIGIN="https://testserver", HTTP_X_CSRFTOKEN=csrf or self.csrf(client),
                           HTTP_IDEMPOTENCY_KEY=key if key is not None else self.key, **headers)

    def get(self, client=None, case_id=None, **headers):
        url = URL if case_id is None else f"{URL}/{case_id}"
        return (client or self.user).get(url, secure=True, **headers)

    @contextmanager
    def custodian(self):
        with transaction.atomic(using="custody"):
            with connections["custody"].cursor() as cursor:
                cursor.execute(f"SET LOCAL ROLE {authority.CUSTODIAN}")
            yield

    def grant(self, action=authority.CREATE, *, actor="actor", case_id=None, revoke=False, expires=None):
        member = self.members["actor" if actor == "reviewer" else actor]
        with self.custodian():
            return authority.provision(
                organization_id=member.organization_id, action=action,
                recipient_id=None if actor == "reviewer" else member.pk, case_id=case_id,
                expires_at=expires or timezone.now() + timedelta(minutes=10), revoke=revoke, using="custody",
            )

    def cases(self, actor="actor"):
        return TradeCase.objects.filter(organization_id=self.members[actor].organization_id)

    def counts(self):
        return (TradeCase.objects.count(), AuditDecisionRecord.objects.count(), CommittedIntent.objects.count())

    def assert_session_denied(self, response):
        self.assertEqual((response.status_code, response["WWW-Authenticate"]), (401, "Session"))
        self.assertEqual(response.json(), {"error": {"code": "AUTHENTICATION_REQUIRED", "message": "Please sign in again."}})

    def new_case(self, actor="actor", title=TITLES[0]):
        client = self.user if actor == "actor" else self.login(actor)
        response = self.post(client, key=str(uuid4()), title=title)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.content, b"")
        self.assertNotIn("Location", response)
        return self.cases(actor).get(title=title)

    def test_create_read_and_audit_require_independent_qualifications(self):
        self.grant()
        before = self.counts()
        case = self.new_case()
        self.assertEqual(self.counts(), tuple(n + 1 for n in before))
        self.assertEqual(self.get(case_id=case.pk).status_code, 404)
        self.assertEqual(self.get().json(), {"cases": [], "next_cursor": None})
        self.grant(authority.READ, case_id=case.pk)
        projection = {"case_id": str(case.pk), "title": TITLES[0]}
        self.assertEqual(self.get(case_id=case.pk).json(), projection)
        self.assertEqual(self.get().json(), {"cases": [projection], "next_cursor": None})
        receipt = CommittedIntent.objects.select_related("audit").get(effect_id=case.pk)
        from sign_in_fixture import assert_trade_evidence
        assert_trade_evidence(self, case.pk, "case.create", "O09", "create_trade_case")
        self.assertEqual(receipt.audit.resource_id, case.pk)
        self.assertEqual(receipt.audit.organization_id, case.organization_id)
        signed_grant = CaseGrant.objects.get(organization_id=case.organization_id, revision=receipt.audit.policy_revision)
        self.assertEqual((signed_grant.action, signed_grant.recipient_id), (authority.CREATE, self.members["actor"].pk))
        self.assertNotIn(TITLES[0], repr(receipt.audit.__dict__))

    def test_missing_expired_revoked_unqualified_and_forged_grants(self):
        before = self.counts()
        self.assertEqual(self.post().status_code, 404)
        granted = self.grant(expires=timezone.now() + timedelta(minutes=1))
        after_expiry = timezone.now() + timedelta(minutes=2)
        with patch.object(timezone, "now", return_value=after_expiry):
            self.assertEqual(self.post().status_code, 404)
        self.grant(revoke=True)
        self.assertEqual(self.post().status_code, 404)
        forged = CaseGrant.objects.get(pk=granted)
        forged.pk = None
        forged.revision += 2
        forged.expires_at = timezone.now() + timedelta(minutes=5)
        with self.custodian():
            forged.save(using="custody", force_insert=True)
        self.assertEqual(self.post().status_code, 404)
        with override_settings(CASE_AUTHORITY_KEY=""):
            self.assertEqual(self.post().status_code, 404)
        with override_settings(CASE_MANIFEST_PATH="missing-manifest.json"):
            self.assertEqual(self.post().status_code, 404)
        self.assertEqual(self.counts(), before)

    def test_unauthenticated_revoked_suspended_removed_viewer_and_admin(self):
        before = self.counts()
        self.grant()
        self.assert_session_denied(self.get(Client()))
        for role in ("viewer", "admin", "reviewer"):
            with self.subTest(role=role):
                client = self.login(role)
                self.assertEqual(self.post(client).status_code, 404)
                expected = 404 if role != "reviewer" else 200
                self.assertEqual(self.get(client).status_code, expected)
        member = self.members["actor"]
        self.cluster.verify_receipt(self.cluster.receipt)
        for status in ("SUSPENDED", "REMOVED"):
            self.cluster.admin(f"UPDATE proof.identity_membership SET status='{status}' WHERE id='{member.pk}'",
                               database=self.cluster.name)
            self.assertEqual(self.post().status_code, 404)
            self.assertEqual(self.get().status_code, 404)
        revoke_all(member.user_id)
        self.assert_session_denied(self.get())
        self.assertEqual(self.counts(), before)

    def test_input_qualification_forged_authority_and_canonical_conflict(self):
        self.grant()
        before = self.counts()
        for data in (
            {"title": "Random unqualified input"}, {"title": 100}, {"title": TITLES[0], "role": "CONTRIBUTOR"},
            {"title": TITLES[0], "tenant_id": str(self.members["foreign"].organization_id)},
        ):
            with self.subTest(data=data):
                self.assertEqual(self.post(data=data).status_code, 400)
        self.assertEqual(self.post(key="short").status_code, 400)
        self.assertEqual(self.counts(), before)
        self.assertEqual(self.post(title="  Fictional   Cedar Run  ").status_code, 201)
        self.assertEqual(self.post().status_code, 204)
        self.assertEqual(self.post(title=TITLES[1]).status_code, 409)
        old = self.members["actor"]
        Membership.objects.using("custody").filter(pk=old.pk).update(status="REMOVED")
        self.members["actor"] = Membership.objects.using("custody").create(
            user_id=old.user_id, organization_id=self.members["foreign"].organization_id,
            status="ACTIVE", role=Role.CONTRIBUTOR,
        )
        self.grant()
        self.assertEqual(self.post().status_code, 409)
        self.assertEqual(self.counts(), tuple(n + 1 for n in before))

    def test_contributor_reviewer_foreign_hidden_and_missing_disclosure(self):
        self.grant()
        self.grant(actor="foreign")
        visible, hidden = self.new_case(), self.new_case(title=TITLES[1])
        other = self.new_case("foreign")
        self.grant(authority.READ, case_id=visible.pk)
        self.grant(authority.READ, actor="reviewer", case_id=hidden.pk)
        reviewer = self.login("reviewer")
        self.assertEqual(self.get(reviewer).json()["cases"], [{"case_id": str(hidden.pk), "title": hidden.title}])
        self.assertEqual(self.get().json()["cases"], [{"case_id": str(visible.pk), "title": visible.title}])
        baseline = self.get(case_id=uuid4())
        self.assertEqual(baseline.status_code, 404)
        for target in (hidden.pk, other.pk):
            denied = self.get(case_id=target, HTTP_X_TENANT_ID=str(other.organization_id),
                              HTTP_X_ROLE="REVIEWER", HTTP_X_RIGHTS_CHECKED="true")
            self.assertEqual((denied.status_code, denied.content), (baseline.status_code, baseline.content))
        self.assertEqual(self.get(reviewer, visible.pk).status_code, 404)
        for role in ("viewer", "admin"):
            self.assertEqual(self.get(self.login(role), visible.pk).status_code, 404)

    def test_pagination_filters_hidden_rows_and_binds_cursor_to_actor_scope_and_revision(self):
        self.grant()
        created = [self.new_case(title=t) for t in TITLES[:3]]
        low, hidden, high = sorted(created, key=lambda case: case.pk)
        for row in (low, high):
            self.grant(authority.READ, case_id=row.pk)
            self.grant(authority.READ, actor="peer", case_id=row.pk)
        first = self.user.get(URL, {"limit": "1"}, secure=True).json()
        self.assertEqual(set(first), {"cases", "next_cursor"})
        self.assertEqual(first["cases"], [{"case_id": str(low.pk), "title": low.title}])
        cursor = first["next_cursor"]
        self.assertTrue(cursor)
        # Insert an unrelated hidden row after the first page.
        self.new_case(title=TITLES[3])
        second = self.user.get(URL, {"cursor": cursor, "limit": "1"}, secure=True).json()
        self.assertEqual(second, {"cases": [{"case_id": str(high.pk), "title": high.title}], "next_cursor": None})
        for client, candidate in ((self.user, cursor + "x"), (self.login("peer"), cursor),
                                  (self.login("foreign"), cursor)):
            self.assertEqual(client.get(URL, {"cursor": candidate}, secure=True).status_code, 400)
        self.grant(authority.READ, case_id=low.pk, revoke=True)
        self.assertEqual(self.user.get(URL, {"cursor": cursor}, secure=True).status_code, 400)
        self.assertEqual(self.get(case_id=hidden.pk).status_code, 404)

    def test_replayed_disclosure_revalidates_read_create_and_session(self):
        self.grant()
        self.assertEqual(self.post().status_code, 201)
        case = self.cases().get()
        self.assertEqual(self.post(**RECONCILE).status_code, 204)
        self.grant(authority.READ, case_id=case.pk)
        result = self.post(**RECONCILE)
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json(), {"case_id": str(case.pk), "title": case.title})
        self.grant(authority.READ, case_id=case.pk, revoke=True)
        self.assertEqual(self.post(**RECONCILE).status_code, 204)
        self.grant(revoke=True)
        self.assertEqual(self.post(**RECONCILE).status_code, 404)
        revoke_all(self.members["actor"].user_id)
        self.assert_session_denied(self.post(**RECONCILE))
        self.assertEqual(self.cases().count(), 1)

    def test_lost_commit_acknowledgement_reconciles_existing_case_only(self):
        self.grant()
        before = self.counts()
        self.assertEqual(self.post(**RECONCILE).status_code, 503)
        self.assertEqual(self.counts(), before)
        csrf = self.csrf(self.user)
        commit = connection.commit

        def lose_acknowledgement():
            commit()
            raise OperationalError("Synthetic commit acknowledgement lost")

        with patch.object(connection, "commit", side_effect=lose_acknowledgement):
            self.assertEqual(self.post(csrf=csrf).status_code, 503)
        connection.close()
        self.assertEqual(self.counts(), tuple(n + 1 for n in before))
        case = self.cases().get()
        self.grant(authority.READ, case_id=case.pk)
        replay = self.post(**RECONCILE)
        self.assertEqual((replay.status_code, replay.json()["case_id"]), (200, str(case.pk)))
        self.assertEqual(self.counts(), tuple(n + 1 for n in before))

    def test_audit_receipt_and_case_insert_failures_roll_back(self):
        self.grant()
        before = self.counts()
        self.cluster.verify_receipt(self.cluster.receipt)
        for table in ("identity_tradecase", "identity_auditdecisionrecord", "identity_committedintent"):
            with self.subTest(table=table):
                self.cluster.admin(f"REVOKE INSERT ON proof.{table} FROM {RUNNER}", database=self.cluster.name)
                try:
                    self.assertEqual(self.post().status_code, 503)
                    self.assertEqual(self.counts(), before)
                finally:
                    self.cluster.admin(f"GRANT INSERT ON proof.{table} TO {RUNNER}", database=self.cluster.name)
        self.assertEqual(self.post().status_code, 201)

    def wait_for_blocker(self, observer, waiter, holder, future):
        self.assertNotEqual(waiter, holder)
        end = monotonic() + 5
        with observer.cursor() as cursor:
            while monotonic() < end and not future.done():
                cursor.execute("SELECT pg_blocking_pids(%s)", (waiter,))
                if holder in cursor.fetchone()[0]:
                    return
                sleep(0.01)
        self.fail("No PostgreSQL lock wait was observed")

    def worker(self, run, announce):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT pg_backend_pid()")
                announce(cursor.fetchone()[0])
            return run()
        finally:
            connections.close_all()

    def test_concurrent_duplicate_commands_commit_one_case_audit_and_receipt(self):
        self.grant()
        peer = self.login("actor")
        csrf_a, csrf_b = self.csrf(self.user), self.csrf(peer)
        before = self.counts()
        entered, release, ready = Event(), Event(), Event()
        observed = {}
        original = services.record_applied

        def pause(*args):
            receipt = original(*args)
            entered.set()
            if not release.wait(10):
                self.fail("Writer was not released")
            return receipt

        def announce(name, pid):
            observed[name] = pid
            if name == "b":
                ready.set()

        with patch.object(services, "record_applied", side_effect=pause) as writer:
            with ThreadPoolExecutor(max_workers=2) as pool:
                a = pool.submit(self.worker, lambda: self.post(csrf=csrf_a), lambda p: announce("a", p))
                try:
                    self.assertTrue(entered.wait(6))
                    b = pool.submit(self.worker, lambda: self.post(peer, csrf=csrf_b), lambda p: announce("b", p))
                    self.assertTrue(ready.wait(5))
                    self.wait_for_blocker(connection, observed["b"], observed["a"], b)
                finally:
                    release.set()
                self.assertEqual(sorted([a.result(timeout=9).status_code, b.result(timeout=9).status_code]), [201, 204])
            self.assertEqual(writer.call_count, 1)
        self.assertEqual(self.counts(), tuple(n + 1 for n in before))
        print(json.dumps({"case": "duplicate_create", "postgres_lock_wait": observed, "committed": 1}), flush=True)

    def test_concurrent_revocation_serializes_against_create_and_read(self):
        self.grant()
        case = self.new_case()
        self.grant(authority.READ, case_id=case.pk)
        csrf = self.csrf(self.user)
        before = self.counts()
        for action, case_id, run in (
            (authority.READ, case.pk, lambda: self.get(case_id=case.pk)),
            (authority.CREATE, None, lambda: self.post(csrf=csrf)),
        ):
            ready, waiting = Event(), []

            def announce(process):
                waiting.append(process)
                ready.set()

            with ThreadPoolExecutor(max_workers=1) as pool:
                with self.custodian():
                    self.grant(action, case_id=case_id, revoke=True)
                    custody = connections["custody"]
                    with custody.cursor() as cursor:
                        cursor.execute("SELECT pg_backend_pid()")
                        holder = cursor.fetchone()[0]
                    future = pool.submit(self.worker, run, announce)
                    self.assertTrue(ready.wait(5))
                    self.wait_for_blocker(custody, waiting[0], holder, future)
                self.assertEqual(future.result(timeout=9).status_code, 404)
            print(json.dumps({"case": "grant_revocation", "action": action, "holder": holder,
                              "waiter": waiting[0], "http": 404}), flush=True)

        def read_with_timeout():
            with connection.cursor() as cursor:
                cursor.execute("SET lock_timeout='1500ms'")
            return self.get(case_id=case.pk)

        with ThreadPoolExecutor(max_workers=1) as pool, self.custodian():
            self.grant(authority.READ, case_id=case.pk)
            custody = connections["custody"]
            with custody.cursor() as cursor:
                cursor.execute("SELECT pg_backend_pid()")
                holder = cursor.fetchone()[0]
            ready.clear()
            waiting.clear()
            future = pool.submit(self.worker, read_with_timeout, announce)
            self.assertTrue(ready.wait(5))
            self.wait_for_blocker(custody, waiting[0], holder, future)
            timed_out = future.result(timeout=6)
            self.assertEqual((timed_out.status_code, timed_out.json()),
                             (503, {"detail": "Case operation unavailable."}))
        self.assertEqual(self.get(case_id=case.pk).status_code, 200)
        self.assertEqual(self.counts(), before)

    def test_runtime_cannot_provision_or_modify_and_cross_tenant_fk_rejects(self):
        grant_id = self.grant()
        grant = CaseGrant.objects.get(pk=grant_id)
        with self.assertRaises(Denied):
            authority.provision(organization_id=grant.organization_id, action=authority.CREATE,
                                recipient_id=grant.recipient_id, case_id=None, expires_at=grant.expires_at)
        for sql in (
            "INSERT INTO proof.identity_casegrant SELECT * FROM proof.identity_casegrant WHERE false",
            "UPDATE proof.identity_casegrant SET revoked=true WHERE false",
            "DELETE FROM proof.identity_casegrant WHERE false",
            "TRUNCATE proof.identity_casegrant",
            f"SET ROLE {authority.CUSTODIAN}",
        ):
            with self.assertRaises(DatabaseError) as caught, transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(sql)
            self.assertEqual(caught.exception.__cause__.sqlstate, "42501")
        case = self.new_case()
        wrong_org = self.members["foreign"].organization_id
        grant.pk = None
        grant.action = authority.READ
        grant.fields = authority.PROJECTION
        grant.organization_id = wrong_org
        grant.case_id = case.pk
        grant.recipient_id = self.members["foreign"].pk
        with self.assertRaises(IntegrityError) as caught, self.custodian():
            grant.save(using="custody", force_insert=True)
        self.assertEqual(caught.exception.__cause__.diag.constraint_name, "case_grant_case_tenant_fk")
