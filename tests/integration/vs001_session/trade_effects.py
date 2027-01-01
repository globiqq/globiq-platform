"""Protected case and document operations on a real PostgreSQL, through the product routes (VS-001 GO 2).

Not a runner. Two hosts supply the database, the restricted roles and the accounts: developer_postgres.py, which is a
developer check of one machine and not product evidence, and wp_m3_02/shared_run.py in hosted CI.
The private file custody works on Linux only. Here the approved synthetic bytes come from the repository
instead, so these cases say nothing about custody. Everything else is the product.
"""
from datetime import timedelta
from functools import partial
from pathlib import Path
import secrets
from tempfile import TemporaryDirectory
from unittest import mock
from uuid import uuid4

from django.db import IntegrityError, OperationalError, connections, transaction
from django.test import override_settings
from django.utils import timezone

from globiq.capabilities.trade_execution.cases import services as cases
from globiq.capabilities.trade_execution.documents import services as documents, staging
from globiq.platform.authorization import case_authority, document_authority
from globiq.platform.identity import tenancy
from globiq.platform.identity.membership import services as membership

from membership_effects import Workspace

ROOT = Path(__file__).resolve().parents[3]
API = "/api/v1/"
HIDDEN_CASE = HIDDEN_DOCUMENT = {"error": {"code": "RESOURCE_NOT_AVAILABLE", "message": "This item is not available."}}
OUTAGE = {"error": {"code": "AUTHORIZATION_UNAVAILABLE", "message": "Service unavailable."}}
ENDED = {"error": {"code": "AUTHENTICATION_REQUIRED", "message": "Please sign in again."}}
SETTINGS = {
    "SYNTHETIC_ORG_BOOTSTRAP": True, "CASE_AUTHORITY_KEY": secrets.token_urlsafe(48),
    "DOCUMENT_AUTHORITY_KEY": secrets.token_urlsafe(48),
}


# The owner's statements for `reset()`: four accounts without any company, ready to be used again.
EMPTY = """
    TRUNCATE identity_membershipevent, identity_admingrant, identity_invitation, identity_founderbootstrap,
        identity_membership, identity_organization, identity_sessiongrant, identity_securityevent,
        identity_auditdecisionrecord, identity_membershipversion, identity_rightsversion,
        identity_refusalsignal CASCADE;
    UPDATE auth_user SET is_active=true;
    UPDATE identity_accountsecurity SET locked=false;
"""


def approved(path):
    """The approved bytes. A Windows checkout may have changed the line ends."""
    return (ROOT / path).read_bytes().replace(b"\r\n", b"\n")


