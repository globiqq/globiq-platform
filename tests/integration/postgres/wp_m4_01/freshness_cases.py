"""WP-M4-01 O36 AssessComparisonFreshness on actual product services and disposable PostgreSQL.

Every run is created through the real O12/O13 -> O22 -> O23 product path with the
existing disposable synthetic authority adapters. Privileged custody writes are
used only to introduce invalid historical lineage that the product must reject.
"""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import json
from threading import Event
from unittest.mock import patch
from uuid import UUID, uuid4

from django.db import DatabaseError, connection, connections, transaction

from scope_review_cases import snapshot
from sign_in_fixture import enter
from wp_m2_01 import RUNNER
from wp_m3_08.comparison_cases import ComparisonCases
from wp_m3_08.s2_cases import ComparisonS2Cases
from globiq.capabilities.trade_execution.comparison import freshness, services
from globiq.capabilities.trade_execution.comparison.models import ComparisonRun
from globiq.capabilities.trade_execution.documents import services as intake_services
from globiq.capabilities.trade_execution.documents.models import Document, DocumentVersion, Family, UploadIntent
from globiq.capabilities.trade_execution.links.models import VersionScopeLink
from globiq.platform.audit.intents import IntentConflict
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
from globiq.platform.audit.services import Unavailable
from globiq.platform.authorization import document_authority
from globiq.platform.identity.membership.services import Denied

LINEAGE = "Comparison dependency lineage unavailable"
GROWN_BY_INTAKE = {"identity_documentversion", "identity_uploadintent", "identity_document",
                   "identity_auditdecisionrecord", "identity_committedintent"}


def evidence(name, **fields):
    print(json.dumps({"wp": "WP-M4-01", "oracle": name, **fields}, default=str, sort_keys=True), flush=True)


class FreshnessMixin:
    def history(self):
        data = snapshot()
        for model in (ComparisonRun, VersionScopeLink, UploadIntent, Document):
            data[model._meta.db_table] = list(model.objects.using("custody").order_by("pk").values())
        return data

    def assert_preserved(self, before, after, grown=frozenset()):
        """Every prior row is byte-identical; only intake tables in `grown` may gain rows."""
        for table, rows in before.items():
            if table in grown:
                self.assertTrue(all(row in after[table] for row in rows), table)
            else:
                self.assertEqual(after[table], rows, table)

    def assess(self, run, **overrides):
        args = dict(organization_id=run.organization_id, case_id=run.case_id, run_id=run.pk,
                    expected_revision=run.revision) | overrides
        with transaction.atomic():
            enter(run.organization_id)
            return freshness.assess_freshness(**args)

    def unavailable(self, run):
        with self.assertRaises(Unavailable) as caught:
            self.assess(run)
        self.assertEqual(str(caught.exception), LINEAGE)

    def custody_update(self, model, pk, **updates):
        rows = model.objects.using("custody").filter(pk=pk)
        original = rows.values(*updates).get()
        self.assertEqual(rows.update(**updates), 1)
        return lambda: rows.update(**original)

    def custody_successor(self, version, *, fixture_id, number, expected):
        """Insert an uncommitted-by-product version row: no O13 receipt exists for it."""
        with transaction.atomic(using="custody"):
            intent = UploadIntent.objects.using("custody").get(pk=version.intent_id)
            fixture = intake_services.intake_fixture(fixture_id)
            intent.pk, intent.version_id = uuid4(), uuid4()
            intent.document_id = intent.new_document_id = version.document_id
            intent.expected_version = expected
            intent.fixture_id, intent.digest, intent.byte_count = fixture_id, fixture.digest, fixture.byte_count
            intent.save(using="custody", force_insert=True)
            return DocumentVersion.objects.using("custody").create(
                id=intent.version_id, organization_id=version.organization_id, case_id=version.case_id,
                document_id=version.document_id, intent_id=intent.pk, number=number, fixture_id=fixture_id,
                digest=fixture.digest, byte_count=fixture.byte_count, maker_actor_id=version.maker_actor_id,
                maker_membership_id=version.maker_membership_id, commit_revision=version.commit_revision,
            )


