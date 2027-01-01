"""WP-M4-03 late provenance claims and the derived risk signal, on the disposable PostgreSQL only.

Reuses the existing S1 setup to build a real BE-M06, O22 and O23 chain before a
late claim. Every claim, account, membership and identity binding is fictional
and disposable. Only the already uncommissioned authority seams are substituted.
"""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import replace
from datetime import timedelta
import hashlib
import json
from pathlib import Path
from threading import Event
from time import sleep
from types import SimpleNamespace
from unittest.mock import patch
from uuid import UUID, uuid4

from django.db import DatabaseError, connection, connections, transaction
from django.utils import timezone

from comparison_cases import ComparisonCases
from scope_review_cases import snapshot
from sign_in_fixture import answer_lost, rejected_insert, enter, evidence_count
from globiq.capabilities.trade_execution.cases.services import UnresolvedIntent
from globiq.capabilities.trade_execution.comparison.models import ComparisonRun
from globiq.capabilities.trade_execution.documents import provenance, provenance_signal, review
from globiq.capabilities.trade_execution.documents.extraction_models import FieldCandidate
from globiq.capabilities.trade_execution.documents.provenance_models import ProvenanceClaim, ProvenanceGrant
from globiq.capabilities.trade_execution.documents.review_models import CorrectionProposal, ReviewEvent
from globiq.capabilities.trade_execution.documents.scope_review_models import ScopeReviewCoverage
from globiq.capabilities.trade_execution.links import services as link_services
from globiq.capabilities.trade_execution.links.models import VersionScopeLink
from globiq.platform.audit.intents import IntentConflict
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
from globiq.platform.audit.services import Unavailable
from globiq.platform.authorization import provenance_authority as rights, review_authority
from globiq.platform.decision_qualification import authority as hold_source
from globiq.platform.decision_qualification import services as reliance
from globiq.platform.identity.membership.services import Denied
from globiq.platform.identity.models import AccountSecurity
from globiq.platform.identity.services import revoke_all


OPERATION = "submit_provenance_claim"
L040_DIR = Path(__file__).resolve().parent.parent / "wp_m3_06" / "fixtures"


def report(case, **values):
    print(json.dumps({"evidence": case, **values}, default=str, sort_keys=True), flush=True)


def claim_audit(claim):
    return CommittedIntent.objects.get(effect_id=claim.pk).audit_id


