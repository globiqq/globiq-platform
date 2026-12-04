"""O23 product and demo-rule oracles, using the existing disposable O22 authority fixtures."""

from types import SimpleNamespace
import json
from unittest.mock import patch
from uuid import UUID, uuid4

from django.db import connection

from link_cases import LinkCases
from globiq.capabilities.trade_execution.comparison import services
from globiq.capabilities.trade_execution.comparison.models import ComparisonRun, RULE_VERSION
from globiq.capabilities.trade_execution.links.models import VersionScopeLink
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
        self.assertEqual(self.totals(), (1, 1, 1))
        run = ComparisonRun.objects.get(pk=UUID(first["comparison_id"].removeprefix("cmp-syn-")))
        self.assertEqual(run.rule_version, RULE_VERSION)
        self.assertEqual(run.revision, 1)
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT has_table_privilege(current_user, 'proof.identity_comparisonrun', 'UPDATE'), "
                "has_table_privilege(current_user, 'proof.identity_comparisonrun', 'DELETE'), "
                "has_table_privilege(current_user, 'proof.identity_comparisonrun', 'TRUNCATE')"
            )
            self.assertEqual(cursor.fetchone(), (False, False, False))

    def test_demo_rule_scenarios_and_value_states(self):
        def present(value, uom="carton"):
            return SimpleNamespace(value_state="PRESENT", normalized_value=value, uom=uom)

        missing = SimpleNamespace(value_state="MISSING", normalized_value=None, uom=None)
        self.assertEqual(services.evaluate_quantity(
            present(100), present(100), invoice_lot="LOT-SYN-A", packing_lot="LOT-SYN-A",
            requested_lot="LOT-SYN-A")[0], "MATCHED")
        self.assertEqual(services.evaluate_quantity(
            present(100), present(110), invoice_lot="LOT-SYN-A", packing_lot="LOT-SYN-A",
            requested_lot="LOT-SYN-A")[0], "POTENTIAL_DISCREPANCY")
        self.assertEqual(services.evaluate_quantity(
            present(100, "carton"), present(100, "kg"), invoice_lot="LOT-SYN-A", packing_lot="LOT-SYN-A",
            requested_lot="LOT-SYN-A")[0], "INCONCLUSIVE")
        self.assertEqual(services.evaluate_quantity(
            present(100), missing, invoice_lot="LOT-SYN-A", packing_lot="LOT-SYN-A",
            requested_lot="LOT-SYN-A")[0], "NOT_RUN")
        self.assertEqual(services.evaluate_quantity(
            present(100), present(100), invoice_lot="LOT-SYN-A", packing_lot="LOT-SYN-B",
            requested_lot="LOT-SYN-A")[0], "NOT_RUN")

    def test_supersession_changes_freshness_not_historical_outcome(self):
        link = self.linked_pair()
        result = self.run_comparison(link)
        run = ComparisonRun.objects.get(pk=UUID(result["comparison_id"].removeprefix("cmp-syn-")))
        self.ex.version("IV-02", document=run.invoice_document_id)
        stale = services.project(run)
        oracle = json.loads((self.fixture_dir / "scenarios.json").read_text(encoding="utf-8"))
        s3 = next(row for row in oracle["scenarios"] if row["id"] == "S3")["expected"]
        self.assertEqual(stale["comparison_outcome"], s3["comparison_outcome"])
        self.assertEqual(stale["freshness"], s3["freshness"])
        self.assertEqual(stale["current_reliance"], s3["current_reliance"])
        self.assertEqual(run.comparison_outcome, "MATCHED")
        self.assertEqual(run.freshness_at_creation, "CURRENT")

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