class FreshnessCases(FreshnessMixin, ComparisonCases):
    """Scenario S1 (IV-01/PV-01) and its only approved successor IV-02 (S3)."""

    def current_run(self):
        link = self.linked_pair()
        result = self.run_comparison(link)
        self.assertEqual((result["comparison_outcome"], result["freshness"], result["current_reliance"]),
                         ("MATCHED", "CURRENT", "UNKNOWN"))
        return link, ComparisonRun.objects.get(pk=UUID(result["comparison_id"].removeprefix("cmp-syn-")))

    def successor_upload(self, document_id):
        intake = self.ex.source.intake
        intake.allow("IV-02")
        return intake.opened("IV-02", family=Family.INVOICE,
                             extra={"document_id": str(document_id), "expected_version": 1})

    def test_qualified_v1_is_current_and_derivation_writes_nothing(self):
        _, run = self.current_run()
        before = self.history()
        self.assertEqual(self.assess(run), "CURRENT")
        # A persisted selector cannot itself grant scope in the next transaction.
        with self.assertRaises(Denied), transaction.atomic():
            services.project(run)
        with transaction.atomic():
            enter(run.organization_id)
            projected = services.project(run)
        self.assertEqual((projected["comparison_outcome"], projected["freshness"], projected["current_reliance"]),
                         ("MATCHED", "CURRENT", "UNKNOWN"))
        self.assertEqual(self.history(), before)
        evidence("P1_QUALIFIED_V1_CURRENT", run=run.pk, freshness="CURRENT", writes=0)

    def test_scope_revision_and_transaction_contract(self):
        _, run = self.current_run()
        before = self.history()
        foreign = self.ex.source.foreign
        for overrides in ({"organization_id": foreign.organization_id}, {"case_id": self.ex.source.sibling.pk},
                          {"case_id": foreign.pk}, {"run_id": uuid4()}, {"expected_revision": 0},
                          {"expected_revision": "1"}, {"run_id": str(run.pk)}):
            with self.subTest(overrides=overrides), self.assertRaises(Denied) as caught:
                self.assess(run, **overrides)
            self.assertEqual(str(caught.exception), "")
        with self.assertRaises(IntentConflict):
            self.assess(run, expected_revision=2)
        with self.assertRaises(Unavailable) as caught:
            freshness.assess_freshness(organization_id=run.organization_id, case_id=run.case_id,
                                       run_id=run.pk, expected_revision=run.revision)
        self.assertEqual(str(caught.exception), "Owning PostgreSQL transaction required")
        with self.assertRaises(Unavailable):
            services.project(run)
        self.assertEqual(self.history(), before)
        evidence("N1_N2_N3_CONTRACT", wrong_scope="DENIED", wrong_revision="CONFLICT", no_transaction="UNAVAILABLE")

    def test_iv02_intake_marks_the_affected_run_stale_without_inheritance(self):
        link, run = self.current_run()
        key = str(uuid4())
        replayed = self.run_comparison(link, key)
        replay_run = ComparisonRun.objects.get(pk=UUID(replayed["comparison_id"].removeprefix("cmp-syn-")))
        before = self.history()
        v1 = self.context["invoice"].version
        self.assertEqual(v1.fixture_id, "IV-01")
        v2 = self.ex.version("IV-02", document=v1.document_id)
        self.assertEqual((v2.document_id, v2.number, v2.fixture_id), (v1.document_id, 2, "IV-02"))
        receipt = CommittedIntent.objects.select_related("audit").get(effect_id=v2.pk)
        self.assertEqual((receipt.audit.operation, receipt.audit.decision, receipt.audit.resource_revision),
                         ("commit_document_version", "APPLIED", 2))
        after_intake = self.history()
        self.assert_preserved(before, after_intake, GROWN_BY_INTAKE)
        for table in ("identity_comparisonrun", "identity_versionscopelink", "identity_scopereviewcoverage",
                      "identity_scopereviewfielddecision"):
            self.assertEqual(after_intake[table], before[table], table)

        for stored in (run, replay_run):
            self.assertEqual(self.assess(stored), "STALE")
        with transaction.atomic():
            enter(run.organization_id)
            stale = services.project(run)
        oracle = json.loads((self.fixture_dir / "scenarios.json").read_text(encoding="utf-8"))
        s3 = next(row for row in oracle["scenarios"] if row["id"] == "S3")
        self.assertEqual((s3["superseded_by"], s3["prior_scenario"], s3["auto_rerun"]), ("IV-02", "S1", False))
        self.assertEqual((stale["comparison_outcome"], stale["freshness"], stale["current_reliance"]),
                         (s3["expected"]["comparison_outcome"], s3["expected"]["freshness"],
                          s3["expected"]["current_reliance"]))
        self.assertEqual(self.history(), after_intake)  # O36 writes nothing and re-runs nothing.

        # No inherited review, link or comparison for v2, and no stale disclosure.
        ctx = self.context["invoice"]
        self.denied(target=replace(ctx.target, version_id=v2.pk))
        self.rejected(pair=replace(self.pair, invoice_version=v2.pk))
        self.rejected()
        for request in (self.request_context, self.ex.source.request("foreign"), self.ex.source.request("viewer")):
            with self.assertRaises(Denied):
                services.request_comparison(request, link_id=link.pk, key=key,
                                            expected_link_revision=str(link.revision))
        with self.assertRaises(Denied):
            self.run_comparison(link)
        self.assertEqual(self.history(), after_intake)
        stored = ComparisonRun.objects.get(pk=run.pk)
        self.assertEqual((stored.comparison_outcome, stored.freshness_at_creation, stored.current_reliance),
                         ("MATCHED", "CURRENT", "UNKNOWN"))
        evidence("P2_P5_P6_N11_N12_S1_QUALIFIED_SUPERSESSION", run=run.pk, replay_run=replay_run.pk,
                 iv01=v1.pk, iv02=v2.pk, freshness="STALE", outcome="MATCHED", reliance="UNKNOWN",
                 inherited_review="DENIED", inherited_link="DENIED", replay="DENIED", new_rows_after_o36=0)

    def test_unrelated_successor_leaves_the_run_current(self):
        _, run = self.current_run()
        other = self.ex.version("IV-01")
        self.assertNotEqual(other.document_id, run.invoice_document_id)
        successor = self.ex.version("IV-02", document=other.document_id)
        self.assertEqual(successor.number, 2)
        self.assertEqual(self.assess(run), "CURRENT")
        evidence("P3_UNAFFECTED_RUN_CURRENT", run=run.pk, unrelated_successor=successor.pk, freshness="CURRENT")

    def test_failed_successor_audit_insert_rolls_back_and_stays_current(self):
        _, run = self.current_run()
        intake = self.ex.source.intake
        upload = self.successor_upload(run.invoice_document_id)
        before = self.history()
        self.cluster.verify_receipt(self.cluster.receipt)
        self.cluster.admin(f"REVOKE INSERT ON proof.identity_auditdecisionrecord FROM {RUNNER}",
                           database=self.cluster.name)
        try:
            self.assertEqual(intake.finish(upload).status_code, 503)
        finally:
            self.cluster.admin(f"GRANT INSERT ON proof.identity_auditdecisionrecord TO {RUNNER}",
                               database=self.cluster.name)
        self.assertEqual(self.history(), before)
        self.assertFalse(DocumentVersion.objects.filter(intent_id=upload).exists())
        self.assertEqual(self.assess(run), "CURRENT")
        self.assertEqual(intake.finish(upload).status_code, 204)
        self.assertEqual(self.assess(run), "STALE")
        evidence("P4_AUDIT_FAILURE_ROLLBACK", run=run.pk, failed_commit=503, rolled_back_rows=0,
                 freshness_after_failure="CURRENT", freshness_after_retry="STALE")

    def test_freshness_waits_for_the_successor_commit_lock(self):
        _, run = self.current_run()
        intake = self.ex.source.intake
        upload = self.successor_upload(run.invoice_document_id)
        original = intake_services.record_applied
        observed = {}
        for outcome in ("ROLLBACK", "COMMIT"):
            entered, release = Event(), Event()
            pids = {}

            def pause(*args):
                receipt = original(*args)  # Version, audit and receipt written but uncommitted.
                with connection.cursor() as cursor:
                    cursor.execute("SELECT pg_backend_pid()")
                    pids["commit"] = cursor.fetchone()[0]
                entered.set()
                self.assertTrue(release.wait(20))
                if outcome == "ROLLBACK":
                    raise DatabaseError("Synthetic failure after the successor effect")
                return receipt

            def commit(csrf):
                try:
                    return intake.finish(upload, csrf=csrf).status_code
                finally:
                    connections.close_all()

            def derive():
                try:
                    with connection.cursor() as cursor:
                        cursor.execute("SELECT pg_backend_pid()")
                        pids["o36"] = cursor.fetchone()[0]
                    return self.assess(run)
                finally:
                    connections.close_all()

            csrf = intake.csrf(intake.client)
            with patch.object(intake_services, "record_applied", side_effect=pause), \
                    ThreadPoolExecutor(max_workers=2) as pool:
                writer = pool.submit(commit, csrf)
                try:
                    self.assertTrue(entered.wait(20))
                    reader = pool.submit(derive)
                    self.wait_for_block(pids["commit"], self._pid_of(pids, "o36"))
                    self.assertFalse(reader.done())
                finally:
                    release.set()
                status = writer.result(timeout=30)
                observed[outcome] = (status, reader.result(timeout=30), dict(pids))
        self.assertEqual(observed["ROLLBACK"][:2], (503, "CURRENT"))
        self.assertEqual(observed["COMMIT"][:2], (204, "STALE"))
        evidence("O36_SERIALIZATION_LOCK_WAIT", run=run.pk,
                 rollback={"status": 503, "freshness": "CURRENT", "pids": observed["ROLLBACK"][2]},
                 commit={"status": 204, "freshness": "STALE", "pids": observed["COMMIT"][2]},
                 postgres_lock_wait_observed=True)

    def _pid_of(self, pids, name):
        for _ in range(500):
            if name in pids:
                return pids[name]
            Event().wait(0.02)
        self.fail(f"{name} backend did not start")

    def test_mismatched_exact_original_version_is_unavailable(self):
        _, run = self.current_run()
        v1 = self.context["invoice"].version
        packing = self.context["packing"].version
        for model, pk, updates in (
            (ComparisonRun, run.pk, {"invoice_version_number": 2}),
            (DocumentVersion, v1.pk, {"fixture_id": "IV-05"}),
            (DocumentVersion, v1.pk, {"byte_count": v1.byte_count + 1}),
            (DocumentVersion, packing.pk, {"maker_membership_id": uuid4()}),
            (Document, v1.document_id, {"family": Family.PACKING}),
            (UploadIntent, v1.intent_id, {"fixture_id": "IV-05"}),
        ):
            restore = self.custody_update(model, pk, **updates)
            try:
                with self.subTest(model=model.__name__, updates=list(updates)):
                    self.unavailable(run)
            finally:
                restore()
        self.assertEqual(self.assess(run), "CURRENT")
        evidence("N4_N5_EXACT_VERSION_INCONSISTENCY", run=run.pk, cases=6, result="UNAVAILABLE")

    def test_non_contiguous_lineage_is_unavailable(self):
        _, run = self.current_run()
        v1 = self.context["invoice"].version
        gap = self.custody_successor(v1, fixture_id="IV-02", number=3, expected=2)
        self.unavailable(run)
        evidence("N6_NON_CONTIGUOUS", run=run.pk, inserted_number=gap.number, result="UNAVAILABLE")

    def test_custody_only_successor_without_receipt_is_unavailable(self):
        link, run = self.current_run()
        v1 = self.context["invoice"].version
        successor = self.custody_successor(v1, fixture_id="IV-02", number=2, expected=1)
        self.assertFalse(CommittedIntent.objects.filter(effect_id=successor.pk).exists())
        before = self.history()
        self.unavailable(run)
        with self.assertRaises(Denied):
            self.run_comparison(link)
        self.assertEqual(self.history(), before)
        evidence("N7_CUSTODY_ONLY_SUCCESSOR", run=run.pk, successor=successor.pk, receipt=None,
                 result="UNAVAILABLE")

    def test_mismatched_commit_receipt_evidence_is_unavailable(self):
        _, run = self.current_run()
        v1 = self.context["invoice"].version
        v2 = self.ex.version("IV-02", document=v1.document_id)
        self.assertEqual(self.assess(run), "STALE")
        other_actor = self.ex.actors["reviewer"].user_id
        packing_receipt = CommittedIntent.objects.get(effect_id=self.context["packing"].version.pk)
        cases = 0
        for version in (v2, v1):
            receipt = CommittedIntent.objects.get(effect_id=version.pk)
            for model, updates in (
                (AuditDecisionRecord, {"actor_id": other_actor}),
                (AuditDecisionRecord, {"policy_revision": version.commit_revision + 1}),
                (CommittedIntent, {"payload_digest": "0" * 64}),
                (CommittedIntent, {"effect_id": uuid4()}),
            ):
                restore = self.custody_update(model, receipt.pk, **updates)
                try:
                    with self.subTest(number=version.number, model=model.__name__, updates=list(updates)):
                        self.unavailable(run)
                    cases += 1
                finally:
                    restore()
        # An unknown packing endpoint is not hidden by the qualified stale invoice endpoint.
        restore = self.custody_update(CommittedIntent, packing_receipt.pk, payload_digest="0" * 64)
        try:
            self.unavailable(run)
        finally:
            restore()
        self.assertEqual(self.assess(run), "STALE")
        evidence("N8_N15_RECEIPT_EVIDENCE", run=run.pk, receipt_cases=cases, unknown_packing_with_stale_invoice=
                 "UNAVAILABLE", restored="STALE", purpose=document_authority.PURPOSE)

    def test_hold_does_not_rewrite_freshness_or_outcome(self):
        link, run = self.current_run()
        before = self.history()
        held = 0
        for side, ctx in self.context.items():
            for row in ctx.coverage["histories"]:
                if row["expected"] not in ("HELD", "UNKNOWN"):
                    continue
                self.histories[ctx.scope] = row["id"]
                with self.subTest(side=side, history=row["id"]):
                    with self.assertRaises(Denied):
                        self.run_comparison(link)
                    self.assertEqual(self.assess(run), "CURRENT")
                held += row["expected"] == "HELD"
            self.histories[ctx.scope] = f"{side}-clear"
        self.assertEqual(held, 2)
        self.assertEqual(self.history(), before)
        stored = ComparisonRun.objects.get(pk=run.pk)
        self.assertEqual((stored.comparison_outcome, stored.current_reliance), ("MATCHED", "UNKNOWN"))
        evidence("N14_S6_T068_HOLD_SEPARATE_AXIS", run=run.pk, held_histories=held, new_comparison="DENIED",
                 freshness="CURRENT", outcome="MATCHED", reliance="UNKNOWN")

    def test_revoked_commit_right_denies_successor_and_stays_current(self):
        _, run = self.current_run()
        intake = self.ex.source.intake
        upload = self.successor_upload(run.invoice_document_id)
        before = self.history()
        intake.grant("IV-02", document_authority.COMMIT, revoke=True)
        self.assertEqual(intake.finish(upload).status_code, 404)
        self.assertEqual(self.history(), before)
        self.assertFalse(DocumentVersion.objects.filter(intent_id=upload).exists())
        self.assertEqual(self.assess(run), "CURRENT")
        evidence("N13_REVOKED_COMMIT_RIGHT", run=run.pk, commit=404, freshness="CURRENT")


