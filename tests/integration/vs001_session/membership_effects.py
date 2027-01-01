"""Effect-time and context exercises on a real PostgreSQL (VS-001 increment 3).

Not a runner. Two hosts supply a database and four synthetic accounts:
  * tests/integration/postgres/wp_m2_03/  the hosted product suite, with the restricted runtime role. Product evidence.
  * developer_postgres.py                 a private temporary cluster of one machine. A developer check, not evidence.

A host class sets RUNTIME (the role of the application), PEOPLE (four usernames) and CREDENTIAL, and implements
reset(), address(username) and owner() (an autocommit psycopg connection of the owner of the tables). The Django
alias "custody" is the same owner. Both see the rows of every company. The application's own connection shows
nothing outside a proven transaction, so a check through it would pass on an empty answer.
"""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from threading import Event
from time import monotonic, sleep
from unittest import mock
from uuid import uuid4

from django.contrib.auth import get_user_model
from django.db import OperationalError, connection, connections, transaction
from django.test import Client, override_settings
from django.test.utils import CaptureQueriesContext

from globiq.platform.authorization.trusted_context import Outcome, Phase, Reason, TrustedContext
from globiq.platform.identity import services as identity
from globiq.platform.identity.membership.models import (
    AdminGrant, FounderBootstrap, Invitation, Membership, MembershipEvent, Organization,
)
from globiq.platform.identity.models import SessionGrant
from globiq.platform.identity.tenancy import RESOLVER

COMMANDS = ("bootstrap", "invite", "accept", "role", "suspend", "remove")
CUSTODY = "custody"
NOBODY = {"status": "NO_ACTIVE_MEMBERSHIP", "organization": None, "membership": None}


def refusal(code, message):
    return {"error": {"code": code, "message": message}}


SIGNED_OUT = refusal("AUTHENTICATION_REQUIRED", "A valid authenticated session is required.")
UNAVAILABLE = refusal("CONTEXT_UNAVAILABLE", "Organization context is temporarily unavailable.")
INCONSISTENT = refusal("CONTEXT_INCONSISTENT", "The current workspace context cannot be safely resolved.")
RESTRICTED = refusal("CONTEXT_ACCESS_DENIED", "Access to the requested context is denied.")


