"""O27 and O28 product proofs with process-local synthetic grants."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Event
from unittest.mock import patch
from uuid import uuid4

from django.db import DatabaseError, connection, connections, transaction
from django.urls import NoReverseMatch, reverse

from globiq.capabilities.trade_execution.cases.services import UnresolvedIntent
from globiq.capabilities.trade_execution.comparison import services as comparison
from globiq.capabilities.trade_execution.comparison.models import ComparisonRun
from globiq.capabilities.trade_execution.documents.models import DocumentVersion, UploadIntent
from globiq.capabilities.trade_execution.findings import services
from globiq.capabilities.trade_execution.findings.models import Finding
from globiq.platform.audit.intents import IntentConflict
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
from globiq.platform.audit.services import Unavailable
from globiq.platform.authorization import finding_authority as auth, link_authority
from globiq.platform.identity.membership.services import Denied
from wp_m3_08.s2_cases import ComparisonS2Cases


class FindingCases(ComparisonS2Cases):
    def setUp(self):
        super().setUp()
        self.finding_rights = {}
        self.enterContext(patch.object(auth, "qualified_grant", side_effect=self.finding_grant))

    def finding_grant(self, scope, action):
        grant = self.finding_rights.get(action)
        return grant if grant is not None and grant.scope == scope else None

    def prepare_run(self, *, with_receipt=True):
        link = self.linked_pair()
        if with_receipt:
            self.compare(link)
        else:
            with patch.object(comparison, "record_applied", return_value=None), \
                    patch.object(comparison, "record_receipt"):
                self.compare(link)
        self.run_row = run = ComparisonRun.objects.get(link=link)
        receipt = CommittedIntent.objects.filter(effect_id=run.pk).first()
        actor = self.grants["LINK_READ"].actor
        profile = link_authority.S2
        scope = auth.Scope(
            actor.actor_id, actor.person_id, actor.identity_revision, actor.membership_id,
            actor.membership_revision, self.scope[0], self.scope[1], run.pk, run.revision,
            link.pk, link.revision, profile.mapping_ref, profile.revision, profile.attestation_ref,
            profile.attestation_digest, (self.pair.invoice_version, self.pair.packing_version),
            (self.context["invoice"].version.digest, self.context["packing"].version.digest),
            self.grants["LINK_READ"].coverage,
            tuple(self.context[side].candidate_ids[1] for side in ("invoice", "packing")),
            receipt.pk if receipt else uuid4(), auth.PURPOSE, run.rule_id, run.rule_version, "quantity",
        )
        for action, fields in ((auth.EXECUTE, frozenset()), (auth.DISCLOSE, auth.PROJECTION)):
            self.finding_rights[action] = auth.Grant(uuid4(), scope, action, auth.ISSUER, 1,
                                                     fields, self.grants["LINK_READ"].validity)
        return run

    def submit(self, *, key=None, request=None, revision=1, reconcile_only=False):
        return services.record_finding(
            request or self.request, run_id=self.run_row.pk, expected_run_revision=revision,
            key=key or str(uuid4()), reconcile_only=reconcile_only,
        )

    def view(self, finding_id, *, request=None, revision=1):
        return services.get_finding(request or self.request, finding_id=finding_id, expected_revision=revision)

    def stored(self):
        return Finding.objects.get(run=self.run_row)

    def finding_totals(self):
        audits = AuditDecisionRecord.objects.filter(organization_id=self.scope[0], operation=services.OPERATION)
        return (Finding.objects.filter(run=self.run_row).count(), audits.count(),
                CommittedIntent.objects.filter(audit__in=audits).count())

    def assert_denied(self, command, *args, **kwargs):
        with self.assertRaises(Denied) as error:
            command(*args, **kwargs)
        self.assertEqual(error.exception.args, ())

    def test_exact_finding_projection_audit_and_reconciliation(self):
        run = self.prepare_run()
        before = self.evidence()[1]
        with self.assertRaises(UnresolvedIntent):
            self.submit(reconcile_only=True)
        read_right = self.finding_rights.pop(auth.DISCLOSE)
        key = str(uuid4())
        self.assertIsNone(self.submit(key=key))
        finding = self.stored()
        self.assert_denied(self.view, finding.pk)
        self.assertIsNone(self.submit(key=key, reconcile_only=True))
        self.assertIsNone(self.submit(key=key))
        self.finding_rights.pop(auth.EXECUTE)
        self.finding_rights[auth.DISCLOSE] = read_right
        self.assertEqual(self.view(finding.pk), {"finding_id": finding.pk, "revision": 1,
                                                 "field": "quantity", "disposition": "OPEN"})
        audit = CommittedIntent.objects.get(effect_id=finding.pk).audit
        self.assertEqual((finding.run_id, finding.run.link_id, finding.actor_id, finding.membership_id,
                          finding.person_id, audit.resource_id, audit.after_revision),
                         (run.pk, run.link_id, read_right.scope.actor_id, read_right.scope.membership_id,
                          read_right.scope.person_id, run.pk, 1))
        self.assertEqual((finding.run.invoice_version_id, finding.run.packing_version_id),
                         (self.pair.invoice_version, self.pair.packing_version))
        self.assertEqual((finding.run.link.invoice_coverage_id, finding.run.link.packing_coverage_id),
                         self.grants["LINK_READ"].coverage)
        self.assertEqual(self.evidence()[1], before)
        self.assertEqual(self.finding_totals(), (1, 1, 1))

    def test_missing_comparison_receipt(self):
        self.prepare_run(with_receipt=False)
        self.assert_denied(self.submit)
        self.assertEqual(self.finding_totals(), (0, 0, 0))

    def test_corrupt_comparison_receipt_audit_outcome_and_revision(self):
        run = self.prepare_run()
        self.assert_denied(self.submit, revision=2)
        receipt = CommittedIntent.objects.get(effect_id=run.pk)
        for model, pk, updates in (
            (ComparisonRun, run.pk, {"comparison_outcome": "MATCHED"}),
            (AuditDecisionRecord, receipt.pk, {"policy_revision": 2}),
            (CommittedIntent, receipt.pk, {"payload_digest": "0" * 64}),
        ):
            original = model.objects.using("custody").values(*updates).get(pk=pk)
            model.objects.using("custody").filter(pk=pk).update(**updates)
            try:
                self.assert_denied(self.submit)
            finally:
                model.objects.using("custody").filter(pk=pk).update(**original)
        self.assertEqual(self.finding_totals(), (0, 0, 0))

    def test_disclosure_requires_committed_finding_evidence(self):
        self.prepare_run()
        scope = self.finding_rights[auth.EXECUTE].scope
        finding = Finding.objects.create(
            run=self.run_row, actor_id=scope.actor_id, person_id=scope.person_id,
            identity_revision=scope.identity_revision, membership_id=scope.membership_id,
            membership_revision=scope.membership_revision, grant_ref=uuid4(), grant_revision=1,
        )
        self.assert_denied(self.view, finding.pk)
        self.assert_denied(self.view, uuid4())
        self.assertEqual(self.finding_totals(), (1, 0, 0))

    def test_independent_grants_and_exact_actor_tenant_source(self):
        self.prepare_run()
        execute = self.finding_rights.pop(auth.EXECUTE)
        self.assert_denied(self.submit)  # O23 and LINK_READ are still valid.
        for validity in (replace(execute.validity, revoked=True), replace(execute.validity, expires_at=self.epoch)):
            self.finding_rights[auth.EXECUTE] = replace(execute, validity=validity)
            self.assert_denied(self.submit)
        for changes in (
            {"actor_id": execute.scope.actor_id + 1}, {"membership_id": uuid4()}, {"case_id": uuid4()},
            {"organization_id": uuid4()}, {"version_ids": execute.scope.version_ids[::-1]},
            {"link_revision": 2}, {"attestation_digest": "0" * 64}, {"person_id": uuid4()},
        ):
            self.finding_rights[auth.EXECUTE] = replace(execute, scope=replace(execute.scope, **changes))
            self.assert_denied(self.submit)
        self.finding_rights[auth.EXECUTE] = execute
        for label in ("foreign", "admin", "owner"):
            self.assert_denied(self.submit, request=self.ex.source.request(label))
        self.submit()
        finding = self.stored()
        read = self.finding_rights.pop(auth.DISCLOSE)
        self.assert_denied(self.view, finding.pk)
        self.assert_denied(self.view, uuid4())
        for unqualified in (
            replace(read, validity=replace(read.validity, revoked=True)),
            replace(read, validity=replace(read.validity, expires_at=self.epoch)),
            replace(read, fields=read.fields | {"outcome"}),
            replace(read, reference=execute.reference),
        ):
            self.finding_rights[auth.DISCLOSE] = unqualified
            self.assert_denied(self.view, finding.pk)
        self.finding_rights[auth.DISCLOSE] = read
        self.assert_denied(self.view, finding.pk, revision=2)
        for label in ("foreign", "admin", "owner"):
            self.assert_denied(self.view, finding.pk, request=self.ex.source.request(label))
        self.assertEqual(self.finding_totals(), (1, 1, 1))

    def test_holds_unknown_and_supersession_preserve_history(self):
        self.prepare_run()
        key = str(uuid4())
        self.submit(key=key)
        finding = self.stored()
        before = list(Finding.objects.filter(pk=finding.pk).values())
        for side, ctx in self.context.items():
            for row in ctx.coverage["histories"]:
                if row["expected"] in ("HELD", "UNKNOWN"):
                    with self.subTest(side=side, history=row["id"]):
                        self.histories[ctx.scope] = row["id"]
                        self.assert_denied(self.submit, key=key)
                        self.assert_denied(self.view, finding.pk)
            self.histories[ctx.scope] = f"{side}-clear"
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
        self.assert_denied(self.submit, key=key)
        self.assert_denied(self.view, finding.pk)
        self.assertEqual(list(Finding.objects.filter(pk=finding.pk).values()), before)
        self.assertEqual(self.finding_totals(), (1, 1, 1))

    def test_conflict_on_changed_authority_and_different_key(self):
        self.prepare_run()
        key = str(uuid4())
        self.submit(key=key)
        execute = self.finding_rights[auth.EXECUTE]
        self.finding_rights[auth.EXECUTE] = replace(execute, validity=replace(execute.validity, revision=2))
        with self.assertRaises(IntentConflict):
            self.submit(key=key)
        with self.assertRaises(IntentConflict):
            self.submit()
        self.assertEqual(self.finding_totals(), (1, 1, 1))

    def test_revocation_after_observed_lock_wait(self):
        run = self.prepare_run()
        ready = Event()
        pids = []
        request = self.ex.source.request("reviewer")
        with ThreadPoolExecutor(max_workers=1) as pool:
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0)), pg_backend_pid()",
                                   (f"globiq.finding.quantity:{run.pk}",))
                    blocker = cursor.fetchone()[1]
                waiter = pool.submit(self.submit_in_connection, request, str(uuid4()), pids, ready)
                self.assertTrue(ready.wait(10))
                self.wait_for_block(blocker, pids[0])
                grant = self.finding_rights[auth.EXECUTE]
                self.finding_rights[auth.EXECUTE] = replace(grant, validity=replace(grant.validity, revoked=True))
            with self.assertRaises(Denied):
                waiter.result(timeout=20)
        self.assertEqual(self.finding_totals(), (0, 0, 0))

    def submit_in_connection(self, request, key, pids, ready):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT pg_backend_pid()")
                pids.append(cursor.fetchone()[0])
            ready.set()
            return self.submit(request=request, key=key)
        finally:
            connections.close_all()

    def test_concurrent_duplicate_requests_commit_once(self):
        self.prepare_run()
        key = str(uuid4())
        entered, release, first_ready, second_ready = Event(), Event(), Event(), Event()
        first_pids, second_pids = [], []
        record = services.record_applied

        def pause(intent, decision):
            entered.set()
            self.assertTrue(release.wait(20))
            return record(intent, decision)

        second_request = self.ex.source.request("reviewer")
        with patch.object(services, "record_applied", side_effect=pause), ThreadPoolExecutor(max_workers=2) as pool:
            first = pool.submit(self.submit_in_connection, self.request, key, first_pids, first_ready)
            try:
                self.assertTrue(first_ready.wait(10))
                self.assertTrue(entered.wait(10))
                second = pool.submit(self.submit_in_connection, second_request, key, second_pids, second_ready)
                self.assertTrue(second_ready.wait(10))
                self.wait_for_block(first_pids[0], second_pids[0])
            finally:
                release.set()
            self.assertIsNone(first.result(timeout=20))
            self.assertIsNone(second.result(timeout=20))
        self.assertEqual(self.finding_totals(), (1, 1, 1))

    def test_effect_audit_and_receipt_database_failures_roll_back(self):
        run = self.prepare_run()
        original = self.evidence()
        for table in ("identity_finding", "identity_auditdecisionrecord", "identity_committedintent"):
            with connections["custody"].cursor() as cursor:
                cursor.execute(f"ALTER TABLE {table} ADD CONSTRAINT finding_injected_failure "
                               f"CHECK (actor_id <> {int(run.actor_id)}) NOT VALID")
            try:
                with self.assertRaises(Unavailable) as failure:
                    self.submit()
                error = failure.exception.__context__.__cause__
                self.assertEqual((error.sqlstate, error.diag.constraint_name), ("23514", "finding_injected_failure"))
                self.assertEqual(self.finding_totals(), (0, 0, 0))
                self.assertEqual(self.evidence(), original)
            finally:
                with connections["custody"].cursor() as cursor:
                    cursor.execute(f"ALTER TABLE {table} DROP CONSTRAINT finding_injected_failure")
        record = services.record_applied

        def revoke_after_receipt(intent, decision):
            record(intent, decision)
            self.finding_rights.pop(auth.EXECUTE)

        with patch.object(services, "record_applied", side_effect=revoke_after_receipt):
            self.assert_denied(self.submit)
        self.assertEqual(self.finding_totals(), (0, 0, 0))
        self.assertEqual(self.evidence(), original)

    def test_postgres_foreign_key_uniqueness_and_immutable_history(self):
        self.prepare_run()
        self.submit()
        finding = self.stored()
        before = list(Finding.objects.filter(pk=finding.pk).values())
        for sql in ("UPDATE identity_finding SET revision = 2", "DELETE FROM identity_finding",
                    "TRUNCATE identity_finding"):
            with self.assertRaises(DatabaseError) as error, transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(sql)
            self.assertEqual(error.exception.__cause__.sqlstate, "42501")
        for changed, state in (({}, "23505"), ({"run_id": uuid4()}, "23503"),
                               ({"revision": 0}, "23514"), ({"disposition": "DONE"}, "23514")):
            with self.assertRaises(DatabaseError) as error, transaction.atomic():
                copy = before[0] | changed | {"id": uuid4()}
                Finding.objects.create(**copy)
                with connection.cursor() as cursor:
                    cursor.execute("SET CONSTRAINTS ALL IMMEDIATE")
            self.assertEqual(error.exception.__cause__.sqlstate, state)
        self.assertEqual(list(Finding.objects.filter(pk=finding.pk).values()), before)
        with self.assertRaises(NoReverseMatch):
            reverse("close-finding", kwargs={"finding_id": finding.pk})
        with self.assertRaises(NoReverseMatch):
            reverse("set-finding-disposition", kwargs={"finding_id": finding.pk})