class FreshnessS2Cases(FreshnessMixin, ComparisonS2Cases):
    """Scenario S2 (IV-03/PV-03, Mapping B r1). No S2 successor is authorized."""

    def s2_run(self):
        link = self.linked_pair()
        result = self.compare(link)
        self.assertEqual(result["freshness"], "CURRENT")
        return ComparisonRun.objects.get(pk=UUID(result["comparison_id"].removeprefix("cmp-syn-")))

    def test_iv02_intake_onto_iv03_is_denied_before_any_effect(self):
        run = self.s2_run()
        v1 = self.context["invoice"].version
        self.assertEqual(v1.fixture_id, "IV-03")
        intake = self.ex.source.intake
        intake.allow("IV-02")  # Otherwise valid synthetic grants.
        target = {"document_id": str(v1.document_id), "expected_version": 1}
        before = self.history()
        self.assertEqual(intake.start("IV-02", family=Family.INVOICE, extra=target).status_code, 404)
        self.assertEqual(self.history(), before)
        # Under-lock commit check: an intent opened while the guard was bypassed is
        # still refused immediately before the version effect.
        with patch.object(intake_services, "lineage_qualified", return_value=True):
            upload = intake.opened("IV-02", family=Family.INVOICE, extra=target)
        opened = self.history()
        self.assertEqual(intake.finish(upload).status_code, 404)
        self.assertEqual(self.history(), opened)
        self.assertFalse(DocumentVersion.objects.filter(intent_id=upload).exists())
        self.assertEqual(self.assess(run), "CURRENT")
        evidence("N10_IV02_ON_IV03_INTAKE_DENIED", run=run.pk, initiate=404, commit=404, versions_created=0,
                 freshness="CURRENT")

    def test_iv02_on_iv03_lineage_is_unavailable(self):
        run = self.s2_run()
        v1 = self.context["invoice"].version
        # Privileged disposable setup: bypass only the intake lineage guard so the
        # invalid successor carries a genuine O13 receipt. O36 must still refuse it.
        with patch.object(intake_services, "lineage_qualified", return_value=True):
            v2 = self.ex.version("IV-02", document=v1.document_id)
        self.assertEqual((v2.number, v2.fixture_id), (2, "IV-02"))
        self.assertTrue(CommittedIntent.objects.filter(effect_id=v2.pk, audit__decision="APPLIED").exists())
        before = self.history()
        self.unavailable(run)
        self.assertEqual(self.history(), before)
        stored = ComparisonRun.objects.get(pk=run.pk)
        self.assertEqual(stored.comparison_outcome, "POTENTIAL_DISCREPANCY")
        evidence("N9_IV02_ON_IV03_LINEAGE", run=run.pk, iv03=v1.pk, iv02=v2.pk, receipt="APPLIED",
                 result="UNAVAILABLE")