class Workspace:
    """What both exercises share: accounts, sign-in, commands, and one proven wait on a real lock."""

    def setUp(self):
        self.reset()
        ids = dict(get_user_model().objects.values_list("username", "id"))
        self.a, self.b, self.member, self.outsider = (ids[name] for name in self.PEOPLE)
        self.names = {ids[name]: name for name in self.PEOPLE}

    def sql(self, statement, *params):
        with self.owner() as owner:
            owner.execute(statement, params or None)

    def persons(self, count):
        """Synthetic people, written by the owner: the application has no right to create one."""
        found = [str(uuid4()) for _ in range(count)]
        for person in found:
            self.sql("INSERT INTO identity_person (id) VALUES (%s)", person)
        return found

    def client(self, user_id):
        client = Client(enforce_csrf_checks=True)
        reply = self.post(client, "/auth/login/", {"email": self.address(self.names[user_id]),
                                                   "password": self.CREDENTIAL})
        self.assertEqual(reply.status_code, 204)
        return client

    @staticmethod
    def post(client, url, body=None, **headers):
        token = client.get("/auth/csrf/", secure=True).json()["csrfToken"]
        return client.generic("POST", url, b"" if body is None else client._encode_json(body, "application/json"),
                              content_type="application/json" if body is not None else "", secure=True,
                              HTTP_ORIGIN="https://testserver", HTTP_X_CSRFTOKEN=token, **headers)

    @staticmethod
    def context(client, query="", **headers):
        return client.get("/auth/context/" + query, secure=True, **headers)

    @staticmethod
    def binding(client):
        return client.get("/auth/session/", secure=True)["X-Globiq-Session-Binding"]

    def company(self, admin, slug="fictional-a"):
        reply = self.post(admin, "/membership/organizations/", {"name": slug, "slug": slug})
        self.assertEqual(reply.status_code, 201)
        return reply.json()["organizationId"]

    def ticket(self, admin, org, recipient, role="VIEWER"):
        reply = self.post(admin, f"/membership/organizations/{org}/invitations/",
                          {"recipient_id": recipient, "role": role})
        self.assertEqual(reply.status_code, 201)
        return reply.json()["invitationToken"]

    def join(self, admin, org, client, recipient, role="VIEWER"):
        reply = self.post(client, "/membership/invitations/accept/",
                          {"invitation_token": self.ticket(admin, org, recipient, role)})
        self.assertEqual(reply.status_code, 201)
        return reply.json()["membershipId"]

    def change(self, admin, org, member, kind, **change):
        return self.post(admin, f"/membership/organizations/{org}/members/{member}/{kind}/", change)

    def assertBlocked(self, pid):
        """PostgreSQL itself reports that this backend waits for a lock of another one."""
        deadline = monotonic() + 6
        with self.owner() as owner:
            while monotonic() < deadline:
                if owner.execute("SELECT cardinality(pg_blocking_pids(%s))", [pid]).fetchone()[0]:
                    return
                sleep(0.01)
        self.fail("The command did not wait for the expected lock")

    @staticmethod
    def background(pool, action):
        """Run on another connection. Returns its backend and the future result."""
        ready, pids = Event(), []

        def run():
            try:
                with connection.cursor() as cursor:
                    cursor.execute("SELECT pg_backend_pid()")
                    pids.append(cursor.fetchone()[0])
                ready.set()
                return action()
            finally:
                ready.set()
                connections.close_all()

        future = pool.submit(run)
        ready.wait(10)
        return pids[0], future

    def contend(self, hold, *actions, meanwhile=lambda: None, abandon=False):
        """Hold a lock, let each action wait for it in turn, act meanwhile, then let go."""
        with ThreadPoolExecutor(len(actions)) as pool:
            with transaction.atomic(), transaction.atomic(using=CUSTODY):
                hold()
                waiting = []
                for action in actions:
                    pid, future = self.background(pool, action)
                    self.assertBlocked(pid)
                    waiting.append(future)
                meanwhile()
                transaction.set_rollback(abandon)
                transaction.set_rollback(abandon, using=CUSTODY)
            return [future.result(timeout=20) for future in waiting]

    @staticmethod
    def org_lock(org):
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", [f"globiq.membership:{org}"])


