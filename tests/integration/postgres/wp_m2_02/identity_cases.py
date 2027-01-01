"""Synthetic product-path tests, run through the actual Django/DRF URLs and services."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import timedelta
import secrets
from time import monotonic, sleep
import unittest

from django.conf import settings
from django.contrib.auth import BACKEND_SESSION_KEY, HASH_SESSION_KEY, SESSION_KEY, get_user_model
from django.contrib.auth.hashers import PBKDF2PasswordHasher
from django.contrib.sessions.backends.signed_cookies import SessionStore
from django.db import DatabaseError, connections
from django.test import Client, RequestFactory

from globiq.platform.identity import attempts, services
from globiq.platform.identity.models import AccountSecurity, SecurityEvent, SessionGrant, SignInFailure
from psycopg import errors, sql

from sign_in_fixture import enrolled
from wp_m2_01 import MIGRATOR, RUNNER

ACCOUNTS = ("fiction-alice", "fiction-alias", "fiction-bob", "fiction-unknown")
FIXTURE_CREDENTIAL = secrets.token_urlsafe(24)
PERSON_A = "00000000-0000-4000-8000-000000000001"
PERSON_B = "00000000-0000-4000-8000-000000000002"
WINDOW = int(attempts.WINDOW.total_seconds())


class IdentityCases(unittest.TestCase):
    def sql(self, statements):
        self.cluster.verify_receipt(self.cluster.receipt)
        self.cluster.admin("SET search_path TO proof, pg_catalog; " + statements, database=self.cluster.name)

    def setUp(self):
        self.users = {user.username: user for user in get_user_model().objects.all()}
        self.alice = self.users["fiction-alice"]
        enrolled("fiction-alice")
        self.sql(f"""
            TRUNCATE identity_accountsecurity, identity_person, identity_sessiongrant,
                identity_securityevent, identity_signinfailure RESTART IDENTITY;
            UPDATE identity_emailcredential SET state='VERIFIED', verified_at=clock_timestamp(),
                intent_digest=NULL, intent_expires_at=NULL;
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

    def post_login(self, client, name="fiction-alice", password=FIXTURE_CREDENTIAL, *, token=None, source=None, **extra):
        address = {} if source is None else {"REMOTE_ADDR": source}
        return client.post("/auth/login/", {"email": f"{name}@example.test", "password": password, **extra},
                           content_type="application/json", secure=True, HTTP_ORIGIN="https://testserver",
                           HTTP_X_CSRFTOKEN=token or self.csrf(client), **address)

    def login(self, client=None, name="fiction-alice"):
        client = client or self.client()
        self.assertEqual(self.post_login(client, name).status_code, 204)
        return client

    def cookie(self, client):
        return client.cookies[settings.SESSION_COOKIE_NAME].value

    def current(self, client, **headers):
        return client.get("/auth/session/", secure=True, **headers)

    def binding(self, client):
        return self.current(client)["X-Globiq-Session-Binding"]

    def post_logout(self, client, binding=None, *, token=None):
        return client.generic("POST", "/auth/logout/", b"", content_type="", secure=True,
                              HTTP_ORIGIN="https://testserver", HTTP_X_CSRFTOKEN=token or self.csrf(client),
                              HTTP_X_GLOBIQ_EXPECTED_SESSION_BINDING=binding or self.binding(client))

    def assertRefused(self, response, status, code):
        self.assertEqual((response.status_code, response.json()["error"]["code"]), (status, code))
        self.assertIn("no-store", response["Cache-Control"])
        self.assertFalse(response.cookies)

    def fail(self, count, *, age=0, name="fiction-alice", source="127.0.0.1"):
        """Committed failures of a known age, written by the administrator of the cluster."""
        keys = attempts.Attempt(f"{name}@example.test", source).hashes
        self.sql(f"""
            INSERT INTO identity_signinfailure(email_hash, source_hash, occurred_at)
            SELECT '{keys["email_hash"]}', '{keys["source_hash"]}', clock_timestamp() - interval '{age} seconds'
            FROM generate_series(1, {count});
        """)

    @contextmanager
    def held(self, user):
        """Another connection holds the account lock, as a slow command would."""
        with self.cluster.connect(MIGRATOR, autocommit=False) as other:
            other.execute("SELECT 1 FROM auth_user WHERE id=%s FOR UPDATE", (user.pk,))
            yield other
            other.rollback()

    def wait_blocked(self, count=1):
        query = (f"SELECT count(*) FROM pg_stat_activity WHERE datname='{self.cluster.name}' "
                 "AND wait_event_type='Lock'")
        deadline = monotonic() + 6
        while int(self.cluster.admin(query)) < count:
            self.assertLess(monotonic(), deadline, "The concurrent request never reached the lock")
            sleep(0.05)

    @staticmethod
    def worker(operation):
        try:
            return operation()
        finally:
            connections.close_all()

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
        self.assertFalse(cookie["domain"] or cookie["expires"] or cookie["max-age"])
        self.assertEqual(cookie["samesite"], "Lax")
        self.assertIn("no-store", response["Cache-Control"])
        self.assertEqual(self.current(client).json(), {"userId": self.alice.pk})
        grant = SessionGrant.objects.get(user=self.alice)
        self.assertEqual((grant.expires_at - grant.issued_at).total_seconds(), 3600)
        self.assertEqual(self.binding(client), grant.binding)
        self.assertRegex(grant.binding, services.BINDING)
        self.assertNotIn(grant.binding, str(dict(SessionStore(self.cookie(client)).load())))
        stored = SessionStore(self.cookie(client)).load()
        self.assertNotEqual(grant.pk, stored[services.SESSION_NONCE])
        self.assertEqual(grant.pk, services.digest(stored[services.SESSION_NONCE]))
        old = self.cookie(client)
        self.assertEqual(self.post_logout(client).status_code, 204)
        self.assertEqual(self.current(self.client(old)).status_code, 401)
        self.assertEqual(list(SecurityEvent.objects.values_list("action", flat=True).order_by("id")),
                         ["LOGIN", "SIGN_OUT"])

    def test_every_sign_in_replaces_the_presented_session(self):
        client = self.login()
        old = self.cookie(client)
        self.login(client)
        new = self.cookie(client)
        self.assertNotEqual(old, new)
        self.assertEqual(self.current(self.client(old)).status_code, 401)
        self.assertEqual(self.current(self.client(new)).status_code, 200)
        # A refused sign-in leaves the presented session alone.
        self.assertRefused(self.post_login(client, "fiction-bob", "wrong"), 401, "AUTHENTICATION_FAILED")
        self.assertEqual(self.current(client).json(), {"userId": self.alice.pk})
        changed = ("A" if new[0] != "A" else "B") + new[1:]
        self.assertEqual(self.current(self.client(changed)).status_code, 401)
        # Another person signs in from the same browser. The session of the first one ends.
        self.login(client, "fiction-bob")
        self.assertEqual(self.current(client).json(), {"userId": self.users["fiction-bob"].pk})
        self.assertEqual(self.current(self.client(new)).status_code, 401)
        self.assertEqual(SessionGrant.objects.filter(revoked_at__isnull=True).count(), 1)
        self.assertEqual(SessionGrant.objects.values("binding").distinct().count(), 3)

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
                for statement in (
                    "UPDATE identity_emailcredential SET state='RETIRED'", "DELETE FROM identity_emailcredential",
                    f"INSERT INTO identity_emailcredential(user_id, email_key, state, created_at, verified_at) "
                    f"VALUES ({target.pk}, 'x@example.test', 'VERIFIED', now(), now())",
                    "UPDATE identity_sessiongrant SET binding=NULL", "UPDATE identity_sessiongrant SET expires_at=now()",
                    "UPDATE identity_signinfailure SET occurred_at=now()", "DELETE FROM identity_signinfailure",
                    "UPDATE identity_securityevent SET action='LOGIN'", "DELETE FROM identity_securityevent",
                ):
                    with self.subTest(statement=statement), self.assertRaises(errors.InsufficientPrivilege):
                        runtime.execute(statement)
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
        body = {"email": "fiction-alice@example.test", "password": FIXTURE_CREDENTIAL}
        for headers in ({"HTTP_ORIGIN": "https://testserver"},
                        {"HTTP_ORIGIN": "https://foreign.invalid", "HTTP_X_CSRFTOKEN": initial}):
            self.assertRefused(client.post("/auth/login/", body, content_type="application/json", secure=True,
                                           **headers), 403, "CSRF_REJECTED")
        self.assertFalse(SessionGrant.objects.exists() or SignInFailure.objects.exists())
        self.login(client)
        binding = self.binding(client)
        # A page from before the sign-in cannot sign the new session out, whatever binding it sends.
        self.assertRefused(self.post_logout(client, binding, token=initial), 403, "CSRF_REJECTED")
        self.assertEqual(self.current(client).status_code, 200)

    def test_forged_actor_headers_and_cross_tenant_inputs_have_no_authority(self):
        headers = {"HTTP_X_USER": str(self.users["fiction-bob"].pk), "HTTP_X_ROLE": "Reviewer",
                   "HTTP_X_ORG_ID": "fictional-foreign", "HTTP_X_IS_ADMIN": "true"}
        self.assertEqual(self.current(self.client(), **headers).status_code, 401)
        client = self.login()
        self.assertEqual(self.current(client, **headers).json(), {"userId": self.alice.pk})
        target = self.users["fiction-bob"].pk
        response = client.get(f"/auth/session/?user_id={target}&org_id=fictional-foreign", secure=True)
        self.assertEqual((response.status_code, response.json()), (200, {"userId": self.alice.pk}))
        self.assertRefused(self.post_login(self.client(), role="Reviewer", tenant_id="foreign", user_id=target),
                           400, "INVALID_REQUEST")
        self.assertFalse(SignInFailure.objects.exists())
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
        self.sql(f"DELETE FROM identity_accountsecurity WHERE user_id={self.alice.pk}; "
                 f"INSERT INTO identity_accountsecurity(user_id,locked,evidence) VALUES ({self.alice.pk},false,'UNKNOWN'); "
                 f"UPDATE auth_user SET is_active=true WHERE id={self.alice.pk};")
        for state, change in (
            ("RETIRED", "state='RETIRED'"),
            ("PENDING", f"state='PENDING', verified_at=NULL, intent_digest='{'0' * 64}', "
                        "intent_expires_at=clock_timestamp() + interval '1 hour'"),
        ):
            with self.subTest(state=state):
                self.sql(f"UPDATE identity_emailcredential SET {change} WHERE user_id={self.alice.pk};")
                self.assertEqual(response(), unknown)
        self.assertFalse(SessionGrant.objects.exists() or SecurityEvent.objects.exists())
        self.assertEqual(SignInFailure.objects.count(), 7)
        # No address and no source is stored in the clear.
        self.assertNotIn("example.test", str(list(SignInFailure.objects.values())))
        self.assertNotIn("127.0.0.1", str(list(SignInFailure.objects.values())))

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
        self.assertRefused(self.current(client), 401, "AUTHENTICATION_REQUIRED")
        # A grant from before the binding existed is never adopted.
        client = self.login()
        self.assertEqual(self.current(client).status_code, 200)
        self.sql("UPDATE identity_sessiongrant SET binding=NULL;")
        self.assertRefused(self.current(client), 401, "AUTHENTICATION_REQUIRED")
        # Nor is one from the future of the database clock.
        client = self.login()
        self.sql("UPDATE identity_sessiongrant SET issued_at=clock_timestamp() + interval '1 hour', "
                 "expires_at=clock_timestamp() + interval '2 hours';")
        self.assertRefused(self.current(client), 401, "AUTHENTICATION_REQUIRED")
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
        self.assertFalse(SecurityEvent.objects.exists() or SignInFailure.objects.exists())
        self.assertRefused(self.current(client), 401, "AUTHENTICATION_REQUIRED")
        client = self.login(client)
        original = self.cookie(client)
        with self.audit_unavailable():
            self.assertRefused(self.post_logout(client), 503, "IDENTITY_UNAVAILABLE")
        self.assertEqual(self.cookie(client), original)
        self.assertIsNone(SessionGrant.objects.get().revoked_at)
        self.assertEqual(self.current(client).status_code, 200)
        self.assertEqual(list(SecurityEvent.objects.values_list("action", flat=True)), ["LOGIN"])

    def test_reading_never_extends_a_session_and_sign_out_checks_the_binding(self):
        client = self.login()
        before = SessionGrant.objects.values().get()
        cookie, first = self.cookie(client), self.binding(client)
        for _ in range(3):
            self.assertFalse(self.current(client).cookies)
        self.assertEqual((SessionGrant.objects.values().get(), self.cookie(client)), (before, cookie))
        self.login(client)
        second = self.binding(client)
        self.assertRefused(self.post_logout(client, first), 412, "SESSION_BINDING_MISMATCH")
        self.assertEqual(self.binding(client), second)
        self.assertFalse(SecurityEvent.objects.filter(action="SIGN_OUT").exists())
        other_device = self.login()
        response = self.post_logout(client, second)
        self.assertEqual((response.status_code, response.content, len(response.cookies)), (204, b"", 0))
        self.assertRefused(self.post_logout(client, second), 401, "AUTHENTICATION_REQUIRED")
        self.assertEqual(self.current(other_device).status_code, 200)

    def test_rolling_limits_and_the_wait(self):
        self.fail(9, age=60)
        self.fail(5, age=WINDOW + 1)
        self.login()  # Nine count. The five old ones do not.
        self.assertEqual(SignInFailure.objects.count(), 14)
        self.assertRefused(self.post_login(self.client(), password="wrong"), 401, "AUTHENTICATION_FAILED")
        for source in ("127.0.0.1", "203.0.113.5"):  # The email limit holds from every source.
            limited = self.post_login(self.client(), source=source)
            self.assertRefused(limited, 429, "RATE_LIMITED")
            # The tenth newest failure is 60 seconds old and must age out.
            self.assertTrue(WINDOW - 75 <= int(limited["Retry-After"]) <= WINDOW - 60, limited["Retry-After"])
        self.assertEqual(SignInFailure.objects.count(), 15)
        self.login(name="fiction-bob")
        self.fail(50, age=WINDOW - 30, name="fiction-stranger", source="198.51.100.9")
        limited = self.post_login(self.client(), "fiction-bob", source="198.51.100.9")
        self.assertRefused(limited, 429, "RATE_LIMITED")
        self.assertTrue(1 <= int(limited["Retry-After"]) <= 30)
        self.assertEqual(self.post_login(self.client(), "fiction-bob", source="198.51.100.10").status_code, 204)

    def test_attempt_state_unavailable_refuses_the_sign_in(self):
        for privilege, password in (("SELECT", FIXTURE_CREDENTIAL), ("INSERT", "wrong")):
            with self.subTest(privilege=privilege):
                self.sql(f"REVOKE {privilege} ON identity_signinfailure FROM {RUNNER};")
                try:
                    self.assertRefused(self.post_login(self.client(), password=password), 503, "IDENTITY_UNAVAILABLE")
                finally:
                    self.sql(f"GRANT {privilege} ON identity_signinfailure TO {RUNNER};")
        self.assertFalse(SessionGrant.objects.exists() or SignInFailure.objects.exists())

    def test_parallel_guesses_cannot_pass_a_limit_together(self):
        for name, count, source in (("fiction-alice", 9, "127.0.0.1"), ("fiction-stranger", 49, "198.51.100.9")):
            with self.subTest(source=source):
                self.fail(count, name=name, source=source)
                clients = [self.client() for _ in range(6)]
                tokens = [self.csrf(client) for client in clients]
                # The source limit is reached by six different addresses.
                names = [name if count == 9 else f"fiction-guess-{n}" for n in range(6)]
                with ThreadPoolExecutor(6) as pool:
                    codes = list(pool.map(lambda n: self.worker(lambda: self.post_login(
                        clients[n], names[n], "wrong", token=tokens[n], source=source).status_code), range(6)))
                self.assertEqual(sorted(codes), [401, 429, 429, 429, 429, 429])

    def test_an_account_change_during_a_sign_in_wins(self):
        for change in ("UPDATE identity_accountsecurity SET locked=true WHERE user_id=%s",
                       "UPDATE auth_user SET is_active=false WHERE id=%s",
                       "UPDATE auth_user SET password='!' WHERE id=%s",
                       "UPDATE identity_emailcredential SET state='RETIRED' WHERE user_id=%s"):
            with self.subTest(change=change), ThreadPoolExecutor(1) as pool:
                try:
                    with self.held(self.alice) as other:
                        pending = pool.submit(self.worker, lambda: self.post_login(self.client()))
                        self.wait_blocked()
                        other.execute(change, (self.alice.pk,))
                        other.commit()
                    self.assertRefused(pending.result(timeout=12), 401, "AUTHENTICATION_FAILED")
                    self.assertFalse(SessionGrant.objects.exists())
                finally:
                    with self.cluster.connect(MIGRATOR) as owner:
                        owner.execute("UPDATE auth_user SET password=%s WHERE id=%s",
                                      (self.alice.password, self.alice.pk))
                    self.setUp()

    def test_revocation_expiry_and_a_second_sign_out_win_over_a_waiting_sign_out(self):
        for change in ("UPDATE identity_sessiongrant SET revoked_at=clock_timestamp()",
                       "UPDATE identity_sessiongrant SET expires_at=clock_timestamp()"):
            with self.subTest(change=change), ThreadPoolExecutor(1) as pool:
                client = self.login()
                binding, token = self.binding(client), self.csrf(client)
                with self.held(self.alice) as other:
                    pending = pool.submit(self.worker, lambda: self.post_logout(client, binding, token=token))
                    self.wait_blocked()
                    other.execute(change)
                    other.commit()
                self.assertRefused(pending.result(timeout=12), 401, "AUTHENTICATION_REQUIRED")
                self.assertFalse(SecurityEvent.objects.filter(action="SIGN_OUT").exists())
        client = self.login()
        binding, token, cookies = self.binding(client), self.csrf(client), client.cookies
        tabs = [self.client() for _ in range(2)]
        for tab in tabs:
            tab.cookies = cookies.copy()
        with ThreadPoolExecutor(2) as pool:
            with self.held(self.alice):
                pending = [pool.submit(self.worker, lambda tab=tab: self.post_logout(tab, binding, token=token))
                           for tab in tabs]
                self.wait_blocked(2)
            self.assertEqual(sorted(reply.result(timeout=12).status_code for reply in pending), [204, 401])
        self.assertEqual(SecurityEvent.objects.filter(action="SIGN_OUT").count(), 1)

    def test_two_people_switch_places_without_a_deadlock(self):
        alice, bob = self.login(), self.login(name="fiction-bob")
        tokens = self.csrf(alice), self.csrf(bob)
        with ThreadPoolExecutor(2) as pool:
            replies = [pool.submit(self.worker, lambda: self.post_login(alice, "fiction-bob", token=tokens[0])),
                       pool.submit(self.worker, lambda: self.post_login(bob, "fiction-alice", token=tokens[1]))]
            self.assertEqual([reply.result(timeout=15).status_code for reply in replies], [204, 204])
        self.assertEqual(self.current(alice).json(), {"userId": self.users["fiction-bob"].pk})
        self.assertEqual(self.current(bob).json(), {"userId": self.alice.pk})
        self.assertEqual(SessionGrant.objects.filter(revoked_at__isnull=True).count(), 2)
