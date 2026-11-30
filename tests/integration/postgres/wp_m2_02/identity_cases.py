"""Synthetic product-path tests, run through the actual Django/DRF URLs and services."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import timedelta
import secrets
from threading import Event, current_thread
import unittest
from unittest.mock import patch

from django.conf import settings
from django.contrib.auth import BACKEND_SESSION_KEY, HASH_SESSION_KEY, SESSION_KEY, get_user_model
from django.contrib.auth.hashers import PBKDF2PasswordHasher
from django.contrib.sessions.backends.signed_cookies import SessionStore
from django.db import DatabaseError, connections, transaction
from django.test import Client, RequestFactory
from django.utils import timezone

from globiq.platform.identity import services
from globiq.platform.identity.models import AccountSecurity, SecurityEvent, SessionGrant
from psycopg import errors, sql

from wp_m2_01 import MIGRATOR, RUNNER

ACCOUNTS = ("fiction-alice", "fiction-alias", "fiction-bob", "fiction-unknown")
FIXTURE_CREDENTIAL = secrets.token_urlsafe(24)
PERSON_A = "00000000-0000-4000-8000-000000000001"
PERSON_B = "00000000-0000-4000-8000-000000000002"


class IdentityCases(unittest.TestCase):
    def sql(self, statements):
        self.cluster.verify_receipt(self.cluster.receipt)
        self.cluster.admin("SET search_path TO proof, pg_catalog; " + statements, database=self.cluster.name)

    def setUp(self):
        self.users = {user.username: user for user in get_user_model().objects.all()}
        self.alice = self.users["fiction-alice"]
        self.sql(f"""
            TRUNCATE identity_accountsecurity, identity_person, identity_sessiongrant,
                identity_securityevent RESTART IDENTITY;
            UPDATE auth_user SET is_active=true, is_staff=false, is_superuser=false;
            INSERT INTO identity_person(id) VALUES ('{PERSON_A}'), ('{PERSON_B}');
            INSERT INTO identity_accountsecurity(user_id,locked,evidence,person_id)
            VALUES ({self.alice.pk},false,'QUALIFIED','{PERSON_A}'),
                   ({self.users['fiction-alias'].pk},false,'QUALIFIED','{PERSON_A}'),
                   ({self.users['fiction-bob'].pk},false,'QUALIFIED','{PERSON_B}'),
                   ({self.users['fiction-unknown'].pk},false,'UNKNOWN',NULL);
        """)

    def client(self, cookie=None):
        client = Client(enforce_csrf_checks=True)
        if cookie is not None:
            client.cookies[settings.SESSION_COOKIE_NAME] = cookie
        return client

    def csrf(self, client):
        response = client.get("/auth/csrf/", secure=True)
        self.assertEqual(response.status_code, 200)
        return response.json()["csrfToken"]

    def post_login(self, client, name="fiction-alice", password=FIXTURE_CREDENTIAL, **extra):
        return client.post("/auth/login/", {"username": name, "password": password, **extra},
                           content_type="application/json", secure=True, HTTP_ORIGIN="https://testserver",
                           HTTP_X_CSRFTOKEN=self.csrf(client))

    def login(self, client=None, name="fiction-alice"):
        client = client or self.client()
        self.assertEqual(self.post_login(client, name).status_code, 204)
        return client

    def cookie(self, client):
        return client.cookies[settings.SESSION_COOKIE_NAME].value

    def current(self, client, **headers):
        return client.get("/auth/session/", secure=True, **headers)

    def post_logout(self, client):
        return client.post("/auth/logout/", {}, content_type="application/json", secure=True,
                           HTTP_ORIGIN="https://testserver", HTTP_X_CSRFTOKEN=self.csrf(client))

    @contextmanager
    def audit_unavailable(self):
        # Actual PostgreSQL permission failure after the state mutation. Restore
        # INSERT in finally; the application connection never becomes an owner.
        self.sql(f"REVOKE INSERT ON identity_securityevent FROM {RUNNER};")
        try:
            yield
        finally:
            self.sql(f"GRANT INSERT ON identity_securityevent TO {RUNNER};")

    def test_login_current_logout_and_hardened_cookie(self):
        client = self.client()
        response = self.post_login(client)
        self.assertEqual(response.status_code, 204)
        cookie = response.cookies[settings.SESSION_COOKIE_NAME]
        self.assertTrue(cookie["secure"] and cookie["httponly"])
        self.assertEqual(cookie["path"], "/")
        self.assertFalse(cookie["domain"])
        self.assertEqual(cookie["samesite"], "Lax")
        self.assertIn("no-store", response["Cache-Control"])
        self.assertEqual(self.current(client).json(), {"userId": self.alice.pk})
        grant = SessionGrant.objects.get(user=self.alice)
        self.assertEqual(int((grant.expires_at - grant.issued_at).total_seconds()), settings.SESSION_COOKIE_AGE)
        stored = SessionStore(self.cookie(client)).load()
        self.assertNotEqual(grant.pk, stored[services.SESSION_NONCE])
        self.assertEqual(grant.pk, services.digest(stored[services.SESSION_NONCE]))
        old = self.cookie(client)
        self.assertEqual(self.post_logout(client).status_code, 204)
        self.assertEqual(self.current(self.client(old)).status_code, 401)
        self.assertEqual(list(SecurityEvent.objects.values_list("action", flat=True).order_by("id")),
                         ["LOGIN", "LOGOUT"])

    def test_fixation_relogin_and_tampered_signature(self):
        client = self.login()
        old = self.cookie(client)
        self.login(client)
        new = self.cookie(client)
        self.assertNotEqual(old, new)
        self.assertEqual(self.current(self.client(old)).status_code, 401)
        self.assertEqual(self.current(self.client(new)).status_code, 200)
        self.assertEqual(self.post_login(client, "fiction-bob").status_code, 401)
        self.assertEqual(self.current(client).json(), {"userId": self.alice.pk})
        changed = ("A" if new[0] != "A" else "B") + new[1:]
        self.assertEqual(self.current(self.client(changed)).status_code, 401)
        self.assertEqual(SessionGrant.objects.filter(revoked_at__isnull=True).count(), 1)

    def test_runtime_cannot_write_credentials_or_account_flags_but_login_works(self):
        target = self.users["fiction-bob"]
        hasher = PBKDF2PasswordHasher()
        stale_hash = hasher.encode(FIXTURE_CREDENTIAL, hasher.salt(), hasher.iterations - 1)
        with self.cluster.connect(MIGRATOR) as owner:
            owner.execute("UPDATE auth_user SET password=%s WHERE id=%s", (stale_hash, target.pk))
        try:
            query = "SELECT password, is_active, is_staff, is_superuser, last_login FROM auth_user WHERE id=%s"
            with self.cluster.connect(RUNNER) as runtime:
                self.assertEqual(runtime.execute("SELECT current_user").fetchone(), (RUNNER,))
                before = runtime.execute(query, (target.pk,)).fetchone()
                for column, value in (
                    ("password", self.alice.password), ("is_active", False),
                    ("is_staff", True), ("is_superuser", True),
                ):
                    with self.subTest(column=column), self.assertRaises(errors.InsufficientPrivilege) as caught:
                        runtime.execute(
                            sql.SQL("UPDATE auth_user SET {}=%s WHERE id=%s").format(sql.Identifier(column)),
                            (value, target.pk),
                        )
                    self.assertEqual(caught.exception.sqlstate, "42501")
            with self.cluster.connect(RUNNER) as independent:
                self.assertEqual(independent.execute(query, (target.pk,)).fetchone(), before)
            client = self.login(name=target.username)
            self.assertEqual(self.current(client).json(), {"userId": target.pk})
            with self.cluster.connect(RUNNER) as independent:
                after = independent.execute(query, (target.pk,)).fetchone()
            self.assertEqual(after[:4], before[:4])
            self.assertIsNotNone(after[4])
            if before[4] is not None:
                self.assertGreater(after[4], before[4])
            print("Runtime auth_user: password/is_active/is_staff/is_superuser denied (42501); "
                  "unchanged account, legitimate login and last_login update verified", flush=True)
        finally:
            with self.cluster.connect(MIGRATOR) as owner:
                owner.execute("UPDATE auth_user SET password=%s WHERE id=%s", (target.password, target.pk))

    def test_csrf_required_for_login_and_logout(self):
        client = self.client()
        initial = self.csrf(client)
        self.assertEqual(client.post("/auth/login/", {"username": self.alice.username, "password": FIXTURE_CREDENTIAL},
                                     content_type="application/json", secure=True,
                                     HTTP_ORIGIN="https://testserver").status_code, 403)
        self.assertEqual(client.post("/auth/login/", {"username": self.alice.username, "password": FIXTURE_CREDENTIAL},
                                     content_type="application/json", secure=True,
                                     HTTP_ORIGIN="https://foreign.invalid", HTTP_X_CSRFTOKEN=initial).status_code, 403)
        self.assertFalse(SessionGrant.objects.exists())
        self.login(client)
        self.assertNotEqual(initial[:], self.csrf(client))
        self.assertEqual(client.post("/auth/logout/", {}, content_type="application/json", secure=True,
                                     HTTP_ORIGIN="https://testserver", HTTP_X_CSRFTOKEN=initial).status_code, 403)
        self.assertEqual(client.post("/auth/logout/", {}, content_type="application/json",
                                     secure=True, HTTP_ORIGIN="https://testserver").status_code, 403)
        self.assertEqual(self.current(client).status_code, 200)

    def test_forged_actor_headers_and_cross_tenant_inputs_have_no_authority(self):
        headers = {"HTTP_X_USER": str(self.users["fiction-bob"].pk), "HTTP_X_ROLE": "Reviewer",
                   "HTTP_X_ORG_ID": "fictional-foreign", "HTTP_X_IS_ADMIN": "true"}
        self.assertEqual(self.current(self.client(), **headers).status_code, 401)
        client = self.login()
        self.assertEqual(self.current(client, **headers).json(), {"userId": self.alice.pk})
        target = self.users["fiction-bob"].pk
        response = client.get(f"/auth/session/?user_id={target}&org_id=fictional-foreign", secure=True)
        self.assertEqual(response.status_code, 400)
        self.assertNotIn("userId", response.json())
        self.assertEqual(self.post_login(self.client(), role="Reviewer", tenant_id="foreign",
                                         user_id=target).status_code, 400)
        self.assertEqual(client.get("/organizations/fictional-foreign/", secure=True).status_code, 404)
        self.assertEqual(SessionGrant.objects.count(), 1)

    def test_missing_locked_inactive_and_incorrect_credentials_fail_closed(self):
        def response(name="fiction-alice", password=FIXTURE_CREDENTIAL):
            reply = self.post_login(self.client(), name, password)
            self.assertEqual(reply.status_code, 401)
            return reply.json()

        unknown = response("fiction-not-enrolled")
        self.assertEqual(response(password="wrong-synthetic-password"), unknown)
        self.sql(f"DELETE FROM identity_accountsecurity WHERE user_id={self.alice.pk};")
        self.assertEqual(response(), unknown)
        self.sql(f"INSERT INTO identity_accountsecurity(user_id,locked,evidence) "
                 f"VALUES ({self.alice.pk},true,'UNKNOWN');")
        self.assertEqual(response(), unknown)
        self.sql(f"UPDATE identity_accountsecurity SET locked=false WHERE user_id={self.alice.pk}; "
                 f"UPDATE auth_user SET is_active=false WHERE id={self.alice.pk};")
        self.assertEqual(response(), unknown)
        self.assertFalse(SessionGrant.objects.exists())

    def test_revocation_and_lock_are_live_and_unlock_does_not_restore_cookies(self):
        sessions = [self.login(), self.login()]
        services.revoke_all(self.alice.pk)
        self.assertEqual([self.current(c).status_code for c in sessions], [401, 401])
        before_lock = self.login()
        services.set_account_lock(self.alice.pk, locked=True)
        self.assertEqual(self.current(before_lock).status_code, 401)
        self.assertEqual(self.post_login(self.client()).status_code, 401)
        services.set_account_lock(self.alice.pk, locked=False)
        self.assertEqual(self.current(before_lock).status_code, 401)
        self.assertEqual(self.current(self.login()).status_code, 200)
        self.assertEqual(SessionGrant.objects.filter(revoked_at__isnull=True).count(), 1)

    def test_expired_and_signed_but_unregistered_sessions_fail(self):
        client = self.login()
        grant = SessionGrant.objects.get(user=self.alice)
        self.sql(f"UPDATE identity_sessiongrant SET expires_at='2000-01-01T00:00:00Z' WHERE digest='{grant.pk}';")
        self.assertEqual(self.current(client).status_code, 401)
        signed = SessionStore()
        signed[SESSION_KEY] = str(self.alice.pk)
        signed[BACKEND_SESSION_KEY] = settings.AUTHENTICATION_BACKENDS[0]
        signed[HASH_SESSION_KEY] = self.alice.get_session_auth_hash()
        signed[services.SESSION_NONCE] = secrets.token_hex(32)
        signed.save()
        self.assertEqual(self.current(self.client(signed.session_key)).status_code, 401)

    def test_person_equivalence_and_unknown_state_do_not_elevate_authority(self):
        def actor(name):
            client = self.login(name=name)
            request = RequestFactory().get("/auth/session/", secure=True)
            request.user = self.users[name]
            request.session = SessionStore(self.cookie(client))
            return services.resolve(request)[1]

        alice, alias, bob, unknown = (actor(name) for name in ACCOUNTS)
        self.assertFalse(services.independent_people(alice, alias))
        self.assertTrue(services.independent_people(alice, bob))
        self.assertFalse(services.independent_people(alice, unknown))
        self.sql(f"UPDATE identity_accountsecurity SET evidence='CONFLICT',person_id=NULL WHERE user_id={bob.user_id};"
                 f"UPDATE auth_user SET is_staff=true,is_superuser=true WHERE id={bob.user_id};")
        self.assertFalse(services.independent_people(alice, actor("fiction-bob")))
        response = self.current(self.login(name="fiction-bob"), HTTP_X_ROLE="AdminGrant")
        self.assertEqual(response.json(), {"userId": bob.user_id})
        self.assertFalse(hasattr(bob, "role") or hasattr(bob, "membership"))

    def test_audit_insert_failure_rolls_back_lock_and_global_revocation(self):
        client = self.login()
        with self.audit_unavailable():
            with self.assertRaises(DatabaseError):
                services.set_account_lock(self.alice.pk, locked=True)
            with self.assertRaises(DatabaseError):
                services.revoke_all(self.alice.pk)
        self.assertFalse(AccountSecurity.objects.get(user=self.alice).locked)
        self.assertIsNone(SessionGrant.objects.get(user=self.alice).revoked_at)
        self.assertEqual(self.current(client).status_code, 200)
        self.assertEqual(list(SecurityEvent.objects.values_list("action", flat=True)), ["LOGIN"])
        services.set_account_lock(self.alice.pk, locked=True)
        with self.audit_unavailable():
            with self.assertRaises(DatabaseError):
                services.set_account_lock(self.alice.pk, locked=False)
        self.assertTrue(AccountSecurity.objects.get(user=self.alice).locked)
        self.assertEqual(self.current(client).status_code, 401)
        self.assertFalse(SecurityEvent.objects.filter(action="UNLOCK").exists())

    def test_audit_insert_failure_rolls_back_login_and_logout(self):
        client = self.client()
        with self.audit_unavailable():
            self.assertEqual(self.post_login(client).status_code, 503)
        self.assertFalse(SessionGrant.objects.exists())
        self.assertFalse(SecurityEvent.objects.exists())
        self.assertEqual(self.current(client).status_code, 401)
        client = self.login(client)
        original = self.cookie(client)
        with self.audit_unavailable():
            self.assertEqual(self.post_logout(client).status_code, 503)
        self.assertEqual(self.cookie(client), original)
        self.assertIsNone(SessionGrant.objects.get().revoked_at)
        self.assertEqual(self.current(client).status_code, 200)
        self.assertEqual(list(SecurityEvent.objects.values_list("action", flat=True)), ["LOGIN"])

    def test_concurrent_issuance_lock_and_revocation_on_independent_connections(self):
        owner_thread = current_thread()
        ready = Event()
        lock = services.locked_user

        def observed_lock(*args, **kwargs):
            if current_thread() is not owner_thread:
                ready.set()
            return lock(*args, **kwargs)

        def worker(operation):
            try:
                return operation()
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=1) as pool, patch.object(services, "locked_user", observed_lock):
            with transaction.atomic():
                lock(self.alice.pk)
                pending_login = pool.submit(worker, lambda: self.post_login(self.client()).status_code)
                self.assertTrue(ready.wait(5), "Concurrent login never reached the row lock")
                services.set_account_lock(self.alice.pk, locked=True)
            self.assertEqual(pending_login.result(timeout=12), 401)
            self.assertFalse(SessionGrant.objects.exists())
            services.set_account_lock(self.alice.pk, locked=False)

            ready.clear()
            with transaction.atomic():
                lock(self.alice.pk)
                issued = self.login()
                pending_revoke = pool.submit(worker, lambda: services.revoke_all(self.alice.pk))
                self.assertTrue(ready.wait(5), "Concurrent revocation never reached the row lock")
                self.assertEqual(self.current(issued).status_code, 200)
            pending_revoke.result(timeout=12)
            self.assertEqual(self.current(issued).status_code, 401)
            self.assertIsNotNone(SessionGrant.objects.get().revoked_at)
            self.assertEqual(list(SecurityEvent.objects.values_list("action", flat=True).order_by("id")),
                             ["LOCK", "UNLOCK", "LOGIN", "REVOKE"])
