"""Product scope review oracles, with disposable-only trusted input adapters."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import timedelta
from threading import Event
from time import monotonic, sleep
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from uuid import uuid4

from django.contrib.auth import get_user_model
from django.db import DatabaseError, connection, connections, transaction
from django.utils import timezone

from extraction_cases import ExtractionCases
from sign_in_fixture import enter
from globiq.capabilities.trade_execution.cases.models import TradeCase
from globiq.capabilities.trade_execution.cases.services import UnresolvedIntent
from globiq.capabilities.trade_execution.documents import scope_review
from globiq.capabilities.trade_execution.documents.extraction_models import ExtractionAttempt, FieldCandidate
from globiq.capabilities.trade_execution.documents.models import DocumentVersion, Family
from globiq.capabilities.trade_execution.documents.review_models import CorrectionProposal, ReviewEvent
from globiq.capabilities.trade_execution.documents.scope_review_models import ScopeReviewCoverage, ScopeReviewFieldDecision
from globiq.platform.audit.intents import IntentConflict
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
from globiq.platform.audit.services import Unavailable
from globiq.platform.authorization import case_authority, scope_review_authority as auth
from globiq.platform.authorization.review_authority import PersonBinding, Validity
from globiq.platform.decision_qualification import authority as hold_source
from globiq.platform.decision_qualification import services as reliance
from globiq.platform.identity.membership.models import Membership, Organization
from globiq.platform.identity.membership.services import Denied, locked_org, users_locked
from globiq.platform.identity.models import AccountSecurity, Person
from globiq.platform.identity.services import revoke_all


def snapshot(*, include_coverage=True):
    models = (Organization, Membership, AccountSecurity, Person, TradeCase, DocumentVersion, ExtractionAttempt,
              FieldCandidate, CorrectionProposal, ReviewEvent, AuditDecisionRecord, CommittedIntent)
    if include_coverage:
        models += ScopeReviewCoverage, ScopeReviewFieldDecision
    # Inspect protection from the disposable custodian, never by granting the
    # runtime role additional reads of identity or historical review evidence.
    return {m._meta.db_table: list(m.objects.using("custody").order_by("pk").values()) for m in models}


def bind_people(data):
    _, _, _, actors = data
    owner = actors["owner"]
    people = {"owner": Person.objects.create(), "reviewer": Person.objects.create(), "packing": Person.objects.create()}
    people.update(owner_alt=people["owner"], packing_alt=people["packing"])
    for label, person in people.items():
        if label in actors:
            AccountSecurity.objects.filter(user_id=actors[label].user_id).update(evidence="QUALIFIED", person=person)
        else:
            user = get_user_model().objects.create(
                username=f"synthetic-scope-{owner.user_id}-{label}", password=owner.user.password,
            )
            AccountSecurity.objects.create(user=user, evidence="QUALIFIED", person=person)
            actors[label] = Membership.objects.create(
                organization_id=owner.organization_id, user=user, status="ACTIVE",
                role="CONTRIBUTOR" if label == "packing" else "REVIEWER",
            )
    return {k: v.pk for k, v in people.items()}


class ScopeReviewCases(unittest.TestCase):
    invoice_fixture = "IV-01"
    packing_fixture = "PV-01"

    def setUp(self):
        self.addCleanup(connections.close_all)
        name = self._testMethodName
        self.ex = ExtractionCases()
        self.ex.root, self.ex.fixture_dir, self.ex.fixtures = self.root, self.fixture_dir, {
            "runTest": self.fixtures[name],
        }
        self.ex.setUp()
        self.people_ids = self.people[name]
        self.epoch = timezone.now()
        self.context = {}
        self.facts = {}
        self.histories = {}
        self.request = self.ex.source.request("reviewer")
        invoice = self.ex.version(self.invoice_fixture)
        self.ex.source.intake.allow(self.packing_fixture, actor="packing")
        client = self.ex.source.intake.login("packing")
        upload = self.ex.source.intake.opened(self.packing_fixture, family=Family.PACKING, client=client)
        self.assertEqual(self.ex.source.intake.finish(upload, client=client).status_code, 204)
        packing = DocumentVersion.objects.get(intent_id=upload)
        with self.ex.source.intake.custodian(case_authority.CUSTODIAN):
            case_authority.provision(organization_id=invoice.organization_id, action=case_authority.READ,
                                     recipient_id=None, case_id=invoice.case_id,
                                     expires_at=self.epoch + timedelta(minutes=15), using="custody")
        for side, v, maker in (("invoice", invoice, "owner"), ("packing", packing, "packing")):
            request, attempt_id = self.ex.prepare(v, actor=maker)
            self.ex.process(request, v, attempt_id)
            self.bind_endpoint(side, v, maker, attempt_id)
        self.enterContext(patch.object(auth, "qualified_facts", side_effect=self.review_facts))
        self.enterContext(patch.object(hold_source, "qualified_facts", side_effect=self.hold_facts))

    def period(self, row, revision):
        return Validity(revision, self.epoch + timedelta(seconds=row["effective_offset_seconds"]),
                        self.epoch + timedelta(seconds=row["expiry_offset_seconds"]), row["revoked"])

    def person(self, label, pin):
        member = self.ex.actors[label]
        return PersonBinding(member.user_id, self.people_ids[label], member.pk, pin["membership_revision"],
                             pin["identity_evidence_revision"], uuid4())

    def bind_endpoint(self, side, version, maker, attempt_id):
        idx = ("invoice", "packing").index(side)
        evidence = self.inputs["scope_review_evidence"]["endpoint_expectations"][idx]
        policy = self.inputs["maker_review_authority"]
        pin = policy["maker_sets"][idx]
        right = policy["review_rights"][idx]
        mapping = self.inputs["shipment_line_mapping"]
        anchor = mapping["source_side_bindings"][idx]
        coverage = self.inputs["o35_pair_coverage"]["endpoints"][idx]
        attempt = ExtractionAttempt.objects.get(pk=attempt_id)
        self.assertEqual((version.digest, attempt.profile, attempt.revision),
                         (evidence["source_sha256"], evidence["profile_revision"],
                          evidence["expected_completed_attempt_revision"]))
        self.assertEqual((version.maker_actor_id, version.maker_membership_id),
                         (self.ex.actors[maker].user_id, self.ex.actors[maker].pk))
        self.assertEqual({evidence["source_version_ref"], pin["source_version_ref"], right["source_version_ref"],
                          anchor["source_version_ref"], coverage["source_version_ref"]},
                         {mapping["source_dependencies"][idx]["source_version_ref"]})
        self.assertEqual({pin["source_sha256"], anchor["source_sha256"], coverage["source_sha256"]}, {version.digest})
        self.assertEqual(right["fields"], list(auth.FIELDS))
        self.assertEqual((right["line_ref"], anchor["line_ref"]), (evidence["line_ref"], evidence["line_ref"]))
        candidates = {c.field_key: c for c in FieldCandidate.objects.filter(attempt=attempt)}
        fields = []
        for spec in evidence["fields"]:
            field = spec["field"]
            candidate = candidates[field]
            self.assertEqual(candidate.normalized_value, spec["expected_source_and_candidate_value"])
            self.assertIn(spec["source_selector"], anchor["selectors"])
            fields.append(auth.FieldEvidence(
                uuid4(), field, spec["source_selector"], candidate.pk, spec["expected_source_and_candidate_value"],
                spec["expected_state"], evidence["planned_evidence_revision"],
            ))
        target = scope_review.Target(version.case_id, version.document_id, version.pk, anchor["line_ref"], attempt.pk)
        scope = (version.organization_id, version.case_id, version.document_id, version.pk)
        expected = scope_review.Expected(reliance.Revisions(**coverage["expected_revisions"]), attempt.revision,
                                         pin["qualification_revision"], right["revision"],
                                         evidence["planned_evidence_revision"], mapping["revision"], 1)
        self.facts[scope] = auth.Facts(
            scope, version.digest, target.line, attempt_id, attempt.result_digest, auth.ISSUER, uuid4(),
            pin["maker_history_revision"], (self.person(maker, policy["people"][idx]),), pin["expected_complete"],
            self.period(pin["validity"], expected.maker), self.person("reviewer", policy["people"][2]),
            uuid4(), right["action"], right["purpose"], self.period(right["validity"], expected.rights),
            auth.EVIDENCE_DIGEST, self.period(right["validity"], expected.evidence), tuple(fields),
            auth.Mapping(auth.ATTESTATION_REF, auth.ISSUER, auth.ATTESTATION_DIGEST, auth.MAPPING_DIGEST,
                         self.period(mapping["validity"], expected.mapping)),
        )
        self.context[side] = SimpleNamespace(target=target, scope=scope, expected=expected, version=version,
                                             coverage=coverage, candidate_ids=tuple(f.candidate_id for f in fields))
        self.histories[scope] = f"{side}-clear"

    def review_facts(self, scope, actor_id):
        facts = self.facts.get(scope)
        return facts if facts is not None and facts.reviewer.actor_id == actor_id else None

    def hold_facts(self, scope, now):
        key = tuple(scope.selectors().values())
        if key not in self.histories:
            return ()
        endpoint = next(x for x in self.context.values() if x.scope == key)
        if scope.revisions != endpoint.expected.reliance or scope.version.digest != endpoint.coverage["source_sha256"]:
            return ()
        chosen = next(x for x in endpoint.coverage["histories"] if x["id"] == self.histories[key])
        v = endpoint.coverage["validity"]
        e = endpoint.expected.reliance
        return tuple(SimpleNamespace(
            digest=scope.version.digest, kind=f["kind"], complete=f["complete"], revision=f["revision"],
            version_number=e.version, provenance_revision=e.provenance,
            dependency_revision=f.get("dependency_revision", e.dependency), policy_revision=e.policy,
            effective_at=self.epoch + timedelta(seconds=v["effective_offset_seconds"]),
            expires_at=self.epoch + timedelta(seconds=f.get("expiry_offset_seconds", v["expiry_offset_seconds"])),
        ) for f in chosen["facts"])

    def command(self, side="invoice", request=None, target=None, **kwargs):
        ctx = self.context[side]
        args = {"key": str(uuid4()), "expected": ctx.expected, "candidate_ids": ctx.candidate_ids} | kwargs
        return scope_review.confirm(request or self.request, target or ctx.target, **args)

    def denied(self, side="invoice", **kwargs):
        before = snapshot()
        with self.assertRaises(Denied):
            self.command(side, **kwargs)
        self.assertEqual(snapshot(), before)

    def counts(self, side="invoice"):
        version = self.context[side].version.pk
        audit = AuditDecisionRecord.objects.filter(resource_id=version, operation=auth.OPERATION)
        return (ScopeReviewCoverage.objects.filter(version_id=version).count(),
                ScopeReviewFieldDecision.objects.filter(version_id=version).count(),
                audit.count(), CommittedIntent.objects.filter(audit__in=audit).count())

    def test_both_exact_endpoints_confirm_three_fields_without_corrections(self):
        before = snapshot(include_coverage=False)
        original = {f: (self.root / f).read_bytes() for f in ("IV-01.content.json", "PV-01.content.json")}
        for side in self.context:
            self.assertIsNone(self.command(side))
            self.assertEqual(self.counts(side), (1, 3, 1, 1))
            v = self.context[side]
            c = ScopeReviewCoverage.objects.get(version_id=v.version.pk)
            self.assertEqual((c.line, c.source_digest, c.attestation_ref, c.attestation_digest),
                             (v.target.line, v.version.digest, auth.ATTESTATION_REF, auth.ATTESTATION_DIGEST))
            self.assertEqual(set(c.scopereviewfielddecision_set.values_list("field_key", flat=True)), set(auth.FIELDS))
            self.assertEqual(dict(c.scopereviewfielddecision_set.values_list("field_key", "confirmed_value")), {
                "item_description": "Illustrative oranges, fresh", "quantity": 100, "uom": "carton",
            })
        self.assertEqual({f: (self.root / f).read_bytes() for f in original}, original)
        for name, values in before.items():
            if name not in ("identity_auditdecisionrecord", "identity_committedintent"):
                self.assertEqual(snapshot(include_coverage=False)[name], values)

    def test_incomplete_ambiguous_and_not_applicable_fields_fail_closed(self):
        ctx = self.context["invoice"]
        original = self.facts[ctx.scope]
        for fields in (original.fields[:1], (replace(original.fields[0], state="AMBIGUOUS"), *original.fields[1:]),
                       (original.fields[0], replace(original.fields[1], state="NOT_APPLICABLE"), original.fields[2]),
                       (original.fields[0], replace(original.fields[1], selector="/fields/other"), original.fields[2])):
            self.facts[ctx.scope] = replace(original, fields=fields)
            self.denied()
        self.facts[ctx.scope] = original
        self.denied(candidate_ids=ctx.candidate_ids[:1])

    def test_existing_field_only_review_does_not_qualify_scope(self):
        ctx = self.context["invoice"]
        facts = self.facts[ctx.scope]
        quantity = facts.fields[1]
        attrs = dict(zip(("organization_id", "case_id", "document_id", "version_id"), ctx.scope, strict=True))
        attrs.update(source_digest=ctx.version.digest, attempt_id=ctx.target.attempt_id,
                     candidate_id=quantity.candidate_id, actor_id=facts.reviewer.actor_id,
                     membership_id=facts.reviewer.membership_id, evidence_ref=quantity.reference,
                     evidence_digest=facts.evidence_digest, maker_decision_ref=facts.maker_ref, maker_revision=1,
                     provenance_revision=1, rights_revision=1, hold_revision=1, quantity=100,
                     recorded_at=timezone.now())
        # Test-owned field-only negative evidence, with no claim of L-040 qualification.
        proposal = CorrectionProposal.objects.using("custody").create(**attrs, revision=2)
        ReviewEvent.objects.using("custody").create(**attrs, revision=3, proposal=proposal)
        self.facts[ctx.scope] = replace(facts, fields=(quantity,))
        self.denied()
        self.assertEqual(self.counts(), (0, 0, 0, 0))

    def test_incomplete_missing_unknown_and_conflicting_maker_evidence(self):
        ctx = self.context["invoice"]
        original = self.facts[ctx.scope]
        for bad in (replace(original, makers=()), replace(original, complete_makers=False),
                    replace(original, maker_history_revision=2)):
            self.facts[ctx.scope] = bad
            self.denied()
        self.facts[ctx.scope] = original
        for status in ("UNKNOWN", "CONFLICT"):
            AccountSecurity.objects.using("custody").filter(user_id=original.makers[0].actor_id).update(
                evidence=status, person=None,
            )
            self.denied()

    def test_both_maker_accounts_and_same_person_alternates_are_denied(self):
        policy = self.inputs["maker_review_authority"]
        for side, maker, alternate, idx in (("invoice", "owner", "owner_alt", 0),
                                             ("packing", "packing", "packing_alt", 1)):
            ctx = self.context[side]
            original = self.facts[ctx.scope]
            Membership.objects.using("custody").filter(pk=self.ex.actors[maker].pk).update(role="REVIEWER")
            for label in (maker, alternate):
                self.facts[ctx.scope] = replace(original, reviewer=self.person(label, policy["people"][idx]))
                self.denied(side, request=self.ex.source.request(label))
            self.facts[ctx.scope] = original

    def test_rights_membership_and_session_denials(self):
        ctx = self.context["invoice"]
        original = self.facts[ctx.scope]
        self.denied(request=self.ex.source.request("admin"))
        for invalid in (replace(original, action="LINK_READ"),
                        replace(original, right_validity=replace(original.right_validity, revoked=True)),
                        replace(original, right_validity=replace(original.right_validity, expires_at=self.epoch))):
            self.facts[ctx.scope] = invalid
            self.denied()
        self.facts[ctx.scope] = original
        m = Membership.objects.using("custody").filter(pk=original.reviewer.membership_id)
        m.update(status="SUSPENDED")
        self.denied()
        m.update(status="ACTIVE")
        revoke_all(original.reviewer.actor_id)
        self.denied()

    def test_wrong_scope_family_line_and_supersession(self):
        ctx = self.context["invoice"]
        for field in ("case_id", "document_id", "version_id", "attempt_id"):
            self.denied(target=replace(ctx.target, **{field: uuid4()}))
        self.denied(request=self.ex.source.request("foreign"))
        self.denied(target=replace(ctx.target, line=auth.ENDPOINT_LINES["PV-01"]))
        self.ex.version("IV-02", document=ctx.version.document_id)
        self.denied()

    def test_mapping_and_both_hold_histories_fail_closed(self):
        for side, ctx in self.context.items():
            original = self.facts[ctx.scope]
            for bad in (None, replace(original.mapping, record_digest="0" * 64),
                        replace(original.mapping, validity=replace(original.mapping.validity, revoked=True))):
                self.facts[ctx.scope] = replace(original, mapping=bad)
                self.denied(side)
            self.facts[ctx.scope] = original
            for history in ctx.coverage["histories"]:
                if history["expected"] != "VERIFIED_NO_HOLD":
                    self.histories[ctx.scope] = history["id"]
                    self.denied(side)
            self.histories[ctx.scope] = f"{side}-clear"
        with patch.object(hold_source, "qualified_facts", return_value=()):
            self.denied()
        with patch.object(auth, "qualified_facts", return_value=None):
            self.denied()

    def test_replay_conflict_uncertain_ack_and_revoked_replay(self):
        key = str(uuid4())
        with self.assertRaises(UnresolvedIntent):
            self.command(key=key, reconcile_only=True)
        self.command(key=key)  # Simulate loss of acknowledgement after a real commit.
        self.assertIsNone(self.command(key=key, reconcile_only=True))
        with self.assertRaises(IntentConflict):
            self.command("packing", key=key)
        ctx = self.context["invoice"]
        facts = self.facts[ctx.scope]
        self.facts[ctx.scope] = replace(facts, right_validity=replace(facts.right_validity, revoked=True))
        self.denied(key=key, reconcile_only=True)
        self.assertEqual(self.counts(), (1, 3, 1, 1))
        self.assertEqual(self.counts("packing"), (0, 0, 0, 0))

    def test_database_effect_audit_receipt_failures_roll_back(self):
        actor = self.facts[self.context["invoice"].scope].reviewer.actor_id
        for table in ("identity_scopereviewcoverage", "identity_auditdecisionrecord", "identity_committedintent"):
            self.cluster.verify_receipt(self.cluster.receipt)
            before = snapshot()
            with connections["custody"].cursor() as cursor:
                cursor.execute(f"ALTER TABLE {table} ADD CONSTRAINT scope_test_failure "
                               f"CHECK (actor_id <> {int(actor)}) NOT VALID")
            try:
                with self.subTest(table=table):
                    with self.assertRaises(Unavailable) as error:
                        self.command()
                    sql_error = error.exception.__context__.__cause__
                    self.assertEqual((sql_error.sqlstate, sql_error.diag.constraint_name),
                                     ("23514", "scope_test_failure"))
                    self.assertEqual(snapshot(), before)
            finally:
                with connections["custody"].cursor() as cursor:
                    cursor.execute(f"ALTER TABLE {table} DROP CONSTRAINT scope_test_failure")
        self.command()
        self.assertEqual(self.counts(), (1, 3, 1, 1))

    def test_database_requires_three_exact_fields_and_restricts_mutation(self):
        # Try to bypass completeness while preserving every other real write.
        with patch.object(ScopeReviewFieldDecision.objects, "bulk_create", return_value=[]):
            with self.assertRaises(Unavailable) as incomplete:
                self.command()
        self.assertEqual(incomplete.exception.__context__.__cause__.sqlstate, "23514")
        self.assertEqual(incomplete.exception.__context__.__cause__.diag.constraint_name, "scope_review_complete")
        self.assertEqual(self.counts(), (0, 0, 0, 0))
        insert = ScopeReviewFieldDecision.objects.bulk_create

        def foreign_scope(rows):
            rows[0].version_id = uuid4()
            return insert(rows)

        with patch.object(ScopeReviewFieldDecision.objects, "bulk_create", side_effect=foreign_scope):
            with self.assertRaises(Unavailable) as foreign:
                self.command()
        self.assertEqual(foreign.exception.__context__.__cause__.sqlstate, "23503")
        self.assertIn(foreign.exception.__context__.__cause__.diag.constraint_name,
                      ("scope_review_decision_parent_fk", "scope_review_decision_candidate_fk"))
        self.assertEqual(self.counts(), (0, 0, 0, 0))
        self.command()
        for t in ("identity_scopereviewcoverage", "identity_scopereviewfielddecision"):
            for sql in (f"UPDATE {t} SET id=id WHERE false", f"DELETE FROM {t} WHERE false", f"TRUNCATE {t}"):
                with self.assertRaises(DatabaseError) as error, transaction.atomic():
                    with connection.cursor() as cursor:
                        cursor.execute(sql)
                self.assertEqual(error.exception.__cause__.sqlstate, "42501")
        print("Database denials: DML 42501, incomplete coverage 23514, foreign decision 23503", flush=True)
        self.assertEqual(self.counts(), (1, 3, 1, 1))

    def wait_for_block(self, blocker, waiter):
        deadline = monotonic() + 12
        with connection.cursor() as cursor:
            while monotonic() < deadline:
                cursor.execute("SELECT pg_blocking_pids(%s)", (waiter,))
                if blocker in cursor.fetchone()[0]:
                    print(f"Observed PostgreSQL lock wait: blocker={blocker}, waiter={waiter}", flush=True)
                    return
                sleep(0.02)
        self.fail("Expected lock wait on independent PostgreSQL connection")

    def test_competing_coverage_commands_serialize(self):
        ready, connected, release = Event(), Event(), Event()
        pids = {}
        original = scope_review.record_applied

        def pause_first(intent, decision):
            if not ready.is_set():
                ready.set()
                self.assertTrue(release.wait(20))
            return original(intent, decision)

        def submit(label, request):
            try:
                with connection.cursor() as cursor:
                    cursor.execute("SELECT pg_backend_pid()")
                    pids[label] = cursor.fetchone()[0]
                if label == "second":
                    connected.set()
                self.command(request=request)
            finally:
                connections.close_all()

        request = self.ex.source.request("reviewer")
        with patch.object(scope_review, "record_applied", side_effect=pause_first), ThreadPoolExecutor(max_workers=2) as pool:
            first = pool.submit(submit, "first", self.request)
            try:
                self.assertTrue(ready.wait(10))
                second = pool.submit(submit, "second", request)
                self.assertTrue(connected.wait(10))
                self.assertNotEqual(pids["first"], pids["second"])
                self.wait_for_block(pids["first"], pids["second"])
            finally:
                release.set()
            first.result(timeout=20)
            with self.assertRaises(IntentConflict):
                second.result(timeout=20)
        self.assertEqual(self.counts(), (1, 3, 1, 1))

    def test_changed_authority_while_waiting_denies_at_effect_time(self):
        for side, kind in (("invoice", "right"), ("packing", "evidence")):
            ctx = self.context[side]
            facts = self.facts[ctx.scope]
            launched = Event()
            pid = []

            def submit():
                try:
                    with connection.cursor() as cursor:
                        cursor.execute("SELECT pg_backend_pid()")
                        pid.append(cursor.fetchone()[0])
                    launched.set()
                    self.command(side)
                finally:
                    connections.close_all()

            with ThreadPoolExecutor(max_workers=1) as pool:
                with transaction.atomic():
                    users_locked(facts.reviewer.actor_id, *(m.actor_id for m in facts.makers))
                    enter(ctx.scope[0])
                    locked_org(ctx.scope[0])
                    with connection.cursor() as cursor:
                        cursor.execute("SELECT pg_backend_pid()")
                        blocker = cursor.fetchone()[0]
                    waiter = pool.submit(submit)
                    self.assertTrue(launched.wait(10))
                    self.wait_for_block(blocker, pid[0])
                    if kind == "right":
                        self.facts[ctx.scope] = replace(facts, right_validity=replace(facts.right_validity, revoked=True))
                    else:
                        self.facts[ctx.scope] = replace(
                            facts, evidence_validity=replace(facts.evidence_validity, revision=2),
                        )
                with self.assertRaises(Denied):
                    waiter.result(timeout=20)
            self.assertEqual(self.counts(side), (0, 0, 0, 0))
