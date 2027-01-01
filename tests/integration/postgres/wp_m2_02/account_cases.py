"""The internal email account services on a real PostgreSQL. They have no public route.

They write accounts, so they run as the owner of the schema and never as the runtime role.
"""
from concurrent.futures import ThreadPoolExecutor
import io
import json
from pathlib import Path
import secrets
import tempfile
import unittest

from django.contrib.auth import authenticate, get_user_model
from django.core.management import CommandError, call_command
from django.db import IntegrityError, connection, connections, transaction

from globiq.platform.identity import email_accounts, services
from globiq.platform.identity.clock import database_now
from globiq.platform.identity.email_accounts import EmailUnavailable
from globiq.platform.identity.models import AccountSecurity, EmailCredential, SecurityEvent, SessionGrant

CREDENTIAL = secrets.token_urlsafe(24)
State = EmailCredential.State


class AccountCases(unittest.TestCase):
    def setUp(self):
        with connection.cursor() as cursor:
            cursor.execute("TRUNCATE identity_emailcredential, identity_sessiongrant, identity_securityevent, "
                           "identity_signinfailure, identity_accountsecurity")
        get_user_model().objects.all().delete()

    def account(self, address="sara@example.test"):
        return email_accounts.verify(email_accounts.provision(address, CREDENTIAL))

    def signs_in(self, address, password=CREDENTIAL):
        return authenticate(None, email_key=address, password=password) is not None

    def expire_intents(self):
        EmailCredential.objects.filter(state=State.PENDING).update(intent_expires_at=database_now())

    def in_parallel(self, *operations):
        def run(operation):
            try:
                return operation()
            except EmailUnavailable:
                return EmailUnavailable
            finally:
                connections.close_all()
        with ThreadPoolExecutor(len(operations)) as pool:
            return [job.result(timeout=15) for job in [pool.submit(run, operation) for operation in operations]]

    def test_one_pending_identity_until_the_address_is_verified(self):
        token = email_accounts.provision("Sara@Example.test", CREDENTIAL)
        user = get_user_model().objects.get()
        self.assertFalse(self.signs_in("sara@example.test"))
        self.assertNotIn("sara", user.username)
        # A repeat makes no second account, keeps the first password and renews nothing.
        self.assertIsNone(email_accounts.provision("SARA@example.test", "other-synthetic"))
        self.assertEqual(get_user_model().objects.count(), 1)
        self.assertNotIn(token, str(list(EmailCredential.objects.values())))
        self.expire_intents()
        with self.assertRaises(EmailUnavailable):
            email_accounts.verify(token)
        renewed = email_accounts.provision("sara@example.test", "other-synthetic")
        self.assertEqual(email_accounts.verify(renewed), user.pk)
        self.assertTrue(self.signs_in("sara@example.test"))
        self.assertFalse(self.signs_in("sara@example.test", "other-synthetic"))
        for used in (token, renewed, "", None, "x" * 43):
            with self.assertRaises(EmailUnavailable):
                email_accounts.verify(used)
        self.assertIsNone(email_accounts.provision("sara@example.test", CREDENTIAL))
        self.assertEqual(list(SecurityEvent.objects.values_list("action", flat=True)), ["EMAIL_VERIFIED"])

    def test_parallel_requests_for_one_address_make_one_identity(self):
        tokens = self.in_parallel(*[lambda: email_accounts.provision("sara@example.test", CREDENTIAL)] * 4)
        self.assertEqual(sum(token is not None for token in tokens), 1)
        self.assertEqual(get_user_model().objects.count(), 1)
        token = next(token for token in tokens if token)
        verified = self.in_parallel(*[lambda: email_accounts.verify(token)] * 3)
        self.assertEqual(verified.count(EmailUnavailable), 2)

    def test_a_verified_change_moves_sign_in_and_ends_every_session(self):
        user_id = self.account()
        now = database_now()
        SessionGrant.objects.create(digest="0" * 64, user_id=user_id, issued_at=now, binding="A" * 43,
                                    expires_at=now + services.MAX_SESSION)
        first = email_accounts.request_change(user_id, "new@example.test")
        self.assertTrue(self.signs_in("sara@example.test"))
        self.assertFalse(self.signs_in("new@example.test"))
        # A newer request ends the earlier one.
        second = email_accounts.request_change(user_id, "newer@example.test")
        with self.assertRaises(EmailUnavailable):
            email_accounts.verify(first)
        self.assertIsNone(SessionGrant.objects.get().revoked_at)
        self.assertEqual(email_accounts.verify(second), user_id)
        self.assertFalse(self.signs_in("sara@example.test"))
        self.assertTrue(self.signs_in("newer@example.test"))
        self.assertIsNotNone(SessionGrant.objects.get().revoked_at)
        self.assertEqual(SecurityEvent.objects.last().action, "EMAIL_CHANGED")
        # Even a superseded request to return to the old address preserves its reservation.
        abandoned = email_accounts.request_change(user_id, "sara@example.test")
        replacement = email_accounts.request_change(user_id, "sara@example.test")
        email_accounts.request_change(user_id, "unused@example.test")
        for stale in (abandoned, replacement):
            with self.assertRaises(EmailUnavailable):
                email_accounts.verify(stale)
        self.assertEqual(EmailCredential.objects.get(email_key="sara@example.test").state, State.RETIRED)
        # The old address stays with this account.
        self.assertIsNone(email_accounts.provision("sara@example.test", CREDENTIAL))
        other = self.account("omar@example.test")
        for address in ("sara@example.test", "newer@example.test", "Omar@example.test", "not an address"):
            with self.subTest(address=address), self.assertRaises(EmailUnavailable):
                email_accounts.request_change(other, address)

    def test_two_accounts_cannot_win_one_address(self):
        people = self.account("one@example.test"), self.account("two@example.test")
        results = self.in_parallel(*[
            lambda user=user: email_accounts.request_change(user, "wanted@example.test") for user in people])
        self.assertEqual(results.count(EmailUnavailable), 1)
        services.set_account_lock(people[results.index(EmailUnavailable) ^ 1], locked=True)
        with self.assertRaises(EmailUnavailable):
            email_accounts.verify(next(result for result in results if result is not EmailUnavailable))

    def test_the_database_refuses_a_second_or_malformed_credential(self):
        user_id, other = self.account(), self.account("omar@example.test")
        now = database_now()
        rows = {
            "same key": dict(user_id=other, email_key="sara@example.test", state=State.RETIRED, verified_at=now),
            "second verified": dict(user_id=user_id, email_key="b@example.test", state=State.VERIFIED, verified_at=now),
            "not canonical": dict(user_id=user_id, email_key="B@example.test", state=State.RETIRED, verified_at=now),
            "verified without proof": dict(user_id=user_id, email_key="b@example.test", state=State.RETIRED),
            "pending without intent": dict(user_id=user_id, email_key="b@example.test", state=State.PENDING),
        }
        for name, row in rows.items():
            with self.subTest(name), self.assertRaises(IntegrityError), transaction.atomic():
                EmailCredential.objects.create(created_at=now, **row)

    def test_existing_accounts_move_only_with_a_proven_address(self):
        create = get_user_model().objects.create_user
        people = {name: create(username=name, email=email, password=CREDENTIAL).pk for name, email in (
            ("clean", "clean@example.test"), ("missing", ""), ("broken", "broken"),
            ("shared-a", "Shared@example.test"), ("shared-b", "shared@example.test"),
            ("looks@example.test", ""),
        )}
        AccountSecurity.objects.bulk_create(AccountSecurity(user_id=pk) for pk in people.values())
        self.assertEqual(email_accounts.classify(), {
            people["clean"]: "UNVERIFIED", people["missing"]: "MISSING", people["broken"]: "MALFORMED",
            people["shared-a"]: "SHARED", people["shared-b"]: "SHARED", people["looks@example.test"]: "MISSING",
        })
        self.assertFalse(self.signs_in("clean@example.test") or self.signs_in("looks@example.test"))
        for refused in (
            {people["clean"]: "clean@example.test", people["shared-a"]: "shared@example.test"},
            {people["clean"]: "same@example.test", people["missing"]: "SAME@example.test"},
            {people["clean"]: "clean@example.test", 0: "nobody@example.test"},
            {people["clean"]: "clean"},
        ):
            with self.subTest(refused=refused), self.assertRaises(EmailUnavailable):
                email_accounts.enroll(refused)
        self.assertFalse(EmailCredential.objects.exists() or SecurityEvent.objects.exists())
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "verified.json"
            path.write_text(json.dumps({people["clean"]: "clean@example.test", people["shared-a"]: "shared@example.test",
                                        people["shared-b"]: "other@example.test"}), encoding="utf-8")
            output = io.StringIO()
            call_command("email_accounts", "enroll", file=path, stdout=output)
            self.assertNotIn("@", output.getvalue())
            with self.assertRaises(CommandError):
                call_command("email_accounts", "enroll", file=path, stdout=output)
        self.assertTrue(self.signs_in("shared@example.test"))
        self.assertEqual(EmailCredential.objects.get(email_key="shared@example.test").user_id, people["shared-a"])
        self.assertEqual(SecurityEvent.objects.filter(action="EMAIL_VERIFIED").count(), 3)
