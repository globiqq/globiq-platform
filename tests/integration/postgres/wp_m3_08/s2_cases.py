"""O23 Mapping B proof, with separate disposable execution and result grants."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Event
from unittest.mock import patch
from uuid import UUID, uuid4

from django.db import DatabaseError, connection, connections, transaction
from django.db.models.query import QuerySet

from o22.s2.link_cases import LinkS2Cases
from globiq.capabilities.trade_execution.cases.services import UnresolvedIntent
from globiq.capabilities.trade_execution.comparison import services
from globiq.capabilities.trade_execution.comparison.models import ComparisonRun, RULE_ID, RULE_VERSION
from globiq.capabilities.trade_execution.documents.extraction_models import FieldCandidate
from globiq.capabilities.trade_execution.documents.models import DocumentVersion, UploadIntent
from globiq.capabilities.trade_execution.links import services as link_services
from globiq.capabilities.trade_execution.links.models import VersionScopeLink
from globiq.platform.audit.intents import IntentConflict
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
from globiq.platform.audit.services import Unavailable
from globiq.platform.authorization import comparison_authority as authority, link_authority
from globiq.platform.identity.membership.services import Denied
from scope_review_cases import snapshot
from sign_in_fixture import answer_lost, evidence_count


class ComparisonS2Cases(LinkS2Cases):
    def setUp(self):
        super().setUp()
        self.comparison_rights = {}
        self.enterContext(patch.object(authority, "qualified_grant", side_effect=self.comparison_grant))

    def comparison_grant(self, scope, action):
        grant = self.comparison_rights.get(action)
        return grant if grant and grant.scope == scope else None

    def linked_pair(self, *, audit=True):
        self.prepare_pair()
        if audit:
            self.link()
        else:
            # Simulate a persisted link with missing O22 commit evidence.
            with patch.object(link_services, "record_applied", return_value=None), \
                    patch.object(link_services, "record_receipt"):
                self.link()
        link = VersionScopeLink.objects.get(organization_id=self.scope[0])
        binding = self.grants["LINK_READ"].actor
        scope = authority.Scope(
            binding.actor_id, binding.person_id, binding.identity_revision, binding.membership_id,
            binding.membership_revision, self.scope[0], link.pk, link.revision, "syn-m307-mapping-b",
            self.grants["LINK_READ"].attestation_digest, (self.pair.invoice_version, self.pair.packing_version),
            self.grants["LINK_READ"].coverage, "demo_quantity_lot", RULE_ID, RULE_VERSION,
        )
        self.comparison_rights.update({
            authority.EXECUTE: authority.Grant(uuid4(), scope, authority.EXECUTE, authority.ISSUER, 1,
                                               frozenset(), self.grants["O22"].validity),
            authority.DISCLOSE: authority.Grant(uuid4(), scope, authority.DISCLOSE, authority.ISSUER, 1,
                                                authority.RESULT_FIELDS, self.grants["LINK_READ"].validity),
        })
        return link

    def compare(self, link, *, key=None, request=None, **overrides):
        args = dict(link_id=link.pk, key=key or str(uuid4()), expected_link_revision=str(link.revision),
                    mapping_ref=link_authority.S2.mapping_ref)
        return services.request_comparison(request or self.request, **(args | overrides))

    def evidence(self):
        # Include complete predecessor history and every persisted comparison.
        return snapshot(), list(ComparisonRun.objects.order_by("pk").values())

    def comparison_evidence(self):
        return evidence_count(self.scope[0], "comparison.request")

    def denied_comparison(self, link, **kwargs):
        before = self.evidence()
        with self.assertRaises(Denied) as exc:
            self.compare(link, **kwargs)
        self.assertEqual(str(exc.exception), "")
        self.assertEqual(self.evidence(), before)

    def control(self, link):
        before = self.evidence()
        with self.assertRaises(UnresolvedIntent):
            self.compare(link, reconcile_only=True)
        self.assertEqual(self.evidence(), before)

    def totals(self):
        audits = AuditDecisionRecord.objects.filter(organization_id=self.scope[0], operation=services.OPERATION)
        return (ComparisonRun.objects.filter(organization_id=self.scope[0]).count(), audits.count(),
                CommittedIntent.objects.filter(audit__in=audits).count())

    def test_exact_comparison_replay_and_lost_acknowledgement(self):
        link = self.linked_pair()
        self.control(link)
        key = str(uuid4())
        with answer_lost(services), self.assertRaises(Unavailable):
            self.compare(link, key=key)  # PostgreSQL has committed.
        self.assertEqual((self.totals(), self.comparison_evidence()), ((1, 1, 1), 1))
        result = self.compare(link, key=key, reconcile_only=True)
        self.assertEqual(self.compare(link, key=key), result)
        self.assertEqual(set(result), authority.RESULT_FIELDS)
        self.assertEqual((result["comparison_outcome"], result["freshness"], result["current_reliance"]),
                         ("POTENTIAL_DISCREPANCY", "CURRENT", "UNKNOWN"))
        self.assertEqual(result["differences"], [
            {"field": "quantity", "invoice_value": 100, "packing_list_value": 110, "uom": "carton"}
        ])
        self.assertEqual(result["differences"][0]["packing_list_value"] - result["differences"][0]["invoice_value"], 10)
        self.assertEqual(result["scope"], {"lot_ref": "LOT-SYN-A"})
        run = ComparisonRun.objects.get(pk=UUID(result["comparison_id"].removeprefix("cmp-syn-")))
        from sign_in_fixture import assert_trade_evidence
        assert_trade_evidence(self, run.pk, "comparison.request", "O23", "request_demo_comparison")
        self.assertEqual((run.link_id, run.invoice_version_id, run.packing_version_id, run.link_revision),
                         (link.pk, self.pair.invoice_version, self.pair.packing_version, 1))
        self.assertEqual((run.invoice_digest, run.packing_digest), (link.invoice_digest, link.packing_digest))
        self.assertEqual(self.totals(), (1, 1, 1))
        current = self.comparison_rights[authority.EXECUTE]
        self.comparison_rights[authority.EXECUTE] = replace(current, reference=uuid4())
        with self.assertRaises(IntentConflict):
            self.compare(link, key=key)
        self.assertEqual(self.totals(), (1, 1, 1))

    def test_link_read_cannot_supply_execution_or_disclosure(self):
        link = self.linked_pair()
        self.control(link)
        self.assertEqual(self.read()["reference"], link.pk)
        for action in (authority.EXECUTE, authority.DISCLOSE):
            saved = self.comparison_rights.pop(action)
            self.denied_comparison(link)
            self.comparison_rights[action] = saved
        key = str(uuid4())
        self.compare(link, key=key)
        for action, grant in self.comparison_rights.copy().items():
            for validity in (replace(grant.validity, revoked=True),
                             replace(grant.validity, expires_at=self.epoch)):
                self.comparison_rights[action] = replace(grant, validity=validity)
                self.denied_comparison(link, key=key)
            self.comparison_rights[action] = grant
        disclosure = self.comparison_rights[authority.DISCLOSE]
        self.comparison_rights[authority.DISCLOSE] = replace(disclosure, fields=frozenset({"differences"}))
        self.denied_comparison(link, key=key)
        self.assertEqual(self.totals(), (1, 1, 1))

    def test_no_effect_without_consistent_o22_receipt(self):
        link = self.linked_pair(audit=False)
        self.denied_comparison(link)
        self.assertEqual(self.totals(), (0, 0, 0))

    def test_wrong_tenant_mapping_rule_and_exact_source(self):
        link = self.linked_pair()
        self.control(link)
        for overrides in ({"mapping_ref": link_authority.MAPPING}, {"mapping_ref": "unknown"},
                          {"rule_id": "unknown"}, {"rule_version": "trade-qualified"},
                          {"expected_link_revision": "2"}, {"link_id": uuid4()},
                          {"request": self.ex.source.request("foreign")}):
            self.denied_comparison(link, **overrides)
        grant = self.comparison_rights[authority.EXECUTE]
        for scope in (replace(grant.scope, source_versions=grant.scope.source_versions[::-1]),
                      replace(grant.scope, coverage_ids=grant.scope.coverage_ids[::-1]),
                      replace(grant.scope, attestation_digest="0" * 64)):
            self.comparison_rights[authority.EXECUTE] = replace(grant, scope=scope)
            self.denied_comparison(link)

    def test_missing_exact_quantity_candidate(self):
        link = self.linked_pair()
        self.control(link)
        candidate_id = self.context["invoice"].candidate_ids[1]
        # A referenced candidate cannot be deleted even by the fixture custodian.
        with self.assertRaises(DatabaseError) as error, transaction.atomic(using="custody"):
            with connections["custody"].cursor() as cursor:
                cursor.execute("DELETE FROM identity_fieldcandidate WHERE id = %s", (candidate_id,))
        self.assertEqual(error.exception.__cause__.sqlstate, "23503")

        original = QuerySet.filter

        def missing_quantity(query, *args, **kwargs):
            if query.model is FieldCandidate and kwargs.get("field_key") == "quantity":
                kwargs["pk"] = 0
            return original(query, *args, **kwargs)

        # Inject a missing exact read while still running the real scoped SQL.
        with patch.object(QuerySet, "filter", missing_quantity):
            self.denied_comparison(link)

    def test_supersession_denies_replay_and_preserves_history(self):
        link = self.linked_pair()
        key = str(uuid4())
        self.compare(link, key=key)
        # The same owning transaction derives CURRENT before the custody seed, so
        # the later failure is caused by the unqualified lineage, not the transaction.
        with transaction.atomic():
            from sign_in_fixture import enter
            enter(link.organization_id)
            self.assertEqual(services.project(ComparisonRun.objects.get(link=link))["freshness"], "CURRENT")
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
        self.denied_comparison(link, key=key)
        self.denied_comparison(link)
        stored = ComparisonRun.objects.get(link=link)
        self.assertEqual(stored.freshness_at_creation, "CURRENT")
        # WP-M4-01 (Founder GO): this custody-only successor has no committed
        # O13 receipt and no approved S2 successor exists, so O36 reports the
        # lineage as unavailable instead of STALE. History is unchanged.
        with self.assertRaises(Unavailable) as unavailable, transaction.atomic():
            from sign_in_fixture import enter
            enter(stored.organization_id)
            services.project(stored)
        self.assertEqual(str(unavailable.exception), "Comparison dependency lineage unavailable")
        self.assertEqual(stored.comparison_outcome, "POTENTIAL_DISCREPANCY")

    def test_held_and_unknown_on_each_endpoint(self):
        link = self.linked_pair()
        self.control(link)
        for side, ctx in self.context.items():
            for row in ctx.coverage["histories"]:
                if row["expected"] in ("HELD", "UNKNOWN"):
                    with self.subTest(side=side, history=row["id"]):
                        self.histories[ctx.scope] = row["id"]
                        self.denied_comparison(link)
            self.histories[ctx.scope] = f"{side}-clear"

    def test_revocation_after_sequence_lock_wait(self):
        link = self.linked_pair()
        self.control(link)
        ready = Event()
        pids = []
        request = self.ex.source.request("reviewer")

        def submit():
            try:
                with connection.cursor() as cursor:
                    cursor.execute("SELECT pg_backend_pid()")
                    pids.append(cursor.fetchone()[0])
                ready.set()
                return self.compare(link, request=request)
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=1) as pool:
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0)), pg_backend_pid()",
                                   (f"globiq.comparison.sequence:{link.pk}",))
                    blocker = cursor.fetchone()[1]
                waiter = pool.submit(submit)
                self.assertTrue(ready.wait(10))
                self.wait_for_block(blocker, pids[0])
                grant = self.comparison_rights[authority.EXECUTE]
                self.comparison_rights[authority.EXECUTE] = replace(
                    grant, validity=replace(grant.validity, revoked=True),
                )
            with self.assertRaises(Denied):
                waiter.result(timeout=20)
        self.assertEqual(self.totals(), (0, 0, 0))

    def test_concurrent_duplicates_commit_once(self):
        link = self.linked_pair()
        key = str(uuid4())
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
                return self.compare(link, key=key, request=request)
            finally:
                connections.close_all()

        second_request = self.ex.source.request("reviewer")
        with patch.object(services, "record_applied", side_effect=pause), ThreadPoolExecutor(max_workers=2) as pool:
            first = pool.submit(submit, "first", self.request)
            try:
                self.assertTrue(entered.wait(10))
                second = pool.submit(submit, "second", second_request)
                self.assertTrue(second_ready.wait(10))
                self.wait_for_block(pids["first"], pids["second"])
            finally:
                release.set()
            self.assertEqual(first.result(timeout=20), second.result(timeout=20))
        self.assertEqual(self.totals(), (1, 1, 1))

    def test_effect_audit_receipt_and_postwrite_disclosure_rollback(self):
        link = self.linked_pair()
        self.control(link)
        for table, person in (("identity_comparisonrun", "actor_id"), ("identity_auditdecisionrecord", "actor_id"),
                              ("identity_committedintent", "actor_id"), ("identity_authorizationevidence", "user_id")):
            before = self.evidence()
            with connections["custody"].cursor() as cursor:
                cursor.execute(f"ALTER TABLE {table} ADD CONSTRAINT o23_s2_failure "
                               f"CHECK ({person} <> {int(link.actor_id)}) NOT VALID")
            try:
                with self.assertRaises(Unavailable) as error:
                    self.compare(link)
                sql_error = error.exception.__context__.__cause__
                self.assertEqual((sql_error.sqlstate, sql_error.diag.constraint_name), ("23514", "o23_s2_failure"))
                self.assertEqual((self.evidence(), self.comparison_evidence()), (before, 0))
            finally:
                with connections["custody"].cursor() as cursor:
                    cursor.execute(f"ALTER TABLE {table} DROP CONSTRAINT o23_s2_failure")
        record = services.record_applied

        def revoke_at_response(intent, decision):
            value = record(intent, decision)
            self.comparison_rights.pop(authority.DISCLOSE)
            return value

        with patch.object(services, "record_applied", side_effect=revoke_at_response):
            self.denied_comparison(link)
        self.assertEqual(self.totals(), (0, 0, 0))
