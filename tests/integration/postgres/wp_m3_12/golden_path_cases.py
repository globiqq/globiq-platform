"""Trace actual protected effects from O09 through S2 recipient disclosure."""

from dataclasses import replace
from datetime import timedelta
import json
from uuid import uuid4

from django.db import connections, transaction
from django.utils import timezone

from intake_cases import IntakeCases
from scope_review_cases import snapshot
from globiq.capabilities.trade_execution.cases.models import CaseGrant, TradeCase
from globiq.capabilities.trade_execution.comparison import services as comparison
from globiq.capabilities.trade_execution.comparison.models import ComparisonRun
from globiq.capabilities.trade_execution.documents import source_read
from globiq.capabilities.trade_execution.documents.extraction_models import ExtractionAttempt, FieldCandidate, PURPOSE
from globiq.capabilities.trade_execution.documents.models import DocumentVersion, UploadIntent
from globiq.capabilities.trade_execution.documents.scope_review_models import ScopeReviewCoverage
from globiq.platform.audit.intents import IntentConflict
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
from globiq.platform.audit.services import Unavailable
from globiq.platform.authorization import case_authority, comparison_projection_authority as projection
from globiq.platform.authorization import document_authority, finding_authority, link_authority, scope_review_authority
from globiq.platform.identity.membership.models import Membership
from globiq.platform.identity.services import resolve
from wp_m3_08.comparison_cases import ComparisonCases
from wp_m3_10.projection_cases import ProjectionCases


class CaseCreation:
    def create_case(self, actor, title):
        member = self.actors[actor]
        intake = IntakeCases()
        intake.actors = self.actors
        client = intake.login(actor)
        with intake.custodian(case_authority.CUSTODIAN):
            case_authority.provision(
                organization_id=member.organization_id, action=case_authority.CREATE, recipient_id=member.pk,
                case_id=None, expires_at=timezone.now() + timedelta(minutes=15), using="custody",
            )
        key = str(uuid4())
        for status in (201, 204):
            response = intake.post("trade-cases", {"title": title}, client=client, key=key)
            self.assertEqual((response.status_code, response.content), (status, b""))
        case = TradeCase.objects.get(organization_id=member.organization_id, title=title)
        receipt = CommittedIntent.objects.get(effect_id=case.pk, audit__operation="create_trade_case")
        self.assertEqual((receipt.actor_id, receipt.audit.membership_id, receipt.audit.organization_id),
                         (member.user_id, member.pk, member.organization_id))
        return case

    def setUp(self):
        name = self._testMethodName
        self.actors = self.actors_by_case[name]
        self.case = self.create_case("owner", "Fictional Cedar Run")
        sibling = self.create_case("owner", "Fictional Harbor Run")
        foreign = self.create_case("foreign", "Fictional Orchard Run")
        self.fixtures = {name: (self.case, sibling, foreign, self.actors)}
        super().setUp()


