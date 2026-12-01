"""Real PostgreSQL tests. Qualified test facts never enter the live O35 trust source."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import UTC, timedelta
import json
from threading import Event
import unittest
from uuid import UUID, uuid4

from django.core.signing import Signer
from django.db import DatabaseError, IntegrityError, connection, connections, transaction
from django.test import Client
from django.utils import timezone
from django.utils.crypto import constant_time_compare

from globiq.capabilities.trade_execution.cases.models import TradeCase
from globiq.capabilities.trade_execution.documents import provenance
from globiq.capabilities.trade_execution.documents.staging import FIXTURES
from globiq.platform.audit.intents import Intent, IntentConflict
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
from globiq.platform.audit.services import AppliedDecision, locked_receipt, record_applied
from globiq.platform.authorization import case_authority, provenance_authority
from globiq.platform.decision_qualification import services
from globiq.platform.decision_qualification.models import FIXTURE_ORIGIN, FIXTURE_PURPOSE, RelianceFact
from globiq.platform.decision_qualification.services import Outcome, Revisions
from globiq.platform.identity.membership.models import Membership
from globiq.platform.identity.membership.services import Denied
from globiq.platform.identity.services import revoke_all
from source_cases import SourceCases

ISSUER = "wp-m3-11-disposable-ci-writer"
EVIDENCE = UUID("077ab286-50f8-4471-88e5-5ade27063b53")
POLICY = 1


class RelianceCases(unittest.TestCase):
    def setUp(self):
        self.source = SourceCases()
        self.source.bind(self.fixtures[self._testMethodName])
        self.version = self.source.make_version()
        self.case_read(self.version)
        self.request = self.source.request("reviewer")

    def case_read(self, version):
        with self.source.intake.custodian(case_authority.CUSTODIAN):
            case_authority.provision(
                organization_id=version.organization_id, action=case_authority.READ, recipient_id=None,
                case_id=version.case_id, expires_at=timezone.now() + timedelta(minutes=15), using="custody",
            )

    def inputs(self, version=None, **overrides):
        return self.source.args(version or self.version, **overrides)

    def expected(self, version=None):
        return Revisions((version or self.version).number, 1, 1, POLICY)

    def live(self, *, version=None, request=None, expected=None, **overrides):
        with transaction.atomic(durable=True):
            return services.evaluate(
                request or self.request, expected=expected or self.expected(version), **self.inputs(version, **overrides),
            )

    @contextmanager
    def writer(self):
        # Use a thread-local default connection for BE-M12's transaction. The
        # runner already verified the disposable target and the migrator login.
        db = connections["default"]
        original = db.settings_dict
        db.close()
        db.settings_dict = dict(connections["custody"].settings_dict)
        try:
            with transaction.atomic(durable=True):
                with db.cursor() as cursor:
                    cursor.execute("SELECT current_database(), current_setting('server_version_num')")
                    self.assertEqual(cursor.fetchone(), (self.cluster.name, "170011"))
                    self.assertEqual(self.writer_role, "globiq_reliance_fixture_writer")
                    cursor.execute("SET LOCAL ROLE globiq_reliance_fixture_writer")
                yield db
        finally:
            db.close()
            db.settings_dict = original

    def sig(self, fact):
        payload = [
            str(fact.pk), str(fact.organization_id), str(fact.case_id), str(fact.document_id), str(fact.version_id),
            fact.origin, fact.purpose, fact.issuer, str(fact.evidence_ref), fact.kind, fact.complete, fact.digest,
            fact.version_number, fact.provenance_revision, fact.dependency_revision, fact.policy_revision, fact.revision,
            fact.effective_at.astimezone(UTC).isoformat(), fact.expires_at.astimezone(UTC).isoformat(),
        ]
        return Signer(key=self.signing_key, salt="globiq.reliance.fixture.v1", fallback_keys=[]).signature(
            json.dumps(payload, separators=(",", ":")),
        )

    def write(self, *, kind="CLEAR", complete=True, version=None, expected=0, key=None, expires=None):
        """Exercise signed technical fact append, audit and receipt as one database effect."""
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_user")
            if cursor.fetchone()[0] != self.writer_role:
                raise Denied
        scope = services._locked_scope(self.request, **self.inputs(version))
        fixture = FIXTURES.get(scope.version.fixture_id)
        if fixture is None or fixture.digest != scope.version.digest:
            raise Denied
        if kind not in ("CLEAR", "HOLD", "REVOKED") or (kind != "CLEAR" and complete):
            raise Denied
        intent = Intent.bind(
            key=key or str(uuid4()), actor_id=scope.actor_id, membership_id=scope.membership_id,
            organization_id=scope.version.organization_id, operation="append_test_reliance_fact",
            purpose="synthetic_o35_test_only", resource_id=scope.version.pk, resource_revision=expected or 1,
            schema_version=1,
            fields=(expected, ("CLEAR", "HOLD", "REVOKED").index(kind), complete, scope.revisions.version,
                    scope.revisions.provenance, scope.revisions.dependency, scope.revisions.policy,
                    None if expires is None else int(expires.timestamp() * 1_000_000), EVIDENCE),
        )
        receipt = locked_receipt(intent)
        facts = RelianceFact.objects.filter(**scope.selectors())
        if receipt is not None:
            prior = facts.get(pk=receipt.effect_id, revision=expected + 1)
            self.assertTrue(constant_time_compare(prior.signature, self.sig(prior)))
            return prior.pk
        latest = facts.order_by("-revision").first()
        if (latest.revision if latest is not None else 0) != expected:
            raise IntentConflict("Stale reference revision")
        now = timezone.now()
        fact = RelianceFact(
            **scope.selectors(), origin=FIXTURE_ORIGIN, purpose=FIXTURE_PURPOSE, issuer=ISSUER, evidence_ref=EVIDENCE,
            kind=kind, complete=complete, digest=scope.version.digest, version_number=scope.revisions.version,
            provenance_revision=scope.revisions.provenance, dependency_revision=scope.revisions.dependency,
            policy_revision=scope.revisions.policy, revision=expected + 1, effective_at=now,
            expires_at=expires or now + timedelta(minutes=15),
        )
        fact.signature = self.sig(fact)
        fact.save(force_insert=True)
        record_applied(intent, AppliedDecision(
            uuid4(), scope.membership_revision, scope.revisions.policy, fact.revision, fact.pk,
        ))
        return fact.pk

    def append(self, **options):
        with self.writer():
            return self.write(**options)

    def technical(self, *, version=None, now=None):
        """Exercise the shared evaluator through a disposable-only qualified source."""
        scope = services._locked_scope(self.request, **self.inputs(version))
        facts = tuple(RelianceFact.objects.filter(**scope.selectors()).order_by("revision"))
        for fact in facts:
            if ((fact.origin, fact.purpose, fact.issuer, fact.evidence_ref)
                    != (FIXTURE_ORIGIN, FIXTURE_PURPOSE, ISSUER, EVIDENCE)
                    or not constant_time_compare(fact.signature, self.sig(fact))):
                return services.Decision(Outcome.UNKNOWN, "test_evidence_unqualified")
        return services._evaluate_qualified(scope, facts, now or timezone.now())

    def test_runtime_defaults_unknown_and_never_consumes_technical_facts(self):
        self.assertEqual(services.evaluate(self.request, expected=self.expected(), **self.inputs()).reason,
                         "transaction_required")
        default = self.live()
        self.assertEqual(default.outcome, Outcome.UNKNOWN)
        self.append()
        with self.writer():
            self.assertEqual(self.technical().outcome, Outcome.VERIFIED_NO_HOLD)
            # Simulate an application with SELECT access to technical facts.
            self.assertEqual(services.evaluate(self.request, expected=self.expected(), **self.inputs()), default)
        self.assertEqual(self.live(), default)
        for statement in (
            "SELECT * FROM identity_reliancefact",
            "INSERT INTO identity_reliancefact SELECT * FROM identity_reliancefact WHERE false",
            "SET ROLE globiq_reliance_fixture_writer",
        ):
            with self.assertRaises(DatabaseError) as denied:
                with transaction.atomic(), connection.cursor() as cursor:
                    cursor.execute(statement)
            self.assertEqual(denied.exception.__cause__.sqlstate, "42501")
        print("Live guard UNKNOWN even with readable signed fixture; runtime SELECT/INSERT/SET ROLE denied 42501",
              flush=True)

    def test_hold_overrides_clear_and_does_not_spread_or_expire_into_clearance(self):
        self.append()
        self.append(kind="HOLD", complete=False, expected=1)
        self.append(expected=2)
        second = self.source.make_version("IV-02", document=self.version.document_id)
        sibling = self.source.make_version("PV-01", case=self.source.sibling)
        self.case_read(sibling)
        self.append(version=sibling)
        with self.writer():
            self.assertEqual(self.technical().outcome, Outcome.HELD)
            self.assertEqual(self.technical(version=second).outcome, Outcome.UNKNOWN)
            self.assertEqual(self.technical(version=sibling).outcome, Outcome.VERIFIED_NO_HOLD)
            self.assertEqual(self.technical(now=timezone.now() + timedelta(minutes=16)).outcome, Outcome.UNKNOWN)
            self.assertEqual(list(RelianceFact.objects.filter(version_id=self.version.pk).order_by("revision")
                                  .values_list("kind", flat=True)), ["CLEAR", "HOLD", "CLEAR"])

    def test_missing_incomplete_expired_revoked_and_forged_coverage_are_unknown(self):
        with self.writer():
            self.assertEqual(self.technical().outcome, Outcome.UNKNOWN)
        self.append(complete=False)
        with self.writer():
            self.assertEqual(self.technical().outcome, Outcome.UNKNOWN)
        expiry = timezone.now() + timedelta(minutes=2)
        self.append(expected=1, expires=expiry)
        with self.writer():
            self.assertEqual(self.technical().outcome, Outcome.VERIFIED_NO_HOLD)
            self.assertEqual(self.technical(now=expiry).outcome, Outcome.UNKNOWN)
        self.append(kind="REVOKED", complete=False, expected=2)
        with self.writer():
            self.assertEqual(self.technical().outcome, Outcome.UNKNOWN)
            fact = RelianceFact.objects.get(version_id=self.version.pk, revision=3)
            fact.pk, fact.revision, fact.kind, fact.complete = uuid4(), 4, "CLEAR", True
            fact.save(force_insert=True)
            self.assertEqual(self.technical().reason, "test_evidence_unqualified")

    def test_provenance_and_dependency_revisions_invalidate_prior_clearance(self):
        self.append()
        with self.writer():
            self.assertEqual(self.technical().outcome, Outcome.VERIFIED_NO_HOLD)
        with self.source.intake.custodian(provenance_authority.CUSTODIAN):
            provenance_authority.provision(
                **self.source.grant_args(self.version), action=provenance_authority.SUBMIT, using="custody",
            )
        provenance.submit(
            self.source.request(), **self.inputs(), preparer_membership_id=self.source.actors["reviewer"].pk,
            expected_revision=1, key=str(uuid4()),
        )
        with self.writer():
            self.assertEqual(self.technical().outcome, Outcome.UNKNOWN)
            self.assertFalse(RelianceFact.objects.filter(version_id=self.version.pk, kind="HOLD").exists())
        self.append(expected=1)
        with self.writer():
            self.assertEqual(self.technical().outcome, Outcome.VERIFIED_NO_HOLD)
        TradeCase.objects.using("custody").filter(pk=self.version.case_id).update(revision=2)
        with self.writer():
            self.assertEqual(self.technical().outcome, Outcome.UNKNOWN)
        self.assertEqual(self.live(expected=Revisions(1, 2, 2, 2)).reason, "revision_unverified")

    def test_scope_and_actor_fail_closed_without_leaking_foreign_references(self):
        foreign = self.source.make_version(case=self.source.foreign, actor="foreign")
        self.append()
        for version, overrides in ((foreign, {}), (self.version, {"case_id": self.source.sibling.pk}),
                                   (self.version, {"version_id": uuid4()}), (self.version, {"document_id": uuid4()})):
            result = self.live(version=version, **overrides)
            self.assertEqual((result.outcome, result.reason, result.revision),
                             (Outcome.UNKNOWN, "scope_unavailable", None))
        anonymous = Client().get("/auth/session/", secure=True).wsgi_request
        for request in (anonymous, self.source.request("admin"), self.source.request(), self.source.request("viewer")):
            self.assertEqual(self.live(request=request).reason, "scope_unavailable")
        reviewer = self.source.actors["reviewer"]
        members = Membership.objects.using("custody").filter(pk=reviewer.pk)
        members.update(status="SUSPENDED")
        self.assertEqual(self.live().reason, "scope_unavailable")
        members.update(status="ACTIVE")
        revoke_all(reviewer.user_id)
        self.assertEqual(self.live().reason, "scope_unavailable")

    def test_idempotent_fact_write_and_conflicts_preserve_audit(self):
        key = str(uuid4())
        first = self.append(key=key)
        self.assertEqual(self.append(key=key), first)
        for args in ({"kind": "HOLD", "complete": False, "key": key}, {}):
            with self.assertRaises(IntentConflict):
                self.append(**args)
        self.assertEqual(CommittedIntent.objects.filter(effect_id=first).count(), 1)
        self.assertEqual(AuditDecisionRecord.objects.filter(resource_id=self.version.pk,
                                                            operation="append_test_reliance_fact").count(), 1)

    def test_waiting_evaluator_observes_hold_committed_by_other_connection(self):
        self.append()
        ready, pids = Event(), []

        def waiting():
            with self.writer() as db:
                pids.append(self.source.pid(db))
                ready.set()
                return self.technical()

        with ThreadPoolExecutor(max_workers=1) as pool:
            with self.writer() as db:
                self.assertEqual(self.technical().outcome, Outcome.VERIFIED_NO_HOLD)
                self.write(kind="HOLD", complete=False, expected=1)
                holder = self.source.pid(db)
                future = pool.submit(waiting)
                self.assertTrue(ready.wait(5))
                self.source.wait_for_blocker(db, pids[0], holder, future)
            self.assertEqual(future.result(9).outcome, Outcome.HELD)
        print(json.dumps({"case": "hold_blocks_waiting_evaluation", "holder": holder, "waiter": pids[0]}), flush=True)

    def test_same_scope_fact_writers_serialize_and_reject_stale_revision(self):
        self.append()
        ready, pids = Event(), []

        def waiting():
            try:
                with self.writer() as db:
                    pids.append(self.source.pid(db))
                    ready.set()
                    self.write(expected=1)
            except IntentConflict:
                return "stale"
            return "unexpected"

        with ThreadPoolExecutor(max_workers=1) as pool:
            with self.writer() as db:
                winning = self.write(expected=1)
                holder = self.source.pid(db)
                future = pool.submit(waiting)
                self.assertTrue(ready.wait(5))
                self.source.wait_for_blocker(db, pids[0], holder, future)
            self.assertEqual(future.result(9), "stale")
        self.assertEqual(CommittedIntent.objects.filter(effect_id=winning).count(), 1)
        print(json.dumps({"case": "stale_fact_writer", "holder": holder, "waiter": pids[0]}), flush=True)

    def test_live_recheck_retains_locks_until_caller_transaction_ends(self):
        self.append()
        ready, pids = Event(), []

        def write_after_effect():
            with self.writer() as db:
                pids.append(self.source.pid(db))
                ready.set()
                return self.write(kind="HOLD", complete=False, expected=1)

        with ThreadPoolExecutor(max_workers=1) as pool:
            with transaction.atomic(durable=True):
                decision = services.evaluate(self.request, expected=self.expected(), **self.inputs())
                self.assertEqual(decision.reason, "coverage_unavailable")
                holder = self.source.pid(connection)
                future = pool.submit(write_after_effect)
                self.assertTrue(ready.wait(5))
                self.source.wait_for_blocker(connection, pids[0], holder, future)
            committed = future.result(9)
        with self.writer():
            self.assertEqual(self.technical().outcome, Outcome.HELD)
        self.assertTrue(CommittedIntent.objects.filter(effect_id=committed).exists())
        self.assertEqual(self.live(), decision)
        print(json.dumps({"case": "caller_transaction_retains_guard_locks", "holder": holder, "waiter": pids[0]}),
              flush=True)

    @contextmanager
    def block_insert(self, table):
        with connections["custody"].cursor() as cursor:
            cursor.execute(f"ALTER TABLE {table} ADD CONSTRAINT test_reliance_failure CHECK (false) NOT VALID")
        try:
            yield
        finally:
            with connections["custody"].cursor() as cursor:
                cursor.execute(f"ALTER TABLE {table} DROP CONSTRAINT test_reliance_failure")

    def test_real_fact_audit_and_receipt_failures_roll_back(self):
        before = AuditDecisionRecord.objects.count(), CommittedIntent.objects.count()
        key = str(uuid4())
        for table in ("identity_reliancefact", "identity_auditdecisionrecord", "identity_committedintent"):
            with self.subTest(table=table), self.block_insert(table), self.assertRaises(IntegrityError) as error:
                self.append(key=key)
            self.assertEqual(error.exception.__cause__.sqlstate, "23514")
            self.assertEqual((AuditDecisionRecord.objects.count(), CommittedIntent.objects.count()), before)
            with self.writer():
                self.assertFalse(RelianceFact.objects.filter(version_id=self.version.pk).exists())
        self.assertTrue(CommittedIntent.objects.filter(effect_id=self.append(key=key)).exists())
        print("Fact, audit and receipt constraint failures each rolled back the whole test write", flush=True)

    def test_postgres_scope_fk_and_append_only_permissions(self):
        fact_id = self.append()
        with self.writer():
            for statement in ("UPDATE identity_reliancefact SET kind='HOLD'", "DELETE FROM identity_reliancefact",
                              "TRUNCATE identity_reliancefact", "UPDATE identity_auditdecisionrecord SET decision='APPLIED'"):
                with self.subTest(statement=statement), self.assertRaises(DatabaseError) as denied:
                    with transaction.atomic(), connection.cursor() as cursor:
                        cursor.execute(statement)
                self.assertEqual(denied.exception.__cause__.sqlstate, "42501")
            for field, value, code in (("case_id", self.source.sibling.pk, "23503"),
                                        ("digest", FIXTURES["PV-01"].digest, "23503"),
                                        ("origin", "HUMAN_QUALIFIED", "23514")):
                foreign = RelianceFact.objects.get(pk=fact_id)
                foreign.pk, foreign.revision = uuid4(), 2
                setattr(foreign, field, value)
                foreign.signature = self.sig(foreign)
                with self.subTest(field=field), self.assertRaises(IntegrityError) as rejected:
                    with transaction.atomic():
                        foreign.save(force_insert=True)
                self.assertEqual(rejected.exception.__cause__.sqlstate, code)
                if code == "23503":
                    self.assertEqual(rejected.exception.__cause__.diag.constraint_name, "reliance_fact_exact_version_fk")
            self.assertEqual(self.technical().outcome, Outcome.VERIFIED_NO_HOLD)
        print("Technical writer DML denied 42501, exact-version FK 23503, human-origin spoofing rejected 23514",
              flush=True)
