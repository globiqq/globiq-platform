"""O22 tests at the internal command boundary with disposable-only qualified authorities."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Event
from unittest.mock import patch
from uuid import uuid4

from django.db import DatabaseError, connection, connections, transaction

from scope_review_cases import ScopeReviewCases
from sign_in_fixture import answer_lost, enter, evidence_count, twice_at_once
from globiq.capabilities.trade_execution.cases.services import UnresolvedIntent
from globiq.capabilities.trade_execution.documents.scope_review_models import ScopeReviewCoverage
from globiq.capabilities.trade_execution.links import services
from globiq.capabilities.trade_execution.links.models import VersionScopeLink
from globiq.platform.audit.intents import IntentConflict
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
from globiq.platform.audit.services import Unavailable
from globiq.platform.authorization import link_authority as source, scope_review_authority as review
from globiq.platform.identity.membership.services import Denied, locked_org, users_locked
from globiq.platform.identity.membership.models import Membership
from globiq.platform.identity.services import revoke_all


class LinkCases(ScopeReviewCases):
    def setUp(self):
        super().setUp()
        i, p = (self.context[side] for side in ("invoice", "packing"))
        self.pair = services.Pair(i.target.case_id, i.target.document_id, i.target.version_id,
                                  p.target.document_id, p.target.version_id)
        self.scope = i.scope + p.scope[2:]
        self.grants = {}
        self.enterContext(patch.object(source, "qualified_grant", side_effect=self.grant))

    def grant(self, scope, actor, action):
        item = self.grants.get(action)
        return item if item and scope == item.scope and actor == item.actor.actor_id else None

    def provision(self):
        fixture = self.inputs["link_authority"]
        mapping = self.inputs["shipment_line_mapping"]
        cov = tuple(ScopeReviewCoverage.objects.get(version_id=self.context[s].version.pk).pk
                    for s in ("invoice", "packing"))
        reviewer = self.facts[self.context["invoice"].scope].reviewer
        for row in fixture["rights"]:
            self.assertEqual((row["actor_ref"], row["person_ref"], row["membership_ref"]),
                             ("syn-reviewer-confirmer-a", "syn-person-reviewer-confirmer-a",
                              "syn-member-reviewer-confirmer-a"))
            self.assertEqual(row["required_current_coverage_refs"], [
                endpoint["coverage_expectation_ref"]
                for endpoint in self.inputs["scope_review_evidence"]["endpoint_expectations"]
            ])
            self.grants[row["action"]] = source.Grant(
                uuid4(), review.ISSUER, reviewer, self.scope, cov,
                tuple(mapping["scope"][k] for k in ("shipment_ref", "lot_ref", "invoice_line_ref", "packing_line_ref")),
                fixture["mapping_ref"], review.ATTESTATION_DIGEST, row["action"], row["purpose"],
                tuple(row["allowed_result_fields"]), row["policy_revision"], row["scope_revision"],
                self.period(row["validity"], row["rights_revision"]),
            )

    def prepare_pair(self):
        self.command("invoice")
        self.command("packing")
        self.provision()

    def link(self, *, request=None, pair=None, key=None, reconcile_only=False):
        return services.confirm(request or self.request, pair or self.pair, key=key or str(uuid4()),
                                reconcile_only=reconcile_only)

    def totals(self):
        audit = AuditDecisionRecord.objects.filter(organization_id=self.scope[0], operation=source.OPERATION)
        return (VersionScopeLink.objects.filter(organization_id=self.scope[0]).count(), audit.count(),
                CommittedIntent.objects.filter(audit__in=audit).count())

    def kept_evidence(self):
        return evidence_count(self.scope[0], "review.link.confirm")

    def test_lost_answer_is_reconciled(self):
        self.prepare_pair()
        key = str(uuid4())
        with answer_lost(services), self.assertRaises(Unavailable):
            self.link(key=key)
        self.assertEqual((self.totals(), self.kept_evidence()), ((1, 1, 1), 1))
        self.assertIsNone(self.link(key=key, reconcile_only=True))
        self.assertIsNone(self.link(key=key))
        self.assertEqual((self.totals(), self.kept_evidence()), ((1, 1, 1), 1))

    def test_concurrent_identical_confirmations_have_one_effect(self):
        self.prepare_pair()
        requests, key = (self.request, self.ex.source.request("reviewer")), str(uuid4())
        self.assertEqual(twice_at_once(self, services, *(
            lambda request=request: self.link(request=request, key=key) for request in requests)), (None, None))
        self.assertEqual((self.totals(), self.kept_evidence()), ((1, 1, 1), 1))

    def rejected(self, **args):
        before = self.totals()
        with self.assertRaises(Denied):
            self.link(**args)
        self.assertEqual(self.totals(), before)

    def test_positive_replay_and_separate_disclosure(self):
        self.prepare_pair()
        key = str(uuid4())
        with self.assertRaises(UnresolvedIntent):
            self.link(key=key, reconcile_only=True)
        self.assertIsNone(self.link(key=key))
        self.assertIsNone(self.link(key=key, reconcile_only=True))
        self.assertEqual(self.totals(), (1, 1, 1))
        response = services.read(self.request, self.pair)
        from sign_in_fixture import assert_trade_evidence
        assert_trade_evidence(self, response["reference"], "review.link.confirm", "O22", "confirm_version_scope_link")
        self.assertEqual(response, {"reference": VersionScopeLink.objects.get(organization_id=self.scope[0]).pk,
                                   "revision": 1, "disposition": "QUALIFIED"})
        original = self.grants["LINK_READ"]
        for grant in (None, replace(original, validity=replace(original.validity, revoked=True))):
            self.grants["LINK_READ"] = grant
            self.assertIsNone(self.link(key=key))
            with self.assertRaises(Denied):
                services.read(self.request, self.pair)
        write = self.grants["O22"]
        self.grants["O22"] = replace(write, reference=uuid4())
        with self.assertRaises(IntentConflict):
            self.link(key=key)
        self.grants["O22"] = replace(write, validity=replace(write.validity, revoked=True))
        self.rejected(key=key, reconcile_only=True)
        self.assertEqual(self.totals(), (1, 1, 1))

    def test_revoked_session_and_suspended_membership_on_replay(self):
        self.prepare_pair()
        key = str(uuid4())
        self.link(key=key)
        reviewer = self.grants["O22"].actor
        member = Membership.objects.using("custody").filter(pk=reviewer.membership_id)
        member.update(status="SUSPENDED")
        self.rejected(key=key, reconcile_only=True)
        with self.assertRaises(Denied):
            services.read(self.request, self.pair)
        member.update(status="ACTIVE")
        revoke_all(reviewer.actor_id)
        self.rejected(key=key)
        with self.assertRaises(Denied):
            services.read(self.request, self.pair)
        self.assertEqual(self.totals(), (1, 1, 1))

    def test_missing_invoice_including_field_only_review(self):
        facts = self.facts.copy()
        super().test_existing_field_only_review_does_not_qualify_scope()
        self.facts = facts
        self.command("packing")
        self.rejected()

    def test_missing_packing(self):
        self.command("invoice")
        self.rejected()

    def test_issuer_scope_and_mapping(self):
        self.prepare_pair()
        grant = self.grants["O22"]
        for bad in (None, replace(grant, issuer="unknown"), replace(grant, scope=self.scope[::-1]),
                    replace(grant, relation=grant.relation[::-1]), replace(grant, action="LINK_READ"),
                    replace(grant, coverage=grant.coverage[::-1]), replace(grant, policy_revision=2),
                    replace(grant, scope_revision=2), replace(grant, mapping_ref="unknown"),
                    replace(grant, validity=replace(grant.validity, revision=2)),
                    replace(grant, validity=replace(grant.validity, revoked=True))):
            self.grants["O22"] = bad
            self.rejected()
        self.grants["O22"] = grant
        with patch.object(source, "qualified_grant", return_value=(grant, replace(grant, reference=uuid4()))):
            self.rejected()
        for side, ctx in self.context.items():
            original = self.facts[ctx.scope]
            mapping = original.mapping
            for invalid in (None, replace(mapping, record_digest="0"*64),
                            replace(mapping, validity=replace(mapping.validity, revoked=True)),
                            replace(mapping, validity=replace(mapping.validity, expires_at=self.epoch)),
                            replace(mapping, validity=replace(mapping.validity, revision=2))):
                self.facts[ctx.scope] = replace(original, mapping=invalid)
                self.rejected()
            self.facts[ctx.scope] = original

    def test_exact_endpoint_and_tenant(self):
        self.prepare_pair()
        for name in vars(self.pair):
            self.rejected(pair=replace(self.pair, **{name: uuid4()}))
        for case in (self.ex.source.sibling, self.ex.source.foreign):
            self.rejected(pair=replace(self.pair, case_id=case.pk))
        self.rejected(pair=services.Pair(self.pair.case_id, *self.scope[4:], *self.scope[2:4]))
        self.rejected(request=self.ex.source.request("foreign"))
        self.rejected(request=self.ex.source.request("admin"))
        self.link()
        self.ex.version("IV-02", document=self.pair.invoice_document)
        self.rejected()
        with self.assertRaises(Denied):
            services.read(self.request, self.pair)
        self.assertEqual(self.totals(), (1, 1, 1))

    def test_independence_and_current_coverage(self):
        self.prepare_pair()
        for label in ("owner", "owner_alt", "packing", "packing_alt"):
            self.rejected(request=self.ex.source.request(label))
        for ctx in self.context.values():
            original = self.facts[ctx.scope]
            for bad in (None, replace(original, complete_makers=False), replace(original, makers=()),
                        replace(original, makers=(original.reviewer,)), replace(original, maker_history_revision=2),
                        replace(original, fields=original.fields[:1]), replace(original, right_ref=uuid4()),
                        replace(original, evidence_validity=replace(original.evidence_validity, revoked=True)),
                        replace(original, fields=(replace(original.fields[0], reference=uuid4()), *original.fields[1:]))):
                self.facts[ctx.scope] = bad
                self.rejected()
            self.facts[ctx.scope] = original

    def test_both_hold_histories_at_commit_and_read(self):
        self.prepare_pair()
        self.link()
        for side, ctx in self.context.items():
            for h in ctx.coverage["histories"]:
                if h["expected"] == "VERIFIED_NO_HOLD":
                    continue
                with self.subTest(side=side, history=h["id"]):
                    self.histories[ctx.scope] = h["id"]
                    self.rejected()
                    with self.assertRaises(Denied):
                        services.read(self.request, self.pair)
            self.histories[ctx.scope] = f"{side}-clear"

    def test_atomic_failures_and_constraints(self):
        self.prepare_pair()
        actor = self.grants["O22"].actor.actor_id
        table = VersionScopeLink._meta.db_table
        for t, person in ((table, "actor_id"), ("identity_auditdecisionrecord", "actor_id"),
                          ("identity_committedintent", "actor_id"), ("identity_authorizationevidence", "user_id")):
            with connections["custody"].cursor() as cur:
                cur.execute(f"ALTER TABLE {t} ADD CONSTRAINT link_test_failure CHECK ({person} <> {int(actor)}) NOT VALID")
            try:
                with self.assertRaises(Unavailable) as err:
                    self.link()
                db_error = err.exception.__context__.__cause__
                self.assertEqual((db_error.sqlstate, db_error.diag.constraint_name), ("23514", "link_test_failure"))
                self.assertEqual((self.totals(), self.kept_evidence()), ((0, 0, 0), 0))
            finally:
                with connections["custody"].cursor() as cur:
                    cur.execute(f"ALTER TABLE {t} DROP CONSTRAINT link_test_failure")
        create = VersionScopeLink.objects.create
        for side in ("invoice", "packing"):
            for field, parent in (("coverage_id", "coverage"), ("digest", "version")):
                def invalid(**attrs):
                    attrs[f"{side}_{field}"] = uuid4() if field == "coverage_id" else "0"*64
                    return create(**attrs)
                with patch.object(VersionScopeLink.objects, "create", side_effect=invalid), self.assertRaises(Unavailable) as err:
                    self.link()
                db_error = err.exception.__context__.__cause__
                self.assertEqual((db_error.sqlstate, db_error.diag.constraint_name), ("23503", f"link_{side}_{parent}_fk"))
                self.assertEqual(self.totals(), (0, 0, 0))
        self.link()
        for statement in (f"UPDATE {table} SET revision=2", f"DELETE FROM {table}", f"TRUNCATE {table}"):
            with self.assertRaises(DatabaseError) as err, transaction.atomic():
                with connection.cursor() as cur:
                    cur.execute(statement)
            self.assertEqual(err.exception.__cause__.sqlstate, "42501")
        self.assertEqual(self.totals(), (1, 1, 1))

    def test_exact_version_wait_rechecks_both_holds(self):
        self.prepare_pair()
        ordered = sorted(self.context.values(), key=lambda ctx: ctx.version.pk)
        first, last = ordered
        started, pids = Event(), []

        def submit():
            try:
                with connection.cursor() as cur:
                    cur.execute("SELECT pg_backend_pid()")
                    pids.append(cur.fetchone()[0])
                started.set()
                self.link()
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=1) as pool:
            with transaction.atomic():
                with connection.cursor() as cur:
                    cur.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0)), pg_backend_pid()",
                                (f"globiq.reliance:{last.version.pk}",))
                    blocker = cur.fetchone()[1]
                waiter = pool.submit(submit)
                self.assertTrue(started.wait(10))
                self.wait_for_block(blocker, pids[0])
                # Time-dependent first-endpoint facts can expire during the second lock wait.
                self.histories[first.scope] = next(h["id"] for h in first.coverage["histories"]
                                                   if h["id"].endswith("-expired"))
            with self.assertRaises(Denied):
                waiter.result(timeout=20)
        self.assertEqual(self.totals(), (0, 0, 0))

    def test_competing_confirmations_serialize(self):
        self.prepare_pair()
        entered, second_ready, release = Event(), Event(), Event()
        pids = {}
        record = services.record_applied

        def pause(intent, decision):
            entered.set()
            self.assertTrue(release.wait(20))
            return record(intent, decision)

        def submit(label, request):
            try:
                with connection.cursor() as cur:
                    cur.execute("SELECT pg_backend_pid()")
                    pids[label] = cur.fetchone()[0]
                if label == "second":
                    second_ready.set()
                self.link(request=request)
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
            first.result(timeout=20)
            with self.assertRaises(IntentConflict):
                second.result(timeout=20)
        self.assertEqual(self.totals(), (1, 1, 1))

    def test_concurrent_confirm_and_revocation(self):
        self.prepare_pair()
        actors = [self.grants["O22"].actor.actor_id,
                  *(f.makers[0].actor_id for f in self.facts.values())]
        for revoke in (True, False):
            started, pids = Event(), []
            request = self.ex.source.request("reviewer")

            def submit():
                try:
                    with connection.cursor() as cur:
                        cur.execute("SELECT pg_backend_pid()")
                        pids.append(cur.fetchone()[0])
                    started.set()
                    self.link(request=request)
                finally:
                    connections.close_all()

            saved = self.grants["O22"]
            with ThreadPoolExecutor(max_workers=1) as pool:
                with transaction.atomic():
                    users_locked(*actors)
                    enter(self.scope[0])
                    locked_org(self.scope[0])
                    with connection.cursor() as cur:
                        cur.execute("SELECT pg_backend_pid()")
                        blocker = cur.fetchone()[0]
                    future = pool.submit(submit)
                    self.assertTrue(started.wait(10))
                    self.wait_for_block(blocker, pids[0])
                    if revoke:
                        self.grants["O22"] = replace(saved, validity=replace(saved.validity, revoked=True))
                if revoke:
                    with self.assertRaises(Denied):
                        future.result(timeout=15)
                    self.assertEqual(self.totals(), (0, 0, 0))
                else:
                    future.result(timeout=15)
            self.grants["O22"] = saved
        with self.assertRaises(IntentConflict):
            self.link()
        self.assertEqual(self.totals(), (1, 1, 1))