class EffectTime(Workspace):
    """ET-01 to ET-06 for each membership command. These commands have an effect and an audit event, and no receipt."""

    current = None

    def _formatMessage(self, msg, standardMsg):
        return f"[{self.current}] {super()._formatMessage(msg, standardMsg)}"

    @staticmethod
    def facts():
        """Every row that a membership command can write."""
        return [list(model.objects.using(CUSTODY).order_by("pk").values()) for model in (
            Organization, FounderBootstrap, Membership, AdminGrant, Invitation, MembershipEvent)]

    def command(self, name):
        """The state before one command, the command, its actor, and a function that takes its last lock."""
        admin = self.client(self.a)
        if name == "bootstrap":
            return self.a, admin, lambda: self.post(
                admin, "/membership/organizations/", {"name": "fictional-a", "slug": "fictional-a"},
            ), lambda: FounderBootstrap.objects.select_for_update().get(user_id=self.a)
        org = self.company(admin)
        if name == "invite":
            return self.a, admin, lambda: self.post(
                admin, f"/membership/organizations/{org}/invitations/",
                {"recipient_id": self.member, "role": "VIEWER"}), lambda: self.org_lock(org)
        recipient = self.client(self.member)
        if name == "accept":
            token = self.ticket(admin, org, self.member)
            return self.member, recipient, lambda: self.post(
                recipient, "/membership/invitations/accept/", {"invitation_token": token},
            ), lambda: Invitation.objects.using(CUSTODY).select_for_update().get(recipient_id=self.member)
        target = self.join(admin, org, recipient, self.member)
        kind, change = {"role": ("role", {"role": "REVIEWER"}), "suspend": ("status", {"status": "SUSPENDED"}),
                        "remove": ("status", {"status": "REMOVED"})}[name]
        return self.a, admin, lambda: self.change(
            admin, org, target, kind, revision=1, **change,
        ), lambda: Membership.objects.using(CUSTODY).select_for_update().get(pk=target)

    def expire(self, user_id):
        # The commands began before this moment, so CURRENT_TIMESTAMP would still call the session valid.
        self.sql("UPDATE identity_sessiongrant SET expires_at=clock_timestamp() WHERE user_id=%s", user_id)

    def contain(self, user_id):
        """What an account lock commits: the lock, and the end of every session."""
        self.sql("UPDATE identity_accountsecurity SET locked=true WHERE user_id=%s", user_id)
        self.sql("UPDATE identity_sessiongrant SET revoked_at=clock_timestamp() "
                 "WHERE user_id=%s AND revoked_at IS NULL", user_id)

    def each(self, names=COMMANDS):
        for self.current in names:
            self.setUp()
            actor, client, run, last_lock = self.command(self.current)
            yield self.current, actor, client, run, last_lock, self.facts()

    def assertNothing(self, reply, before, status=401):
        self.assertEqual(reply.status_code, status)
        if status == 404:
            self.assertEqual(reply.json(), {"error": {"code": "RESOURCE_NOT_AVAILABLE", "message": "This item is not available."}})
        if status in (409, 503):
            self.assertEqual(set(reply.json()), {"detail"})
        if status == 401:
            self.assertEqual(reply.json(), {"error": {"code": "AUTHENTICATION_REQUIRED", "message": "Please sign in again."}})
            self.assertEqual(reply["WWW-Authenticate"], "Session")
        self.assertFalse(reply.cookies)
        self.assertEqual(self.facts(), before)

    def assertOnce(self, reply, before):
        self.assertIn(reply.status_code, (200, 201))
        after = self.facts()
        self.assertNotEqual(after[:-1], before[:-1])
        self.assertEqual(len(after[-1]), len(before[-1]) + 1)
        return after

    def test_et01_expiry_during_the_last_lock_wait(self):
        for _, actor, _, run, last_lock, before in self.each():
            [reply] = self.contend(last_lock, run, meanwhile=lambda: self.expire(actor))
            self.assertNothing(reply, before)

    def test_et02_et03_revocation_or_account_lock_first(self):
        for end in ("revoke", "contain"):
            for _, actor, _, run, _, before in self.each():
                hold = {"revoke": lambda: identity.revoke_all(actor),
                        "contain": lambda: identity.locked_user(actor)}[end]
                [reply] = self.contend(hold, run, meanwhile=lambda: end == "contain" and self.contain(actor))
                self.assertNothing(reply, before)

    def test_et04_et05_the_write_first_then_the_session_ends(self):
        for end in ("revoke", "contain"):
            for _, actor, _, run, last_lock, before in self.each():
                def finish():
                    if end == "revoke":
                        return identity.revoke_all(actor)
                    with transaction.atomic():
                        identity.locked_user(actor)
                        self.contain(actor)

                reply, _ = self.contend(last_lock, run, finish)
                after = self.assertOnce(reply, before)
                self.assertNothing(run(), after)

    def test_sign_out_and_a_write_in_both_orders(self):
        for first in ("sign-out", "write"):
            for _, actor, client, run, _, before in self.each():
                binding, tab = self.binding(client), Client(enforce_csrf_checks=True)
                tab.cookies = client.cookies.copy()

                def leave():
                    return self.post(tab, "/auth/logout/", HTTP_X_GLOBIQ_EXPECTED_SESSION_BINDING=binding)

                order = (leave, run) if first == "sign-out" else (run, leave)
                replies = self.contend(lambda: identity.locked_user(actor), *order)
                self.assertEqual(replies[order.index(leave)].status_code, 204)
                if first == "sign-out":
                    self.assertNothing(replies[1], before)
                else:
                    self.assertOnce(replies[0], before)

    def test_et06_failure_after_the_audit_and_a_retry_after_the_confirmed_rollback(self):
        for _, _, _, run, _, before in self.each():
            # Deferred: PostgreSQL refuses at COMMIT, when the effect and its audit row both exist.
            self.sql("CREATE FUNCTION refuse_commit() RETURNS trigger LANGUAGE plpgsql AS "
                     "$$ BEGIN RAISE EXCEPTION 'synthetic refusal at commit'; END $$")
            self.sql("CREATE CONSTRAINT TRIGGER refuse_commit AFTER INSERT ON identity_membershipevent "
                     "DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION refuse_commit()")
            try:
                self.assertNothing(run(), before, 503)
            finally:
                self.sql("DROP TRIGGER refuse_commit ON identity_membershipevent")
                self.sql("DROP FUNCTION refuse_commit()")
            self.assertOnce(run(), before)

    def test_an_uncertain_commit_is_reported_as_unavailable_and_a_retry_adds_nothing(self):
        for name, _, _, run, _, before in self.each():
            wrapper, lost = type(connections["default"]), []
            commit = wrapper._commit

            def committed_but_unconfirmed(self):
                commit(self)
                if not lost:
                    lost.append(True)
                    raise OperationalError("synthetic loss of the commit answer")

            with mock.patch.object(wrapper, "_commit", committed_but_unconfirmed):
                self.assertEqual(run().status_code, 503)
            after = self.facts()
            self.assertEqual(len(after[-1]), len(before[-1]) + 1)
            # The winning effect stays. A repeated bootstrap finds its company; the others report the changed state.
            self.assertEqual(run().status_code, 200 if name == "bootstrap" else 409)
            self.assertEqual(self.facts(), after)

    def test_expiry_during_a_wait_of_the_audit_insert(self):
        for _, actor, _, run, _, before in self.each():
            with ThreadPoolExecutor(1) as pool, self.owner() as owner:
                with owner.transaction():
                    owner.execute("LOCK TABLE identity_membershipevent IN SHARE ROW EXCLUSIVE MODE")
                    pid, future = self.background(pool, run)
                    self.assertBlocked(pid)
                    self.expire(actor)
                self.assertNothing(future.result(timeout=20), before)

    def test_expiry_while_an_insert_waits_for_the_same_company_name(self):
        admin = self.client(self.a)
        before = self.facts()
        [reply] = self.contend(
            lambda: Organization.objects.using(CUSTODY).create(name="other", slug="fictional-a"),
            lambda: self.post(admin, "/membership/organizations/", {"name": "x", "slug": "fictional-a"}),
            meanwhile=lambda: self.expire(self.a), abandon=True)
        self.assertNothing(reply, before)

    def test_a_repeated_bootstrap_needs_a_current_session_after_its_wait(self):
        admin = self.client(self.a)
        org = self.company(admin)
        before = self.facts()
        [reply] = self.contend(
            lambda: self.org_lock(org),
            lambda: self.post(admin, "/membership/organizations/", {"name": "fictional-a", "slug": "fictional-a"}),
            meanwhile=lambda: self.expire(self.a))
        self.assertNothing(reply, before)

    def test_an_admin_grant_revoked_during_the_wait_denies_the_command(self):
        for _, _, _, run, last_lock, before in self.each([name for name in COMMANDS if name != "bootstrap"]):
            # For an acceptance this is the grant of the issuer.
            [reply] = self.contend(last_lock, run, meanwhile=lambda: self.sql(
                "UPDATE identity_admingrant SET revoked_at=clock_timestamp()"))
            before[3] = self.facts()[3]  # The revocation itself.
            self.assertNothing(reply, before, 404)

    def test_a_command_acts_on_another_active_person_only(self):
        """QA-EP04-063-16: also when a second account belongs to the person who administers."""
        admin, client = self.client(self.a), self.client(self.member)
        org = self.company(admin)
        target = self.join(admin, org, client, self.member)
        same, another = self.persons(2)
        prove = "UPDATE identity_accountsecurity SET evidence='QUALIFIED', person_id=%s WHERE user_id=%s"
        self.sql(prove, same, self.a)
        self.sql(prove, same, self.member)
        before = self.facts()
        for kind, change in (("role", {"role": "REVIEWER"}), ("status", {"status": "SUSPENDED"}),
                             ("status", {"status": "REMOVED"})):
            self.assertNothing(self.change(admin, org, target, kind, revision=1, **change), before, 404)
        self.sql(prove, another, self.member)
        self.assertEqual(self.change(admin, org, target, "role", revision=1, role="REVIEWER").status_code, 200)
        self.sql("UPDATE identity_accountsecurity SET evidence='UNKNOWN', person_id=NULL")
        # Suspension and removal need an ACTIVE target. No command removes a suspended member.
        self.assertEqual(self.change(admin, org, target, "status", revision=2, status="SUSPENDED").status_code, 200)
        before = self.facts()
        for kind, change in (("role", {"role": "VIEWER"}), ("status", {"status": "REMOVED"})):
            self.assertNothing(self.change(admin, org, target, kind, revision=3, **change), before, 404)

    def test_an_invitation_that_expires_during_the_wait_is_not_accepted(self):
        for _, _, _, run, _, before in self.each(["accept"]):
            org = Organization.objects.using(CUSTODY).get().pk
            [reply] = self.contend(lambda: self.org_lock(org), run, meanwhile=lambda: self.sql(
                "UPDATE identity_invitation SET expires_at=clock_timestamp()"))
            before[4] = self.facts()[4]
            self.assertNothing(reply, before, 409)

    def test_audit_time_is_the_database_clock_after_the_wait(self):
        for _, _, _, run, last_lock, before in self.each():
            released = []

            def note():
                with self.owner() as owner:
                    released.append(owner.execute("SELECT clock_timestamp()").fetchone()[0])

            [reply] = self.contend(last_lock, run, meanwhile=note)
            self.assertOnce(reply, before)
            self.assertGreater(MembershipEvent.objects.using(CUSTODY).latest("pk").occurred_at, released[0])
        # An insert waiting on a unique key can be the last wait, after all explicit locks.
        admin = self.client(self.b)
        released = []
        [reply] = self.contend(
            lambda: Organization.objects.using(CUSTODY).create(name="other", slug="contended"),
            lambda: self.post(admin, "/membership/organizations/", {"name": "second", "slug": "contended"}),
            meanwhile=note, abandon=True)
        self.assertEqual(reply.status_code, 201)
        self.assertGreater(MembershipEvent.objects.using(CUSTODY).latest("pk").occurred_at, released[0])