class TradeEffects(Workspace):
    TABLES = ("tradecase", "document", "uploadintent", "documentversion", "auditdecisionrecord", "committedintent")

    def setUp(self):
        super().setUp()
        manifest = Path(self.enterContext(TemporaryDirectory(prefix="vs001-manifest-"))) / "cases.json"
        manifest.write_bytes(approved("tests/integration/postgres/wp_m3_01/fixtures/cases.json"))
        self.enterContext(override_settings(**SETTINGS, CASE_MANIFEST_PATH=str(manifest)))
        self.enterContext(mock.patch.object(
            staging, "read_stable", lambda name, size: approved(f"tests/fixtures/synthetic/invoice_pl/{name}")))
        self.admin, self.neighbour = self.client(self.a), self.client(self.b)
        self.org, self.other_org = self.company(self.admin), self.company(self.neighbour, "fictional-b")
        self.worker, self.viewer = self.client(self.member), self.client(self.outsider)
        self.member_id = self.join(self.admin, self.org, self.worker, self.member, "CONTRIBUTOR")
        self.join(self.admin, self.org, self.viewer, self.outsider)

    def facts(self):
        """Read by the owner of the tables, so that a missing right of the application hides nothing."""
        with self.owner() as owner:
            return {table: owner.execute(f"SELECT * FROM identity_{table} ORDER BY 1").fetchall()
                    for table in self.TABLES}

    def ask(self, statement, *params):
        with self.owner() as owner:
            return owner.execute(statement, params or None).fetchall()

    def other_case(self):
        """A case of the other company. Its administrator got the role and the right for it."""
        [[founder]] = self.ask("SELECT id FROM identity_membership WHERE user_id=%s", self.b)
        self.allow_case(case_authority.CREATE, member=founder, org=self.other_org)
        self.assertEqual(self.send(self.neighbour, "trade-cases", {"title": "Fictional Cedar Run"}).status_code, 201)
        [[case]] = self.ask("SELECT id FROM identity_tradecase WHERE organization_id=%s", self.other_org)
        return str(case)

    def custodian(self, authority, **decision):
        with transaction.atomic(using="custody"), connections["custody"].cursor() as cursor:
            cursor.execute(f"SET LOCAL ROLE {authority.CUSTODIAN}")
            return authority.provision(expires_at=timezone.now() + timedelta(minutes=15), using="custody", **decision)

    def allow_case(self, action, case=None, member=None, org=None):
        self.custodian(case_authority, organization_id=org or self.org, action=action,
                       recipient_id=member or self.member_id, case_id=case)

    def allow_document(self, case, *actions, revoke=False):
        for action in actions:
            self.custodian(document_authority, organization_id=self.org, case_id=case, membership_id=self.member_id,
                           action=action, fixture_id="IV-01", revoke=revoke)

    def send(self, client, path, body, key=None, **headers):
        return self.post(client, API + path, body, HTTP_IDEMPOTENCY_KEY=key or str(uuid4()), **headers)

    def new_case(self, key=None, **headers):
        return self.send(self.worker, "trade-cases", {"title": "Fictional Cedar Run"}, key, **headers)

    def opened(self):
        """A case that the contributor may read and fill."""
        self.allow_case(case_authority.CREATE)
        key = str(uuid4())
        self.assertEqual(self.new_case(key).status_code, 201)
        with self.owner() as owner:
            [[case]] = owner.execute("SELECT id FROM identity_tradecase").fetchall()
        self.allow_case(case_authority.READ, case)
        self.allow_document(case, document_authority.UPLOAD, document_authority.STORE, document_authority.COMMIT)
        return case, key

    def upload(self, case, client=None, key=None):
        return self.send(client or self.worker, f"trade-cases/{case}/document-uploads",
                         {"fixture_id": "IV-01", "family": staging.FIXTURES["IV-01"].family}, key)

    def commit(self, upload, client=None, key=None):
        return self.send(client or self.worker, f"document-uploads/{upload}/commit", {}, key)

    def assertRefused(self, reply, body, before, status=404):
        self.assertEqual((reply.status_code, reply.json()), (status, body))
        self.assertEqual((reply["Cache-Control"], reply["Vary"]), (reply["Cache-Control"], "Cookie"))
        self.assertIn("no-store", reply["Cache-Control"])
        self.assertEqual(self.facts(), before)

    def test_the_whole_path_and_its_replays(self):
        case, key = self.opened()
        self.assertEqual(self.new_case(key).json(), {"case_id": str(case), "title": "Fictional Cedar Run"})
        page = self.worker.get(API + "trade-cases", secure=True)
        self.assertEqual([row["case_id"] for row in page.json()["cases"]], [str(case)])
        self.assertEqual(self.worker.get(f"{API}trade-cases/{case}", secure=True).status_code, 200)
        key = str(uuid4())
        first = self.upload(case, key=key)
        self.assertEqual(first.status_code, 201)
        replay = self.upload(case, key=key)
        self.assertEqual((replay.status_code, replay.json()), (200, first.json()))
        upload, key = first.json()["upload_intent_id"], str(uuid4())
        self.assertEqual(self.commit(upload, key=key).status_code, 204)
        before = self.facts()
        self.assertEqual(self.commit(upload, key=key).status_code, 204)
        self.assertEqual(self.commit(upload).status_code, 409)
        self.assertEqual(self.facts(), before)
        self.assertEqual([len(before[table]) for table in self.TABLES], [1, 1, 1, 1, 3, 3])

    def test_no_role_and_no_grant_replaces_the_required_role(self):
        case, _ = self.opened()
        upload = self.upload(case).json()["upload_intent_id"]
        self.sql("UPDATE identity_membership SET role=NULL WHERE user_id=%s", self.a)  # Administers only.
        before = self.facts()
        for client in (self.viewer, self.admin, self.neighbour):
            self.assertRefused(client.get(f"{API}trade-cases/{case}", secure=True), HIDDEN_CASE, before)
            self.assertRefused(self.upload(case, client), HIDDEN_DOCUMENT, before)
            self.assertRefused(self.commit(upload, client), HIDDEN_DOCUMENT, before)
        for client in (self.viewer, self.admin):
            self.assertRefused(client.get(API + "trade-cases", secure=True), HIDDEN_CASE, before)
            self.assertRefused(self.send(client, "trade-cases", {"title": "Fictional Cedar Run"}), HIDDEN_CASE, before)
        self.assertEqual(self.neighbour.get(API + "trade-cases", secure=True).json()["cases"], [])
        # An object of another company and one that does not exist are the same bytes.
        hidden = [self.neighbour.get(f"{API}trade-cases/{item}", secure=True) for item in (case, uuid4())]
        self.assertEqual(len({(reply.status_code, reply.content, str(sorted(
            item for item in reply.items() if item[0] != "Expires"))) for reply in hidden}), 1)  # Expires is a clock.

    def test_an_eligible_role_is_not_an_authorization(self):
        """The owner's own rights stay necessary: the registry only narrows."""
        case, _ = self.opened()
        self.allow_document(case, document_authority.UPLOAD, revoke=True)
        before = self.facts()
        self.assertRefused(self.upload(case), HIDDEN_DOCUMENT, before)
        self.assertRefused(self.neighbour.get(f"{API}trade-cases/{case}", secure=True), HIDDEN_CASE, before)

    def test_authority_that_ends_during_the_last_wait(self):
        case, _ = self.opened()
        upload = self.upload(case).json()["upload_intent_id"]
        runs = {
            "create": lambda: self.new_case(), "upload": lambda: self.upload(case),
            "commit": lambda: self.commit(upload),
            "open": lambda: self.worker.get(f"{API}trade-cases/{case}", secure=True),
        }
        ends = {
            "session": ("UPDATE identity_sessiongrant SET expires_at=clock_timestamp()+%s*interval '1 second' "
                        "WHERE user_id=" + str(self.member), 0, 3600),
            "role": ("UPDATE identity_membership SET role=%s WHERE user_id=" + str(self.member), "VIEWER", "CONTRIBUTOR"),
            "status": ("UPDATE identity_membership SET status=%s WHERE user_id=" + str(self.member), "SUSPENDED", "ACTIVE"),
        }
        before = self.facts()
        for end, (statement, ended, restored) in ends.items():
            for name, run in runs.items():
                with self.subTest(end=end, operation=name):
                    [reply] = self.contend(lambda: self.org_lock(self.org), run,
                                           meanwhile=lambda: self.sql(statement, ended))
                    if end == "session":
                        self.assertRefused(reply, ENDED, before, 401)
                    else:
                        self.assertRefused(reply, HIDDEN_CASE, before)
                    self.sql(statement, restored)

    def test_target_lookup_failure_has_the_missing_response(self):
        case, _ = self.opened()
        before = self.facts()
        with mock.patch.object(cases.TradeCase.objects, "filter", side_effect=OperationalError("private lookup")):
            self.assertRefused(self.worker.get(f"{API}trade-cases/{case}", secure=True), HIDDEN_CASE, before)
            self.assertRefused(self.upload(case), HIDDEN_DOCUMENT, before)

    def test_an_unreadable_authority_is_an_outage(self):
        case, _ = self.opened()
        before = self.facts()
        self.sql("ALTER TABLE identity_admingrant RENAME TO hidden_grant")
        try:
            self.assertRefused(self.worker.get(f"{API}trade-cases/{case}", secure=True),
                               OUTAGE, before, 503)
            self.assertRefused(self.upload(case), OUTAGE, before, 503)
        finally:
            self.sql("ALTER TABLE hidden_grant RENAME TO identity_admingrant")

    def test_two_companies_with_the_same_case_name_stay_apart(self):
        """AC-EP04-065-11 and 12: equal names, a known identifier, and lists while both companies have readable cases."""
        case, _ = self.opened()
        foreign = self.other_case()  # With the same name.
        [[founder]] = self.ask("SELECT id FROM identity_membership WHERE user_id=%s", self.b)
        self.allow_case(case_authority.READ, foreign, member=founder, org=self.other_org)
        self.assertEqual(self.ask("SELECT count(*), count(DISTINCT organization_id), count(DISTINCT title) "
                                  "FROM identity_tradecase"), [(2, 2, 1)])
        for client, own, other in ((self.worker, str(case), foreign), (self.neighbour, foreign, str(case))):
            listed = client.get(API + "trade-cases", secure=True)
            self.assertEqual(listed.json(), {"cases": [{"case_id": own, "title": "Fictional Cedar Run"}],
                                             "next_cursor": None})
            self.assertNotIn(other, listed.content.decode())
            opened = [client.get(f"{API}trade-cases/{item}", secure=True) for item in (own, other, uuid4())]
            self.assertEqual([reply.status_code for reply in opened], [200, 404, 404])
            self.assertEqual(opened[1].content, opened[2].content)
        # The other company's server code inserts an identifier that exists here.
        self.assertEqual(self.commit(self.upload(case).json()["upload_intent_id"]).status_code, 204)
        [[document]] = self.ask("SELECT id FROM identity_document")
        before = self.facts()
        rows = {
            "tradecase": (cases.TradeCase, {"id": case, "organization_id": self.other_org, "title": "Fictional Cedar Run"}),
            "document": (documents.Document, {"id": document, "organization_id": self.other_org, "case_id": foreign,
                                              "family": staging.FIXTURES["IV-01"].family}),
            "document of a foreign case": (documents.Document, {"id": uuid4(), "organization_id": self.other_org,
                                                                "case_id": case, "family": staging.FIXTURES["IV-01"].family}),
        }
        for name, (model, row) in rows.items():
            with self.subTest(row=name):
                with self.assertRaises(IntegrityError) as refused, transaction.atomic():
                    tenancy.enter(self.other_org, tenancy.Basis.ACTOR)
                    model.objects.bulk_create([model(**row)])
                self.assertEqual(refused.exception.__cause__.sqlstate, "23503" if "foreign" in name else "23505")
                self.assertEqual(self.facts(), before)

    def same_answer(self, runs, status, step):
        """The caller's own object, one of another company and one that does not exist: one status, the same bytes."""
        replies = {}
        for target, run in runs.items():
            before = self.facts()
            replies[target] = run()
            self.assertEqual(self.facts(), before, (step, target))
        self.assertEqual({target: reply.status_code for target, reply in replies.items()},
                         dict.fromkeys(runs, status), step)
        self.assertEqual(len({reply.content for reply in replies.values()}), 1, step)

    def test_an_outage_after_the_lookup_never_tells_which_object_exists(self):
        """AC-EP04-071-07. Every read between the lookup and the authorization fails in turn."""
        case, _ = self.opened()
        upload = self.upload(case).json()["upload_intent_id"]
        [[neighbour_id]] = self.ask("SELECT id FROM identity_membership WHERE user_id=%s", self.b)
        [[viewer_id]] = self.ask("SELECT id FROM identity_membership WHERE user_id=%s", self.outsider)
        foreign_case, nobody = self.other_case(), str(uuid4())
        outage = OperationalError("synthetic outage")
        later = [outage] * 9  # The first call belongs to the known authority. Every later one fails.

        def among(own, foreign, run):
            return {"own": lambda: run(own), "foreign": lambda: run(foreign), "missing": lambda: run(nobody)}

        def uploaded():
            return {"own": lambda: self.commit(upload), "missing": lambda: self.commit(nobody)}

        def opened(item):
            return self.worker.get(f"{API}trade-cases/{item}", secure=True)

        def role(item):
            return self.change(self.admin, self.org, item, "role", revision=1, role="REVIEWER")

        def removal(item):
            return self.change(self.admin, self.org, item, "status", revision=1, status="REMOVED")

        def invitation(item):
            return self.post(self.admin, f"/membership/organizations/{self.org}/invitations/",
                             {"recipient_id": item, "role": "VIEWER"})

        def second(module, name):
            """The first call answers, and the second fails: it runs after the lookup."""
            real, calls = getattr(module, name), []

            def answer(*args, **kwargs):
                calls.append(name)
                if len(calls) > 1:
                    raise outage
                return real(*args, **kwargs)
            return mock.patch.object(module, name, answer)

        def fails(module, name):
            return mock.patch.object(module, name, side_effect=later)

        # A qualified account without a membership can be invited. The neighbour's own can not.
        people = {"own": lambda: invitation(self.b), "missing": lambda: invitation(2**31 - 1)}
        members = among(viewer_id, neighbour_id, role), among(viewer_id, neighbour_id, removal)
        matrix = [
            *((among(case, foreign_case, opened), lambda m=module, n=name: fails(m, n)) for module, name in (
                (cases, "actor_now"), (case_authority, "read_grants"))),
            *((among(case, foreign_case, self.upload), lambda m=module, n=name: fails(m, n)) for module, name in (
                (documents, "actor_now"), (case_authority, "read_grants"), (document_authority, "qualified"))),
            *((uploaded(), lambda m=module, n=name: fails(m, n)) for module, name in (
                (documents.UploadIntent.objects, "filter"), (documents, "actor_now"),
                (case_authority, "read_grants"), (document_authority, "qualified"))),
            *((runs, lambda n=name: fails(membership, n)) for runs in members for name in (
                "users_locked", "locked_org", "another_person")),
            *((runs, lambda: second(membership, "admin_now")) for runs in members),
            *((people, lambda n=name: fails(membership, n)) for name in ("users_locked", "locked_org", "usable")),
        ]
        def during(broken, run):
            with broken():  # Each target gets a fresh failure.
                return run()

        for number, (runs, broken) in enumerate(matrix):
            self.same_answer({target: partial(during, broken, run) for target, run in runs.items()}, 404, number)
        # A real missing table, not only a raised error: PostgreSQL has also ended the transaction.
        self.sql("ALTER TABLE identity_casegrant RENAME TO hidden_casegrant")
        try:
            self.same_answer(among(case, foreign_case, opened), 404, "case grants")
            self.same_answer(among(case, foreign_case, self.upload), 404, "case grants")
            self.same_answer(uploaded(), 404, "case grants")
        finally:
            self.sql("ALTER TABLE hidden_casegrant RENAME TO identity_casegrant")
        # Known before any lookup: the same outage for each target, and an ended session stays 401.
        everything = (among(case, foreign_case, opened), among(case, foreign_case, self.upload),
                      uploaded(), *(among(viewer_id, neighbour_id, run)
                                                                 for run in (role, removal)))
        self.sql("ALTER TABLE identity_admingrant RENAME TO hidden_grant")
        try:
            for runs in everything:
                self.same_answer(runs, 503, "known outage")
        finally:
            self.sql("ALTER TABLE hidden_grant RENAME TO identity_admingrant")
        self.sql("UPDATE identity_sessiongrant SET revoked_at=clock_timestamp()")
        for runs in everything:
            self.same_answer(runs, 401, "ended session")