class LateProvenanceCases(ComparisonCases):
    # Names defined by the reused setup classes are deliberately not overridden;
    # in particular `grant` is the O22 authority seam.

    def version(self, side="invoice"):
        return self.context[side].version

    def refs(self, version):
        return {"case_id": version.case_id, "document_id": version.document_id, "version_id": version.pk}

    def claim_grant(self, version, actor="owner", *, action=rights.SUBMIT, revoke=False, expires=None):
        with self.ex.source.intake.custodian(rights.CUSTODIAN):
            return rights.provision(**self.ex.source.grant_args(version, actor, expires), action=action,
                                    revoke=revoke, using="custody")

    def claim(self, version, request, *, preparer="reviewer", expected=1, **options):
        return provenance.submit(
            request, **self.refs(version), preparer_membership_id=self.ex.actors[preparer].pk,
            expected_revision=expected, **({"key": str(uuid4())} | options),
        )

    def claim_evidence(self, version):
        audits = AuditDecisionRecord.objects.filter(resource_id=version.pk, operation=OPERATION)
        return (
            list(ProvenanceClaim.objects.filter(version_id=version.pk).order_by("revision").values()),
            list(audits.order_by("pk").values()),
            list(CommittedIntent.objects.filter(audit__in=audits).order_by("pk").values()),
        )

    def derive(self, version, **overrides):
        refs = {"organization_id": version.organization_id, **self.refs(version), **overrides}
        with transaction.atomic():
            enter(version.organization_id)
            return provenance_signal.derive(**refs)

    def unavailable(self, version, case):
        with self.subTest(case=case), self.assertRaises(Unavailable):
            self.derive(version)

    def history(self):
        rows = snapshot()
        for model in (VersionScopeLink, ComparisonRun, ProvenanceClaim):
            rows[model._meta.db_table] = list(model.objects.using("custody").order_by("pk").values())
        return rows

    def assert_history_preserved(self, before):
        after = self.history()
        appended = {m._meta.db_table for m in (AuditDecisionRecord, CommittedIntent, ProvenanceClaim)}
        for table, rows in before.items():
            if table in appended:
                self.assertTrue(all(row in after[table] for row in rows), table)
            else:
                self.assertEqual(after[table], rows, table)

    def evaluate(self, side, *, request=None, provenance_revision=None):
        expected = self.context[side].expected.reliance
        if provenance_revision is not None:
            expected = replace(expected, provenance=provenance_revision)
        version = self.version(side)
        with transaction.atomic():
            return reliance.evaluate(request or self.request, **self.refs(version), expected=expected)

    @contextmanager
    def altered(self, model, pk, **changes):
        rows = model.objects.using("custody").filter(pk=pk)
        original = rows.values(*changes).get()
        self.assertEqual(rows.update(**changes), 1)
        try:
            yield
        finally:
            rows.update(**original)

    @contextmanager
    def removed(self, *instances):
        """Delete rows from custody in the given order and restore them in reverse."""
        saved = [(type(row), type(row).objects.using("custody").get(pk=row.pk)) for row in instances]
        for model, row in saved:
            model.objects.using("custody").filter(pk=row.pk).delete()
        try:
            yield
        finally:
            for model, row in reversed(saved):
                values = {f.attname: getattr(row, f.attname) for f in model._meta.concrete_fields}
                model.objects.using("custody").bulk_create([model(**values)])
                if "recorded_at" in values:
                    # auto_now_add would otherwise restamp the restored row.
                    model.objects.using("custody").filter(pk=row.pk).update(recorded_at=values["recorded_at"])

    @contextmanager
    def reject_insert(self, table):
        db = connections["custody"]
        with db.cursor() as cursor:
            cursor.execute(f"ALTER TABLE {table} ADD CONSTRAINT late_provenance_failure CHECK (false) NOT VALID")
        try:
            yield
        finally:
            with db.cursor() as cursor:
                cursor.execute(f"ALTER TABLE {table} DROP CONSTRAINT late_provenance_failure")

    @contextmanager
    def advisory_lock(self, name):
        db = connections["custody"]
        with transaction.atomic(using="custody"):
            with db.cursor() as cursor:
                cursor.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", [name])
            yield self.ex.source.pid(db)

    def intent_lock_name(self, actor, key):
        return (f"globiq.audit.intent:{self.ex.actors[actor].user_id}:"
                f"{hashlib.sha256(key.encode('ascii')).hexdigest()}")

    def start_blocked(self, pool, holder, work):
        ready, pids = Event(), []

        def run():
            try:
                pids.append(self.ex.source.pid(connection))
                ready.set()
                return work()
            finally:
                connections.close_all()

        future = pool.submit(run)
        self.assertTrue(ready.wait(5))
        self.ex.source.wait_for_blocker(connections["custody"], pids[0], holder, future)
        return future, pids[0]

    def sleep_past(self, moment):
        sleep(max(0, (moment - timezone.now()).total_seconds()) + 0.2)

    def chain(self):
        self.prepare_pair()
        link_key, run_key = str(uuid4()), str(uuid4())
        self.link(key=link_key)
        link = VersionScopeLink.objects.get(organization_id=self.scope[0])
        result = self.run_comparison(link, run_key)
        self.assertEqual(result["comparison_outcome"], "MATCHED")
        return link, link_key, run_key

    # Historical chain, exact signal and preserved history.

    def test_real_chain_then_late_claim_derives_exact_signal_and_preserves_history(self):
        link, link_key, run_key = self.chain()
        invoice, packing = self.version(), self.version("packing")
        run = ComparisonRun.objects.get(link=link)
        coverage = ScopeReviewCoverage.objects.get(version_id=invoice.pk)
        owner = self.ex.source.request("owner")
        self.claim_grant(invoice)
        link_services.read(self.request, self.pair)
        self.assertIsNone(self.derive(invoice))
        before = self.history()

        self.assertIsNone(self.claim(invoice, owner, preparer="packing"))

        claim = ProvenanceClaim.objects.get(version_id=invoice.pk)
        from sign_in_fixture import assert_trade_evidence
        assert_trade_evidence(self, claim.pk, "provenance.amendment.submit", "O31", "submit_provenance_claim")
        receipt = CommittedIntent.objects.get(effect_id=claim.pk)
        audit = receipt.audit
        self.assertEqual(
            (claim.revision, claim.state, claim.claimant_actor_id, claim.preparer_actor_id),
            (2, ProvenanceClaim.PENDING, self.ex.actors["owner"].user_id, self.ex.actors["packing"].user_id),
        )
        self.assertEqual((audit.operation, audit.before_revision, audit.after_revision, audit.policy_revision),
                         (OPERATION, 1, 2, claim.evidence_grant.revision))
        counts = self.history()
        signal = self.derive(invoice)
        self.assertEqual(signal, provenance_signal.ProvenanceSignal(
            organization_id=invoice.organization_id, case_id=invoice.case_id, document_id=invoice.document_id,
            version_id=invoice.pk, digest=invoice.digest, provenance_revision=2,
            claims=(provenance_signal.ClaimTrace(
                claim.pk, 2, audit.pk, claim.claimant_actor_id, claim.claimant_membership_id,
                claim.preparer_actor_id, claim.preparer_membership_id, claim.recorded_at,
            ),),
            field_review_ids=(), scope_coverage_ids=(coverage.pk,), link_ids=(link.pk,),
            comparison_run_ids=(run.pk,), triage="PENDING_TRIAGE", dependency_coverage="NOT_ASSESSED",
            qualified_maker_set_changed=False,
        ))
        self.assertEqual(self.history(), counts, "Deriving the signal persisted something")
        self.assertIsNone(self.derive(packing), "A claim on one version must not signal another")

        # Existing reliance guards react to the new claim revision on this version only.
        stale = self.evaluate("invoice")
        self.assertEqual((stale.outcome, stale.reason), (reliance.Outcome.UNKNOWN, "revision_unverified"))
        self.assertEqual(self.evaluate("packing").outcome, reliance.Outcome.VERIFIED_NO_HOLD)
        totals = self.totals()
        for name, action in (
            ("link_read", lambda: link_services.read(self.request, self.pair)),
            ("link_replay", lambda: self.link(key=link_key)),
            ("comparison_replay", lambda: self.run_comparison(link, run_key)),
            ("new_comparison", lambda: self.run_comparison(link)),
        ):
            with self.subTest(dependent=name), self.assertRaises(Denied):
                action()
        self.assertEqual(self.totals(), totals)

        self.assert_history_preserved(before)
        invoice.refresh_from_db()
        self.assertEqual((invoice.maker_actor_id, invoice.maker_membership_id),
                         (self.ex.actors["owner"].user_id, self.ex.actors["owner"].pk))
        self.assertIsNone(provenance._history(invoice).qualified_maker_set_revision)
        report("historical_chain", version_id=invoice.pk, coverage_id=coverage.pk, link_id=link.pk,
               comparison_run_id=run.pk, claim_id=claim.pk, receipt_audit_id=audit.pk,
               signal=repr(signal), packing_signal=None, packing_reliance="VERIFIED_NO_HOLD")

    def test_sequential_contributor_and_reviewer_claims_and_exact_successor_scope(self):
        invoice = self.version()
        owner = self.ex.source.request("owner")
        self.claim_grant(invoice)
        self.claim_grant(invoice, "reviewer")
        self.claim(invoice, self.request, preparer="owner")
        self.claim(invoice, owner, preparer="packing", expected=2)
        self.claim(invoice, self.request, preparer="packing", expected=3)
        with self.assertRaises(IntentConflict):
            self.claim(invoice, owner, preparer="packing", expected=4)
        first = self.derive(invoice)
        self.assertEqual([c.revision for c in first.claims], [2, 3, 4])
        self.assertEqual([(c.claimant_actor_id, c.preparer_actor_id) for c in first.claims], [
            (self.ex.actors[a].user_id, self.ex.actors[b].user_id)
            for a, b in (("reviewer", "owner"), ("owner", "packing"), ("reviewer", "packing"))
        ])
        self.assertEqual((first.field_review_ids, first.scope_coverage_ids, first.link_ids,
                          first.comparison_run_ids), ((), (), (), ()))

        successor = self.ex.version("IV-02", document=invoice.document_id)
        self.assertIsNone(self.derive(successor))
        self.claim_grant(successor)
        self.claim(successor, owner)
        second = self.derive(successor)
        self.assertEqual((second.version_id, second.digest, second.provenance_revision, len(second.claims)),
                         (successor.pk, successor.digest, 2, 1))
        self.assertEqual(self.derive(invoice), first)
        report("sequential_and_successor", revisions=[2, 3, 4], successor_version_id=successor.pk)

    def test_references_exclude_other_versions(self):
        # Structural selection only. These rows are inserted by custody and are
        # not O20 or O21 product history, which this task does not establish.
        ids = {}
        for side in ("invoice", "packing"):
            ctx = self.context[side]
            facts, version = self.facts[ctx.scope], ctx.version
            quantity = facts.fields[1]
            attrs = dict(zip(("organization_id", "case_id", "document_id", "version_id"), ctx.scope, strict=True))
            attrs.update(source_digest=version.digest, attempt_id=ctx.target.attempt_id,
                         candidate_id=quantity.candidate_id, actor_id=facts.reviewer.actor_id,
                         membership_id=facts.reviewer.membership_id, evidence_ref=quantity.reference,
                         evidence_digest=facts.evidence_digest, maker_decision_ref=facts.maker_ref,
                         maker_revision=1, provenance_revision=1, rights_revision=1, hold_revision=1, quantity=100,
                         recorded_at=timezone.now())
            proposal = CorrectionProposal.objects.using("custody").create(**attrs, revision=2)
            ids[side] = ReviewEvent.objects.using("custody").create(**attrs, revision=3, proposal=proposal).pk
        invoice = self.version()
        self.claim_grant(invoice)
        self.claim(invoice, self.ex.source.request("owner"))
        self.assertEqual(self.derive(invoice).field_review_ids, (ids["invoice"],))
        with patch.object(provenance_signal, "LIMIT", 0), self.assertRaises(Unavailable):
            self.derive(invoice)

    def test_signal_scope_transaction_and_lock_ordering(self):
        invoice, packing = self.version(), self.version("packing")
        self.claim_grant(invoice)
        self.claim(invoice, self.ex.source.request("owner"))
        exact = {"organization_id": invoice.organization_id, **self.refs(invoice)}
        with self.assertRaises(Unavailable):
            provenance_signal.derive(**exact)
        with self.assertRaises(Unavailable), transaction.atomic():
            with connection.cursor() as cursor:
                cursor.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
            provenance_signal.derive(**exact)
        for field, value in (("organization_id", self.ex.source.foreign.organization_id),
                             ("organization_id", uuid4()), ("case_id", self.ex.source.sibling.pk),
                             ("case_id", self.ex.source.foreign.pk), ("document_id", packing.document_id),
                             ("version_id", uuid4()), ("version_id", str(invoice.pk))):
            with self.subTest(field=field, value=value), self.assertRaises(Denied):
                self.derive(invoice, **{field: value})
        for name in (f"globiq.membership:{invoice.organization_id}", f"globiq.reliance:{invoice.pk}"):
            with ThreadPoolExecutor(max_workers=1) as pool:
                with self.advisory_lock(name) as holder:
                    future, waiter = self.start_blocked(pool, holder, lambda: self.derive(invoice))
                self.assertEqual(future.result(9).provenance_revision, 2)
            report("signal_lock_wait", lock=name.split(":")[0], holder=holder, waiter=waiter)

    def test_rolled_back_and_uncommitted_claims_never_signal(self):
        invoice = self.version()
        owner = self.ex.source.request("owner")
        self.claim_grant(invoice)
        key = str(uuid4())
        before = self.claim_evidence(invoice)
        for table in ("identity_provenanceclaim", "identity_auditdecisionrecord", "identity_committedintent",
                      "identity_authorizationevidence"):
            with self.subTest(table=table), self.reject_insert(table):
                with rejected_insert(table, "late_provenance_failure"), self.assertRaises(Unavailable):
                    self.claim(invoice, owner, key=key)
                self.assertEqual(self.claim_evidence(invoice), before)
                self.assertEqual(evidence_count(invoice.organization_id, "provenance.amendment.submit"), 0)
                self.assertIsNone(self.derive(invoice))

        reached, release, writer = Event(), Event(), []
        real = provenance.record_applied

        class Abort(Exception):
            pass

        def pause(*args):
            real(*args)
            writer.append(self.ex.source.pid(connection))
            reached.set()
            release.wait(5)
            raise Abort

        def submit():
            try:
                with self.assertRaises(Abort):
                    self.claim(invoice, owner, key=key)
            finally:
                connections.close_all()

        with patch.object(provenance, "record_applied", side_effect=pause):
            with ThreadPoolExecutor(max_workers=2) as pool:
                writing = pool.submit(submit)
                self.assertTrue(reached.wait(5))
                try:
                    reading, reader = self.start_blocked(pool, writer[0], lambda: self.derive(invoice))
                finally:
                    release.set()
                writing.result(9)
                self.assertIsNone(reading.result(9))
        self.assertEqual(self.claim_evidence(invoice), before)
        report("uncommitted_claim", writer=writer[0], waiting_reader=reader, signal=None)
        with answer_lost(provenance), self.assertRaises(Unavailable):
            self.claim(invoice, owner, key=key)  # PostgreSQL has committed.
        committed = self.claim_evidence(invoice)
        self.assertEqual([len(rows) for rows in committed], [1, 1, 1])
        self.assertEqual(evidence_count(invoice.organization_id, "provenance.amendment.submit"), 1)
        for options in ({"reconcile_only": True}, {}):
            self.claim(invoice, owner, key=key, **options)
            self.assertEqual(self.derive(invoice).provenance_revision, 2)
            self.assertEqual(self.claim_evidence(invoice), committed)
            self.assertEqual(evidence_count(invoice.organization_id, "provenance.amendment.submit"), 1)

    # Receipt, audit, revision and grant history qualification.

    def committed(self, count=1):
        invoice = self.version()
        owner = self.ex.source.request("owner")
        self.claim_grant(invoice)
        keys = []
        for number, preparer in enumerate(("reviewer", "packing")[:count], start=1):
            keys.append(str(uuid4()))
            self.claim(invoice, owner, preparer=preparer, expected=number, key=keys[-1])
        claims = list(ProvenanceClaim.objects.filter(version_id=invoice.pk).order_by("revision"))
        self.assertIsNotNone(self.derive(invoice))
        return invoice, owner, claims, keys

    def test_missing_committed_receipt_is_unavailable(self):
        invoice, _, (claim,), _ = self.committed()
        with self.removed(CommittedIntent.objects.get(effect_id=claim.pk)):
            self.unavailable(invoice, "missing_receipt")
        self.assertIsNotNone(self.derive(invoice))

    def test_revision_gap_is_unavailable(self):
        invoice, _, (first, second), _ = self.committed(2)
        # Leave the protected audit, evidence and receipts intact. The revision
        # check must reject the gap before consulting the now-mismatched receipt.
        self.assertEqual(second.revision, first.revision + 1)
        with self.altered(ProvenanceClaim, second.pk, revision=second.revision + 1):
            with self.assertRaisesRegex(Unavailable, "^Provenance revision history is incomplete$"):
                self.derive(invoice)
        self.assertEqual(self.derive(invoice).provenance_revision, second.revision)

    def test_duplicated_malformed_and_inconsistent_receipts_and_audits_deny(self):
        invoice, owner, (claim,), (key,) = self.committed()
        receipt = CommittedIntent.objects.get(effect_id=claim.pk)
        audit = receipt.audit
        copy = AuditDecisionRecord.objects.using("custody").get(pk=audit.pk)
        values = {f.attname: getattr(copy, f.attname) for f in AuditDecisionRecord._meta.concrete_fields}
        values["id"] = uuid4()
        orphan = AuditDecisionRecord.objects.using("custody").create(**values)
        self.unavailable(invoice, "audit_without_receipt")
        duplicate = CommittedIntent.objects.using("custody").create(
            audit=orphan, actor_id=receipt.actor_id, key_digest="1" * 64,
            payload_digest=receipt.payload_digest, effect_id=claim.pk,
        )
        self.unavailable(invoice, "duplicate_receipt")
        with self.assertRaises(Unavailable):
            self.claim(invoice, owner, key=key)
        duplicate.delete(using="custody")
        orphan.delete(using="custody")

        other = self.ex.actors["packing"]
        for name, model, pk, changes in (
            ("payload", CommittedIntent, audit.pk, {"payload_digest": "0" * 64}),
            ("receipt_actor", CommittedIntent, audit.pk, {"actor_id": other.user_id}),
            ("audit_actor", AuditDecisionRecord, audit.pk, {"actor_id": other.user_id}),
            ("audit_membership", AuditDecisionRecord, audit.pk, {"membership_id": other.pk}),
            ("audit_organization", AuditDecisionRecord, audit.pk, {"organization_id": uuid4()}),
            ("audit_purpose", AuditDecisionRecord, audit.pk, {"purpose": "another_purpose"}),
            ("resource_revision", AuditDecisionRecord, audit.pk, {"resource_revision": 2}),
            ("before_revision", AuditDecisionRecord, audit.pk, {"before_revision": 2}),
            ("after_revision", AuditDecisionRecord, audit.pk, {"after_revision": 3}),
            ("policy_revision", AuditDecisionRecord, audit.pk, {"policy_revision": 9}),
            ("membership_revision", AuditDecisionRecord, audit.pk, {"membership_revision": 0}),
            ("membership_revision_ahead", AuditDecisionRecord, audit.pk, {"membership_revision": 9}),
            ("claim_preparer", ProvenanceClaim, claim.pk,
             {"preparer_actor_id": other.user_id, "preparer_membership_id": other.pk}),
        ):
            with self.altered(model, pk, **changes):
                self.unavailable(invoice, name)
        for name, changes in (("replay_after_revision", {"after_revision": 3}),
                              ("replay_policy_revision", {"policy_revision": 9})):
            with self.altered(AuditDecisionRecord, audit.pk, **changes):
                with self.subTest(case=name), self.assertRaises(Unavailable):
                    self.claim(invoice, owner, key=key)
        self.assertIsNotNone(self.derive(invoice))
        self.assertIsNone(self.claim(invoice, owner, key=key))

    def test_historical_grant_attribution_is_qualified_at_the_recorded_time(self):
        invoice, _, (claim,), _ = self.committed()
        expected = self.derive(invoice)
        self.claim_grant(invoice, revoke=True)
        self.assertEqual(self.derive(invoice), expected, "A later revocation must not erase the historical claim")
        grant = ProvenanceGrant.objects.get(pk=claim.evidence_grant_id)
        later = claim.recorded_at + timedelta(seconds=1)
        for name, changes in (
            ("revoked", {"revoked": True}),
            ("other_role", {"role": "REVIEWER" if grant.role == "CONTRIBUTOR" else "CONTRIBUTOR"}),
            ("not_yet_effective", {"effective_at": later, "expires_at": later + timedelta(minutes=1)}),
            ("expired", {"expires_at": claim.recorded_at}),
            ("other_action", {"action": rights.METADATA}),
            ("other_digest", {"digest": "0" * 64}),
        ):
            changed = ProvenanceGrant.objects.using("custody").get(pk=grant.pk)
            for field, value in changes.items():
                setattr(changed, field, value)
            # The role case keeps the old signature; the rest are re-signed so
            # that only the changed binding can be the reason.
            signature = grant.signature if name == "other_role" else rights._signature(changed)
            with self.altered(ProvenanceGrant, grant.pk, signature=signature, **changes):
                self.unavailable(invoice, name)
        with self.altered(ProvenanceGrant, grant.pk, signature="0" * 64):
            self.unavailable(invoice, "signature")
        superseding = ProvenanceGrant.objects.filter(membership_id=grant.membership_id, revoked=True).get()
        with self.altered(ProvenanceGrant, superseding.pk, effective_at=grant.effective_at):
            self.unavailable(invoice, "superseded_before_recording")
        self.assertEqual(self.derive(invoice), expected)

    # Historical attribution on replay.

    def denied_replay(self, version, request, key, error=Unavailable):
        """Both reconciliation forms and the signal fail, and nothing is rewritten or duplicated."""
        before = self.claim_evidence(version)
        for reconcile in (False, True):
            with self.assertRaises(error):
                self.claim(version, request, key=key, reconcile_only=reconcile)
        self.assertEqual(self.claim_evidence(version), before)

    def test_replay_accepts_an_intact_original_grant_that_is_no_longer_current(self):
        invoice = self.version()
        owner = self.ex.source.request("owner")
        key = str(uuid4())
        expires = self.expiring_grant(invoice, 4)
        self.claim(invoice, owner, key=key)
        committed = self.claim_evidence(invoice)
        original = committed[0][0]["evidence_grant_id"]
        signal = self.derive(invoice)
        self.sleep_past(expires)
        self.denied_replay(invoice, owner, key, Denied)
        current = self.claim_grant(invoice)
        self.assertNotEqual(current, original)
        self.assertIsNone(self.claim(invoice, owner, key=key))
        self.assertIsNone(self.claim(invoice, owner, key=key, reconcile_only=True))
        self.assertEqual(self.claim_evidence(invoice), committed)
        self.claim_grant(invoice, revoke=True)
        self.denied_replay(invoice, owner, key, Denied)
        self.assertEqual(self.derive(invoice), signal, "A later revocation must not erase the historical claim")
        report("replay_under_newer_grant", original_grant=original, current_grant=current,
               original_expired=True, revoked_current="DENIED", claims=len(committed[0]))

    def test_inconsistent_original_grant_defeats_replay_despite_a_valid_current_grant(self):
        invoice, owner, (claim,), (key,) = self.committed()
        current = ProvenanceGrant.objects.get(pk=self.claim_grant(invoice))
        self.assertIsNone(self.claim(invoice, owner, key=key))
        committed = self.claim_evidence(invoice)
        grant = ProvenanceGrant.objects.get(pk=claim.evidence_grant_id)
        later = claim.recorded_at + timedelta(seconds=1)
        for name, changes, resign in (
            ("signature", {"signature": "0" * 64}, False),
            ("role", {"role": "REVIEWER" if grant.role == "CONTRIBUTOR" else "CONTRIBUTOR"}, False),
            ("revoked", {"revoked": True}, True),
            ("not_yet_effective", {"effective_at": later, "expires_at": later + timedelta(minutes=1)}, True),
            ("expired_at_recording", {"expires_at": claim.recorded_at}, True),
            ("action", {"action": rights.METADATA}, True),
            ("fixture", {"fixture_id": "PV-01"}, True),
            ("digest", {"digest": "0" * 64}, True),
            ("issuer", {"issuer": "another-issuer"}, True),
            ("evidence", {"evidence": "another-evidence"}, True),
        ):
            if resign:
                changed = ProvenanceGrant.objects.using("custody").get(pk=grant.pk)
                for field, value in changes.items():
                    setattr(changed, field, value)
                changes = {**changes, "signature": rights._signature(changed)}
            with self.subTest(case=name), self.altered(ProvenanceGrant, grant.pk, **changes):
                self.denied_replay(invoice, owner, key)
                self.unavailable(invoice, name)
        # The newer grant is re-signed so it still authorizes today, yet it was
        # already in effect when the claim was recorded.
        changed = ProvenanceGrant.objects.using("custody").get(pk=current.pk)
        changed.effective_at = grant.effective_at
        with self.subTest(case="superseded"), self.altered(
            ProvenanceGrant, current.pk, effective_at=grant.effective_at, signature=rights._signature(changed),
        ):
            self.denied_replay(invoice, owner, key)
            self.unavailable(invoice, "superseded")
        # The current grant cannot be substituted for the original one.
        with self.subTest(case="substituted"), self.altered(ProvenanceClaim, claim.pk, evidence_grant_id=current.pk):
            with self.assertRaises(Unavailable):
                self.claim(invoice, owner, key=key)
            self.unavailable(invoice, "substituted")
        self.assertEqual(self.claim_evidence(invoice), committed)
        self.assertIsNone(self.claim(invoice, owner, key=key))
        report("replay_original_grant_inconsistent", valid_current_grant=current.pk, result="UNAVAILABLE")

    def test_wrong_attribution_defeats_replay_and_constraints_prevent_the_rest(self):
        invoice, owner, (claim,), (key,) = self.committed()
        committed = self.claim_evidence(invoice)
        other = self.ex.actors["packing"]
        grant = claim.evidence_grant_id
        # PostgreSQL itself refuses these, so no product guard is claimed for them.
        for name, model, pk, changes in (
            ("claimant_moved_off_its_grant", ProvenanceClaim, claim.pk,
             {"claimant_actor_id": other.user_id, "claimant_membership_id": other.pk}),
            ("claimant_without_membership", ProvenanceClaim, claim.pk, {"claimant_actor_id": other.user_id}),
            ("grant_member", ProvenanceGrant, grant, {"membership_id": other.pk}),
            ("grant_document", ProvenanceGrant, grant, {"document_id": self.version("packing").document_id}),
            ("grant_purpose", ProvenanceGrant, grant, {"purpose": "another_purpose"}),
            ("grant_policy", ProvenanceGrant, grant, {"policy_revision": 2}),
        ):
            with self.subTest(prevented=name), self.assertRaises(DatabaseError):
                with transaction.atomic(using="custody"):
                    model.objects.using("custody").filter(pk=pk).update(**changes)
        # The product detects these.
        for name, model, pk, changes in (
            ("preparer", ProvenanceClaim, claim.pk,
             {"preparer_actor_id": other.user_id, "preparer_membership_id": other.pk}),
            ("audit_actor", AuditDecisionRecord, claim_audit(claim), {"actor_id": other.user_id}),
        ):
            with self.subTest(detected=name), self.altered(model, pk, **changes):
                with self.assertRaises(Unavailable):
                    self.claim(invoice, owner, key=key)
                self.unavailable(invoice, name)
        self.assertEqual(self.claim_evidence(invoice), committed)

    def test_impossible_claim_and_audit_timing_is_unavailable(self):
        invoice, owner, (claim,), (key,) = self.committed()
        committed = self.claim_evidence(invoice)
        audit = claim_audit(claim)
        expires = claim.evidence_grant.expires_at
        second = timedelta(seconds=1)
        for name, model, pk, changes in (
            ("audit_before_claim", AuditDecisionRecord, audit, {"recorded_at": claim.recorded_at - second}),
            ("audit_at_grant_expiry", AuditDecisionRecord, audit, {"recorded_at": expires}),
            ("claim_after_audit", ProvenanceClaim, claim.pk, {"recorded_at": claim.recorded_at + 60 * second}),
        ):
            with self.subTest(case=name), self.altered(model, pk, **changes):
                with self.assertRaises(Unavailable):
                    self.claim(invoice, owner, key=key)
                self.unavailable(invoice, name)
        self.assertEqual(self.claim_evidence(invoice), committed)
        self.assertIsNone(self.claim(invoice, owner, key=key))

    # Actual O20 and O21 field-review history under the unchanged L-040 scenario.

    def field_review(self):
        """Propose and confirm through the product with only the L-040 test authority substituted."""
        ctx = self.context["invoice"]
        version = ctx.version
        policy, fact, coverage = (self.review_inputs[name] for name in
                                  ("review_authority", "field_evidence", "hold_coverage"))
        for fixture in (policy, fact, coverage):
            self.assertEqual((fixture["scope"]["source_sha256"], fixture["scope"]["version_number"]),
                             (version.digest, version.number))
        candidate = FieldCandidate.objects.select_related("attempt").get(
            attempt_id=ctx.target.attempt_id, field_key="quantity",
        )
        self.assertEqual((candidate.attempt.revision, candidate.normalized_value, candidate.uom),
                         (fact["expected_completed_attempt_revision"], fact["expected_extracted"]["value"],
                          fact["expected_extracted"]["unit"]))
        bindings = {
            label: review_authority.PersonBinding(
                self.ex.actors[label].user_id, self.people_ids[label], self.ex.actors[label].pk,
                person["membership_revision"], person["identity_evidence_revision"], uuid4(),
            ) for label, person in zip(("owner", "reviewer", "owner_alt"), policy["people"], strict=True)
        }

        def validity(revision, value):
            return review_authority.Validity(
                revision, self.epoch + timedelta(seconds=value["effective_seconds_from_run_epoch"]),
                self.epoch + timedelta(seconds=value["expires_seconds_from_run_epoch"]), value["revoked"],
            )

        digest = hashlib.sha256((L040_DIR / "field_evidence.json").read_bytes()).hexdigest()
        evidence = review_authority.Evidence(
            uuid4(), digest, version.digest, candidate.attempt_id, candidate.attempt.result_digest, candidate.pk,
            fact["field_key"], fact["expected_extracted"]["value"], fact["proposed_correction"]["value"],
            fact["proposed_correction"]["unit"], self.people_ids["reviewer"],
        )
        operations = {"O20": review_authority.PROPOSE, "O21": review_authority.CONFIRM,
                      "REVIEW_READ": review_authority.READ}
        facts = review_authority.Facts(
            ctx.scope, policy["proposed_issuer_ref"], uuid4(), policy["history_revision"], (bindings["owner"],),
            validity(policy["qualification_revision"], policy["validity"]), policy["complete_maker_set"],
            tuple(review_authority.Right(
                bindings["reviewer"], operations[g["operation"]], g["purpose"], g["field_keys"][0],
                validity(g["revision"], g["validity"]),
            ) for g in policy["proposed_grants"]),
            evidence,
        )
        expected = reliance.Revisions(**coverage["revisions"])
        clear = next(row for row in coverage["histories"] if row["id"] == "clear-complete")

        def holds(scope, now):
            if tuple(scope.selectors().values()) != ctx.scope:
                return self.hold_facts(scope, now)
            if scope.revisions != expected:
                return ()
            window = validity(1, coverage["validity"])
            return tuple(SimpleNamespace(
                digest=scope.version.digest, kind=f["kind"], complete=f["complete"], revision=f["revision"],
                version_number=expected.version, provenance_revision=expected.provenance,
                dependency_revision=expected.dependency, policy_revision=expected.policy,
                effective_at=window.effective_at, expires_at=window.expires_at,
            ) for f in clear["facts"])

        def review_facts(scope, actor_id):
            return facts if scope == ctx.scope and actor_id in {b.actor_id for b in bindings.values()} else None

        self.enterContext(patch.object(review_authority, "qualified_facts", side_effect=review_facts))
        self.enterContext(patch.object(hold_source, "qualified_facts", side_effect=holds))
        target = review.Target(version.case_id, version.document_id, version.pk, candidate.attempt_id, candidate.pk)
        options = {"expected": expected, "attempt_revision": candidate.attempt.revision, "review_revision": 1,
                   "hold_revision": 1, "evidence_ref": evidence.ref, "quantity": evidence.corrected_quantity}
        proposed = review.propose(self.request, target, key=str(uuid4()), **options)
        self.assertEqual(proposed["disposition"], "PROPOSED")
        confirmed = review.confirm(self.request, target, proposal_id=UUID(proposed["reference"]),
                                   key=str(uuid4()), **{**options, "review_revision": 2})
        self.assertEqual(confirmed["disposition"], "CONFIRMED")
        return (CorrectionProposal.objects.get(pk=proposed["reference"]),
                ReviewEvent.objects.get(pk=confirmed["reference"]))

    def test_actual_field_review_history_is_referenced_and_preserved(self):
        invoice, packing = self.version(), self.version("packing")
        proposal, event = self.field_review()
        self.assertEqual((event.proposal_id, event.quantity, event.version_id), (proposal.pk, 101, invoice.pk))
        # An unrelated product review on the other version of the same case.
        self.command("packing")
        coverage = ScopeReviewCoverage.objects.get(version_id=packing.pk)
        owner = self.ex.source.request("owner")
        self.claim_grant(invoice)
        self.claim_grant(packing)
        audits = AuditDecisionRecord.objects.filter(
            resource_id=invoice.pk, operation__in=(review_authority.PROPOSE, review_authority.CONFIRM),
        ).order_by("pk")

        def review_history():
            return (
                list(CorrectionProposal.objects.filter(pk=proposal.pk).values()),
                list(ReviewEvent.objects.filter(pk=event.pk).values()),
                list(audits.values()),
                list(CommittedIntent.objects.filter(audit__in=audits).order_by("pk").values()),
            )

        history, before = review_history(), self.history()
        self.assertEqual([len(rows) for rows in history], [1, 1, 2, 2])
        self.assertEqual({row["effect_id"] for row in history[3]}, {proposal.pk, event.pk})

        self.claim(invoice, owner, preparer="packing")
        signal = self.derive(invoice)
        self.assertEqual((signal.field_review_ids, signal.scope_coverage_ids, signal.link_ids,
                          signal.comparison_run_ids), ((event.pk,), (), (), ()))
        self.assertFalse(signal.qualified_maker_set_changed)
        self.assertEqual(review_history(), history)
        self.assert_history_preserved(before)
        self.assertIsNone(provenance._history(invoice).qualified_maker_set_revision)
        stale = self.evaluate("invoice")
        self.assertEqual((stale.outcome, stale.reason), (reliance.Outcome.UNKNOWN, "revision_unverified"))
        self.assertIsNone(self.derive(packing))
        self.assertEqual(self.evaluate("packing").outcome, reliance.Outcome.VERIFIED_NO_HOLD)

        self.claim(packing, owner)
        other = self.derive(packing)
        self.assertEqual((other.field_review_ids, other.scope_coverage_ids), ((), (coverage.pk,)))
        self.assertEqual(self.derive(invoice), signal)
        self.assertEqual(review_history(), history)
        report("actual_field_review_history", version_id=invoice.pk, proposal_id=proposal.pk,
               review_event_id=event.pk, review_audit_ids=[row["id"] for row in history[2]],
               unrelated_coverage_id=coverage.pk, signal=repr(signal))

    # Current authority, replay and source evidence.

    def test_current_authority_and_payload_denials_change_nothing(self):
        invoice = self.version()
        owner = self.ex.source.request("owner")
        before = self.claim_evidence(invoice)

        def denied(request=owner, version=invoice, **options):
            with self.assertRaises(Denied):
                self.claim(version, request, **options)

        denied()
        self.claim_grant(invoice, action=rights.METADATA)
        denied()
        for label in ("viewer", "admin"):
            denied(self.ex.source.request(label))
            with self.assertRaises(Denied):
                self.claim_grant(invoice, label)
        denied(self.ex.source.request("foreign"))
        expires = timezone.now() + timedelta(minutes=1)
        self.claim_grant(invoice, expires=expires)
        with patch.object(timezone, "now", return_value=expires):
            denied()
        self.claim_grant(invoice, revoke=True)
        denied()
        self.claim_grant(invoice)
        denied(preparer="foreign")
        for field, value in (("case_id", self.ex.source.sibling.pk), ("version_id", uuid4()),
                             ("document_id", self.version("packing").document_id)):
            with self.subTest(selector=field), self.assertRaises(Denied):
                provenance.submit(owner, **{**self.refs(invoice), field: value}, expected_revision=1,
                                  preparer_membership_id=self.ex.actors["reviewer"].pk, key=str(uuid4()))
        with self.assertRaises(IntentConflict):
            self.claim(invoice, owner, expected=5)
        self.assertEqual(self.claim_evidence(invoice), before)

        key = str(uuid4())
        with self.assertRaises(UnresolvedIntent):
            self.claim(invoice, owner, key=key, reconcile_only=True)
        self.assertIsNone(self.claim(invoice, owner, key=key))
        committed = self.claim_evidence(invoice)
        self.assertIsNone(self.claim(invoice, owner, key=key))
        self.assertIsNone(self.claim(invoice, owner, key=key, reconcile_only=True))
        for options in ({"preparer": "packing"}, {"expected": 2}):
            with self.subTest(changed=options), self.assertRaises(IntentConflict):
                self.claim(invoice, owner, key=key, **options)
        self.claim_grant(invoice, revoke=True)
        denied(key=key)
        denied(key=key, reconcile_only=True)
        self.claim_grant(invoice)
        revoke_all(self.ex.actors["owner"].user_id)
        denied(key=key)
        self.assertEqual(self.claim_evidence(invoice), committed)

    def test_ahead_expected_revision_conflicts(self):
        invoice = self.version()
        self.claim_grant(invoice)
        before = self.claim_evidence(invoice)
        with self.assertRaises(IntentConflict):
            self.claim(invoice, self.ex.source.request("owner"), expected=5)
        self.assertEqual(self.claim_evidence(invoice), before)

    def test_altered_source_denies_submission(self):
        invoice = self.version()
        owner = self.ex.source.request("owner")
        self.claim_grant(invoice)
        original = (self.fixture_dir / "IV-01.content.json").read_bytes()
        before = self.claim_evidence(invoice)
        source = self.ex.source
        with source.substitute(lambda path: source.replace_bytes(path, b"?" + original[1:])):
            with self.assertRaises(Unavailable):
                self.claim(invoice, owner)
        self.assertEqual(self.claim_evidence(invoice), before)

    def test_unavailable_source_blocks_submission_and_replay_without_erasing_history(self):
        invoice = self.version()
        owner = self.ex.source.request("owner")
        self.claim_grant(invoice)
        source = self.ex.source
        original = (self.fixture_dir / "IV-01.content.json").read_bytes()
        other = (self.fixture_dir / "PV-01.content.json").read_bytes()
        installers = {
            "missing": lambda path: None,
            "unreadable": lambda path: source.replace_bytes(path, original, 0o000),
            "short": lambda path: source.replace_bytes(path, original[:-1]),
            "long": lambda path: source.replace_bytes(path, original + b" "),
            "other_fixture": lambda path: source.replace_bytes(path, other),
        }
        before = self.claim_evidence(invoice)
        for name, installer in installers.items():
            with self.subTest(case=name), source.substitute(installer), self.assertRaises(Unavailable):
                self.claim(invoice, owner)
        self.assertEqual(self.claim_evidence(invoice), before)
        key = str(uuid4())
        self.claim(invoice, owner, key=key)
        committed = self.claim_evidence(invoice)
        for name, installer in installers.items():
            for reconcile in (False, True):
                with self.subTest(replay=name, reconcile=reconcile), source.substitute(installer):
                    with self.assertRaises(Unavailable):
                        self.claim(invoice, owner, key=key, reconcile_only=reconcile)
        self.assertEqual(self.claim_evidence(invoice), committed)
        self.assertIsNotNone(self.derive(invoice), "The signal does not read source bytes")
        self.assertIsNone(self.claim(invoice, owner, key=key))
        self.assertEqual(self.claim_evidence(invoice), committed)

    # Effect-time authority.

    def expiring_grant(self, version, seconds=5):
        expires = timezone.now() + timedelta(seconds=seconds)
        self.claim_grant(version, expires=expires)
        return expires

    def test_expiry_during_source_verification_or_before_effect_denies(self):
        invoice = self.version()
        owner = self.ex.source.request("owner")
        before = self.claim_evidence(invoice)
        for name in ("_verify_source", "_history"):
            expires = self.expiring_grant(invoice, 3)
            real = getattr(provenance, name)

            def delayed(*args, real=real, expires=expires):
                result = real(*args)
                self.sleep_past(expires)
                return result

            with self.subTest(step=name), patch.object(provenance, name, side_effect=delayed) as step:
                with patch.object(provenance, "record_applied") as recorded, self.assertRaises(Denied):
                    self.claim(invoice, owner)
                step.assert_called_once()
                recorded.assert_not_called()
            self.assertEqual(self.claim_evidence(invoice), before)

    def test_expiry_during_intent_lock_wait_denies_a_new_claim(self):
        invoice = self.version()
        owner = self.ex.source.request("owner")
        before = self.claim_evidence(invoice)
        key = str(uuid4())
        expires = self.expiring_grant(invoice)

        def work():
            with self.assertRaises(Denied):
                self.claim(invoice, owner, key=key)

        with ThreadPoolExecutor(max_workers=1) as pool:
            with self.advisory_lock(self.intent_lock_name("owner", key)) as holder:
                future, waiter = self.start_blocked(pool, holder, work)
                self.assertLess(timezone.now(), expires)
                self.sleep_past(expires)
            future.result(9)
        self.assertEqual(self.claim_evidence(invoice), before)
        report("expiry_during_intent_wait", holder=holder, waiter=waiter, committed=0)

    def test_expiry_during_replay_lock_wait_denies(self):
        invoice = self.version()
        owner = self.ex.source.request("owner")
        key = str(uuid4())
        expires = self.expiring_grant(invoice)
        self.claim(invoice, owner, key=key)
        committed = self.claim_evidence(invoice)

        def work():
            with self.assertRaises(Denied):
                self.claim(invoice, owner, key=key)

        with ThreadPoolExecutor(max_workers=1) as pool:
            with self.advisory_lock(self.intent_lock_name("owner", key)) as holder:
                future, waiter = self.start_blocked(pool, holder, work)
                self.assertLess(timezone.now(), expires)
                self.sleep_past(expires)
            future.result(9)
        self.assertEqual(self.claim_evidence(invoice), committed)
        report("expiry_during_replay_wait", holder=holder, waiter=waiter, history_changed=False)

    def expiry_boundary(self, *, after_evidence):
        from wp_m4_03.expiry_boundary import check_expiry

        invoice = self.version()
        owner = self.ex.source.request("owner")
        before = self.claim_evidence(invoice)
        expires = self.expiring_grant(invoice, 3)
        effect = check_expiry(self, invoice, expires, lambda: self.claim(invoice, owner),
                              after_evidence=after_evidence)
        self.assertEqual(self.claim_evidence(invoice), before)
        self.assertIsNone(self.derive(invoice))
        report("post_audit_expiry", after_evidence=after_evidence, inserted_effect=effect, persisted=0)

    def test_expiry_before_evidence_rolls_back(self):
        self.expiry_boundary(after_evidence=False)

    def test_expiry_after_audit_rolls_back(self):
        self.expiry_boundary(after_evidence=True)

    # Observed serialization.

    def behind_org_lock(self, version, first_call, second_call, *, same_actor):
        """Queue two submissions behind the organization lock and observe each wait."""
        with ThreadPoolExecutor(max_workers=2) as pool:
            with self.advisory_lock(f"globiq.membership:{version.organization_id}") as holder:
                first, first_pid = self.start_blocked(pool, holder, first_call)
                # The same actor's second command waits on the first one's user row.
                second, second_pid = self.start_blocked(pool, first_pid if same_actor else holder, second_call)
            return holder, [first_pid, second_pid], [first.result(9), second.result(9)]

    def outcome(self, version, request, **options):
        try:
            self.claim(version, request, **options)
        except IntentConflict:
            return "CONFLICT"
        return "SUCCESS"

    def test_concurrent_same_intent_commits_once(self):
        invoice = self.version()
        owner = self.ex.source.request("owner")
        self.claim_grant(invoice)
        key = str(uuid4())
        work = lambda: self.outcome(invoice, owner, key=key)
        holder, waiters, results = self.behind_org_lock(invoice, work, work, same_actor=True)
        self.assertEqual(results, ["SUCCESS", "SUCCESS"])
        self.assertEqual([len(rows) for rows in self.claim_evidence(invoice)], [1, 1, 1])
        report("concurrent_same_intent", holder=holder, waiters=waiters, results=results, claims=1)

    def test_competing_expected_revision_commits_one(self):
        invoice = self.version()
        owner = self.ex.source.request("owner")
        self.claim_grant(invoice)
        self.claim_grant(invoice, "reviewer")
        holder, waiters, results = self.behind_org_lock(
            invoice,
            lambda: self.outcome(invoice, owner, preparer="packing"),
            lambda: self.outcome(invoice, self.request, preparer="owner"),
            same_actor=False,
        )
        self.assertEqual(sorted(results), ["CONFLICT", "SUCCESS"])
        self.assertEqual([len(rows) for rows in self.claim_evidence(invoice)], [1, 1, 1])
        report("competing_revision", holder=holder, waiters=waiters, results=results, claims=1)

    def test_comparison_waiting_behind_a_late_claim_is_denied(self):
        # One scoped ordering only. This is not the full WP-M4-07 race matrix.
        self.prepare_pair()
        self.link()
        link = VersionScopeLink.objects.get(organization_id=self.scope[0])
        invoice = self.version()
        owner = self.ex.source.request("owner")
        self.claim_grant(invoice)
        totals = self.totals()
        reached, release, writer = Event(), Event(), []
        real = provenance.record_applied

        def pause(*args):
            result = real(*args)
            writer.append(self.ex.source.pid(connection))
            reached.set()
            release.wait(5)
            return result

        def submit():
            try:
                self.claim(invoice, owner)
            finally:
                connections.close_all()

        def compare():
            with self.assertRaises(Denied):
                self.run_comparison(link)

        with patch.object(provenance, "record_applied", side_effect=pause):
            with ThreadPoolExecutor(max_workers=2) as pool:
                writing = pool.submit(submit)
                self.assertTrue(reached.wait(5))
                try:
                    comparing, waiter = self.start_blocked(pool, writer[0], compare)
                finally:
                    release.set()
                writing.result(9)
                comparing.result(9)
        self.assertEqual(self.totals(), totals)
        self.assertEqual(self.derive(invoice).comparison_run_ids, ())
        report("claim_before_comparison", writer=writer[0], waiting_comparison=waiter, runs_added=0)

    # Product independence guards with the late preparer in the qualified facts.

    def late_maker(self):
        """Claim that `packing` prepared the invoice, then qualify facts for the new revision."""
        invoice, ctx = self.version(), self.context["invoice"]
        self.claim_grant(invoice)
        self.claim(invoice, self.ex.source.request("owner"), preparer="packing")
        policy = self.inputs["maker_review_authority"]
        stale = self.facts[ctx.scope]
        facts = replace(stale, maker_history_revision=2,
                        makers=(*stale.makers, self.person("packing", policy["people"][1])))
        ctx.expected = replace(ctx.expected, reliance=replace(ctx.expected.reliance, provenance=2))
        self.facts[ctx.scope] = facts
        return ctx, stale, facts, policy

    def test_stale_maker_history_is_denied_after_a_late_claim(self):
        ctx, stale, _, _ = self.late_maker()
        # A revision and maker-set mismatch denial. It does not exercise identity.
        self.facts[ctx.scope] = stale
        self.denied()

    def test_same_person_second_account_is_denied_by_independence(self):
        ctx, _, facts, policy = self.late_maker()
        alternate = self.ex.source.request("packing_alt")
        self.facts[ctx.scope] = replace(facts, reviewer=self.person("packing_alt", policy["people"][2]))
        self.assertEqual(self.evaluate("invoice", request=alternate).outcome, reliance.Outcome.VERIFIED_NO_HOLD)
        self.denied(request=alternate)
        # Identical revisions, maker set and holds; only the reviewer's person differs.
        self.facts[ctx.scope] = facts
        self.assertIsNone(self.command())
        self.assertEqual(self.counts(), (1, 3, 1, 1))
        report("same_person_second_account", alternate="DENIED", independent_control="COMMITTED")

    def test_unknown_late_maker_identity_is_denied(self):
        ctx, _, _, _ = self.late_maker()
        security = AccountSecurity.objects.using("custody").filter(user_id=self.ex.actors["packing"].user_id)
        original = security.values("evidence", "person_id").get()
        security.update(evidence="UNKNOWN", person=None)
        self.assertEqual(self.evaluate("invoice").outcome, reliance.Outcome.VERIFIED_NO_HOLD)
        self.denied()
        security.update(**original)
        self.assertIsNone(self.command())
        self.assertEqual(self.counts(), (1, 3, 1, 1))
        report("unknown_late_maker", unknown="DENIED", qualified_control="COMMITTED")

    # Existing guard.

    def test_existing_reliance_guard_sees_the_claim_revision(self):
        invoice = self.version()
        self.claim_grant(invoice)
        self.assertEqual(self.evaluate("invoice").outcome, reliance.Outcome.VERIFIED_NO_HOLD)
        self.claim(invoice, self.ex.source.request("owner"))
        decision = self.evaluate("invoice")
        self.assertEqual((decision.outcome, decision.reason), (reliance.Outcome.UNKNOWN, "revision_unverified"))

