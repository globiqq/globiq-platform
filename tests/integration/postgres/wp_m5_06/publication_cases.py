"""Fixed fixture-only PostgreSQL guard and PG-C01 through PG-C15."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from threading import Event
from time import monotonic
import unittest
from uuid import UUID, uuid4

from django.contrib.auth import get_user_model
from django.db import DatabaseError, connection, connections, transaction
from psycopg import Error, sql

from globiq.platform.audit.intents import Intent, IntentConflict
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
from globiq.platform.audit.services import AppliedDecision, locked_receipt, record_applied
from globiq.platform.identity.membership.models import Membership, MembershipStatus, Organization, Role
from globiq.platform.identity.membership.services import Denied, locked_org, usable, users_locked
from globiq.platform.identity.models import AccountSecurity
from sign_in_fixture import enter_company_of
from wp_m2_01 import MIGRATOR, RUNNER, docker, need

A = "wp-m5-06-fixture-a"
B = "wp-m5-06-fixture-b"
ACTIVATE = "fixture_catalog_activate"
REVERT = "fixture_catalog_revert"
READ = "fixture_catalog_read"
PURPOSE = "disposable_fixture"
TABLES = ("scope", "snapshot", "candidate", "authority", "transition")


class Rejected(Exception):
    pass


class LostAcknowledgment(Exception):
    pass


def provision_identities():
    actors = {}
    org = Organization.objects.create(name="Fictional Fixture Tenant", slug="fixture-publication")
    foreign = Organization.objects.create(name="Fictional Neighbor Tenant", slug="fixture-neighbor")
    for name, tenant, status in (
        ("actor", org, MembershipStatus.ACTIVE), ("peer", org, MembershipStatus.ACTIVE),
        ("inactive", org, MembershipStatus.SUSPENDED), ("foreign", foreign, MembershipStatus.ACTIVE),
    ):
        user = get_user_model().objects.create_user(username=f"fictional-m506-{name}")
        AccountSecurity.objects.create(user=user)
        member = Membership.objects.create(user=user, organization=tenant, status=status, role=Role.CONTRIBUTOR)
        actors[name] = (user.pk, member.pk, tenant.pk)
    return actors


def canonical(data):
    return (json.dumps(data, indent=2, ensure_ascii=True, sort_keys=True, allow_nan=False) + "\n").encode()


def digest(raw):
    return sha256(raw).hexdigest()


def execute(query, params=()):
    with connection.cursor() as cursor:
        cursor.execute(query, params)
        return cursor.fetchone() if cursor.description else cursor.rowcount


def validate_snapshot(body, scope):
    if UUID(body["scope_id"]) != scope:
        raise Rejected("scope")
    if body["market"] != {"key": "wp-m5-06-fictional-market", "mapping_status": "FIXTURE_ONLY_ACCEPTED",
                           "country_iso2": None}:
        raise Rejected("geography")
    if body["provenance"] != {"dataset_kind": "MANUALLY_AUTHORED_SYNTHETIC_FIXTURE",
                              "source_owner": "Globiq", "trade_derivation_status": "NOT_PERFORMED",
                              "derivation_source": None}:
        raise Rejected("provenance")
    supplier, product, association, listing = (body[name] for name in ("supplier", "product", "association", "listing"))
    if (not all(item["is_synthetic"] is True for item in (body, supplier, product, listing))
            or supplier["verification_status"] != "not_verified"
            or listing["goods_origin_country"] is not None or listing["origin_data_status"] != "UNKNOWN"
            or listing["commercial_claim"] != "FICTIONAL_TEST_SCENARIO"):
        raise Rejected("claims")
    if (association["eligible"] is not True or association["id"] != listing["association_id"]
            or supplier["id"] != association["supplier_id"] or supplier["id"] != listing["supplier_id"]
            or product["id"] != association["product_id"] or product["id"] != listing["product_id"]):
        raise Rejected("association")
    if (listing["price"] != {"amount": "10.00", "currency": "USD", "basis_quantity": "1.00", "basis_unit": "TEST_UNIT"}
            or (listing["stock"], listing["status"]) not in {("0.00", "out_of_stock"), ("1.00", "active")}):
        raise Rejected("commercial")


def lock_scope(actor, scope):
    user = users_locked(actor)[actor]
    if not usable(user):
        raise Rejected("identity")
    enter_company_of(actor)
    member = Membership.objects.filter(user_id=actor, status=MembershipStatus.ACTIVE, role=Role.CONTRIBUTOR).first()
    if member is None:
        raise Rejected("membership")
    locked_org(member.organization_id)
    member.refresh_from_db()
    if member.status != MembershipStatus.ACTIVE or member.role != Role.CONTRIBUTOR:
        raise Rejected("membership")
    row = execute("""SELECT revision, target, digest FROM wp_m5_06.scope
                     WHERE id=%s AND organization=%s FOR UPDATE""", (scope, member.organization_id))
    if row is None:
        raise Rejected("scope")
    return member, row


def authority(actor, member, scope, operation):
    # Authority/candidate mutation triggers take the same scope row lock.
    row = execute("""SELECT revision FROM wp_m5_06.authority
        WHERE scope_id=%s AND actor=%s AND membership=%s AND organization=%s
          AND operation=%s AND purpose=%s AND NOT revoked
          AND effective <= clock_timestamp() AND expires > clock_timestamp()""",
        (scope, actor, member.pk, member.organization_id, operation, PURPOSE))
    if row is None:
        raise Rejected("rights")
    return row[0]


def qualified_snapshot(scope, target, expected_digest):
    row = execute("SELECT body FROM wp_m5_06.snapshot WHERE scope_id=%s AND id=%s AND digest=%s",
                  (scope, target, expected_digest))
    if row is None or digest(bytes(row[0])) != expected_digest:
        raise Rejected("digest")
    return bytes(row[0])


def history(scope, target, expected_digest, revision=None, effect=None):
    row = execute("""SELECT t.id FROM wp_m5_06.transition AS t
         JOIN proof.identity_committedintent AS i ON i.effect_id = t.id
         JOIN proof.identity_auditdecisionrecord AS a ON a.id = i.audit_id
           AND a.resource_id = t.scope_id AND a.after_revision = t.after_revision
           AND a.before_revision = t.before_revision AND a.actor_id = i.actor_id
           AND a.operation IN ('fixture_catalog_activate', 'fixture_catalog_revert')
         WHERE t.scope_id=%s AND t.after_target=%s AND t.after_digest=%s
           AND (%s::bigint IS NULL OR t.after_revision=%s)
           AND (%s::uuid IS NULL OR t.id=%s)
         LIMIT 1""", (scope, target, expected_digest, revision, revision, effect, effect))
    if row is None:
        raise Rejected("history")
    return row[0]


def command(*, actor, scope, key, revision, candidate_revision, raw, expected_digest, operation=ACTIVATE):
    if operation not in (ACTIVATE, REVERT):
        raise Rejected("operation")
    body = json.loads(raw)
    with transaction.atomic(durable=True):
        member, (current, old_target, old_digest) = lock_scope(actor, scope)
        authority(actor, member, scope, operation)
        authority(actor, member, scope, READ)
        validate_snapshot(body, scope)
        target = UUID(body["snapshot_id"])
        if digest(raw) != expected_digest or qualified_snapshot(scope, target, expected_digest) != raw:
            raise Rejected("digest")
        words = tuple(int(expected_digest[i:i + 8], 16) for i in range(0, 64, 8))
        intent = Intent.bind(key=key, actor_id=actor, membership_id=member.pk,
                             organization_id=member.organization_id, operation=operation, purpose=PURPOSE,
                             resource_id=scope, resource_revision=revision, schema_version=1,
                             fields=(target, candidate_revision, *words))
        receipt = locked_receipt(intent)
        if receipt is not None:
            history(scope, target, expected_digest, revision + 1, receipt.effect_id)
            authority(actor, member, scope, operation)
            authority(actor, member, scope, READ)
            return "replay", receipt.effect_id
        if current != revision:
            raise Rejected("revision")
        candidate = execute("SELECT revision FROM wp_m5_06.candidate WHERE scope_id=%s AND target=%s AND digest=%s",
                            (scope, target, expected_digest))
        if candidate != (candidate_revision,):
            raise Rejected("candidate")
        if operation == REVERT:
            history(scope, target, expected_digest)
        policy_revision = authority(actor, member, scope, operation)
        authority(actor, member, scope, READ)
        effect = uuid4()
        if execute("""UPDATE wp_m5_06.scope SET target=%s, digest=%s, revision=revision+1
                      WHERE id=%s AND revision=%s""", (target, expected_digest, scope, revision)) != 1:
            raise Rejected("revision")
        execute("INSERT INTO wp_m5_06.transition VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
                (effect, scope, revision, old_target, old_digest, revision+1, target, expected_digest))
        record_applied(intent, AppliedDecision(uuid4(), member.revision, policy_revision, revision+1, effect))
    return "applied", effect


def read_current(actor, scope, cached_revision=None):
    with transaction.atomic(durable=True):
        member, (revision, target, expected_digest) = lock_scope(actor, scope)
        authority(actor, member, scope, READ)
        if target is None or (cached_revision is not None and cached_revision != revision):
            raise Rejected("revision")
        qualified_snapshot(scope, target, expected_digest)
        authority(actor, member, scope, READ)
        return revision, target



class PublicationCases(unittest.TestCase):
    def setUp(self):
        self.actor, self.membership, self.org = self.actors["actor"]
        self.scope = UUID(json.loads(self.inputs[A])["scope_id"])
        self.other_scope = UUID(json.loads(self.inputs["wp-m5-06-neg-foreign-scope"])["mutation"]["value"])
        self.owner = self.cluster.connect(MIGRATOR)
        self.addCleanup(self.owner.close)
        with self.owner.transaction():
            self.owner.execute("TRUNCATE " + ", ".join("wp_m5_06." + table for table in TABLES))
            self.owner.execute("INSERT INTO wp_m5_06.scope(id, organization) VALUES (%s,%s),(%s,%s)",
                               (self.scope, self.org, self.other_scope, self.actors["foreign"][2]))
            for name in (A, B):
                raw = self.inputs[name]
                target = UUID(json.loads(raw)["snapshot_id"])
                self.owner.execute("INSERT INTO wp_m5_06.snapshot VALUES (%s,%s,%s,%s)",
                                   (self.scope, target, digest(raw), raw))
                self.owner.execute("INSERT INTO wp_m5_06.candidate VALUES (%s,%s,%s,1)",
                                   (self.scope, target, digest(raw)))
            for operation in (ACTIVATE, REVERT, READ):
                self.owner.execute("""INSERT INTO wp_m5_06.authority
                    VALUES (%s,%s,%s,%s,%s,%s,1,clock_timestamp()-interval '1 hour',
                            clock_timestamp()+interval '1 hour',false)""",
                    (self.scope, self.actor, self.membership, self.org, operation, PURPOSE))

    def request(self, name=A, **changes):
        raw = self.inputs[name]
        return {"actor": self.actor, "scope": self.scope, "key": str(uuid4()), "revision": 1,
                "candidate_revision": 1, "raw": raw, "expected_digest": digest(raw), **changes}

    def state(self):
        tables = [f"wp_m5_06.{name}" for name in TABLES] + [
            "proof.identity_auditdecisionrecord", "proof.identity_committedintent",
        ]
        return tuple(self.owner.execute(f"SELECT * FROM {table} ORDER BY 1,2").fetchall() for table in tables)

    def pointer(self):
        return self.owner.execute("SELECT revision,target,digest FROM wp_m5_06.scope WHERE id=%s",
                                  (self.scope,)).fetchone()

    def reject(self, reason, request=None, *, error=Rejected, apply=command):
        before = self.state()
        with self.assertRaisesRegex(error, reason):
            apply(**request)
        self.assertEqual(self.state(), before)
        print(f"{self._testMethodName}: denied {reason}; committed state unchanged", flush=True)

    def assert_effect(self, result, revision, name, previous, operation=ACTIVATE):
        status, effect = result
        self.assertEqual(status, "applied")
        raw = self.inputs[name]
        self.assertEqual(self.pointer(), (revision, UUID(json.loads(raw)["snapshot_id"]), digest(raw)))
        record = AuditDecisionRecord.objects.get(committedintent__effect_id=effect)
        self.assertEqual(
            (record.actor_id, record.membership_id, record.organization_id, record.resource_id,
             record.membership_revision, record.policy_revision, record.before_revision,
             record.after_revision, record.operation, record.decision),
            (self.actor, self.membership, self.org, self.scope, 1, 1, revision - 1, revision, operation, "APPLIED"),
        )
        intents = CommittedIntent.objects.filter(effect_id=effect)
        self.assertEqual(intents.count(), 1)
        self.assertEqual(self.owner.execute("SELECT count(*) FROM wp_m5_06.transition WHERE id=%s", (effect,)).fetchone(), (1,))
        after = self.state()
        for idx in (4, 5, 6):
            self.assertEqual(len(after[idx]), len(previous[idx]) + 1)
        self.assertEqual(after[1:4], previous[1:4])
        self.assertEqual(self.owner.execute(
            "SELECT revision,target,digest FROM wp_m5_06.scope WHERE id=%s", (self.other_scope,)).fetchone(),
            (1, None, None))
        print(json.dumps({"actor": self.actor, "membership_revision": 1, "scope": str(self.scope),
                          "rights_revision": 1, "pointer_revision": revision, "audit": 1, "receipt": 1}))

    def test_c01(self):
        before = self.state()
        self.assert_effect(command(**self.request()), 2, A, before)
        before = self.state()
        self.assert_effect(command(**self.request(B, revision=2)), 3, B, before)

    def test_c02(self):
        request = self.request()
        _, effect = command(**request)
        command(**self.request(B, revision=2))
        before = self.state()
        self.assertEqual(command(**request), ("replay", effect))
        self.assertEqual(self.state(), before)

    def test_c03(self):
        command(**self.request())
        command(**self.request(B, revision=2))
        before = self.state()
        self.assert_effect(command(**self.request(revision=3, operation=REVERT)), 4, A, before, REVERT)
        after = self.state()
        self.assertTrue(set(before[4]).issubset(after[4]))
        for table in ("snapshot", "transition"):
            for verb in ("UPDATE", "DELETE", "TRUNCATE"):
                statement = {"UPDATE": f"UPDATE {table} SET scope_id=scope_id",
                             "DELETE": f"DELETE FROM {table}", "TRUNCATE": f"TRUNCATE {table}"}[verb]
                with self.cluster.connect(RUNNER) as db:
                    with self.assertRaises(Error) as denied:
                        db.execute("SET search_path TO wp_m5_06, pg_catalog")
                        db.execute(statement)
                self.assertEqual(denied.exception.sqlstate, "42501")
                self.assertEqual(self.state(), after)
                print(f"immutable {table} {verb}: 42501")

    def test_c04(self):
        request = self.request()
        command(**request)
        delta = json.loads(self.inputs["wp-m5-06-neg-missing-rights"])["mutation"]
        self.assertEqual(delta, {"op": "omit", "path": "/rights", "target": "test_setup"})
        self.owner.execute("DELETE FROM wp_m5_06.authority WHERE operation=%s", (ACTIVATE,))
        self.reject("rights", self.request(B, revision=2))
        self.reject("rights", request)
        self.owner.execute("""INSERT INTO wp_m5_06.authority
            VALUES (%s,%s,%s,%s,%s,%s,2,clock_timestamp()-interval '2 hours',
                    clock_timestamp()-interval '1 hour',false)""",
            (self.scope, self.actor, self.membership, self.org, ACTIVATE, PURPOSE))
        self.reject("rights", self.request(B, revision=2))
        self.reject("rights", request)
        self.owner.execute("""UPDATE wp_m5_06.authority SET revision=3,
            expires=clock_timestamp()+interval '1 hour', revoked=true WHERE operation=%s""", (ACTIVATE,))
        self.reject("rights", self.request(B, revision=2))
        self.reject("rights", request)

    def mutation(self, name):
        fixture = json.loads(self.inputs["wp-m5-06-neg-" + name])
        changed = json.loads(self.inputs[fixture["base_fixture_id"]])
        keys = fixture["mutation"]["path"].strip("/").split("/")
        node = changed
        for key in keys[:-1]:
            node = node[key]
        node[keys[-1]] = fixture["mutation"]["value"]
        return canonical(changed)

    def test_c05(self):
        self.reject("rights", self.request(actor=self.actors["peer"][0]))
        self.reject("membership", self.request(actor=self.actors["inactive"][0]))
        self.reject("scope", self.request(actor=self.actors["foreign"][0]))
        self.reject("scope", self.request(scope=self.other_scope))
        self.reject("scope", self.request(raw=self.mutation("foreign-scope")))

    def test_c06(self):
        self.owner.execute("UPDATE wp_m5_06.candidate SET revision=2")
        self.reject("candidate", self.request())
        self.owner.execute("DELETE FROM wp_m5_06.candidate")
        self.reject("candidate", self.request(candidate_revision=2))

    def test_c07(self):
        self.reject("digest", self.request(expected_digest=digest(self.inputs[B])))
        request = self.request()
        command(**request)
        self.reject("Intent does not match", self.request(B, key=request["key"]), error=IntentConflict)
        self.reject("Intent does not match", self.request(key=request["key"], candidate_revision=2), error=IntentConflict)
        self.reject("scope", self.request(key=request["key"], scope=self.other_scope))

    def worker(self, pending, request):
        try:
            pid = execute("SELECT pg_backend_pid()")[0]
            pending.append(pid)
            try:
                return command(**request)
            except Rejected as error:
                return ("denied", str(error))
        finally:
            connections.close_all()

    def wait_blocked(self, pending, blocker):
        deadline = monotonic() + 4
        while monotonic() < deadline:
            if pending and blocker in self.owner.execute(
                    "SELECT pg_blocking_pids(%s)", (pending[0],)).fetchone()[0]:
                print(f"observed PostgreSQL lock wait {pending[0]} blocked by {blocker}", flush=True)
                return
            Event().wait(0.02)
        self.fail("Required PostgreSQL lock wait was not observed")

    def race(self, first, second):
        pids = ([], [])
        with ThreadPoolExecutor(2) as workers:
            with self.owner.transaction():
                self.owner.execute("SELECT id FROM wp_m5_06.scope WHERE id=%s FOR UPDATE", (self.scope,))
                f1 = workers.submit(self.worker, pids[0], first)
                self.wait_blocked(pids[0], self.owner.info.backend_pid)
                f2 = workers.submit(self.worker, pids[1], second)
                self.wait_blocked(pids[1], pids[0][0])
            return f1.result(timeout=12), f2.result(timeout=12)

    def test_c08(self):
        self.reject("revision", self.request(revision=2))
        before = self.state()
        first, second = self.race(self.request(), self.request(B))
        self.assert_effect(first, 2, A, before)
        self.assertEqual(second, ("denied", "revision"))
        request = self.request(B, revision=2)
        before = self.state()
        first, second = self.race(request, request)
        self.assert_effect(first, 3, B, before)
        self.assertEqual(second, ("replay", first[1]))

    def test_c09(self):
        request = self.request()
        with ThreadPoolExecutor(1) as workers:
            pending = []
            with self.owner.transaction():
                self.owner.execute("UPDATE wp_m5_06.authority SET revoked=true, revision=revision+1 WHERE operation=%s",
                                   (ACTIVATE,))
                before = self.state()
                waiter = workers.submit(self.worker, pending, request)
                self.wait_blocked(pending, self.owner.info.backend_pid)
            self.assertEqual(waiter.result(timeout=12), ("denied", "rights"))
            self.assertEqual(self.state(), before)
        self.owner.execute("UPDATE wp_m5_06.authority SET revoked=false WHERE operation=%s", (ACTIVATE,))

        def revoke_read(pending):
            with self.cluster.connect(MIGRATOR) as db:
                pending.append(db.info.backend_pid)
                db.execute("UPDATE wp_m5_06.authority SET revoked=true, revision=revision+1 WHERE operation=%s",
                           (READ,))

        self.owner.execute("""
            CREATE FUNCTION wp_m5_06.pause_transition() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN
                PERFORM pg_advisory_xact_lock(50609);
                RETURN NEW;
            END; $$;
            CREATE TRIGGER pause_transition BEFORE INSERT ON wp_m5_06.transition
            FOR EACH ROW EXECUTE FUNCTION wp_m5_06.pause_transition();
        """)
        try:
            pending, revoker = [], []
            with ThreadPoolExecutor(2) as workers:
                with self.owner.transaction():
                    self.owner.execute("SELECT pg_advisory_xact_lock(50609)")
                    activation = workers.submit(self.worker, pending, request)
                    self.wait_blocked(pending, self.owner.info.backend_pid)
                    revocation = workers.submit(revoke_read, revoker)
                    self.wait_blocked(revoker, pending[0])
                self.assertEqual(activation.result(timeout=12)[0], "applied")
                revocation.result(timeout=12)
            self.assertEqual(self.pointer()[0], 2)
            self.reject("rights", request)
        finally:
            self.owner.execute("DROP TRIGGER pause_transition ON wp_m5_06.transition")
            self.owner.execute("DROP FUNCTION wp_m5_06.pause_transition()")

        self.owner.execute("UPDATE wp_m5_06.authority SET revoked=false WHERE operation=%s", (READ,))
        with ThreadPoolExecutor(1) as workers:
            pending = []
            with self.owner.transaction():
                self.owner.execute("UPDATE wp_m5_06.authority SET revoked=true, revision=revision+1 WHERE operation=%s",
                                   (READ,))
                before = self.state()
                waiter = workers.submit(self.worker, pending, request)
                self.wait_blocked(pending, self.owner.info.backend_pid)
            self.assertEqual(waiter.result(timeout=12), ("denied", "rights"))
            self.assertEqual(self.state(), before)

    def test_c10(self):
        for name, reason in (("unresolved-geography", "geography"), ("invalid-provenance", "provenance"),
                             ("false-commercial-claim", "claims")):
            self.reject(reason, self.request(raw=self.mutation(name)))
        original = json.loads(self.inputs[A])
        controls = [
            ("association", "supplier_id", str(uuid4()), "association"),
            ("association", "product_id", str(uuid4()), "association"),
            ("association", "eligible", False, "association"),
            ("supplier", "verification_status", "verified", "claims"),
            ("listing", "goods_origin_country", "US", "claims"),
            ("listing", "stock", "0.000", "commercial"),
        ]
        for table, field, value, reason in controls:
            changed = deepcopy(original)
            changed[table][field] = value
            self.reject(reason, self.request(raw=canonical(changed)))
        for field, value in (("amount", "10.000"), ("currency", "EUR"),
                             ("basis_quantity", "2.00"), ("basis_unit", "KG")):
            changed = deepcopy(original)
            changed["listing"]["price"][field] = value
            self.reject("commercial", self.request(raw=canonical(changed)))
        before = self.state()
        with self.assertRaises(Error) as mismatched_fk:
            self.owner.execute("INSERT INTO wp_m5_06.candidate VALUES (%s,%s,%s,1)",
                               (self.other_scope, UUID(original["snapshot_id"]), digest(self.inputs[A])))
        self.assertEqual(mismatched_fk.exception.sqlstate, "23503")
        self.assertEqual(self.state(), before)
        print("foreign snapshot reference: 23503")

    def test_c11(self):
        command(**self.request())
        for table in ("wp_m5_06.transition", "proof.identity_auditdecisionrecord", "proof.identity_committedintent"):
            target = sql.Identifier(*table.split("."))
            self.owner.execute(sql.SQL("ALTER TABLE {} ADD CONSTRAINT fixture_fail CHECK (false) NOT VALID").format(target))
            try:
                before = self.state()
                with self.assertRaises(DatabaseError) as failure:
                    command(**self.request(B, revision=2))
                underlying = failure.exception.__cause__
                self.assertEqual((underlying.sqlstate, underlying.diag.constraint_name), ("23514", "fixture_fail"))
                self.assertEqual(self.state(), before)
                print(f"injected {table}: 23514, pointer, transition, audit and receipt rolled back")
            finally:
                self.owner.execute(sql.SQL("ALTER TABLE {} DROP CONSTRAINT fixture_fail").format(target))

    def test_c12(self):
        def drop_response(request):
            command(**request)
            raise LostAcknowledgment

        request = self.request()
        with self.assertRaises(LostAcknowledgment):
            drop_response(request)
        before = self.state()
        effect = self.owner.execute("SELECT id FROM wp_m5_06.transition").fetchone()[0]
        self.assertEqual(command(**request), ("replay", effect))
        self.assertEqual(self.state(), before)

    def test_c13(self):
        command(**self.request())
        revision, _ = read_current(self.actor, self.scope)
        command(**self.request(B, revision=2))
        self.reject("revision", {"actor": self.actor, "scope": self.scope, "cached_revision": revision},
                    apply=read_current)
        self.assertEqual(read_current(self.actor, self.scope), (3, self.pointer()[1]))
        self.owner.execute("UPDATE wp_m5_06.authority SET revoked=true, revision=revision+1 WHERE operation=%s", (READ,))
        self.reject("rights", {"actor": self.actor, "scope": self.scope}, apply=read_current)

    def test_c14(self):
        request = self.request()
        command(**request)
        command(**self.request(B, revision=2))
        # Only the disposable custodian can simulate a damaged history.
        self.owner.execute("DELETE FROM wp_m5_06.transition WHERE after_revision=2")
        self.reject("history", self.request(revision=3, operation=REVERT))
        self.reject("history", request)

    def test_c15(self):
        from os import environ

        run_id = f"{environ['GITHUB_RUN_ID']}_{environ['GITHUB_RUN_ATTEMPT']}"
        for probe in ("success", "work", "cleanup"):
            process = subprocess.run([sys.executable, str(Path(__file__).with_name("run.py")),
                                      "--run-id", run_id, "--probe", probe],
                                     capture_output=True, text=True, timeout=140)
            print(process.stdout, end="", flush=True)
            self.assertEqual(process.returncode, int(probe != "success"))
            self.assertIn(f"probe {probe}: run-owned resources removed", process.stdout)