class ContextAnswers(Workspace):
    """GET /auth/context/ (IC-EP03-CONTEXT v1.1.0) and the resolver behind it (IC-EP04-061 v1.0.0)."""

    def assertContext(self, client, status, body, **options):
        reply = self.context(client, **options)
        self.assertEqual((reply.status_code, reply.json()), (status, body))
        self.assertIn("no-store", reply["Cache-Control"])
        self.assertIn("Cookie", reply["Vary"])
        self.assertFalse(reply.cookies)
        if status in (200, 403):
            self.assertEqual(reply["X-Globiq-Session-Binding"], self.binding(client))
        else:
            self.assertNotIn("X-Globiq-Session-Binding", reply.headers)
        return reply

    @staticmethod
    def active(org, name, member, role, admin, revision):
        return {"status": "ACTIVE", "organization": {"id": str(org), "name": name}, "membership": {
            "id": str(member), "status": "ACTIVE", "operationalRole": role, "adminGrant": admin, "revision": revision}}

    def test_roles_and_admin_grants_are_separate_and_current(self):
        admin, client = self.client(self.a), self.client(self.member)
        org = self.company(admin)
        own = Membership.objects.using(CUSTODY).get(user_id=self.a).pk
        self.assertContext(admin, 200, self.active(org, "fictional-a", own, "CONTRIBUTOR", True, 1))
        member = self.join(admin, org, client, self.member)
        self.assertContext(client, 200, self.active(org, "fictional-a", member, "VIEWER", False, 1))
        self.assertEqual(self.change(admin, org, member, "role", revision=1, role="REVIEWER").status_code, 200)
        self.assertContext(client, 200, self.active(org, "fictional-a", member, "REVIEWER", False, 2))
        # No product command issues or revokes this grant, or removes a role. The owner of the tables does it here.
        self.sql("INSERT INTO identity_admingrant(membership_id) VALUES (%s)", member)
        self.sql("UPDATE identity_membership SET role=NULL, revision=3 WHERE id=%s", member)
        self.assertContext(client, 200, self.active(org, "fictional-a", member, None, True, 3))
        self.sql("UPDATE identity_admingrant SET revoked_at=clock_timestamp() WHERE membership_id=%s", member)
        self.sql("UPDATE identity_membership SET revision=4 WHERE id=%s", member)
        self.assertContext(client, 200, self.active(org, "fictional-a", member, None, False, 4))

    def test_missing_suspended_and_removed_are_the_same_bytes(self):
        admin, client = self.client(self.a), self.client(self.member)
        missing = self.assertContext(client, 200, NOBODY).content
        org = self.company(admin)
        member = self.join(admin, org, client, self.member)
        other = self.client(self.outsider)
        removed = self.join(admin, org, other, self.outsider)
        for tab, target, status in ((client, member, "SUSPENDED"), (other, removed, "REMOVED")):
            self.assertEqual(self.change(admin, org, target, "status", revision=1, status=status).status_code, 200)
            self.assertEqual(self.assertContext(tab, 200, NOBODY).content, missing)
            self.assertEqual(tab.get("/auth/session/", secure=True).status_code, 200)

    def test_hints_of_the_client_select_nothing(self):
        first, second = self.client(self.a), self.client(self.b)
        self.company(first)
        foreign = self.company(second, "fictional-b")
        plain = self.context(first).content
        for org in (foreign, "00000000-0000-4000-8000-000000000000", "x"):
            reply = self.context(first, f"?organization={org}&organizationId={org}&adminGrant=true&role=REVIEWER",
                                 HTTP_X_ORGANIZATION_ID=org, HTTP_X_TENANT_ID=org, HTTP_X_ROLE="REVIEWER",
                                 HTTP_X_USER_ID=str(self.b))
            self.assertEqual((reply.status_code, reply.content), (200, plain))

    def test_every_end_of_the_session_is_the_same_401(self):
        ends = {
            "expired": "UPDATE identity_sessiongrant SET expires_at=clock_timestamp()",
            "revoked": "UPDATE identity_sessiongrant SET revoked_at=clock_timestamp()",
            "future": "UPDATE identity_sessiongrant SET issued_at=clock_timestamp()+interval '1 minute'",
            "unbound": "UPDATE identity_sessiongrant SET binding=NULL",
            "malformed": "UPDATE identity_sessiongrant SET binding='invalid'",
            "locked": "UPDATE identity_accountsecurity SET locked=true",
            "inactive": "UPDATE auth_user SET is_active=false",
        }
        self.assertContext(Client(), 401, SIGNED_OUT)
        for name, statement in ends.items():
            with self.subTest(end=name):
                self.setUp()
                client = self.client(self.a)
                self.company(client)
                self.sql(statement)
                self.assertContext(client, 401, SIGNED_OUT)

    def test_two_active_memberships_are_inconsistent_and_none_is_chosen(self):
        first, second = self.client(self.a), self.client(self.b)
        self.company(first)
        other = self.company(second, "fictional-b")
        # The database forbids this state. Only its owner can create it.
        self.sql("DROP INDEX identity_one_active_membership")
        try:
            self.sql("INSERT INTO identity_membership(id, organization_id, user_id, status, role, revision) "
                     "VALUES (gen_random_uuid(), %s, %s, 'ACTIVE', 'VIEWER', 1)", other, self.a)
            self.assertContext(first, 503, INCONSISTENT)
            reply = self.post(first, f"/membership/organizations/{other}/invitations/",
                              {"recipient_id": self.member, "role": "VIEWER"})
            self.assertEqual(reply.status_code, 503)
            self.assertFalse(Invitation.objects.using(CUSTODY).exists())
        finally:
            self.sql("DELETE FROM identity_membership WHERE organization_id=%s AND user_id=%s", other, self.a)
            self.sql("CREATE UNIQUE INDEX identity_one_active_membership ON identity_membership (user_id) "
                     "WHERE status = 'ACTIVE'")
        self.assertEqual(self.context(first).json()["status"], "ACTIVE")

    def test_an_unreadable_fact_is_an_outage_and_never_a_missing_right(self):
        client = self.client(self.a)
        org = self.company(client)
        expected = self.context(client).json()
        for table in ("identity_membership", "identity_admingrant", "identity_organization", "identity_sessiongrant"):
            with self.subTest(table=table):
                # The resolver reads the three facts of the membership. The application reads its own session.
                reader = self.RUNTIME if table == "identity_sessiongrant" else RESOLVER
                self.sql(f"REVOKE SELECT ON {table} FROM {reader}")
                try:
                    self.assertContext(client, 503, UNAVAILABLE)
                    before = MembershipEvent.objects.using(CUSTODY).count()
                    self.assertEqual(self.post(client, f"/membership/organizations/{org}/invitations/",
                                               {"recipient_id": self.member, "role": "VIEWER"}).status_code, 503)
                    self.assertEqual(MembershipEvent.objects.using(CUSTODY).count(), before)
                finally:
                    self.sql(f"GRANT SELECT ON {table} TO {reader}")
                self.assertContext(client, 200, expected)

    def test_an_installed_policy_restricts_without_organization_data(self):
        client, nobody = self.client(self.a), self.client(self.member)
        self.company(client)
        with override_settings(ORGANIZATION_CONTEXT_POLICY=lambda user_id: user_id not in (self.a, self.member)):
            self.assertContext(client, 403, RESTRICTED)
            self.assertContext(nobody, 403, RESTRICTED)
            self.assertContext(self.client(self.outsider), 200, NOBODY)
            self.assertContext(Client(), 401, SIGNED_OUT)
        from globiq.platform.identity.membership.views import ContextAccessDenied, CurrentContextView

        class EarlyDenial:
            def has_permission(self, request, view):
                raise ContextAccessDenied

        with mock.patch.object(CurrentContextView, "permission_classes", [EarlyDenial]):
            response = self.context(client)
            self.assertEqual((response.status_code, response.json()), (403, RESTRICTED))
            self.assertNotIn("X-Globiq-Session-Binding", response.headers)
            self.assertFalse(response.cookies)
            self.assertEqual((response["Cache-Control"], response["Vary"]), ("no-store", "Cookie"))
        with override_settings(ORGANIZATION_CONTEXT_POLICY=lambda _: None):
            self.assertContext(client, 503, UNAVAILABLE)
        self.assertEqual(self.context(client).json()["status"], "ACTIVE")

    def test_a_new_sign_in_of_the_same_person_has_another_binding(self):
        first, second = self.client(self.a), self.client(self.a)
        self.company(first)
        self.assertEqual(self.context(first).json(), self.context(second).json())
        original = self.context(first).wsgi_request
        resolver = TrustedContext(original)
        self.assertEqual(resolver.resolve(Phase.INITIAL, requires_qualified_person=False).outcome, Outcome.RESOLVED)
        original.session = self.context(second).wsgi_request.session
        changed = resolver.resolve(Phase.UNDER_LOCK, requires_qualified_person=False)
        self.assertEqual((changed.outcome, changed.reason, changed.actor), (Outcome.DENY, Reason.ACTOR_CHANGED, None))
        self.assertNotEqual(self.context(first)["X-Globiq-Session-Binding"],
                            self.context(second)["X-Globiq-Session-Binding"])

    def test_one_statement_never_mixes_two_commits(self):
        first, second, client = self.client(self.a), self.client(self.b), self.client(self.member)
        orgs = [self.company(first), self.company(second, "fictional-b")]
        members = [self.join(first, orgs[0], client, self.member)]
        # One membership in each company; each commit moves ACTIVE, the role and the grant together.
        with self.owner() as owner:
            members.append(str(owner.execute(
                "INSERT INTO identity_membership(id, organization_id, user_id, status, role, revision) VALUES "
                "(gen_random_uuid(), %s, %s, 'SUSPENDED', NULL, 1) RETURNING id", [orgs[1], self.member]).fetchone()[0]))
        self.sql("INSERT INTO identity_admingrant(membership_id) VALUES (%s)", members[1])
        allowed = [self.active(orgs[0], "fictional-a", members[0], "VIEWER", False, 1),
                   self.active(orgs[1], "fictional-b", members[1], None, True, 1)]
        stop, moves = Event(), []

        def move():
            with self.owner() as owner:
                while not stop.is_set():
                    leave, enter = members if len(moves) % 2 == 0 else members[::-1]
                    with owner.transaction():
                        owner.execute("UPDATE identity_membership SET status='SUSPENDED' WHERE id=%s", [leave])
                        owner.execute("UPDATE identity_membership SET status='ACTIVE' WHERE id=%s", [enter])
                    moves.append(1)

        with ThreadPoolExecutor(1) as pool:
            writer = pool.submit(move)
            try:
                seen = [self.context(client).json() for _ in range(150)]
            finally:
                stop.set()
            writer.result(timeout=10)
        self.assertGreater(len(moves), 10)
        self.assertTrue(all(answer in allowed for answer in seen))
        self.assertTrue(all(answer in seen for answer in allowed), "Both commits must have been observed")
        with CaptureQueriesContext(connection) as queries:
            self.context(client)
        self.assertEqual(sum("globiq_own_memberships" in query["sql"] for query in queries), 1)

    def test_under_lock_keeps_the_original_actor(self):
        def request_of(client):
            return client.get("/auth/session/", secure=True).wsgi_request

        def under_lock(context, person=False):
            return context.resolve(Phase.UNDER_LOCK, requires_qualified_person=person)

        first, second, client = self.client(self.a), self.client(self.b), self.client(self.member)
        org, other = self.company(first), self.company(second, "fictional-b")
        member = self.join(first, org, client, self.member)

        def begun():
            context = TrustedContext(request_of(client))
            result = context.resolve(Phase.INITIAL, requires_qualified_person=False)
            self.assertEqual(result.outcome, Outcome.RESOLVED)
            return context, result.actor

        # UNDER_LOCK alone has no original actor to keep.
        self.assertEqual(under_lock(TrustedContext(request_of(client))).reason, Reason.ACTOR_CHANGED)
        context, actor = begun()
        self.assertEqual((actor.user_id, str(actor.organization_id), str(actor.membership_id), actor.operational_role,
                          actor.admin_grant, actor.person_evidence, actor.person_id),
                         (self.member, org, member, "VIEWER", False, "UNKNOWN", None))
        self.assertEqual(under_lock(context, person=True).reason, Reason.PERSON_UNQUALIFIED)
        # A current role and revision are taken over. Another membership is not.
        self.change(first, org, member, "role", revision=1, role="REVIEWER")
        current = under_lock(context).actor
        self.assertEqual((current.operational_role, current.membership_revision), ("REVIEWER", 2))
        self.assertGreater(current.checked_at, actor.checked_at)
        self.change(first, org, member, "status", revision=2, status="REMOVED")
        self.assertEqual(under_lock(context).reason, Reason.NO_ACTIVE_MEMBERSHIP)
        self.join(second, other, client, self.member)
        self.assertEqual(under_lock(context).reason, Reason.ACTOR_CHANGED)
        # INITIAL cannot be repeated to replace the original actor on the same resolver.
        again = context.resolve(Phase.INITIAL, requires_qualified_person=False)
        self.assertEqual((again.outcome, again.reason, again.actor), (Outcome.DENY, Reason.ACTOR_CHANGED, None))
        self.assertEqual(under_lock(context).reason, Reason.ACTOR_CHANGED)
        # A failed first resolution cannot be reused as a successful authentication.
        unresolved = TrustedContext(request_of(client))
        self.assertEqual(unresolved.resolve(Phase.INITIAL, requires_qualified_person=True).reason,
                         Reason.PERSON_UNQUALIFIED)
        self.assertEqual(under_lock(unresolved).reason, Reason.ACTOR_CHANGED)
        # The end of the session or of the account during the wait.
        for statement, reason in (
            ("UPDATE auth_user SET is_active=false WHERE id=%s", Reason.ACCOUNT_INELIGIBLE),
            ("UPDATE identity_sessiongrant SET expires_at=clock_timestamp() WHERE user_id=%s", Reason.SESSION_INVALID),
        ):
            context, _ = begun()
            self.sql(statement, self.member)
            self.assertEqual(under_lock(context).reason, reason)
            self.sql("UPDATE auth_user SET is_active=true WHERE id=%s", self.member)
        self.assertFalse(SessionGrant.objects.get(user_id=self.member).revoked_at)
