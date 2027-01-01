"""O23 product and demo-rule oracles, using the existing disposable O22 authority fixtures."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Event
from types import SimpleNamespace
import json
from unittest.mock import patch
from uuid import UUID, uuid4

from django.db import IntegrityError, connection, connections, transaction

from link_cases import LinkCases
from globiq.capabilities.trade_execution.comparison import services
from globiq.capabilities.trade_execution.comparison.models import ComparisonRun, RULE_VERSION
from globiq.capabilities.trade_execution.links import services as link_services
from globiq.capabilities.trade_execution.links.models import VersionScopeLink
from globiq.platform.audit.intents import IntentConflict
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
from globiq.platform.decision_qualification import authority as hold_source
from globiq.platform.identity.membership.services import Denied


class ComparisonCases(LinkCases):
    def linked_pair(self):
        self.prepare_pair()
        self.link()
        return VersionScopeLink.objects.get(
            organization_id=self.scope[0], case_id=self.pair.case_id,
            invoice_version_id=self.pair.invoice_version, packing_version_id=self.pair.packing_version,
        )

    def totals(self):
        audits = AuditDecisionRecord.objects.filter(operation=services.OPERATION)
        return (ComparisonRun.objects.count(), audits.count(),
                CommittedIntent.objects.filter(audit__in=audits).count())

    def run_comparison(self, link, key=None, **kwargs):
        return services.request_comparison(
            self.request_context, link_id=link.pk, key=key or str(uuid4()),
            expected_link_revision=str(link.revision), **kwargs,
        )

    def setUp(self):
        super().setUp()
        self.request_context = self.request

    def test_comparison_commit_and_idempotent_replay(self):
        link = self.linked_pair()
        before = self.totals()
        key = str(uuid4())
        first = self.run_comparison(link, key)
        second = self.run_comparison(link, key)
        self.assertEqual(first, second)
        self.assertEqual(first["comparison_outcome"], "MATCHED")
        self.assertEqual(first["freshness"], "CURRENT")
        self.assertEqual(first["current_reliance"], "UNKNOWN")
        self.assertEqual(first["link_confirmation_id"], str(link.pk))
        self.assertEqual(first["source_versions"], [str(link.invoice_version_id), str(link.packing_version_id)])
        self.assertEqual(first["scope"], {"lot_ref": "LOT-SYN-A"})
        self.assertEqual(self.totals(), (before[0] + 1, before[1] + 1, before[2] + 1))
        run = ComparisonRun.objects.get(pk=UUID(first["comparison_id"].removeprefix("cmp-syn-")))
        self.assertEqual(run.rule_version, RULE_VERSION)
        self.assertEqual(run.revision, 1)
        self.assertEqual(run.link_revision, link.revision)
        common = {
            "link": link,
            "organization_id": run.organization_id,
            "case_id": run.case_id,
            "invoice_document_id": run.invoice_document_id,
            "invoice_version_id": run.invoice_version_id,
            "invoice_version_number": run.invoice_version_number,
            "invoice_digest": run.invoice_digest,
            "invoice_attempt_id": run.invoice_attempt_id,
            "packing_document_id": run.packing_document_id,
            "packing_version_id": run.packing_version_id,
            "packing_version_number": run.packing_version_number,
            "packing_digest": run.packing_digest,
            "packing_attempt_id": run.packing_attempt_id,
            "lot_ref": run.lot_ref,
            "rule_id": run.rule_id,
            "rule_version": run.rule_version,
            "rule_status": run.rule_status,
            "comparison_outcome": run.comparison_outcome,
            "freshness_at_creation": run.freshness_at_creation,
            "current_reliance": run.current_reliance,
            "differences": run.differences,
            "actor_id": run.actor_id,
            "membership_id": run.membership_id,
            "membership_revision": run.membership_revision,
            "link_revision": run.link_revision,
            "recorded_at": run.recorded_at,
        }
        with self.assertRaises(IntegrityError) as bad_snapshot:
            with transaction.atomic():
                ComparisonRun.objects.create(**{**common, "invoice_version_id": uuid4(), "revision": 2})
        self.assertEqual(
            (bad_snapshot.exception.__cause__.sqlstate, bad_snapshot.exception.__cause__.diag.constraint_name),
            ("23514", "comparison_link_snapshot"),
        )
        with self.assertRaises(IntegrityError) as bad_actor:
            with transaction.atomic():
                ComparisonRun.objects.create(**{**common, "actor_id": run.actor_id + 1, "revision": 3})
        self.assertEqual(
            (bad_actor.exception.__cause__.sqlstate, bad_actor.exception.__cause__.diag.constraint_name),
            ("23503", "comparison_actor_membership_fk"),
        )
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT has_table_privilege(current_user, 'proof.identity_comparisonrun', 'UPDATE'), "
                "has_table_privilege(current_user, 'proof.identity_comparisonrun', 'DELETE'), "
                "has_table_privilege(current_user, 'proof.identity_comparisonrun', 'TRUNCATE')"
            )
            self.assertEqual(cursor.fetchone(), (False, False, False))

    def test_demo_rule_scenarios_and_value_states(self):
        oracle = json.loads((self.fixture_dir / "scenarios.json").read_text(encoding="utf-8"))

        def quantity(document_ref):
            extraction = json.loads(
                (self.fixture_dir / f"{document_ref}.expected_extraction.json").read_text(encoding="utf-8")
            )
            row = next(row for row in extraction["field_candidates"] if row["field_key"] == "quantity")
            return SimpleNamespace(**row)

        for scenario in oracle["scenarios"]:
            expected = scenario["expected"]
            lot = expected["scope"]["lot_ref"]
            outcome, differences = services.evaluate_quantity(
                quantity(scenario["invoice"]), quantity(scenario["packing_list"]),
                invoice_lot=lot, packing_lot=lot, requested_lot=lot,
            )
            self.assertEqual(outcome, expected["comparison_outcome"], scenario["id"])
            self.assertEqual(differences, expected["differences"], scenario["id"])

        present = SimpleNamespace(value_state="PRESENT", normalized_value=100, uom="carton")
        for state in ("AMBIGUOUS", "MISSING", "UNAVAILABLE", "NOT_APPLICABLE"):
            non_present = SimpleNamespace(value_state=state, normalized_value=None, uom=None)
            self.assertEqual(services.evaluate_quantity(
                present, non_present, invoice_lot="LOT-SYN-A", packing_lot="LOT-SYN-A",
                requested_lot="LOT-SYN-A")[0], "NOT_RUN", state)
        self.assertEqual(services.evaluate_quantity(
            present, present, invoice_lot="LOT-SYN-A", packing_lot="LOT-SYN-B",
            requested_lot="LOT-SYN-A")[0], "NOT_RUN")

    def test_supersession_changes_freshness_not_historical_outcome(self):
        link = self.linked_pair()
        result = self.run_comparison(link)
        run = ComparisonRun.objects.get(pk=UUID(result["comparison_id"].removeprefix("cmp-syn-")))
        self.ex.version("IV-02", document=run.invoice_document_id)
        # O36 derives freshness inside an owning PostgreSQL transaction (WP-M4-01).
        with transaction.atomic():
            from sign_in_fixture import enter
            enter(run.organization_id)
            stale = services.project(run)
        oracle = json.loads((self.fixture_dir / "scenarios.json").read_text(encoding="utf-8"))
        s3 = next(row for row in oracle["scenarios"] if row["id"] == "S3")["expected"]
        self.assertEqual(stale["comparison_outcome"], s3["comparison_outcome"])
        self.assertEqual(stale["freshness"], s3["freshness"])
        self.assertEqual(stale["current_reliance"], s3["current_reliance"])
        self.assertEqual(run.comparison_outcome, "MATCHED")
        self.assertEqual(run.freshness_at_creation, "CURRENT")

    def test_foreign_tenant_actor_cannot_create_comparison(self):
        link = self.linked_pair()
        before = self.totals()
        with self.assertRaises(Denied):
            services.request_comparison(
                self.ex.source.request("foreign"), link_id=link.pk, key=str(uuid4()),
                expected_link_revision=str(link.revision),
            )
        self.assertEqual(self.totals(), before)

    def test_changed_authority_cannot_replay_a_committed_comparison(self):
        link = self.linked_pair()
        key = str(uuid4())
        self.run_comparison(link, key)
        pair = link_services.Pair(
            link.case_id, link.invoice_document_id, link.invoice_version_id,
            link.packing_document_id, link.packing_version_id,
        )
        with transaction.atomic():
            member, coverage, grant = link_services._qualified(self.request_context, pair, "LINK_READ")
        changed_grant = replace(grant, reference=uuid4())
        before = self.totals()
        with patch.object(link_services, "_qualified", return_value=(member, coverage, changed_grant)):
            with self.assertRaises(IntentConflict):
                self.run_comparison(link, key)
        self.assertEqual(self.totals(), before)

    def test_concurrent_same_intent_serializes_to_one_comparison(self):
        link = self.linked_pair()
        key = str(uuid4())
        before = self.totals()
        entered, second_ready, release = Event(), Event(), Event()
        pids = {}
        record = services.record_applied

        def pause(intent, decision):
            entered.set()
            self.assertTrue(release.wait(20))
            return record(intent, decision)

        def submit(label, request):
            try:
                with connection.cursor() as cursor:
                    cursor.execute("SELECT pg_backend_pid()")
                    pids[label] = cursor.fetchone()[0]
                if label == "second":
                    second_ready.set()
                return services.request_comparison(
                    request, link_id=link.pk, key=key, expected_link_revision=str(link.revision),
                )
            finally:
                connections.close_all()

        second_request = self.ex.source.request("reviewer")
        with patch.object(services, "record_applied", side_effect=pause), ThreadPoolExecutor(max_workers=2) as pool:
            first = pool.submit(submit, "first", self.request_context)
            try:
                self.assertTrue(entered.wait(10))
                second = pool.submit(submit, "second", second_request)
                self.assertTrue(second_ready.wait(10))
                self.assertNotEqual(pids["first"], pids["second"])
                self.wait_for_block(pids["first"], pids["second"])
            finally:
                release.set()
            first_result = first.result(timeout=20)
            second_result = second.result(timeout=20)
        self.assertEqual(first_result, second_result)
        self.assertEqual(self.totals(), (before[0] + 1, before[1] + 1, before[2] + 1))

    def test_unknown_hold_fails_closed_without_comparison_effect(self):
        link = self.linked_pair()
        before = self.totals()
        with patch.object(hold_source, "qualified_facts", return_value=()):
            with self.assertRaises(Denied):
                self.run_comparison(link)
        self.assertEqual(self.totals(), before)

    def test_unqualified_rule_revision_is_rejected(self):
        link = self.linked_pair()
        before = self.totals()
        with self.assertRaises(Denied):
            self.run_comparison(link, rule_id="commercial_compliance", rule_version="1")
        self.assertEqual(self.totals(), before)

    def test_audit_failure_rolls_back_comparison(self):
        link = self.linked_pair()
        before = self.totals()
        # Authority can expire during the sequence wait or during the audit.
        original = services._qualified_context
        for cutoff in (3, 4):
            calls = 0

            def expire(*args, **kwargs):
                nonlocal calls
                calls += 1
                if calls == cutoff:
                    raise Denied
                return original(*args, **kwargs)

            with patch.object(services, "_qualified_context", side_effect=expire), self.assertRaises(Denied):
                self.run_comparison(link)
            self.assertEqual(calls, cutoff)
            self.assertEqual(self.totals(), before)
        with patch.object(services, "record_applied", side_effect=RuntimeError("injected audit failure")):
            with self.assertRaises(RuntimeError):
                self.run_comparison(link)
        self.assertEqual(self.totals(), before)

    def test_reconcile_only_without_receipt_creates_nothing(self):
        from globiq.capabilities.trade_execution.cases.services import UnresolvedIntent
        link = self.linked_pair()
        before = self.totals()
        with self.assertRaises(UnresolvedIntent):
            self.run_comparison(link, reconcile_only=True)
        self.assertEqual(self.totals(), before)
