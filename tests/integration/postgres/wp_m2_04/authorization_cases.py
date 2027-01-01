"""P0 authorization-port cases with actual sessions, membership and PostgreSQL locks."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from copy import deepcopy
import secrets
from threading import Event
from time import monotonic, sleep
import unittest
from uuid import UUID

from django.contrib.auth import get_user_model
from django.db import connection, connections, transaction
from django.test import Client
from psycopg.types.json import Jsonb
from rest_framework.renderers import JSONRenderer

from globiq.platform.authorization.policy import Action
from globiq.platform.authorization.ports import Decision, Result, Revisions, RightUse, Unavailable
from globiq.platform.authorization.services import AuthorizationPort
from globiq.platform.authorization.trusted_context import Outcome, Phase, Reason, TrustedContext
from globiq.platform.identity.membership.models import AdminGrant, Membership, Organization, Role
from globiq.platform.identity.membership.services import change_member, users_locked
from globiq.platform.identity.models import AccountSecurity
from globiq.platform.identity.services import revoke_all
from sign_in_fixture import enrolled
from wp_m2_01 import RUNNER

from fixture_adapter import CASE, COMPARISON, DATA, FOREIGN_CASE, FOREIGN_ORG, ORG
from fixture_adapter import FixtureOwner, qualified_grants, reset_resource

CREDENTIAL = secrets.token_urlsafe(24)
ABSENT = UUID("43000000-0000-0000-0000-000000000099")


def provision_identities():
    Organization.objects.create(pk=ORG, name="Fictional Test Tenant", slug="authorization-test")
    Organization.objects.create(pk=FOREIGN_ORG, name="Fictional Neighbor", slug="authorization-neighbor")
    actors = {}
    for name, role in (
        ("viewer", Role.VIEWER), ("contributor", Role.CONTRIBUTOR), ("reviewer", Role.REVIEWER),
        ("admin", None), ("outsider", Role.CONTRIBUTOR), ("unaffiliated", None),
    ):
        user = get_user_model().objects.create_user(username=f"synthetic-m204-{name}", password=CREDENTIAL)
        actors[name] = user.pk
        AccountSecurity.objects.create(user=user)
        if name == "unaffiliated":
            continue
        member = Membership.objects.create(
            user=user, organization_id=FOREIGN_ORG if name == "outsider" else ORG,
            status="ACTIVE", role=role,
        )
        if name == "admin":
            AdminGrant.objects.create(membership=member)
    return actors


class AuthorizationCases(unittest.TestCase):
    def setUp(self):
        Membership.objects.using("custody").filter(organization_id=ORG).update(status="ACTIVE", revision=1)
        Membership.objects.using("custody").filter(user_id=self.actors["reviewer"]).update(role=Role.REVIEWER)
        reset_resource(self.actors)
        self.members = {m.user_id: m.pk for m in Membership.objects.using("custody").all()}
        self.port = AuthorizationPort(FixtureOwner())

    def authenticated_request(self, name, **headers):
        client = Client(enforce_csrf_checks=True)
        csrf = client.get("/auth/csrf/", secure=True).json()["csrfToken"]
        response = client.post(
            "/auth/login/", {"email": enrolled(f"synthetic-m204-{name}"), "password": CREDENTIAL},
            secure=True, content_type="application/json", HTTP_ORIGIN="https://testserver",
            HTTP_X_CSRFTOKEN=csrf,
        )
        self.assertEqual(response.status_code, 204)
        response = client.get("/auth/session/", secure=True, **headers)
        self.assertEqual(response.json(), {"userId": self.actors[name]})
        return response.wsgi_request

    def revisions(self, actor, **overrides):
        return Revisions(**{
            "membership_id": self.members[self.actors[actor]], "membership": 1,
            "resource": 1, "rights": 1, "policy": 1, **overrides,
        })

    def detail(self, request, actor="contributor", **overrides):
        return self.port.read(request, **{
            "action": Action.READ_DETAIL, "case_id": CASE, "resource_id": COMPARISON,
            "expected": self.revisions(actor), **overrides,
        })

    def fixture_sql(self, query, params=()):
        with connection.cursor() as cursor:
            cursor.execute(query, params)

    def set_grants(self, grants):
        self.fixture_sql("UPDATE proof.wp_m2_04_resource SET rights=%s", [Jsonb(grants)])

    def effects(self):
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT (SELECT count(*) FROM proof.wp_m2_04_effect),
                       (SELECT count(*) FROM proof.wp_m2_04_audit)
            """)
            return cursor.fetchone()

    def assert_blocked(self, result, decision=Decision.DENY):
        self.assertEqual(result.decision, decision)
        self.assertIsNone(result.payload)

    def held_read(self, reader, writer):
        """Prove a second real backend is waiting before committing the writer."""
        ready = Event()
        pids = []

        def attempt():
            try:
                with connection.cursor() as cursor:
                    cursor.execute("SELECT pg_backend_pid()")
                    pids.append(cursor.fetchone()[0])
                ready.set()
                return reader()
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=1) as pool:
            with transaction.atomic():
                writer()
                future = pool.submit(attempt)
                self.assertTrue(ready.wait(timeout=5), "Reader failed to connect")
                with connection.cursor() as cursor:
                    cursor.execute("SELECT pg_backend_pid()")
                    writer_pid = cursor.fetchone()[0]
                    self.assertNotEqual(writer_pid, pids[0])
                    deadline = monotonic() + 5
                    while monotonic() < deadline and not future.done():
                        cursor.execute("SELECT pg_blocking_pids(%s)", pids)
                        if writer_pid in cursor.fetchone()[0]:
                            break
                        sleep(0.01)
                    else:
                        self.fail("Reader did not wait on the expected PostgreSQL lock")
            return future.result(timeout=8)

    def test_qualified_detail_for_contributor_and_reviewer(self):
        before = self.effects()
        for role in ("contributor", "reviewer"):
            with self.subTest(role=role):
                result = self.detail(self.authenticated_request(role), role)
                self.assertEqual(result.decision, Decision.ALLOW)
                self.assertEqual(result.payload, {"comparison_outcome": "POTENTIAL_DISCREPANCY"})
        self.assertEqual(self.effects(), tuple(n + 2 for n in before))

    def test_viewer_payload_serialized_with_no_sensitive_fields_or_metadata(self):
        request = self.authenticated_request("viewer")

        def summary():
            return self.detail(request, "viewer", action=Action.READ_LIFECYCLE)

        result = summary()
        self.assertEqual(result.decision, Decision.ALLOW)
        self.assertEqual(JSONRenderer().render(result.payload), b'{"execution_state":"COMPLETED","freshness":"STALE"}')
        self.assert_blocked(self.detail(request, "viewer"))
        self.fixture_sql("UPDATE proof.wp_m2_04_resource SET fields=%s",
                         [Jsonb({**DATA["fields"], "freshness": DATA["fields"]["supplier"]})])
        before = self.effects()
        self.assert_blocked(summary(), Decision.UNKNOWN)
        self.assertEqual(self.effects(), before)

    def test_missing_foreign_case_tenant_and_evidence_are_indistinguishable(self):
        request = self.authenticated_request("contributor")
        missing = self.detail(request, resource_id=ABSENT)
        self.assertEqual(missing, Result(Decision.DENY, "unavailable_scope"))
        self.assertEqual(self.detail(request, case_id=FOREIGN_CASE), missing)
        outsider = self.authenticated_request("outsider")
        self.assertEqual(self.detail(outsider, "outsider"), missing)
        self.fixture_sql("UPDATE proof.wp_m2_04_resource SET source_case=%s", [FOREIGN_CASE])
        self.assertEqual(self.detail(request), missing)
        self.fixture_sql("UPDATE proof.wp_m2_04_resource SET source_case=case_id, source_org=%s", [FOREIGN_ORG])
        self.assertEqual(self.detail(request), missing)

    def test_forged_authority_and_admin_grant_do_not_create_operational_role(self):
        before = self.effects()
        admin = self.authenticated_request(
            "admin", HTTP_X_USER_ID=str(self.actors["reviewer"]), HTTP_X_ROLE="REVIEWER",
            HTTP_X_TENANT_ID=str(ORG), HTTP_X_RESOURCE_ID=str(COMPARISON),
            HTTP_X_ACTION="read_detail", HTTP_X_PURPOSE="internal_case_work", HTTP_X_RIGHTS_CHECKED="true",
        )
        self.assertTrue(AdminGrant.objects.using("custody").filter(membership_id=self.members[self.actors["admin"]]).exists())
        self.assert_blocked(self.detail(admin, "admin"))
        self.assertEqual(self.detail(admin, "admin", action=Action.REVIEW_VERSION).reason, "operational_role_required")
        reviewer = self.authenticated_request("reviewer")
        self.assert_blocked(self.detail(reviewer, "reviewer", action=Action.REVIEW_VERSION), Decision.UNKNOWN)
        self.assert_blocked(self.detail(reviewer, "reviewer", action="read_detail"))
        self.assertEqual(self.effects(), before)

    def test_ambiguous_missing_denied_unknown_expired_and_revoked_rights(self):
        request = self.authenticated_request("contributor")
        grants = qualified_grants(self.actors)
        indexes = [i for i, grant in enumerate(grants)
                   if grant["recipient_user_id"] == self.actors["contributor"]]
        i = indexes[0]
        before = self.effects()
        for name, gaps, expected in (
            ("absent", None, Decision.UNKNOWN),
            ("unknown", {"qualification": "unknown"}, Decision.UNKNOWN),
            ("denied", {"qualification": "denied"}, Decision.DENY),
            ("revoked", {"revoked": True}, Decision.DENY),
            ("expired", {"valid_until": "2000-01-01T00:00:00+00:00"}, Decision.DENY),
            ("wrong purpose", {"purpose": "unqualified-purpose"}, Decision.UNKNOWN),
            ("wrong recipient", {"recipient_user_id": self.actors["admin"]}, Decision.UNKNOWN),
            ("missing field", {"fields": []}, Decision.DENY),
        ):
            with self.subTest(gap=name):
                altered = deepcopy(grants)
                if gaps is None:
                    altered.pop(i)
                else:
                    altered[i].update(gaps)
                self.set_grants(altered)
                self.assert_blocked(self.detail(request), expected)
        self.set_grants([*grants, grants[i]])
        self.assert_blocked(self.detail(request), Decision.UNKNOWN)
        self.assertEqual(self.effects(), before)

    def test_source_view_does_not_allow_derive_export_or_disclosure(self):
        request = self.authenticated_request("contributor")
        before = self.effects()
        grants = qualified_grants(self.actors)
        source = next(g for g in grants if g["recipient_user_id"] == self.actors["contributor"])
        self.set_grants([{**source, "use": RightUse.VIEW_ORIGINAL.value, "action": Action.READ_ORIGINAL.value}])
        self.assert_blocked(self.detail(request), Decision.UNKNOWN)
        for action in (Action.READ_ORIGINAL, Action.DERIVE, Action.EXPORT, Action.DISCLOSE_EXTERNALLY):
            self.assert_blocked(self.detail(request, action=action))
        self.set_grants([source])
        self.assert_blocked(self.detail(request), Decision.UNKNOWN)
        self.assertEqual(self.effects(), before)

    def test_stale_membership_resource_rights_and_policy_revisions(self):
        request = self.authenticated_request("reviewer")
        expected = self.revisions("reviewer")
        before = self.effects()
        for field in ("revision", "rights_revision", "policy_revision"):
            with self.subTest(field=field):
                # Column names are the closed, test-owned tuple above.
                self.fixture_sql(f"UPDATE proof.wp_m2_04_resource SET {field}=2")
                self.assertEqual(self.detail(request, "reviewer", expected=expected).reason, "stale_revision")
                reset_resource(self.actors)
        lead = self.authenticated_request("admin")
        change_member(lead, self.actors["admin"], ORG, expected.membership_id, revision=1, role=Role.CONTRIBUTOR)
        self.assertEqual(self.detail(request, "reviewer", expected=expected).reason, "stale_revision")
        self.assertEqual(self.effects(), before)

    def test_concurrent_membership_suspension_blocks_later_effect(self):
        request = self.authenticated_request("reviewer")
        admin = self.authenticated_request("admin")
        member = self.revisions("reviewer").membership_id
        before = self.effects()

        def suspend():
            users_locked(self.actors["admin"], self.actors["reviewer"])
            change_member(admin, self.actors["admin"], ORG, member, revision=1, status="SUSPENDED")

        self.assert_blocked(self.held_read(lambda: self.detail(request, "reviewer"), suspend))
        self.assertEqual(self.effects(), before)

    def test_concurrent_rights_revocation_blocks_later_effect(self):
        request = self.authenticated_request("contributor")
        before = self.effects()

        def revoke():
            grants = qualified_grants(self.actors)
            for grant in grants:
                if grant["recipient_user_id"] == self.actors["contributor"]:
                    grant["revoked"] = True
            self.set_grants(grants)

        self.assertEqual(self.held_read(lambda: self.detail(request), revoke).reason, "disclosure_not_qualified")
        self.assertEqual(self.effects(), before)

    def test_missing_actor_unqualified_membership_and_concurrent_session_revocation(self):
        expected = self.revisions("contributor")
        request = self.authenticated_request("contributor")
        before = self.effects()
        self.assert_blocked(self.detail(None))
        self.assert_blocked(self.detail(self.authenticated_request("unaffiliated"), expected=expected))
        actor_id = self.actors["contributor"]
        self.cluster.verify_receipt(self.cluster.receipt)
        self.cluster.admin(
            f"UPDATE proof.identity_accountsecurity SET locked=true WHERE user_id={actor_id}",
            database=self.cluster.name,
        )
        try:
            self.assert_blocked(self.detail(request))
        finally:
            self.cluster.admin(
                f"UPDATE proof.identity_accountsecurity SET locked=false WHERE user_id={actor_id}",
                database=self.cluster.name,
            )
        self.assertEqual(self.detail(request).decision, Decision.ALLOW)
        before = tuple(n + 1 for n in before)
        self.assert_blocked(self.held_read(lambda: self.detail(request),
                                           lambda: revoke_all(actor_id)))
        with transaction.atomic():
            self.assert_blocked(self.detail(request), Decision.UNKNOWN)
        self.assertEqual(self.effects(), before)

    def test_trusted_context_is_resolved_again_for_the_original_actor_after_a_lock_wait(self):
        """US-061: a resolved context is no permission, and a changed one stops the waiting operation."""
        actor_id = self.actors["reviewer"]
        admin = self.authenticated_request("admin")

        def begun():
            context = TrustedContext(self.authenticated_request("reviewer", HTTP_X_TENANT_ID=str(FOREIGN_ORG),
                                                                HTTP_X_ROLE="ADMIN", HTTP_X_ADMIN_GRANT="true"))
            result = context.resolve(Phase.INITIAL, requires_qualified_person=False)
            self.assertEqual(result.outcome, Outcome.RESOLVED)
            self.assertEqual(
                (result.actor.user_id, result.actor.organization_id, result.actor.operational_role,
                 result.actor.admin_grant), (actor_id, ORG, Role.REVIEWER, False))

            def under_lock():
                with transaction.atomic():
                    users_locked(actor_id)
                    return context.resolve(Phase.UNDER_LOCK, requires_qualified_person=False)
            return under_lock

        def suspend():
            users_locked(self.actors["admin"], actor_id)
            change_member(admin, self.actors["admin"], ORG, self.members[actor_id], revision=1, status="SUSPENDED")

        before = self.effects()
        self.assertEqual(begun()().outcome, Outcome.RESOLVED)
        for writer, reason in ((lambda: revoke_all(actor_id), Reason.SESSION_INVALID),
                               (suspend, Reason.NO_ACTIVE_MEMBERSHIP)):
            with self.subTest(reason=reason):
                result = self.held_read(begun(), writer)
                self.assertEqual((result.outcome, result.reason, result.actor), (Outcome.DENY, reason, None))
        self.assertEqual(self.effects(), before)

    def test_unavailable_adapter_database_and_audit_fail_closed(self):
        request = self.authenticated_request("contributor")
        before = self.effects()

        class UnlockedOwner(FixtureOwner):
            def lock_scope(self, organization_id, case_id, resource_id):
                raise Unavailable("Owner cannot lock")

        self.port = AuthorizationPort(UnlockedOwner())
        self.assert_blocked(self.detail(request), Decision.UNKNOWN)
        self.port = AuthorizationPort(FixtureOwner())
        with self.without_privilege("SELECT", "wp_m2_04_resource"):
            self.assert_blocked(self.detail(request), Decision.UNKNOWN)
        with self.without_privilege("INSERT", "wp_m2_04_audit"):
            self.assert_blocked(self.detail(request), Decision.UNKNOWN)
        self.assertEqual(self.effects(), before)
        self.assertEqual(self.detail(request).decision, Decision.ALLOW)
        self.assertEqual(self.effects(), tuple(n + 1 for n in before))

    @contextmanager
    def without_privilege(self, privilege, table):
        self.cluster.verify_receipt(self.cluster.receipt)
        self.cluster.admin(f"REVOKE {privilege} ON proof.{table} FROM {RUNNER}", database=self.cluster.name)
        try:
            yield
        finally:
            self.cluster.admin(f"GRANT {privilege} ON proof.{table} TO {RUNNER}", database=self.cluster.name)
