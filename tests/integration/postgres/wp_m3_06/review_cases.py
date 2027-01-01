"""Product review oracles. Only the two uncommissioned authority seams are substituted."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import timedelta
import hashlib
from pathlib import Path
from threading import Event
from time import monotonic, sleep
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from uuid import UUID, uuid4

from django.contrib.auth import get_user_model
from django.db import DatabaseError, connection, connections, transaction
from django.utils import timezone

from extraction_cases import ExtractionCases
from sign_in_fixture import answer_lost, rejected_insert, evidence_count, twice_at_once
from globiq.capabilities.trade_execution.cases.models import TradeCase
from globiq.capabilities.trade_execution.cases.services import UnresolvedIntent
from globiq.capabilities.trade_execution.documents import review
from globiq.capabilities.trade_execution.documents.extraction_models import ExtractionAttempt, FieldCandidate
from globiq.capabilities.trade_execution.documents.models import DocumentVersion
from globiq.capabilities.trade_execution.documents.review_models import CorrectionProposal, ReviewEvent
from globiq.platform.audit.intents import IntentConflict
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
from globiq.platform.audit.services import Unavailable
from globiq.platform.authorization import case_authority, review_authority as auth
from globiq.platform.decision_qualification import services as reliance
from globiq.platform.decision_qualification import authority as hold_source
from globiq.platform.identity.membership.models import Membership, Organization
from globiq.platform.identity.membership.services import Denied
from globiq.platform.identity.models import AccountSecurity, Person
from globiq.platform.identity.services import revoke_all


def snapshot(*, include_review=True):
    models = (Organization, Membership, AccountSecurity, TradeCase, DocumentVersion, ExtractionAttempt,
              FieldCandidate, AuditDecisionRecord, CommittedIntent)
    if include_review:
        models += CorrectionProposal, ReviewEvent
    # RUNNER sees no company outside a proven transaction, so an empty answer would prove nothing.
    return tuple(list(model.objects.using("custody" if model in (Organization, Membership) else "default")
                      .order_by("pk").values()) for model in models)


def bind_people(data):
    _, _, _, actors = data
    maker = Person.objects.create()
    reviewer = Person.objects.create()
    owner = actors["owner"]
    for actor, person in ((owner, maker), (actors["reviewer"], reviewer)):
        AccountSecurity.objects.filter(user_id=actor.user_id).update(evidence="QUALIFIED", person=person)
    alternate = get_user_model().objects.create(
        username=f"synthetic-alternate-{owner.user_id}", password=owner.user.password,
    )
    AccountSecurity.objects.create(user=alternate, evidence="QUALIFIED", person=maker)
    actors["alternate"] = Membership.objects.create(
        organization_id=owner.organization_id, user=alternate, role="REVIEWER", status="ACTIVE",
    )
    return {"owner": maker.pk, "reviewer": reviewer.pk, "alternate": maker.pk}


class ReviewCases(unittest.TestCase):
    def setUp(self):
        name = self._testMethodName
        self.ex = ExtractionCases()
        self.ex.root, self.ex.fixture_dir, self.ex.fixtures = self.root, self.fixture_dir, {
            "runTest": self.fixtures[name],
        }
        self.ex.setUp()
        self.version = v = self.ex.version()
        request, attempt = self.ex.prepare(v)
        self.ex.process(request, v, attempt)
        candidate = FieldCandidate.objects.get(attempt_id=attempt, field_key="quantity")
        self.target = review.Target(v.case_id, v.document_id, v.pk, attempt, candidate.pk)
        self.people_ids = self.people[name]
        self.member = self.ex.actors["reviewer"]
        self.request = self.ex.source.request("reviewer")
        self.epoch = timezone.now()
        self.scope = (v.organization_id, v.case_id, v.document_id, v.pk)
        with self.ex.source.intake.custodian(case_authority.CUSTODIAN):
            case_authority.provision(
                organization_id=v.organization_id, action=case_authority.READ, recipient_id=None,
                case_id=v.case_id, expires_at=self.epoch + timedelta(minutes=15), using="custody",
            )
        policy = self.inputs["review_authority"]
        fact = self.inputs["field_evidence"]
        coverage = self.inputs["hold_coverage"]
        self.assertEqual(policy["proposed_issuer_ref"], auth.ISSUER)
        for fixture in (policy, fact, coverage):
            self.assertEqual((fixture["scope"]["source_sha256"], fixture["scope"]["version_number"]),
                             (v.digest, v.number))
            self.assertEqual(fixture["scope"], fact["scope"])
        self.assertEqual(policy["maker_accounts"], ["maker-account-a"])
        self.bindings = {
            label: auth.PersonBinding(self.ex.actors[label].user_id, self.people_ids[label], self.ex.actors[label].pk,
                                      person["membership_revision"], person["identity_evidence_revision"], uuid4())
            for label, person in zip(("owner", "reviewer", "alternate"), policy["people"], strict=True)
        }
        self.assertEqual(fact["expected_completed_attempt_revision"], candidate.attempt.revision)
        self.assertEqual(fact["expected_extracted"]["value"], candidate.normalized_value)
        self.assertEqual(fact["expected_extracted"]["unit"], candidate.uom)
        self.assertEqual(fact["expected_extracted"]["evidence_locator_status"], candidate.evidence_status)
        digest = hashlib.sha256((Path(__file__).parent / "fixtures/field_evidence.json").read_bytes()).hexdigest()
        self.ev = auth.Evidence(
            uuid4(), digest, v.digest, attempt, candidate.attempt.result_digest, candidate.pk, fact["field_key"],
            fact["expected_extracted"]["value"], fact["proposed_correction"]["value"],
            fact["proposed_correction"]["unit"], self.people_ids["reviewer"],
        )
        ops = {"O20": auth.PROPOSE, "O21": auth.CONFIRM, "REVIEW_READ": auth.READ}
        self.facts = auth.Facts(
            self.scope, policy["proposed_issuer_ref"], uuid4(), policy["history_revision"],
            (self.bindings["owner"],), self.validity(policy["qualification_revision"], policy["validity"]),
            policy["complete_maker_set"],
            tuple(auth.Right(self.bindings["reviewer"], ops[g["operation"]], g["purpose"], g["field_keys"][0],
                             self.validity(g["revision"], g["validity"])) for g in policy["proposed_grants"]),
            self.ev,
        )
        self.expected = reliance.Revisions(**coverage["revisions"])
        self.coverage = "clear-complete"
        self.options = {
            "expected": self.expected, "attempt_revision": candidate.attempt.revision, "review_revision": 1,
            "hold_revision": 1, "evidence_ref": self.ev.ref, "quantity": self.ev.corrected_quantity,
        }
        self.addCleanup(connections.close_all)
        self.mock_review = self.enterContext(patch.object(auth, "qualified_facts", side_effect=self.review_facts))
        self.mock_hold = self.enterContext(patch.object(hold_source, "qualified_facts", side_effect=self.hold_facts))

    def validity(self, revision, value):
        return auth.Validity(revision, self.epoch + timedelta(seconds=value["effective_seconds_from_run_epoch"]),
                             self.epoch + timedelta(seconds=value["expires_seconds_from_run_epoch"]),
                             value["revoked"])

    def review_facts(self, scope, actor_id):
        return self.facts if scope == self.scope and actor_id in {
            binding.actor_id for binding in self.bindings.values()
        } else None

    def hold_facts(self, scope, now):
        fixture = self.inputs["hold_coverage"]
        if (tuple(scope.selectors().values()) != self.scope or scope.revisions != self.expected
                or scope.version.digest != fixture["scope"]["source_sha256"]
                or fixture["proposed_issuer_ref"] != auth.ISSUER
                or fixture["purpose_of_fact"] != "SYNTHETIC_O35_TEST_ONLY"):
            return ()
        history = next(row for row in fixture["histories"] if row["id"] == self.coverage)
        validity = self.validity(1, fixture["validity"])
        return tuple(SimpleNamespace(
            digest=scope.version.digest, kind=f["kind"], complete=f["complete"], revision=f["revision"],
            version_number=self.expected.version, provenance_revision=self.expected.provenance,
            dependency_revision=f.get("dependency_revision", self.expected.dependency),
            policy_revision=self.expected.policy, effective_at=validity.effective_at,
            expires_at=self.epoch + timedelta(seconds=f.get(
                "expires_seconds_from_run_epoch", fixture["validity"]["expires_seconds_from_run_epoch"],
            )),
        ) for f in history["facts"])

    def propose(self, request=None, target=None, **kwargs):
        return review.propose(request or self.request, target or self.target,
                              **({"key": str(uuid4()), **self.options} | kwargs))

    def confirm(self, proposal, request=None, **kwargs):
        return review.confirm(request or self.request, self.target, proposal_id=UUID(proposal["reference"]),
                              **({"key": str(uuid4()), **self.options, "review_revision": 2} | kwargs))

    def denied(self, **options):
        before = snapshot()
        with self.assertRaises(Denied):
            self.propose(**options)
        self.assertEqual(snapshot(), before)

    def review_counts(self):
        return (CorrectionProposal.objects.filter(version_id=self.version.pk).count(),
                ReviewEvent.objects.filter(version_id=self.version.pk).count(),
                AuditDecisionRecord.objects.filter(resource_id=self.version.pk, operation__in=(
                    auth.PROPOSE, auth.CONFIRM,
                )).count(),
                CommittedIntent.objects.filter(audit__resource_id=self.version.pk, audit__operation__in=(
                    auth.PROPOSE, auth.CONFIRM,
                )).count())

    def test_independent_proposal_confirmation_safe_projection_and_immutability(self):
        before = snapshot()[:7]
        source = (self.root / "IV-01.content.json").read_bytes()
        proposal = self.propose()
        self.assertEqual(proposal, {"reference": proposal["reference"], "revision": 2, "disposition": "PROPOSED"})
        self.assertEqual(self.review_counts(), (1, 0, 1, 1))
        confirmation = self.confirm(proposal)
        self.assertEqual(confirmation, {"reference": confirmation["reference"], "revision": 3,
                                        "disposition": "CONFIRMED"})
        self.assertNotEqual(confirmation["reference"], proposal["reference"])
        self.assertEqual(review.read(self.request, self.target, expected=self.expected, attempt_revision=2,
                                     reference=UUID(confirmation["reference"])), confirmation)
        event = ReviewEvent.objects.get(pk=confirmation["reference"])
        from sign_in_fixture import assert_trade_evidence
        assert_trade_evidence(self, event.proposal_id, "correction.propose", "O20", "propose_field_correction")
        assert_trade_evidence(self, event.pk, "review.field.decide", "O21", "confirm_field_review")
        self.assertEqual((event.proposal_id, event.quantity, event.evidence_digest),
                         (UUID(proposal["reference"]), 101, self.ev.digest))
        self.assertEqual(snapshot()[:7], before)
        self.assertEqual((self.root / "IV-01.content.json").read_bytes(), source)
        self.assertEqual(self.review_counts(), (1, 1, 2, 2))

    def test_maker_same_account_and_same_person_alternate(self):
        actor = self.ex.actors["owner"]
        Membership.objects.using("custody").filter(pk=actor.pk).update(role="REVIEWER")
        for label in ("owner", "alternate"):
            binding = self.bindings[label]
            with self.subTest(label=label):
                original = self.facts
                self.facts = replace(original, grants=tuple(replace(g, actor=binding) for g in original.grants),
                                     evidence=replace(self.ev, reviewer_person_id=binding.person_id))
                self.denied(request=self.ex.source.request(label))
                self.facts = original

    def test_missing_incomplete_stale_conflicting_and_revoked_maker(self):
        original = self.facts
        for bad in (replace(original, makers=()), replace(original, complete=False),
                    replace(original, maker_history_revision=2),
                    replace(original, maker_validity=replace(original.maker_validity, revoked=True))):
            self.facts = bad
            self.denied()
        self.facts = original
        owner = self.ex.actors["owner"]
        for state in ("UNKNOWN", "CONFLICT"):
            AccountSecurity.objects.using("custody").filter(user_id=owner.user_id).update(evidence=state, person=None)
            self.denied()

    def test_unauthorized_inactive_and_revoked_reviewer(self):
        self.denied(request=self.ex.source.request("admin"))
        self.denied(request=self.ex.source.request("owner"))
        member = Membership.objects.using("custody").filter(pk=self.member.pk)
        member.update(status="SUSPENDED")
        self.denied()
        member.update(status="ACTIVE", revision=2)
        self.denied()
        member.update(revision=1)
        revoke_all(self.member.user_id)
        self.denied()

    def test_rights_and_read_revocation(self):
        proposal = self.propose()
        original = self.facts
        for valid in (replace(original.grants[1].validity, revoked=True),
                      replace(original.grants[1].validity, expires_at=self.epoch - timedelta(seconds=1))):
            self.facts = replace(original, grants=(original.grants[0], replace(original.grants[1], validity=valid),
                                                   original.grants[2]))
            with self.assertRaises(Denied):
                self.confirm(proposal)
        self.facts = replace(original, grants=original.grants[:2])
        with self.assertRaises(Denied):
            review.read(self.request, self.target, expected=self.expected, attempt_revision=2,
                        reference=UUID(proposal["reference"]))
        self.assertEqual(self.review_counts(), (1, 0, 1, 1))

    def test_wrong_scope_stale_and_unqualified_evidence(self):
        for selector in ("case_id", "document_id", "version_id", "attempt_id"):
            self.denied(target=replace(self.target, **{selector: uuid4()}))
        self.denied(request=self.ex.source.request("foreign"))
        self.denied(target=replace(self.target, candidate_id=self.target.candidate_id + 1))
        self.denied(attempt_revision=1)
        self.denied(evidence_ref=uuid4())
        original = self.facts
        for ev in (None, replace(self.ev, digest="invalid"), replace(self.ev, source_digest="0" * 64),
                   replace(self.ev, candidate_id=self.ev.candidate_id + 1)):
            self.facts = replace(original, evidence=ev)
            self.denied()

    def test_hold_histories_and_live_default(self):
        for history in self.inputs["hold_coverage"]["histories"]:
            if history["expected"] != "VERIFIED_NO_HOLD":
                with self.subTest(history=history["id"]):
                    self.coverage = history["id"]
                    self.denied()
        self.coverage = "clear-complete"
        with patch.object(hold_source, "qualified_facts", return_value=()):
            self.denied()
        with patch.object(auth, "qualified_facts", return_value=None):
            self.denied()

    def test_exact_replay_conflict_uncertain_result_and_no_disclosure(self):
        key = str(uuid4())
        with self.assertRaises(UnresolvedIntent):
            self.propose(key=key, reconcile_only=True)
        self.propose(key=key)  # Simulate loss of the result after commit.
        self.assertEqual(self.propose(key=key, reconcile_only=True), self.propose(key=key))
        with self.assertRaises(IntentConflict):
            self.propose(key=key, quantity=102)
        with self.assertRaises(IntentConflict):
            self.propose()
        self.facts = replace(self.facts, grants=self.facts.grants[:2])
        self.assertIsNone(self.propose(key=key, reconcile_only=True))
        self.assertEqual(self.review_counts(), (1, 0, 1, 1))

    def test_database_effect_audit_and_receipt_failures_roll_back(self):
        self.refused_writes("identity_correctionproposal", self.propose)
        proposal = self.propose()
        self.refused_writes("identity_reviewevent", lambda: self.confirm(proposal))
        self.assertEqual(self.confirm(proposal)["disposition"], "CONFIRMED")

    def refused_writes(self, effect, command):
        """O20 or O21: the database refuses the effect, the audit, the receipt and the evidence, once each."""
        for table, person in ((effect, "actor_id"), ("identity_auditdecisionrecord", "actor_id"),
                              ("identity_committedintent", "actor_id"), ("identity_authorizationevidence", "user_id")):
            self.cluster.verify_receipt(self.cluster.receipt)
            with self.subTest(effect=effect, table=table):
                before, kept = snapshot(), self.review_evidence()
                with connections["custody"].cursor() as cursor:
                    cursor.execute(f"ALTER TABLE {table} ADD CONSTRAINT review_test_failure "
                                   f"CHECK ({person} <> {int(self.member.user_id)}) NOT VALID")
                try:
                    with rejected_insert(table, "review_test_failure"), self.assertRaises(Unavailable):
                        command()
                    self.assertEqual((snapshot(), self.review_evidence()), (before, kept))
                finally:
                    with connections["custody"].cursor() as cursor:
                        cursor.execute(f"ALTER TABLE {table} DROP CONSTRAINT review_test_failure")

    def review_evidence(self):
        return tuple(evidence_count(self.version.organization_id, action)
                     for action in ("correction.propose", "review.field.decide"))

    def test_lost_answers_are_reconciled(self):
        key = str(uuid4())
        with answer_lost(review), self.assertRaises(Unavailable):
            self.propose(key=key)
        self.assertEqual((self.review_counts(), self.review_evidence()), ((1, 0, 1, 1), (1, 0)))
        proposal = self.propose(key=key, reconcile_only=True)
        self.assertEqual(self.propose(key=key), proposal)
        key = str(uuid4())
        with answer_lost(review), self.assertRaises(Unavailable):
            self.confirm(proposal, key=key)
        self.assertEqual((self.review_counts(), self.review_evidence()), ((1, 1, 2, 2), (1, 1)))
        confirmation = self.confirm(proposal, key=key, reconcile_only=True)
        self.assertEqual(confirmation["disposition"], "CONFIRMED")
        self.assertEqual(self.confirm(proposal, key=key), confirmation)
        self.assertEqual((self.review_counts(), self.review_evidence()), ((1, 1, 2, 2), (1, 1)))

    def test_concurrent_identical_commands_have_one_effect(self):
        requests, key = (self.request, self.ex.source.request("reviewer")), str(uuid4())
        proposal, second = twice_at_once(self, review, *(
            lambda request=request: self.propose(request=request, key=key) for request in requests))
        self.assertEqual(second, proposal)
        self.assertEqual((self.review_counts(), self.review_evidence()), ((1, 0, 1, 1), (1, 0)))
        key = str(uuid4())
        first, second = twice_at_once(self, review, *(
            lambda request=request: self.confirm(proposal, request, key=key) for request in requests))
        self.assertEqual(second, first)
        self.assertEqual((self.review_counts(), self.review_evidence()), ((1, 1, 2, 2), (1, 1)))

    def test_postgresql_privileges_and_composite_scope(self):
        proposal = self.propose()
        confirmation = self.confirm(proposal)
        for table in ("identity_correctionproposal", "identity_reviewevent"):
            for statement in (f"UPDATE {table} SET quantity=999 WHERE false",
                              f"DELETE FROM {table} WHERE false", f"TRUNCATE {table}"):
                with self.subTest(statement=statement):
                    with self.assertRaises(DatabaseError) as error, transaction.atomic():
                        with connection.cursor() as cursor:
                            cursor.execute(statement)
                    self.assertEqual(error.exception.__cause__.sqlstate, "42501")
        row = CorrectionProposal.objects.values().get(pk=proposal["reference"])
        row.update(id=uuid4(), case_id=uuid4(), revision=9)
        with self.assertRaises(DatabaseError) as error, transaction.atomic():
            CorrectionProposal.objects.create(**row)
        self.assertEqual(error.exception.__cause__.sqlstate, "23503")
        self.assertTrue(ReviewEvent.objects.filter(pk=confirmation["reference"], quantity=101).exists())

    def test_independent_connections_serialize_competing_corrections(self):
        first_at_audit, second_connected, release = Event(), Event(), Event()
        pids = {}
        original = review.record_applied

        def pause_first(intent, decision):
            if not first_at_audit.is_set():
                first_at_audit.set()
                self.assertTrue(release.wait(15))
            return original(intent, decision)

        def submit(label, request):
            try:
                with connection.cursor() as cursor:
                    cursor.execute("SELECT pg_backend_pid()")
                    pids[label] = cursor.fetchone()[0]
                if label == "second":
                    second_connected.set()
                return self.propose(request=request)
            finally:
                connections.close_all()

        second_request = self.ex.source.request("reviewer")
        with patch.object(review, "record_applied", side_effect=pause_first), ThreadPoolExecutor(max_workers=2) as pool:
            first = pool.submit(submit, "first", self.request)
            try:
                self.assertTrue(first_at_audit.wait(8))
                second = pool.submit(submit, "second", second_request)
                self.assertTrue(second_connected.wait(8))
                self.assertNotEqual(pids["first"], pids["second"])
                with connection.cursor() as cursor:
                    until = monotonic() + 8
                    while monotonic() < until:
                        cursor.execute("SELECT pg_blocking_pids(%s)", (pids["second"],))
                        if pids["first"] in cursor.fetchone()[0]:
                            break
                        sleep(0.02)
                    else:
                        self.fail("Expected PostgreSQL lock wait between competing correction transactions")
                    print("Observed distinct PostgreSQL backends serializing competing corrections", flush=True)
            finally:
                release.set()
            self.assertEqual(first.result(timeout=15)["disposition"], "PROPOSED")
            with self.assertRaises(IntentConflict):
                second.result(timeout=15)
        self.assertEqual(self.review_counts(), (1, 0, 1, 1))
