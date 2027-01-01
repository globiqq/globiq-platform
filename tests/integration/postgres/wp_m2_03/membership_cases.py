"""O01–O05 synthetic product tests through authenticated Django/DRF routes."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import secrets
from threading import Barrier, Event, current_thread
import unittest
from unittest.mock import patch

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import connections, transaction
from django.test import Client, override_settings
from psycopg import errors

from globiq.platform.identity import services as identity
from globiq.platform.identity.membership import services
from globiq.platform.identity.membership.models import (
    AdminGrant, FounderBootstrap, Invitation, Membership, MembershipEvent, Organization, Role,
)
from isolation_effects import PooledEffects, TenantEffects
from membership_effects import ContextAnswers, EffectTime
from sign_in_fixture import enrolled, enter
from wp_m2_01 import MIGRATOR, RUNNER

ACCOUNTS = ("synthetic-founder-a", "synthetic-founder-b", "synthetic-invitee", "synthetic-outsider")
FIXTURE_CREDENTIAL = secrets.token_urlsafe(24)
BASE = "/membership/"
OWNER = "custody"  # MIGRATOR sees both companies. RUNNER sees none outside a proven transaction.


class MembershipCases(unittest.TestCase):
    def sql(self, statements):
        self.cluster.verify_receipt(self.cluster.receipt)
        self.cluster.admin("SET search_path TO proof, pg_catalog; " + statements, database=self.cluster.name)

    def setUp(self):
        self.ids = dict(get_user_model().objects.values_list("username", "id"))
        self.a, self.b, self.member, self.outsider = (self.ids[name] for name in ACCOUNTS)
        self.sql(f"""
            TRUNCATE identity_reviewevent, identity_correctionproposal,
                identity_finding, identity_comparisonrun, identity_versionscopelink,
                identity_scopereviewfielddecision, identity_scopereviewcoverage,
                identity_extractionworkergrant, identity_extractionjob, identity_extractionworker,
                identity_evidencereadgrant, identity_reliancefact, identity_fieldcandidate,
                identity_extractionattempt, identity_extractiongrant,
                identity_provenanceclaim, identity_provenancegrant,
                identity_documentreadgrant, identity_documentversion, identity_uploadintent,
                identity_documentgrant, identity_document,
                identity_casegrant, identity_tradecase,
                identity_authorizationevidence, identity_membershipevent, identity_admingrant, identity_invitation,
                identity_founderbootstrap, identity_membership, identity_organization,
                identity_sessiongrant, identity_securityevent RESTART IDENTITY;
            UPDATE auth_user SET is_active=true, is_staff=false, is_superuser=false;
            UPDATE identity_accountsecurity SET locked=false;
            INSERT INTO identity_founderbootstrap(user_id) VALUES ({self.a}), ({self.b});
        """)

    def csrf(self, client):
        response = client.get("/auth/csrf/", secure=True)
        self.assertEqual(response.status_code, 200)
        return response.json()["csrfToken"]

    def post(self, client, url, body, **headers):
        return client.post(url, body, content_type="application/json", secure=True,
                           HTTP_ORIGIN="https://testserver", HTTP_X_CSRFTOKEN=self.csrf(client), **headers)

    def login(self, uid):
        name = next(name for name, pk in self.ids.items() if pk == uid)
        client = Client(enforce_csrf_checks=True)
        result = self.post(client, "/auth/login/", {"email": enrolled(name), "password": FIXTURE_CREDENTIAL})
        self.assertEqual(result.status_code, 204)
        return client

    def bootstrap(self, client, slug="fictional-a"):
        return self.post(client, BASE + "organizations/", {"name": slug, "slug": slug})

    def org(self, client, slug="fictional-a"):
        reply = self.bootstrap(client, slug)
        self.assertEqual(reply.status_code, 201)
        return reply.json()["organizationId"]

    def invite(self, client, org, recipient, role="VIEWER"):
        return self.post(client, f"{BASE}organizations/{org}/invitations/",
                         {"recipient_id": recipient, "role": role})

    def ticket(self, client, org, recipient, role="VIEWER"):
        response = self.invite(client, org, recipient, role)
        self.assertEqual(response.status_code, 201)
        self.assertIn("no-store", response["Cache-Control"])
        body = response.json()
        self.assertEqual(Invitation.objects.using(OWNER).get(pk=body["invitationId"]).digest,
                         services.token_digest(body["invitationToken"]))
        return body

    def accept(self, client, raw):
        return self.post(client, BASE + "invitations/accept/", {"invitation_token": raw})

    def enroll(self, admin, org, client, uid):
        reply = self.accept(client, self.ticket(admin, org, uid)["invitationToken"])
        self.assertEqual(reply.status_code, 201)
        return reply.json()["membershipId"]

    def update(self, admin, org, member, kind, **fields):
        return self.post(admin, f"{BASE}organizations/{org}/members/{member}/{kind}/", fields)

    def race(self, *operations):
        barrier = Barrier(len(operations), timeout=8)

        def run(operation):
            try:
                with connections["default"].cursor() as cursor:
                    cursor.execute("SELECT pg_backend_pid()")
                    pid = cursor.fetchone()[0]
                barrier.wait()
                return pid, operation()
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=len(operations)) as pool:
            results = list(pool.map(run, operations, timeout=30))
        self.assertEqual(len({pid for pid, _ in results}), len(operations))
        return [reply for _, reply in results]

    @contextmanager
    def deny_audit_insert(self):
        self.sql(f"REVOKE INSERT ON identity_membershipevent FROM {RUNNER};")
        try:
            yield
        finally:
            self.sql(f"GRANT INSERT ON identity_membershipevent TO {RUNNER};")

    def test_bootstrap_requires_trusted_synthetic_enrollment_and_is_retry_safe(self):
        admin = self.login(self.a)
        outsider = self.login(self.outsider)
        self.sql(f"UPDATE auth_user SET is_staff=true,is_superuser=true WHERE id={self.outsider};")
        self.assertEqual(self.bootstrap(outsider).status_code, 404)
        forged = self.post(outsider, BASE + "organizations/",
                           {"name": "fictional", "slug": "fictional", "founder": True, "adminGrant": True})
        self.assertEqual(forged.status_code, 400)
        with override_settings(SYNTHETIC_ORG_BOOTSTRAP=False):
            self.assertEqual(self.bootstrap(admin).status_code, 404)
        self.assertFalse(Organization.objects.using(OWNER).exists())
        second_admin = self.login(self.a)
        a, b = self.race(lambda: self.bootstrap(admin), lambda: self.bootstrap(second_admin))
        self.assertEqual(sorted([a.status_code, b.status_code]), [200, 201])
        self.assertEqual(a.json(), b.json())
        self.assertEqual(self.bootstrap(admin, "fictional-other").status_code, 409)
        self.assertEqual(Organization.objects.using(OWNER).count(), 1)
        member = Membership.objects.using(OWNER).get()
        self.assertEqual((member.user_id, member.status, member.role), (self.a, "ACTIVE", Role.CONTRIBUTOR))
        self.assertTrue(AdminGrant.objects.using(OWNER).filter(membership=member, revoked_at__isnull=True).exists())
        self.assertEqual(list(MembershipEvent.objects.using(OWNER).values_list("action", flat=True)), ["BOOTSTRAP"])

    def test_duplicate_invites_misbound_token_replay_and_forbidden_grant(self):
        admin = self.login(self.a)
        org = self.org(admin)
        self.assertEqual(self.invite(admin, org, self.member, "ADMIN").status_code, 400)
        self.assertEqual(self.invite(self.login(self.outsider), org, self.member).status_code, 404)
        self.assertEqual(self.invite(admin, org, self.a).status_code, 404)
        second_admin = self.login(self.a)
        first, second = self.race(lambda: self.invite(admin, org, self.member),
                                  lambda: self.invite(second_admin, org, self.member))
        self.assertEqual(sorted([first.status_code, second.status_code]), [201, 409])
        body = next(r.json() for r in (first, second) if r.status_code == 201)
        raw = body["invitationToken"]
        self.assertEqual(Invitation.objects.using(OWNER).count(), 1)
        self.assertEqual(Invitation.objects.using(OWNER).get().digest, services.token_digest(raw))
        self.assertFalse(MembershipEvent.objects.using(OWNER).filter(after__has_key="invitationToken").exists())
        self.assertEqual(self.accept(self.login(self.outsider), raw).status_code, 404)
        recipient = self.login(self.member)
        second_recipient = self.login(self.member)
        one, two = self.race(lambda: self.accept(recipient, raw),
                             lambda: self.accept(second_recipient, raw))
        self.assertEqual(sorted([one.status_code, two.status_code]), [201, 409])
        self.assertEqual(self.accept(recipient, raw).status_code, 409)
        self.assertEqual(Membership.objects.using(OWNER).filter(user_id=self.member).count(), 1)
        self.assertFalse(AdminGrant.objects.using(OWNER).filter(membership__user_id=self.member).exists())
        self.assertEqual(MembershipEvent.objects.using(OWNER).filter(action="INVITE").count(), 1)
        self.assertEqual(MembershipEvent.objects.using(OWNER).filter(action="ACCEPT").count(), 1)

    def test_invite_expiry_and_revoked_issuer_fail_closed(self):
        admin = self.login(self.a)
        org = self.org(admin)
        recipient = self.login(self.member)
        old = self.ticket(admin, org, self.member)
        self.sql(f"UPDATE identity_invitation SET expires_at=now()-interval '1 second' WHERE id='{old['invitationId']}';")
        self.assertEqual(self.accept(recipient, old["invitationToken"]).status_code, 409)
        new = self.ticket(admin, org, self.member)
        self.assertNotEqual(new["invitationToken"], old["invitationToken"])
        self.assertEqual(Invitation.objects.using(OWNER).filter(closed_at__isnull=True).count(), 1)
        self.sql(f"UPDATE identity_admingrant SET revoked_at=now() WHERE membership_id IN "
                 f"(SELECT id FROM identity_membership WHERE user_id={self.a});")
        self.assertEqual(self.accept(recipient, new["invitationToken"]).status_code, 404)
        self.assertEqual(self.invite(admin, org, self.outsider).status_code, 404)
        self.assertFalse(Membership.objects.using(OWNER).filter(user_id=self.member).exists())

    def test_concurrent_cross_organization_activation_and_database_constraint(self):
        admin_a, admin_b = self.login(self.a), self.login(self.b)
        org_a, org_b = self.org(admin_a), self.org(admin_b, "fictional-b")
        t_a = self.ticket(admin_a, org_a, self.member)["invitationToken"]
        t_b = self.ticket(admin_b, org_b, self.member)["invitationToken"]
        one, two = self.login(self.member), self.login(self.member)
        first, second = self.race(lambda: self.accept(one, t_a), lambda: self.accept(two, t_b))
        self.assertEqual(sorted([first.status_code, second.status_code]), [201, 409])
        member = Membership.objects.using(OWNER).get(user_id=self.member, status="ACTIVE")
        other = org_b if str(member.organization_id) == org_a else org_a
        insert = ("INSERT INTO identity_membership(id,organization_id,user_id,status,role,revision) "
                  "VALUES (gen_random_uuid(),%s,%s,'ACTIVE','VIEWER',1)")
        # Without a proof RLS must win. Then prove only the losing organization on
        # this same runtime connection to independently exercise the global constraint.
        for proven, expected in ((False, errors.InsufficientPrivilege), (True, errors.UniqueViolation)):
            with self.assertRaises(expected) as failure, transaction.atomic():
                runtime = connections["default"].connection
                self.assertEqual(runtime.execute("SELECT session_user, current_user").fetchone(), (RUNNER, RUNNER))
                if proven:
                    enter(other)
                runtime.execute(insert, (other, self.member))
            if not proven:
                self.assertEqual(failure.exception.sqlstate, "42501")
                self.assertIn("tenant_boundary", str(failure.exception))
        self.assertEqual(failure.exception.sqlstate, "23505")
        self.assertEqual(failure.exception.diag.constraint_name, "identity_one_active_membership")
        self.assertEqual(MembershipEvent.objects.using(OWNER).filter(action="ACCEPT").count(), 1)

    def assert_kept(self, expected):
        from globiq.platform.audit.evidence_models import AuthorizationEvidence, MembershipVersion

        rows = list(AuthorizationEvidence.objects.using(OWNER).select_related("event", "policy", "membership_version"))
        self.assertCountEqual([row.action for row in rows], expected)
        for row in rows:
            self.assertIsNone(row.audit_id)
            self.assertIsNone(row.rights_id)
            self.assertEqual((row.event.target, row.event.actor_id, row.event.organization_id, row.policy.action),
                             (row.resource_id, row.user_id, row.organization_id, row.action))
            version = row.membership_version
            self.assertEqual((version.membership_id, version.revision, version.status, version.admin_grant),
                             (row.membership_id, row.membership_revision, "ACTIVE", True))
            self.assertLessEqual(version.effective_from, row.authorized_at)
            if row.action == "membership.invite":
                self.assertEqual((row.policy.owner_operation, row.effect_id), ("O02", row.resource_id))
            else:
                target = MembershipVersion.objects.using(OWNER).get(pk=row.effect_id)
                self.assertEqual(row.policy.owner_operation, "O04" if row.action == "membership.role.change" else "O05")
                self.assertEqual((target.membership_id, target.revision), (row.resource_id, row.after_revision))

    def test_role_changes_are_current_scoped_and_non_admin_only(self):
        admin_a, admin_b = self.login(self.a), self.login(self.b)
        org_a, org_b = self.org(admin_a), self.org(admin_b, "fictional-b")
        viewer = self.login(self.member)
        mid = self.enroll(admin_a, org_a, viewer, self.member)
        for client, org in ((admin_b, org_a), (admin_a, org_b), (viewer, org_a)):
            self.assertEqual(self.update(client, org, mid, "role", revision=1, role="REVIEWER").status_code, 404)
        self.assertEqual(self.update(admin_a, org_a, mid, "role", revision=1, role="ADMIN").status_code, 400)
        second_admin = self.login(self.a)
        r1, r2 = self.race(
            lambda: self.update(admin_a, org_a, mid, "role", revision=1, role="REVIEWER"),
            lambda: self.update(second_admin, org_a, mid, "role", revision=1, role="CONTRIBUTOR"),
        )
        self.assertEqual(sorted([r1.status_code, r2.status_code]), [200, 409])
        self.assertEqual(Membership.objects.using(OWNER).get(pk=mid).revision, 2)
        self.assertEqual(MembershipEvent.objects.using(OWNER).filter(action="ROLE_CHANGE").count(), 1)
        self.assert_kept(["membership.invite", "membership.role.change"])
        self.assertFalse(AdminGrant.objects.using(OWNER).filter(membership_id=mid).exists())

    def test_routine_admin_removal_denied_and_grants_separate_from_operational_roles(self):
        admin, other = self.login(self.a), self.login(self.member)
        org = self.org(admin)
        first = Membership.objects.using(OWNER).get(user_id=self.a)
        self.assertEqual(self.update(admin, org, first.pk, "status", revision=1, status="REMOVED").status_code, 404)
        self.assertEqual(self.update(admin, org, first.pk, "role", revision=1, role="REVIEWER").status_code, 404)
        second = self.enroll(admin, org, other, self.member)
        # Trusted fixture setup of a separate admin-only actor, never via public invitation.
        self.sql(f"UPDATE identity_membership SET role=NULL WHERE id='{second}'; "
                 f"INSERT INTO identity_admingrant(membership_id) VALUES ('{second}');")
        a, b = self.race(
            lambda: self.update(admin, org, second, "status", revision=1, status="REMOVED"),
            lambda: self.update(other, org, first.pk, "status", revision=1, status="REMOVED"),
        )
        self.assertEqual([a.status_code, b.status_code], [404, 404])
        self.assertEqual(AdminGrant.objects.using(OWNER).filter(membership__status="ACTIVE").count(), 2)
        reviewer = self.login(self.outsider)
        reviewer_id = self.enroll(other, org, reviewer, self.outsider)
        self.assertEqual(self.update(other, org, reviewer_id, "role", revision=1,
                                     role=Role.REVIEWER).status_code, 200)
        self.assertEqual(self.update(other, org, reviewer_id, "role", revision=2,
                                     role="ADMIN").status_code, 400)
        self.assertEqual(self.update(reviewer, org, reviewer_id, "role", revision=2,
                                     role=Role.VIEWER).status_code, 404)
        self.assertEqual(self.invite(reviewer, org, self.b).status_code, 404)
        self.assertFalse(Invitation.objects.using(OWNER).filter(organization_id=org, recipient_id=self.b).exists())
        reviewer_membership = Membership.objects.using(OWNER).get(pk=reviewer_id)
        self.assertEqual(reviewer_membership.role, Role.REVIEWER)
        self.assertEqual(reviewer_membership.revision, 2)
        self.assertFalse(AdminGrant.objects.using(OWNER).filter(membership_id=reviewer_id).exists())
        self.assertIsNone(Membership.objects.using(OWNER).get(pk=second).role)
        self.assertTrue(AdminGrant.objects.using(OWNER).filter(membership_id=second, revoked_at__isnull=True).exists())
        self.assertEqual(other.get("/auth/session/", secure=True, HTTP_X_ROLE="Reviewer").json(),
                         {"userId": self.member})

    def test_a_suspended_member_stays_and_a_removed_one_needs_a_new_membership(self):
        admin, client = self.login(self.a), self.login(self.member)
        org = self.org(admin)
        old = self.enroll(admin, org, client, self.member)
        self.assertEqual(self.update(admin, org, old, "status", revision=1, status="SUSPENDED").status_code, 200)
        self.assertEqual(client.get("/auth/session/", secure=True).status_code, 200)
        self.assertEqual(self.invite(client, org, self.outsider).status_code, 404)
        self.assertEqual(self.update(admin, org, old, "role", revision=2, role="REVIEWER").status_code, 404)
        self.assertEqual(self.invite(admin, org, self.member).status_code, 409)
        # US-063 rule 12: a removal needs another ACTIVE member.
        self.assertEqual(self.update(admin, org, old, "status", revision=2, status="REMOVED").status_code, 404)
        self.assertEqual(self.update(admin, org, old, "status", revision=2, status="ACTIVE").status_code, 400)
        client = self.login(self.outsider)
        old = self.enroll(admin, org, client, self.outsider)
        self.assertEqual(self.update(admin, org, old, "status", revision=1, status="REMOVED").status_code, 200)
        fresh = self.enroll(admin, org, client, self.outsider)
        self.assertNotEqual(old, fresh)
        self.assert_kept(["membership.invite"] * 3 + ["membership.suspend", "membership.remove"])
        self.assertEqual(Membership.objects.using(OWNER).get(pk=old).status, "REMOVED")
        self.assertEqual(Membership.objects.using(OWNER).get(pk=fresh).status, "ACTIVE")

    def test_effect_time_recheck_denies_inflight_command_after_session_revocation(self):
        admin = self.login(self.a)
        org = self.org(admin)
        ready = Event()
        main = current_thread()
        original_lock = services.users_locked

        def observed_lock(*args):
            if current_thread() is not main:
                ready.set()
            return original_lock(*args)

        def pending():
            try:
                return self.invite(admin, org, self.member).status_code
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=1) as pool, patch.object(services, "users_locked", observed_lock):
            with transaction.atomic():
                identity.locked_user(self.a)
                outcome = pool.submit(pending)
                self.assertTrue(ready.wait(6), "Invitation did not reach the effect-time lock")
                identity.revoke_all(self.a)
            self.assertEqual(outcome.result(timeout=12), 401)  # AC-EP04-061-05
        self.assertFalse(Invitation.objects.using(OWNER).exists())
        self.assertFalse(MembershipEvent.objects.using(OWNER).filter(action="INVITE").exists())

    def test_audit_failure_rolls_back_each_protected_command(self):
        admin, member = self.login(self.a), self.login(self.member)
        with self.deny_audit_insert():
            self.assertEqual(self.bootstrap(admin).status_code, 503)
        self.assertFalse(Organization.objects.using(OWNER).exists())
        self.assertFalse(AdminGrant.objects.using(OWNER).exists())
        self.assertIsNone(FounderBootstrap.objects.get(user_id=self.a).organization_id)
        org = self.org(admin)
        with self.deny_audit_insert():
            self.assertEqual(self.invite(admin, org, self.member).status_code, 503)
        self.assertFalse(Invitation.objects.using(OWNER).exists())
        ticket = self.ticket(admin, org, self.member)
        with self.deny_audit_insert():
            self.assertEqual(self.accept(member, ticket["invitationToken"]).status_code, 503)
        self.assertIsNone(Invitation.objects.using(OWNER).get().closed_at)
        self.assertFalse(Membership.objects.using(OWNER).filter(user_id=self.member).exists())
        reply = self.accept(member, ticket["invitationToken"])
        self.assertEqual(reply.status_code, 201)
        mid = reply.json()["membershipId"]
        with self.deny_audit_insert():
            self.assertEqual(self.update(admin, org, mid, "role", revision=1, role="REVIEWER").status_code, 503)
            self.assertEqual(self.update(admin, org, mid, "status", revision=1, status="SUSPENDED").status_code, 503)
        row = Membership.objects.using(OWNER).get(pk=mid)
        self.assertEqual((row.role, row.status, row.revision), (Role.VIEWER, "ACTIVE", 1))
        self.assertEqual(list(MembershipEvent.objects.using(OWNER).order_by("id").values_list("action", flat=True)),
                         ["BOOTSTRAP", "INVITE", "ACCEPT"])


class Hosted:
    """The database and accounts of this suite, for the exercises that developer_postgres.py also runs."""

    PEOPLE, CREDENTIAL, RUNTIME = ACCOUNTS, FIXTURE_CREDENTIAL, RUNNER
    PROTECTED_GRANTS = f"""
        GRANT SELECT ON identity_organization, identity_membership, identity_admingrant, identity_invitation,
            identity_membershipevent, identity_membershipversion, identity_rightsversion TO {RUNNER};
        GRANT INSERT ON identity_organization, identity_membership, identity_admingrant, identity_invitation,
            identity_membershipevent, identity_rightsversion, identity_authorizationevidence TO {RUNNER};
        GRANT UPDATE (status, role, revision) ON identity_membership TO {RUNNER};
        GRANT UPDATE (closed_at) ON identity_invitation TO {RUNNER};
    """

    def reset(self):
        MembershipCases().setUp()

    def address(self, username):
        return enrolled(username)

    def owner(self):
        # MIGRATOR owns the tables. The application itself keeps running as RUNNER.
        return MembershipCases.cluster.connect(MIGRATOR)


class EffectTimeCases(Hosted, EffectTime, unittest.TestCase):
    pass


class ContextCases(Hosted, ContextAnswers, unittest.TestCase):
    pass


class TenantCases(Hosted, TenantEffects, unittest.TestCase):
    """RLS-01 to RLS-08 of IC-EP04-065 on the product tables."""


class PooledCases(Hosted, PooledEffects, unittest.TestCase):
    """RLS-06 on Django's native connection pool, as RUNNER."""