class GoldenPathCases(CaseCreation, ProjectionCases):
    def compare(self, link, *, key=None, **kwargs):
        if not hasattr(self, "comparison_key"):
            self.comparison_key = key or str(uuid4())
            key = self.comparison_key
        return super().compare(link, key=key, **kwargs)

    def prepare_pair(self):
        # These negatives run before independent coverage exists so they
        # cannot pass merely because a prior decision already committed.
        if self._testMethodName == "test_review_independence_exact_link_and_atomic_failure":
            self.prove_review_denials()
        super().prepare_pair()
        if self._testMethodName == "test_review_independence_exact_link_and_atomic_failure":
            before = self.state()
            self.assert_denied(self.link, pair=replace(self.pair, invoice_version=uuid4()))
            grant = self.grants["O22"]
            for index in (1, 2):
                relation = list(grant.relation)
                relation[index] = "WRONG-SYNTHETIC-SCOPE"
                self.grants["O22"] = replace(grant, relation=tuple(relation))
                self.assert_denied(self.link)
            self.grants["O22"] = grant
            self.assertEqual(self.state(), before)

    def prove_review_denials(self):
        self.assert_denied(self.link)  # Neither endpoint has coverage.
        policy = self.inputs["maker_review_authority"]
        for index, (side, maker) in enumerate((("invoice", "owner"), ("packing", "packing"))):
            ctx = self.context[side]
            original = self.facts[ctx.scope]
            member = self.actors[maker]
            custody = Membership.objects.using("custody").filter(pk=member.pk)
            # Qualify the test account's role but retain its original
            # maker identity. An alternate account keeps the same person.
            custody.update(role="REVIEWER")
            try:
                for actor in (maker, f"{maker}_alt"):
                    request = self.ex.source.request(actor)
                    self.facts[ctx.scope] = replace(original, reviewer=self.person(actor, policy["people"][index]))
                    self.denied(side, request=request)
            finally:
                custody.update(role=member.role)
                self.facts[ctx.scope] = original
        before = snapshot()
        reviewer = int(self.actors["reviewer"].user_id)
        with connections["custody"].cursor() as cursor:
            cursor.execute("ALTER TABLE identity_auditdecisionrecord ADD CONSTRAINT golden_review_audit_failure "
                           f"CHECK (actor_id <> {reviewer}) NOT VALID")
        try:
            with self.assertRaises(Unavailable) as err:
                self.command()
            failure = err.exception.__context__.__cause__
            self.assertEqual((failure.sqlstate, failure.diag.constraint_name), ("23514", "golden_review_audit_failure"))
            self.assertEqual(snapshot(), before)
            self.assertEqual(self.counts(), (0, 0, 0, 0))
            print(json.dumps({"oracle": "P0-AUDIT-01", "sqlstate": failure.sqlstate,
                              "audit_constraint": failure.diag.constraint_name, "rollback": True}), flush=True)
        finally:
            with connections["custody"].cursor() as cursor:
                cursor.execute("ALTER TABLE identity_auditdecisionrecord DROP CONSTRAINT golden_review_audit_failure")

    def test_golden_path_lineage_receipts_and_recipient_projections(self):
        before = self.state()
        run, finding = self.run_row, self.stored()
        self.assertEqual((run.organization_id, run.case_id, finding.run_id),
                         (self.case.organization_id, self.case.pk, run.pk))
        self.assertEqual((run.link.mapping_ref, run.link.revision, run.link.attestation_ref),
                         ("syn-m307-mapping-b", 1, "syn-m307-mapping-attestation-s2-r1"))
        self.assertEqual(run.lot_ref, "LOT-SYN-A")
        self.assertEqual(self.grants["O22"].relation, ("SYN-SHIP-M307-03", "LOT-SYN-A",
                                                     "SYN-INV-LINE-03", "SYN-PL-LINE-03"))
        self.assertEqual((run.rule_id, run.rule_version), ("demo_quantity_lot", "demo-v0.1-not-qualified-for-trade"))
        result = self.compare(run.link, key=self.comparison_key, reconcile_only=True)
        self.assertEqual(result, self.compare(run.link, key=self.comparison_key))
        self.assertEqual((result["comparison_outcome"], result["freshness"], result["current_reliance"]),
                         ("POTENTIAL_DISCREPANCY", "CURRENT", "UNKNOWN"))
        expected_delta = {"field": "quantity", "invoice_value": 100, "packing_list_value": 110, "uom": "carton"}
        self.assertEqual(result["differences"], [expected_delta])
        self.assertEqual(expected_delta["packing_list_value"] - expected_delta["invoice_value"], 10)
        self.assertEqual(self.view(finding.pk), {"finding_id": finding.pk, "revision": 1,
                                                "field": "quantity", "disposition": "OPEN"})
        self.assertEqual(len({resolve(self.requests[label])[1].user_id for label in
                              ("owner", "detail_reviewer", "viewer", "reviewer")}), 4)
        projections = {label: self.query(label, action) for label, action in
                       (("owner", projection.DETAIL), ("detail_reviewer", projection.DETAIL),
                        ("viewer", projection.SUMMARY))}
        self.assertEqual(projections["owner"], result)
        self.assertEqual(projections["detail_reviewer"], result)
        self.assertEqual(json.loads(json.dumps(projections["viewer"])),
                         {"representation": "LIFECYCLE_SUMMARY",
                          "comparison": {"execution_state": "COMPLETED", "freshness": "CURRENT"}})
        self.assert_denied(self.query, "viewer", projection.DETAIL)
        self.assert_denied(self.view, finding.pk, request=self.requests["viewer"])
        lineage = []
        for side, maker in (("invoice", "owner"), ("packing", "packing")):
            ctx = self.context[side]
            version = ctx.version
            attempt = ExtractionAttempt.objects.get(pk=ctx.target.attempt_id)
            coverage = ScopeReviewCoverage.objects.get(version_id=version.pk)
            self.assertEqual((version.organization_id, version.case_id, version.maker_actor_id,
                              version.maker_membership_id, version.number, attempt.case_id, attempt.version_id,
                              coverage.attempt_id, coverage.actor_id, coverage.source_digest),
                             (self.case.organization_id, self.case.pk, self.actors[maker].user_id,
                              self.actors[maker].pk, 1, self.case.pk, version.pk, attempt.pk,
                              self.actors["reviewer"].user_id, version.digest))
            self.assertEqual((attempt.state, attempt.revision, attempt.source_state, attempt.pipeline),
                             ("COMPLETED", 2, "VERIFIED", "mock-syn-v1"))
            self.assertEqual(FieldCandidate.objects.filter(attempt_id=attempt.pk, version_id=version.pk).count(), 12)
            self.assertEqual(FieldCandidate.objects.get(attempt_id=attempt.pk, field_key="quantity").normalized_value,
                             expected_delta["invoice_value" if side == "invoice" else "packing_list_value"])
            self.assertEqual(getattr(run.link, f"{side}_coverage_id"), coverage.pk)
            lineage.append({"side": side, "document": version.document_id, "version": version.pk,
                            "upload": version.intent_id, "digest": version.digest, "attempt": attempt.pk,
                            "coverage": coverage.pk, "maker": version.maker_actor_id})
        audit = self.trace_audit(lineage, run, finding)
        self.assertEqual(self.state(), before)
        print(json.dumps({"oracle": "S2_GOLDEN_PATH", "organization": self.case.organization_id,
                          "case": self.case.pk, "documents": lineage, "link": run.link_id, "run": run.pk,
                          "finding": finding.pk, "O23": result, "O25_O26": projections,
                          "O28": self.view(finding.pk), "audit_receipts": audit}, default=str), flush=True)

    def trace_audit(self, lineage, run, finding):
        # All expected effects are matched against the same case's exact IDs.
        expected = {self.case.pk: (self.actors["owner"], {"create_trade_case"}),
                    run.link_id: (self.actors["reviewer"], {"confirm_version_scope_link"}),
                    run.pk: (self.actors["reviewer"], {"request_demo_comparison"}),
                    finding.pk: (self.actors["reviewer"], {"record_finding_from_run"})}
        for item in lineage:
            maker = next(m for m in self.actors.values() if m.user_id == item["maker"])
            expected[item["upload"]] = (maker, {"initiate_document_upload"})
            expected[item["version"]] = (maker, {"commit_document_version"})
            expected[item["attempt"]] = (maker, {"request_extraction", "accept_local_extraction_result"})
            expected[item["coverage"]] = (self.actors["reviewer"], {"confirm_mapped_scope_review"})
        checks = {
            "create_trade_case": (case_authority.PURPOSE, self.case.pk, 1, 1),
            "confirm_version_scope_link": (link_authority.PURPOSE, run.invoice_version_id, 1, 1),
            "request_demo_comparison": (comparison.PURPOSE, run.link_id, run.link_revision, run.revision),
            "record_finding_from_run": (finding_authority.PURPOSE, run.pk, run.revision, finding.revision),
        }
        endpoint_checks = {
            item["upload"]: {"initiate_document_upload": (document_authority.PURPOSE, item["upload"], 1, 1)}
            for item in lineage
        }
        for item in lineage:
            endpoint_checks[item["version"]] = {
                "commit_document_version": (document_authority.PURPOSE, item["version"], 1, 1),
            }
            endpoint_checks[item["attempt"]] = {
                "request_extraction": (PURPOSE.lower(), item["attempt"], 1, 1),
                "accept_local_extraction_result": (PURPOSE.lower(), item["attempt"], 1, 2),
            }
            endpoint_checks[item["coverage"]] = {
                "confirm_mapped_scope_review": (scope_review_authority.PURPOSE, item["version"], 1, 1),
            }
        audits = []
        for effect, (member, operations) in expected.items():
            receipts = list(CommittedIntent.objects.filter(effect_id=effect).select_related("audit"))
            self.assertEqual({r.audit.operation for r in receipts}, operations)
            self.assertEqual(len(receipts), len(operations))
            for receipt in receipts:
                row = receipt.audit
                self.assertEqual((receipt.actor_id, row.actor_id, row.membership_id, row.organization_id,
                                  row.membership_revision, row.decision),
                                 (member.user_id, member.user_id, member.pk, self.case.organization_id,
                                  member.revision, "APPLIED"))
                self.assertEqual((row.purpose, row.resource_id, row.resource_revision, row.after_revision),
                                 endpoint_checks.get(effect, checks)[row.operation])
                self.assertEqual(row.before_revision, row.resource_revision)
                policy_revision = 1
                if row.operation == "create_trade_case":
                    grant = CaseGrant.objects.get(organization_id=self.case.organization_id,
                                                 action=case_authority.CREATE, revision=row.policy_revision)
                    self.assertEqual(grant.recipient_id, member.pk)
                    policy_revision = grant.revision
                elif row.operation == "initiate_document_upload":
                    policy_revision = UploadIntent.objects.get(pk=effect).upload_revision
                elif row.operation == "commit_document_version":
                    policy_revision = DocumentVersion.objects.get(pk=effect).commit_revision
                elif row.operation == "request_extraction":
                    policy_revision = ExtractionAttempt.objects.get(pk=effect).request_grant.revision
                self.assertEqual(row.policy_revision, policy_revision)
                audits.append({"effect": effect, "audit_and_receipt": receipt.pk, "actor": row.actor_id,
                               "membership": row.membership_id, "operation": row.operation, "purpose": row.purpose,
                               "resource": row.resource_id, "resource_revision": row.resource_revision,
                               "before": row.before_revision, "after": row.after_revision,
                               "policy": row.policy_revision})
        self.assertEqual(AuditDecisionRecord.objects.filter(pk__in=[row["audit_and_receipt"]
                                                                  for row in audits]).count(), len(audits))
        return audits

    def test_review_independence_exact_link_and_atomic_failure(self):
        self.assertEqual(self.run_row.link.mapping_ref, "syn-m307-mapping-b")
        self.assertEqual(self.stored().disposition, "OPEN")

    def test_tenant_rights_holds_and_no_leakage(self):
        before = self.state()
        foreign = self.requests["foreign"]
        missing_case = self.ex.source.intake.start(
            "IV-03", case=self.ex.source.foreign, family="COMMERCIAL_INVOICE",
            client=self.ex.source.intake.login("owner"),
        )
        self.assertEqual(missing_case.status_code, 404)
        for request, case_id in ((foreign, self.case.pk), (self.requests["owner"], self.ex.source.sibling.pk)):
            version = self.context["invoice"].version
            with self.assertRaises(source_read.Denied) as error:
                with source_read.open_verified_source(
                    request, case_id=case_id, document_id=version.document_id, version_id=version.pk,
                ):
                    self.fail("Unauthorized source disclosure")
            self.assertEqual(error.exception.args, ())
        self.test_no_inherited_access_or_role_bypass()
        self.test_independent_source_case_derivative_and_forged_bindings()
        self.test_both_endpoint_held_unknown_and_reviewer_only_o35()
        self.assertEqual(self.state(), before)

    def test_wrong_rule_intent_conflict_and_revoked_replay(self):
        before = self.state()
        link = self.run_row.link
        self.assert_denied(self.compare, link, rule_version="unqualified-rule")
        self.assert_denied(self.compare, link, expected_link_revision="2")
        right = self.comparison_rights["O23"]
        self.comparison_rights["O23"] = replace(right, reference=uuid4())
        with self.assertRaises(IntentConflict):
            self.compare(link, key=self.comparison_key)
        self.comparison_rights["O23"] = replace(right, validity=replace(right.validity, revoked=True))
        self.assert_denied(self.compare, link, key=self.comparison_key, reconcile_only=True)
        self.assertEqual(self.state(), before)

    def test_revocation_after_observed_lock_wait(self):
        self.test_revocation_while_waiting_for_exact_version_lock()
        print(json.dumps({"oracle": "recipient_revocation", "postgres_lock_wait_observed": True,
                          "disclosure": "DENIED"}), flush=True)


