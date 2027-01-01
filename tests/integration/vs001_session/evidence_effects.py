"""Kept authorization evidence, its atomicity and the refusal signal on a real PostgreSQL (IC-EP04-072, VS-001 GO 2).

Not a runner. The hosts are those of trade_effects.py: a developer check of one machine, and wp_m3_02/shared_run.py in
hosted CI.
"""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from io import StringIO
import json
import logging
from threading import Barrier
from unittest import mock
from uuid import UUID, uuid4

from django.core.management import call_command
from django.db import OperationalError, connection, connections, transaction
from django.test import Client

from globiq.capabilities.trade_execution.cases import services as cases
from globiq.capabilities.trade_execution.documents import services as documents, staging
from globiq.platform.audit import evidence, refusals
from globiq.platform.audit.evidence_models import AuthorizationEvidence, RefusalSignal
from globiq.platform.authorization import case_authority, evidence_reader_authority as readers
from globiq.platform.authorization.enforcement import OwnerOperation
from globiq.platform.identity import tenancy

from trade_effects import API, HIDDEN_CASE, TradeEffects, approved

VERSIONS = ("policyversion", "membershipversion", "rightsversion")
CONTRACT = "packages/contracts/vs-001/contracts/internal/ic-ep04-072.v1."


def shape(value):
    return {key: shape(item) for key, item in value.items()} if isinstance(value, dict) else None


