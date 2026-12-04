"""PostgreSQL product authorization and exact DTO oracles for O25/O26."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import json
from threading import Event
from unittest.mock import patch
from uuid import uuid4

from django.db import connection, connections, transaction

from globiq.capabilities.trade_execution.comparison import projection_queries as queries, recipient_dtos
from globiq.capabilities.trade_execution.documents import source_read
from globiq.capabilities.trade_execution.documents.models import DocumentVersion, UploadIntent
from globiq.capabilities.trade_execution.findings.models import Finding
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
from globiq.platform.authorization import comparison_authority, comparison_projection_authority as auth
from globiq.platform.decision_qualification import services as reliance
from globiq.platform.identity.services import resolve, session_digest
from wp_m3_09.finding_cases import FindingCases


class ProjectionCases(FindingCases):
    def setUp(self):
        super().setUp()
        self.run_row = self.prepare_run()
        self.submit()  # Establish the pre-existing OPEN Finding via O27.
        original = auth.OriginalExecution(
            self.grants["LINK_READ"], self.comparison_rights[comparison_authority.EXECUTE],
            self.comparison_rights[comparison_authority.DISCLOSE],
        )
        self.history = {self.run_row.pk: original}
        self.recipient_rights = {}
        self.enterContext(patch.object(auth, "original_execution", side_effect=self.history.get))
        self.enterContext(patch.object(auth, "qualified_grant", side_effect=self.lookup_right))
        self.requests = {label: self.ex.source.request(label)
                         for label in ("owner", "detail_reviewer", "viewer", "admin", "foreign")}
        self.requests["reviewer"] = self.request
        for label, action in (("owner", auth.DETAIL), ("detail_reviewer", auth.DETAIL), ("viewer", auth.SUMMARY)):
            self.provision_recipient(label, action)

    def lookup_right(self, scope, action):
        return self.recipient_rights.get((scope.actor_id, action))

    def provision_recipient(self, label, action):
        request = self.requests[label]
        actor = resolve(request)[1]
        member = self.ex.source.actors[label]
        run = self.run_row
        scope = auth.Scope(
            actor.user_id, actor.person_id, session_digest(request), member.pk, member.revision, member.role,
            member.organization_id, self.scope[1], run.pk, run.revision, run.link_id, run.link_revision,
            run.link.mapping_ref, self.grants["LINK_READ"].attestation_digest,
            ((self.pair.invoice_document, self.pair.invoice_version, self.context["invoice"].version.digest),
             (self.pair.packing_document, self.pair.packing_version, self.context["packing"].version.digest)),
            auth.PURPOSE,
        )
        period = self.grants["LINK_READ"].validity
        fields = auth.DETAIL_FIELDS if action == auth.DETAIL else auth.SUMMARY_FIELDS
        visibility = auth.Right("QUALIFIED_CASE" if action == auth.DETAIL else "LIFECYCLE_ONLY",
                                scope.case_id, frozenset(), period)
        sources = (tuple(auth.Right("DISCLOSE_FROM_SOURCE", item[1], fields, period) for item in scope.sources)
                   if action == auth.DETAIL else ())
        derivative = auth.Right("RESULT" if action == auth.DETAIL else "SUMMARY", run.pk, fields, period)
        self.recipient_rights[(actor.user_id, action)] = auth.Grant(
            scope, action, auth.ISSUER, 1, period, visibility, sources, derivative, False,
        )

    def query(self, label, action, **kwargs):
        fn = queries.get_comparison_detail if action == auth.DETAIL else queries.get_comparison_lifecycle_summary
        args = {"run_id": self.run_row.pk, "expected_revision": self.run_row.revision}
        return fn(self.requests[label], **(args | kwargs))

    def state(self):
        return self.evidence(), list(Finding.objects.order_by("pk").values())

    def test_three_distinct_recipients_and_exact_serialized_outputs(self):
        before = self.state()
        run = self.run_row
        expected_detail = {
            "representation": "DETAILED_COMPARISON", "comparison_id": f"cmp-syn-{run.pk}",
            "source_versions": [str(self.pair.invoice_version), str(self.pair.packing_version)],
            "link_confirmation_id": str(run.link_id), "scope": {"lot_ref": "LOT-SYN-A"},
            "comparison_outcome": "POTENTIAL_DISCREPANCY", "freshness": "CURRENT",
            "current_reliance": "UNKNOWN", "differences": [
                {"field": "quantity", "invoice_value": 100, "packing_list_value": 110, "uom": "carton"}
            ],
        }
        expected_summary = {"representation": "LIFECYCLE_SUMMARY",
                            "comparison": {"execution_state": "COMPLETED", "freshness": "CURRENT"}}
        reads = (("owner", auth.DETAIL, expected_detail), ("detail_reviewer", auth.DETAIL, expected_detail),
                 ("viewer", auth.SUMMARY, expected_summary))
        self.assertEqual(len({resolve(self.requests[label])[1].user_id for label, _, _ in reads}
                             | {run.actor_id}), 4)
        # Current recipient reads use the actual original execution grants as
        # provenance. Neither live O23 grant lookup nor execution may be used.
        with patch.object(comparison_authority, "qualified_grant", side_effect=AssertionError):
            for label, action, expected in reads:
                with self.assertLogs(queries.logger, "INFO") as logs:
                    actual = json.loads(json.dumps(self.query(label, action)))
                self.assertEqual(actual, expected)
                self.assertEqual([r.getMessage() for r in logs.records],
                                 [f"Synthetic comparison projection disclosed: {action}"])
                print(json.dumps({"recipient": label, "action": action, "dto": actual}), flush=True)
        with patch.object(recipient_dtos, "detail", side_effect=AssertionError):
            self.assertEqual(self.query("viewer", auth.SUMMARY), expected_summary)
        self.assertEqual(self.state(), before)

    def test_no_inherited_access_or_role_bypass(self):
        before = self.state()
        self.assertEqual(self.query("viewer", auth.SUMMARY)["comparison"]["execution_state"], "COMPLETED")
        for label, action in (("viewer", auth.DETAIL), ("owner", auth.SUMMARY),
                              ("admin", auth.DETAIL), ("admin", auth.SUMMARY),
                              ("reviewer", auth.DETAIL), ("detail_reviewer", auth.SUMMARY)):
            self.assert_denied(self.query, label, action)
        self.assert_denied(self.compare, self.run_row.link, request=self.requests["viewer"])
        self.assert_denied(self.view, self.stored().pk, request=self.requests["viewer"])
        version = self.context["invoice"].version

        def read_original(label):
            with source_read.open_verified_source(
                self.requests[label], case_id=version.case_id, document_id=version.document_id,
                version_id=version.pk,
            ):
                self.fail("A projection grant improperly authorized original source access")

        self.assert_denied(read_original, "viewer")
        self.assert_denied(read_original, "detail_reviewer")
        self.assertEqual(self.state(), before)

    def test_neutral_missing_foreign_hidden_and_wrong_revision(self):
        before = self.state()
        with self.assertNoLogs(queries.logger, "INFO"):
            self.assert_denied(self.query, "viewer", auth.SUMMARY, run_id=uuid4())
            self.assert_denied(self.query, "foreign", auth.DETAIL)
            self.assert_denied(self.query, "viewer", auth.SUMMARY, expected_revision=2)
            member = self.ex.source.actors["viewer"]
            self.recipient_rights.pop((member.user_id, auth.SUMMARY))
            self.assert_denied(self.query, "viewer", auth.SUMMARY)
        self.assertEqual(self.state(), before)

    def test_independent_source_case_derivative_and_forged_bindings(self):
        before = self.state()
        for label, action in (("owner", auth.DETAIL), ("viewer", auth.SUMMARY)):
            member = self.ex.source.actors[label]
            k = (member.user_id, action)
            grant = self.recipient_rights[k]
            invalid = [
                replace(grant, case_visibility=None), replace(grant, derivative=None),
                replace(grant, audit_required=True), replace(grant, audit_required=None),
                replace(grant, validity=replace(grant.validity, revoked=True)),
                replace(grant, validity=replace(grant.validity, expires_at=self.epoch)),
                replace(grant, derivative=replace(grant.derivative, fields=frozenset())),
            ]
            if action == auth.DETAIL:
                invalid.append(replace(grant, source_rights=grant.source_rights[:1]))
                invalid.append(replace(grant, source_rights=grant.source_rights[::-1]))
            for forged in (
                {"actor_id": member.user_id + 1}, {"person_id": uuid4()}, {"session_ref": "forged"},
                {"organization_id": uuid4()}, {"case_id": uuid4()}, {"membership_id": uuid4()},
                {"membership_revision": 2}, {"role": "REVIEWER" if label == "viewer" else "VIEWER"},
                {"sources": grant.scope.sources[::-1]}, {"run_revision": 2}, {"link_id": uuid4()},
            ):
                invalid.append(replace(grant, scope=replace(grant.scope, **forged)))
            for unauthorized in invalid:
                self.recipient_rights[k] = unauthorized
                self.assert_denied(self.query, label, action)
            self.recipient_rights[k] = grant
        self.assertEqual(self.state(), before)

    def test_missing_and_inconsistent_committed_evidence(self):
        run = self.run_row
        original = self.history.pop(run.pk)
        self.assert_denied(self.query, "viewer", auth.SUMMARY)
        self.history[run.pk] = replace(original, execute=replace(original.execute, reference=uuid4()))
        self.assert_denied(self.query, "viewer", auth.SUMMARY)
        self.history[run.pk] = original
        receipt = CommittedIntent.objects.get(effect_id=run.pk)
        for model, field, value in (
            (AuditDecisionRecord, "actor_id", self.ex.source.actors["owner"].user_id),
            (CommittedIntent, "payload_digest", "0" * 64), (CommittedIntent, "effect_id", uuid4()),
        ):
            rows = model.objects.using("custody").filter(pk=receipt.pk)
            old = rows.values_list(field, flat=True).get()
            rows.update(**{field: value})
            try:
                self.assert_denied(self.query, "viewer", auth.SUMMARY)
                self.assert_denied(self.query, "owner", auth.DETAIL)
            finally:
                rows.update(**{field: old})

    def test_both_endpoint_held_unknown_and_reviewer_only_o35(self):
        before = self.state()
        for side, ctx in self.context.items():
            for row in ctx.coverage["histories"]:
                if row["expected"] in ("HELD", "UNKNOWN"):
                    with self.subTest(side=side, history=row["id"]):
                        self.histories[ctx.scope] = row["id"]
                        self.assert_denied(self.query, "viewer", auth.SUMMARY)
                        self.assert_denied(self.query, "owner", auth.DETAIL)
            self.histories[ctx.scope] = f"{side}-clear"
        with transaction.atomic():
            args = {"case_id": self.scope[1], "document_id": self.pair.invoice_document,
                    "version_id": self.pair.invoice_version, "expected": reliance.Revisions(1, 1, 1, 1)}
            self.assertIs(reliance.evaluate(self.request, **args).outcome, reliance.Outcome.VERIFIED_NO_HOLD)
            self.assertIs(reliance.evaluate(self.requests["viewer"], **args).outcome, reliance.Outcome.UNKNOWN)
            self.assert_denied(reliance.require_comparison_disclosure_clearance, self.requests["viewer"],
                               run_id=self.run_row.pk, expected_revision=1, action=auth.DETAIL)
            self.assert_denied(reliance.require_comparison_disclosure_clearance, self.request,
                               run_id=self.run_row.pk, expected_revision=1, action=auth.DETAIL)
            viewer_id = self.ex.source.actors["viewer"].user_id
            self.recipient_rights.pop((viewer_id, auth.SUMMARY))
            self.assert_denied(reliance.require_comparison_disclosure_clearance, self.requests["viewer"],
                               run_id=self.run_row.pk, expected_revision=1, action=auth.SUMMARY)
        self.assertEqual(self.state(), before)

    def test_revocation_while_waiting_for_exact_version_lock(self):
        before = self.state()
        ready, pids = Event(), []

        def submit():
            try:
                with connection.cursor() as cursor:
                    cursor.execute("SELECT pg_backend_pid()")
                    pids.append(cursor.fetchone()[0])
                ready.set()
                return self.query("viewer", auth.SUMMARY)
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=1) as pool:
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0)), pg_backend_pid()",
                                   (f"globiq.reliance:{self.pair.invoice_version}",))
                    blocker = cursor.fetchone()[1]
                waiter = pool.submit(submit)
                self.assertTrue(ready.wait(10))
                self.wait_for_block(blocker, pids[0])
                key = (self.ex.source.actors["viewer"].user_id, auth.SUMMARY)
                grant = self.recipient_rights[key]
                self.recipient_rights[key] = replace(grant, validity=replace(grant.validity, revoked=True))
            self.assert_denied(waiter.result, timeout=20)
        self.assertEqual(self.state(), before)

    def test_unqualified_supersession_denies_both_and_preserves_history(self):
        version = self.context["invoice"].version
        with transaction.atomic(using="custody"):
            intent = UploadIntent.objects.using("custody").get(pk=version.intent_id)
            intent.pk, intent.version_id = uuid4(), uuid4()
            intent.document_id = intent.new_document_id = version.document_id
            intent.expected_version = 1
            intent.save(using="custody", force_insert=True)
            DocumentVersion.objects.using("custody").create(
                id=intent.version_id, organization_id=version.organization_id, case_id=version.case_id,
                document_id=version.document_id, intent_id=intent.pk, number=2, fixture_id=version.fixture_id,
                digest=version.digest, byte_count=version.byte_count, maker_actor_id=version.maker_actor_id,
                maker_membership_id=version.maker_membership_id, commit_revision=2,
            )
        before = self.state()
        self.assert_denied(self.query, "viewer", auth.SUMMARY)
        self.assert_denied(self.query, "owner", auth.DETAIL)
        self.assertEqual(self.state(), before)