class QualifiedSupersessionCases(CaseCreation, ComparisonCases):
    def test_iv02_product_intake_preserves_the_s1_history(self):
        link = self.linked_pair()
        key = str(uuid4())
        result = self.run_comparison(link, key)
        self.assertEqual((result["comparison_outcome"], result["freshness"]), ("MATCHED", "CURRENT"))
        historical = ComparisonRun.objects.filter(link=link)
        before = list(historical.values())
        v1 = self.context["invoice"].version
        original = DocumentVersion.objects.filter(pk=v1.pk)
        original_snapshot = list(original.values())
        self.assertEqual(v1.fixture_id, "IV-01")
        v2 = self.ex.version("IV-02", document=v1.document_id)
        self.assertEqual((v2.organization_id, v2.case_id, v2.document_id, v2.number, v2.fixture_id),
                         (v1.organization_id, v1.case_id, v1.document_id, 2, "IV-02"))
        with self.assertRaises(source_read.Denied):
            self.run_comparison(link, key)
        # O36 derives freshness inside an owning PostgreSQL transaction (WP-M4-01).
        with transaction.atomic():
            from sign_in_fixture import enter
            enter(link.organization_id)
            self.assertEqual(comparison.project(historical.get())["freshness"], "STALE")
        self.assertEqual(list(historical.values()), before)
        self.assertEqual(list(original.values()), original_snapshot)
        self.assertTrue(CommittedIntent.objects.filter(effect_id=v2.pk, audit__operation="commit_document_version",
                                                       audit__decision="APPLIED").exists())
        print(json.dumps({"oracle": "S1_QUALIFIED_SUPERSESSION", "document": v1.document_id,
                          "IV-01": v1.pk, "IV-02": v2.pk, "prior_run": before[0]["id"],
                          "freshness": "STALE", "replay": "DENIED"}, default=str), flush=True)