class EvidenceEffects(TradeEffects):
    """Inherits the workspace of the trade exercises, not their tests."""

    TABLES = (*TradeEffects.TABLES, "membership", "invitation", "membershipevent", "authorizationevidence",
              "rightsversion")

    def setUp(self):
        super().setUp()
        refusals._recent.clear()

    def rows(self, table, where="true", *params):
        with self.owner() as owner:
            cursor = owner.execute(f"SELECT * FROM identity_{table} WHERE {where}", params)
            names = [column.name for column in cursor.description]
            return [dict(zip(names, row)) for row in cursor.fetchall()]

    def evidence_of(self, action):
        return self.rows("authorizationevidence", "action=%s ORDER BY recorded_at", action)

    @contextmanager
    def broken(self, table, when="INSERT"):
        """The database refuses this one write, after every earlier statement of the owner succeeded."""
        self.sql(f"CREATE FUNCTION refuse_{table}() RETURNS trigger LANGUAGE plpgsql AS $$ "
                 "BEGIN RAISE EXCEPTION 'synthetic refusal of TOP-SECRET-VALUE'; END $$")
        self.sql(f"CREATE TRIGGER refuse_{table} BEFORE {when} ON identity_{table} "
                 f"FOR EACH ROW EXECUTE FUNCTION refuse_{table}()")
        try:
            yield
        finally:
            self.sql(f"DROP TRIGGER refuse_{table} ON identity_{table}")
            self.sql(f"DROP FUNCTION refuse_{table}()")

    @contextmanager
    def later_policy(self):
        """A newer revision for case.create, with another owner operation than the code."""
        self.sql("INSERT INTO identity_policyversion SELECT gen_random_uuid(), 2, action, 'O99', authority_basis, "
                 "purpose, rights_required, clock_timestamp() FROM identity_policyversion WHERE action='case.create'")
        try:
            yield
        finally:
            self.sql("ALTER TABLE identity_policyversion DISABLE TRIGGER USER")
            self.sql("DELETE FROM identity_policyversion WHERE revision=2")
            self.sql("ALTER TABLE identity_policyversion ENABLE TRIGGER USER")

    @contextmanager
    def appointed(self, evidence_id, org=None):
        """A test binding of the reader's appointment. The product appoints nobody."""
        scope = readers.ReaderScope(evidence_id, UUID(str(org or self.org)), evidence.PURPOSE)
        self.sql(f"GRANT SELECT ON identity_authorizationevidence TO {self.RUNTIME}")
        try:
            with mock.patch.object(readers, "current_scope", lambda *_: scope):
                yield
        finally:
            self.sql(f"REVOKE SELECT ON identity_authorizationevidence FROM {self.RUNTIME}")

    def verify(self, evidence_id, org=None, client=None):
        request = (client or self.admin).get("/auth/session/", secure=True).wsgi_request
        return evidence.verify(request, evidence_id=evidence_id, reader_organization_id=UUID(str(org or self.org)),
                               purpose=evidence.PURPOSE)

    def administered(self):
        """One evidence row for each membership command that needs it."""
        self.assertEqual(self.change(self.admin, self.org, self.member_id, "role", revision=1,
                                     role="REVIEWER").status_code, 200)
        self.assertEqual(self.change(self.admin, self.org, self.member_id, "status", revision=2,
                                     status="SUSPENDED").status_code, 200)
        [viewer] = self.rows("membership", "user_id=%s", self.outsider)
        self.assertEqual(self.change(self.admin, self.org, viewer["id"], "status", revision=1,
                                     status="REMOVED").status_code, 200)

    def test_each_effect_has_one_closed_record(self):
        case, _ = self.opened()
        upload = self.upload(case).json()["upload_intent_id"]
        self.assertEqual(self.commit(upload).status_code, 204)
        self.administered()
        expected = {"case.create": 1, "document.upload": 1, "document.version.commit": 1, "membership.invite": 2,
                    "membership.role.change": 1, "membership.suspend": 1, "membership.remove": 1}
        self.assertEqual({action: len(self.evidence_of(action)) for action in expected}, expected)
        self.assertEqual(len(self.rows("authorizationevidence")), sum(expected.values()))
        example = json.loads(approved(CONTRACT + "fixtures.json"))
        found = next(value for value in self.walk(example) if "evidenceId" in value and "actor" in value)
        with self.owner() as owner, self.appointed(uuid4()), transaction.atomic():
            tenancy.enter(self.org, tenancy.Basis.EVIDENCE_READER)
            for [pk] in owner.execute("SELECT id FROM identity_authorizationevidence").fetchall():
                row = AuthorizationEvidence.objects.get(pk=pk)
                kept = evidence.projection(row)
                rights = {"state": None} if row.rights_id is None else {"state": None, "referenceId": None, "revision": None}
                self.assertEqual(shape(kept), {**shape(found), "rightsEvidence": rights})
                self.assertEqual((kept["authorizationOutcome"], kept["effectOutcome"]), ("ALLOW", "APPLIED"))
                self.assertTrue(kept["authorizedAt"].endswith("Z") and kept["authorizedAt"] <= kept["recordedAt"])
                self.assertEqual(kept["rightsEvidence"]["state"],
                                 "NOT_APPLICABLE" if kept["action"].startswith("membership.") else "QUALIFIED")
                self.assertEqual(kept["actor"]["userId"], self.a if row.rights_id is None else self.member)
                self.assertTrue(evidence.consistent(row), kept["action"])

    def walk(self, value):
        if isinstance(value, dict):
            yield value
        for item in value.values() if isinstance(value, dict) else value if isinstance(value, list) else ():
            yield from self.walk(item)

    def test_effect_audit_receipt_and_evidence_are_kept_together_or_not_at_all(self):
        self.allow_case(case_authority.CREATE)
        [viewer] = self.rows("membership", "user_id=%s", self.outsider)
        runs = {
            "case.create": self.new_case,
            "role": lambda: self.change(self.admin, self.org, viewer["id"], "role", revision=1, role="REVIEWER"),
            "suspend": lambda: self.change(self.admin, self.org, viewer["id"], "status", revision=1, status="SUSPENDED"),
            "remove": lambda: self.change(self.admin, self.org, viewer["id"], "status", revision=1, status="REMOVED"),
            "invite": lambda: self.post(self.admin, f"/membership/organizations/{self.org}/invitations/",
                                        {"recipient_id": self.b, "role": "VIEWER"}),
        }
        before, records = self.facts(), StringIO()
        handler = logging.StreamHandler(records)
        logging.getLogger("globiq").addHandler(handler)
        self.addCleanup(logging.getLogger("globiq").removeHandler, handler)
        for table in ("authorizationevidence", "auditdecisionrecord", "committedintent", "rightsversion", "tradecase"):
            with self.subTest(table=table), self.broken(table):
                self.assertEqual(runs["case.create"]().status_code, 503)
                self.assertEqual(self.facts(), before)
        for table in ("authorizationevidence", "membershipevent"):
            for name in ("role", "suspend", "remove", "invite"):
                with self.subTest(table=table, command=name), self.broken(table):
                    self.assertEqual(runs[name]().status_code, 503)
                    self.assertEqual(self.facts(), before)
        text = records.getvalue()
        self.assertIn("Required authorization evidence was not kept", text)
        self.assertNotIn("TOP-SECRET-VALUE", text)
        self.assertNotIn("Fictional Cedar Run", text)

    def test_an_upload_and_a_version_are_kept_with_their_records_or_not_at_all(self):
        """O12 and O13: the effect, its audit, receipt, right and evidence. Each write fails once."""
        case, _ = self.opened()
        upload = self.upload(case).json()["upload_intent_id"]
        records = ("authorizationevidence", "auditdecisionrecord", "committedintent", "rightsversion")
        before = self.facts()
        for name, run, tables in (("O12", lambda: self.upload(case), ("uploadintent", *records)),
                                  ("O13", lambda: self.commit(upload), ("document", "documentversion", *records))):
            for table in tables:
                with self.subTest(operation=name, table=table), self.broken(table):
                    self.assertEqual(run().status_code, 503)
                    self.assertEqual(self.facts(), before)
        self.assertEqual(self.commit(upload).status_code, 204)
        self.assertEqual(len(self.evidence_of("document.version.commit")), 1)

    def test_a_missing_or_different_policy_stops_the_effect(self):
        self.allow_case(case_authority.CREATE)
        before = self.facts()
        with self.later_policy():
            self.assertEqual(self.new_case().status_code, 503)
        self.sql("ALTER TABLE identity_policyversion RENAME TO hidden_policy")
        try:
            self.assertEqual(self.new_case().status_code, 503)
        finally:
            self.sql("ALTER TABLE hidden_policy RENAME TO identity_policyversion")
        self.assertEqual(self.facts(), before)
        self.assertEqual(self.new_case().status_code, 201)

    def together(self, sessions, request, times=1):
        """The same request from several sessions of one person at once, each one `times` times."""
        start = Barrier(sessions, timeout=15)

        def run(client):
            try:
                start.wait()
                return [request(client) for _ in range(times)]
            finally:
                connections.close_all()

        with ThreadPoolExecutor(sessions) as pool:
            return [reply for replies in pool.map(run, [self.client(self.member) for _ in range(sessions)])
                    for reply in replies]

    def test_a_hundred_equal_requests_have_one_effect_and_one_record(self):
        """Gate US-072-P2, on O09."""
        self.allow_case(case_authority.CREATE)
        before, key = self.facts(), str(uuid4())
        replies = self.together(10, lambda client: self.send(
            client, "trade-cases", {"title": "Fictional Cedar Run"}, key), times=10)
        self.assertEqual(sorted(reply.status_code for reply in replies), [201] + [204] * 99)
        after = self.facts()
        self.assertEqual({table: len(after[table]) - len(before[table]) for table in self.TABLES},
                         {**dict.fromkeys(self.TABLES, 0), "tradecase": 1, "auditdecisionrecord": 1, "committedintent": 1,
                          "authorizationevidence": 1, "rightsversion": 1})

    def test_a_concurrent_upload_and_commit_have_one_effect_and_one_record(self):
        case, _ = self.opened()
        key = str(uuid4())
        replies = self.together(2, lambda client: self.upload(case, client, key))
        self.assertEqual(sorted(reply.status_code for reply in replies), [200, 201])
        self.assertEqual(replies[0].json(), replies[1].json())
        self.assertEqual(len(self.evidence_of("document.upload")), 1)
        upload, key = replies[0].json()["upload_intent_id"], str(uuid4())
        replies = self.together(2, lambda client: self.commit(upload, client, key))
        self.assertEqual([reply.status_code for reply in replies], [204, 204])
        self.assertEqual(len(self.evidence_of("document.version.commit")), 1)
        kept = self.facts()
        self.assertEqual([len(kept[table]) for table in TradeEffects.TABLES], [1, 1, 1, 1, 3, 3])

    def test_a_repeated_or_concurrent_request_has_one_effect_and_one_record(self):
        self.allow_case(case_authority.CREATE)
        key = str(uuid4())
        replies = self.together(2, lambda client: self.send(client, "trade-cases", {"title": "Fictional Cedar Run"}, key))
        # A replay without a read right has no content.
        self.assertEqual(sorted(reply.status_code for reply in replies), [201, 204])
        before = self.facts()
        self.assertEqual(self.new_case(key).status_code, 204)
        self.assertEqual(self.send(self.worker, "trade-cases", {"title": "Fictional Harbor Run"}, key).status_code, 409)
        self.sql("UPDATE identity_membership SET role='VIEWER' WHERE id=%s", self.member_id)
        # Without the right, the same key and another content are the ordinary refusal.
        lost = [self.send(self.worker, "trade-cases", {"title": title}, key) for title in ("Fictional Cedar Run", "Fictional Harbor Run")]
        self.assertEqual([(reply.status_code, reply.json()) for reply in lost], [(404, HIDDEN_CASE)] * 2)
        self.sql("UPDATE identity_membership SET role='CONTRIBUTOR' WHERE id=%s", self.member_id)
        self.assertEqual(self.facts(), before)
        self.assertEqual(len(self.evidence_of("case.create")), 1)

    @contextmanager
    def answer_lost(self, services):
        """PostgreSQL commits the next effect of this owner, and the application does not learn it."""
        backend = type(connections["default"])
        commit, original, armed = backend._commit, services.record_receipt, [1]

        def lost(self_):
            commit(self_)
            if armed:
                armed.clear()
                raise OperationalError("synthetic loss")

        def record(*args):  # Only the commit of this effect loses its answer.
            patcher.start()
            return original(*args)

        patcher = mock.patch.object(backend, "_commit", lost)
        with mock.patch.object(services, "record_receipt", record):
            try:
                yield
            finally:
                patcher.stop()
        self.assertEqual(armed, [])

    def test_an_answer_lost_after_the_commit_is_found_and_not_sent_again(self):
        self.allow_case(case_authority.CREATE)
        key = str(uuid4())
        missing = self.send(self.worker, "trade-cases", {"title": "Fictional Cedar Run"}, key,
                            HTTP_IDEMPOTENCY_RECONCILE="true")
        self.assertEqual(missing.status_code, 503)  # Not found: no claim that nothing happened.
        with self.answer_lost(cases):
            self.assertEqual(self.new_case(key).status_code, 503)
        before = self.facts()
        self.assertEqual([len(before[table]) for table in ("tradecase", "committedintent")], [1, 1])
        found = self.new_case(key, HTTP_IDEMPOTENCY_RECONCILE="true")
        self.assertEqual(found.status_code, 204)
        self.assertEqual(self.facts(), before)
        self.assertEqual(len(self.evidence_of("case.create")), 1)

    def test_a_lost_answer_of_an_upload_or_a_version_is_found(self):
        case, _ = self.opened()
        family = staging.FIXTURES["IV-01"].family

        def upload(key, **headers):
            return self.send(self.worker, f"trade-cases/{case}/document-uploads",
                             {"fixture_id": "IV-01", "family": family}, key, **headers)

        def commit(key, **headers):
            [row] = self.rows("uploadintent")
            return self.send(self.worker, f"document-uploads/{row['id']}/commit", {}, key, **headers)

        for run, action, found in ((upload, "document.upload", 200), (commit, "document.version.commit", 204)):
            with self.subTest(action=action):
                key = str(uuid4())
                with self.answer_lost(documents):
                    self.assertEqual(run(key).status_code, 503)
                before = self.facts()
                self.assertEqual(len(self.evidence_of(action)), 1)
                self.assertEqual(run(key, HTTP_IDEMPOTENCY_RECONCILE="true").status_code, found)
                self.assertEqual(run(key).status_code, found)
                self.assertEqual(self.facts(), before)

    def test_old_evidence_uses_the_versions_of_its_moment(self):
        self.opened()
        [row] = self.evidence_of("case.create")
        [invited, _] = self.evidence_of("membership.invite")
        self.sql("UPDATE identity_membership SET role='VIEWER', revision=revision+1 WHERE id=%s", self.member_id)
        self.sql("UPDATE identity_admingrant SET revoked_at=clock_timestamp()")
        with self.later_policy():
            for kept in (row, invited):
                with self.appointed(kept["id"]):
                    self.assertEqual(self.verify(kept["id"]), {"outcome": "VERIFIED", "evidenceId": str(kept["id"])})
        self.assertEqual(self.new_case().status_code, 404)  # It gives nobody a right today.

    def test_a_record_that_does_not_match_is_unknown_and_is_not_repaired(self):
        self.opened()
        [row] = self.evidence_of("case.create")
        changes = {
            "effect": f"UPDATE identity_authorizationevidence SET effect_id='{uuid4()}'",
            "another operation": "UPDATE identity_auditdecisionrecord SET operation='request_demo_comparison'",
            "company of the receipt": f"UPDATE identity_auditdecisionrecord SET organization_id='{uuid4()}'",
            "receipt": f"UPDATE identity_committedintent SET effect_id='{uuid4()}'",
            "membership revision": "UPDATE identity_authorizationevidence SET membership_revision=9",
            "before the policy": "UPDATE identity_authorizationevidence SET authorized_at='2000-01-01T00:00:00Z'",
            "right of another item": f"UPDATE identity_rightsversion SET resource_id='{uuid4()}'",
            "right of another purpose": "UPDATE identity_rightsversion SET purpose='INDEPENDENT_REVIEW'",
            "right already over": "UPDATE identity_rightsversion SET effective_until=effective_from+interval '1 microsecond'",
            "membership not active": "UPDATE identity_membershipversion SET status='SUSPENDED'",
            "policy of another operation": "UPDATE identity_policyversion SET owner_operation='O10'",
        }
        for name, change in changes.items():
            table = change.split()[1]
            with self.subTest(change=name):
                with self.owner() as owner:
                    owner.execute(f"CREATE TABLE saved AS SELECT * FROM {table}")
                    owner.execute(f"ALTER TABLE {table} DISABLE TRIGGER USER")
                    owner.execute(change)
                before = self.facts()
                with self.appointed(row["id"]):
                    answer = self.verify(row["id"])
                after = self.facts()
                columns = {"identity_authorizationevidence": "effect_id membership_revision authorized_at",
                           "identity_auditdecisionrecord": "organization_id operation", "identity_committedintent": "effect_id",
                           "identity_rightsversion": "resource_id purpose effective_until",
                           "identity_membershipversion": "status", "identity_policyversion": "owner_operation"}[table]
                pk = "audit_id" if table == "identity_committedintent" else "id"
                with self.owner() as owner:
                    owner.execute(f"UPDATE {table} t SET " + ", ".join(f"{c}=s.{c}" for c in columns.split())
                                  + f" FROM saved s WHERE s.{pk}=t.{pk}")
                    owner.execute(f"ALTER TABLE {table} ENABLE TRIGGER USER")
                    owner.execute("DROP TABLE saved")
                self.assertEqual((answer, after), ({"outcome": "UNKNOWN"}, before))
        with self.appointed(row["id"]):
            self.assertEqual(self.verify(row["id"])["outcome"], "VERIFIED")
        # A refused reader learns nothing about a damaged record either.
        self.assertEqual(self.verify(row["id"]), {"outcome": "DENY"})

    def test_a_reader_without_a_scope_for_the_record_learns_nothing(self):
        self.opened()
        [row] = self.evidence_of("case.create")
        self.sql("UPDATE identity_membership SET role='REVIEWER' WHERE user_id=%s", self.a)
        refused = {"outcome": "DENY"}
        self.assertEqual(self.verify(row["id"]), refused)  # An Admin Grant and the Reviewer role, together.
        missing = uuid4()
        with self.appointed(missing):
            self.assertEqual(self.verify(missing), refused)
            self.assertEqual(self.verify(row["id"]), refused)  # A scope for another record.
        with self.appointed(row["id"], self.other_org):
            self.assertEqual(self.verify(row["id"], self.other_org), refused)
        ended = iter([readers.ReaderScope(row["id"], UUID(self.org), evidence.PURPOSE), None])
        with self.appointed(row["id"]), mock.patch.object(readers, "current_scope", lambda *_: next(ended)):
            self.assertEqual(self.verify(row["id"]), refused)

    def test_the_database_keeps_the_history(self):
        self.opened()
        allowed = {"rightsversion": {"INSERT"}, "authorizationevidence": {"INSERT"}, "refusalsignal": {"INSERT"}}
        with self.owner() as owner:
            for table in (*VERSIONS, "authorizationevidence", "refusalsignal", "auditdecisionrecord", "committedintent"):
                held = {right for right in ("INSERT", "UPDATE", "DELETE", "TRUNCATE") if owner.execute(
                    "SELECT has_table_privilege(%s, %s, %s)", [self.RUNTIME, f"identity_{table}", right]).fetchone()[0]}
                self.assertEqual(held, allowed.get(table, {"INSERT"} if table in self.TABLES else set()), table)
        for table in (*VERSIONS, "authorizationevidence"):
            with self.owner() as owner, self.subTest(table=table):
                for statement in (f"UPDATE identity_{table} SET id=id", f"DELETE FROM identity_{table}"):
                    with self.assertRaisesRegex(Exception, "append-only"):
                        owner.execute(statement)

    def test_every_change_of_a_membership_is_kept_in_order(self):
        self.administered()
        states = [(row["revision"], row["role"], row["status"], row["admin_grant"]) for row in self.rows(
            "membershipversion", "membership_id=%s ORDER BY sequence", self.member_id)]
        self.assertEqual(states, [(1, "CONTRIBUTOR", "ACTIVE", False), (2, "REVIEWER", "ACTIVE", False),
                                  (2 + 1, "REVIEWER", "SUSPENDED", False)])
        [admin] = self.rows("membership", "user_id=%s", self.a)
        self.sql("UPDATE identity_admingrant SET revoked_at=clock_timestamp() WHERE membership_id=%s", admin["id"])
        self.assertEqual([row["admin_grant"] for row in self.rows(
            "membershipversion", "membership_id=%s ORDER BY sequence", admin["id"])], [False, True, False])

    def test_only_the_exact_owner_operation_can_write(self):
        self.allow_case(case_authority.CREATE)
        request = self.worker.get("/auth/session/", secure=True).wsgi_request
        before = self.facts()
        for action, owner_operation in (("case.create", "O10"), ("case.open", "O09"), ("review.requalify", "O21")):
            with self.subTest(action=action), self.assertRaises(Exception), transaction.atomic():
                evidence._record(OwnerOperation(request, action, ("DATABASE_READ",)), owner_operation, None)
        with self.assertRaises(TypeError):  # A worker has no person, and an unknown field refuses the whole record.
            AuthorizationEvidence(kind="SERVICE")
        self.assertEqual(self.facts(), before)

    def test_a_refused_try_leaves_a_signal_without_its_target(self):
        case, _ = self.opened()
        self.sql("DELETE FROM identity_refusalsignal")
        foreign = self.neighbour.get(f"{API}trade-cases/{case}", secure=True)
        self.assertEqual((foreign.status_code, foreign.json()), (404, HIDDEN_CASE))
        self.assertEqual(Client().get(API + "trade-cases", secure=True).status_code, 401)
        [known, unknown] = self.rows("refusalsignal", "true ORDER BY recorded_at")
        self.assertEqual((known["category"], known["outcome"], known["user_id"], str(known["organization_id"])),
                         ("AUTHORIZATION", "DENY", self.b, self.other_org))
        self.assertEqual((unknown["user_id"], unknown["organization_id"], unknown["membership_id"]), (None, None, None))
        self.assertNotIn(str(case), str([known, unknown]))
        self.assertEqual(set(known), {"id", "correlation_id", "recorded_at", "category", "outcome", "user_id",
                                      "organization_id", "membership_id"})
        self.sql("ALTER TABLE identity_admingrant RENAME TO hidden_grant")
        try:
            self.assertEqual(self.worker.get(f"{API}trade-cases/{case}", secure=True).status_code, 503)
        finally:
            self.sql("ALTER TABLE hidden_grant RENAME TO identity_admingrant")
        [outage] = self.rows("refusalsignal", "category='POLICY_UNAVAILABLE'")
        self.assertEqual((outage["outcome"], outage["user_id"]), ("UNKNOWN", None))

    def test_a_lost_signal_changes_nothing_and_is_counted(self):
        case, _ = self.opened()

        def refused():
            reply = self.neighbour.get(f"{API}trade-cases/{case}", secure=True)
            return reply.status_code, reply.content, sorted(item for item in reply.items() if item[0] != "Expires")

        kept, lost = refused(), refusals.lost()
        with self.broken("refusalsignal"), self.assertLogs("globiq", "ERROR") as logs:
            self.assertEqual(refused(), kept)
        self.assertEqual(refusals.lost(), lost + 1)
        self.assertNotIn("TOP-SECRET-VALUE", str(logs.output))
        with mock.patch.object(refusals, "UNKNOWN_ACTOR_LIMIT", 0), self.assertLogs("globiq", "ERROR"):
            Client().get(API + "trade-cases", secure=True)
        self.assertEqual(refusals.lost(), lost + 2)

    def test_signals_older_than_thirty_days_are_deleted_by_a_separate_process(self):
        self.sql("DELETE FROM identity_refusalsignal")
        for age in ("31 days", "29 days"):
            self.sql("INSERT INTO identity_refusalsignal (id, correlation_id, recorded_at, category, outcome) VALUES "
                     "(gen_random_uuid(), gen_random_uuid(), clock_timestamp()-%s::interval, 'AUTHORIZATION', 'DENY')", age)
        with self.assertRaises(Exception):  # The application cannot do it.
            call_command("expire_refusal_signals", stdout=StringIO())
        self.assertEqual(len(self.rows("refusalsignal")), 2)
        saved = dict(connection.settings_dict)
        connection.close()
        connection.settings_dict.update({name: connections["custody"].settings_dict[name]
                                         for name in ("USER", "PASSWORD", "OPTIONS")})
        try:
            call_command("expire_refusal_signals", stdout=StringIO())
            self.assertEqual(RefusalSignal.objects.count(), 1)
        finally:
            connection.close()
            connection.settings_dict.update(saved)


for name in [name for name in vars(TradeEffects) if name.startswith("test_")]:
    setattr(EvidenceEffects, name, None)  # They run once, in their own class.
