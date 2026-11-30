"""PostgreSQL product oracles for exact-version provenance and disclosure."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import timedelta
import json
from threading import Event
import unittest
from unittest.mock import patch
from uuid import uuid4

from django.db import DatabaseError, IntegrityError, connection, connections, transaction
from django.test import Client, override_settings
from django.utils import timezone
from rest_framework.renderers import JSONRenderer

from globiq.capabilities.trade_execution.cases.services import UnresolvedIntent
from globiq.capabilities.trade_execution.documents import provenance
from globiq.capabilities.trade_execution.documents.provenance_models import ProvenanceClaim, ProvenanceGrant
from globiq.capabilities.trade_execution.documents.staging import FIXTURES
from globiq.platform.audit.intents import IntentConflict
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
from globiq.platform.audit.services import Unavailable
from globiq.platform.authorization import case_authority, provenance_authority as rights
from globiq.platform.identity.membership.models import Membership
from globiq.platform.identity.membership.services import Denied, locked_org
from globiq.platform.identity.services import Actor, independent_people, revoke_all
from source_cases import SourceCases


class ProvenanceCases(unittest.TestCase):
    def setUp(self):
        self.source = SourceCases()
        self.source.root, self.source.fixture_dir = self.root, self.fixture_dir
        self.source.bind(self.fixtures[self._testMethodName])
        self.actors = self.source.actors

    def grant(self, version, action, *, actor="owner", revoke=False, expires=None):
        with self.source.intake.custodian(rights.CUSTODIAN):
            return rights.provision(
                **self.source.grant_args(version, actor, expires), action=action, revoke=revoke, using="custody",
            )

    def read(self, request, version, **overrides):
        return provenance.metadata(request, **self.source.args(version, **overrides))

    def submit(self, request, version, **overrides):
        args = {"preparer_membership_id": self.actors["reviewer"].pk, "expected_revision": 1, "key": str(uuid4())}
        return provenance.submit(request, **self.source.args(version), **{**args, **overrides})

    def evidence(self, version):
        return (
            list(ProvenanceClaim.objects.filter(version_id=version.pk).order_by("revision").values()),
            list(AuditDecisionRecord.objects.filter(resource_id=version.pk).order_by("pk").values()),
            list(CommittedIntent.objects.filter(audit__resource_id=version.pk).order_by("pk").values()),
        )

    def reviewer_case_access(self, version):
        with self.source.intake.custodian(case_authority.CUSTODIAN):
            case_authority.provision(
                organization_id=version.organization_id, action=case_authority.READ, recipient_id=None,
                case_id=version.case_id, expires_at=timezone.now() + timedelta(minutes=15), using="custody",
            )

    def test_three_exact_maker_lineages_and_serialized_allowlist(self):
        first = self.source.make_version()
        packing = self.source.make_version("PV-01")
        second = self.source.make_version("IV-02", document=first.document_id)
        for version in (first, packing, second):
            self.source.grant(version)
            self.grant(version, rights.METADATA)
        self.grant(first, rights.SUBMIT)
        before = self.source.historical()
        request = self.source.request()
        for version, fixture in ((first, "IV-01"), (packing, "PV-01"), (second, "IV-02")):
            with self.subTest(fixture=fixture):
                self.assertEqual((version.fixture_id, version.digest), (fixture, FIXTURES[fixture].digest))
                history = provenance._history(version)
                self.assertEqual((history.observed_actor_id, history.observed_membership_id),
                                 (self.actors["owner"].user_id, self.actors["owner"].pk))
                self.assertEqual(history.claim_revision, 1)
                self.assertIsNone(history.qualified_maker_set_revision)
                projected = json.loads(JSONRenderer().render(self.read(request, version)))
                self.assertEqual(projected, {
                    "version_id": str(version.pk), "document_id": str(version.document_id),
                    "provenance_revision": 1, "evidence_availability": "AVAILABLE",
                    "observed_at": projected["observed_at"],
                })
                self.assertTrue(projected["observed_at"].endswith("+00:00"))
        self.assertEqual(self.source.historical(), before)
        self.assertEqual(first.document_id, second.document_id)
        self.assertNotEqual(first.pk, second.pk)
        self.assertIsNone(self.submit(request, first))
        self.assertEqual(self.read(request, first)["provenance_revision"], 2)
        self.assertEqual(self.read(request, second)["provenance_revision"], 1)
        self.assertIsNone(provenance._history(first).qualified_maker_set_revision)
        claim = ProvenanceClaim.objects.get(version_id=first.pk)
        audit = AuditDecisionRecord.objects.get(resource_id=first.pk, operation="submit_provenance_claim")
        receipt = CommittedIntent.objects.get(audit=audit)
        self.assertEqual(claim.state, ProvenanceClaim.PENDING)
        self.assertEqual(claim.preparer_actor_id, self.actors["reviewer"].user_id)
        self.assertEqual(receipt.effect_id, claim.pk)
        self.assertEqual((audit.before_revision, audit.after_revision), (1, 2))
        first.refresh_from_db()
        self.assertEqual(first.maker_actor_id, self.actors["owner"].user_id)
        self.assertEqual(first.digest, FIXTURES["IV-01"].digest)

    def test_unavailable_is_a_live_authorized_observation(self):
        version = self.source.make_version()
        self.source.grant(version)
        self.grant(version, rights.METADATA)
        request = self.source.request()
        self.assertEqual(self.read(request, version)["evidence_availability"], "AVAILABLE")
        before = self.evidence(version)
        corrupt = lambda path: self.source.replace_bytes(path, b"x" * version.byte_count)
        for substitute in (lambda path: None, corrupt):
            with self.source.substitute(substitute):
                self.assertEqual(self.read(request, version)["evidence_availability"], "UNAVAILABLE")
        self.assertEqual(self.read(request, version)["evidence_availability"], "AVAILABLE")
        with self.source.substitute(corrupt):
            self.source.grant(version, revoke=True)
            with self.assertRaises(Denied):
                self.read(request, version)
        self.assertEqual(self.evidence(version), before)

    def test_independent_authorities_and_expiry_around_verification(self):
        version = self.source.make_version()
        request = self.source.request()
        with patch.object(provenance, "verify", wraps=provenance.verify) as verify:
            with self.assertRaises(Denied):
                self.read(request, version)
            self.source.grant(version)
            with self.assertRaises(Denied):
                self.read(request, version)
            with self.assertRaises(Denied):
                self.submit(request, version)
            self.source.grant(version, revoke=True)
            self.grant(version, rights.METADATA)
            with self.assertRaises(Denied):
                self.read(request, version)
            verify.assert_not_called()
        self.source.grant(version)
        expires = timezone.now() + timedelta(minutes=1)
        grant = ProvenanceGrant.objects.get(pk=self.grant(version, rights.METADATA, expires=expires))
        real_verify = provenance.verify
        with patch.object(timezone, "now", return_value=grant.effective_at) as clock:
            def advances(*args):
                fixture = real_verify(*args)
                clock.return_value = expires
                return fixture

            with patch.object(provenance, "verify", side_effect=advances) as verify, self.assertRaises(Denied):
                self.read(request, version)
            verify.assert_called_once()

    def test_session_status_viewer_and_admin_grant_are_fail_closed(self):
        version = self.source.make_version()
        self.source.grant(version)
        for action in (rights.METADATA, rights.SUBMIT):
            self.grant(version, action)
        request = self.source.request()
        before = self.evidence(version)

        def denied(subject):
            with self.assertRaises(Denied):
                self.read(subject, version)
            with self.assertRaises(Denied):
                self.submit(subject, version)

        denied(Client().get("/auth/session/", secure=True).wsgi_request)
        for label in ("viewer", "admin"):
            denied(self.source.request(label))
            for action in (rights.METADATA, rights.SUBMIT):
                with self.assertRaises(Denied):
                    self.grant(version, action, actor=label)
        membership = Membership.objects.using("custody").filter(pk=self.actors["owner"].pk)
        for status in ("SUSPENDED", "REMOVED"):
            membership.update(status=status)
            denied(request)
        membership.update(status="ACTIVE")
        revoke_all(self.actors["owner"].user_id)
        denied(request)
        self.assertEqual(self.evidence(version), before)

    def test_foreign_wrong_and_missing_references_never_probe_source(self):
        version = self.source.make_version()
        hidden = self.source.make_version(case=self.source.sibling)
        foreign = self.source.make_version(case=self.source.foreign, actor="foreign")
        self.source.grant(version)
        self.grant(version, rights.METADATA)
        self.grant(version, rights.SUBMIT)
        request = self.source.request()
        with patch.object(provenance, "verify", wraps=provenance.verify) as verify:
            for target, refs in ((hidden, {}), (foreign, {}), (version, {"version_id": uuid4()}),
                                 (version, {"case_id": hidden.case_id}), (version, {"document_id": hidden.document_id}),
                                 (version, {"version_id": hidden.pk})):
                with self.assertRaises(Denied) as failure:
                    self.read(request, target, **refs)
                self.assertEqual(failure.exception.args, ())
            verify.assert_not_called()
        with self.assertRaises(Denied):
            self.submit(request, version, preparer_membership_id=self.actors["foreign"].pk)
        for forged in ("maker_actor_id", "digest", "qualified", "pdf_page", "extraction_attempt"):
            with self.assertRaises(TypeError):
                self.submit(request, version, **{forged: True})
        self.assertEqual(self.evidence(version)[0], [])

    def test_forged_expired_revoked_and_wrong_digest_grants_fail_closed(self):
        version = self.source.make_version()
        request = self.source.request()
        grant_id = self.grant(version, rights.SUBMIT, expires=timezone.now() + timedelta(minutes=1))
        grant = ProvenanceGrant.objects.get(pk=grant_id)
        with patch.object(timezone, "now", return_value=grant.expires_at), self.assertRaises(Denied):
            self.submit(request, version)
        grant.pk = None
        grant.revision += 1
        with self.source.intake.custodian(rights.CUSTODIAN):
            grant.save(using="custody", force_insert=True)
        with self.assertRaises(Denied):
            self.submit(request, version)
        grant.pk = None
        grant.revision += 1
        grant.digest = FIXTURES["PV-01"].digest
        grant.signature = rights._signature(grant)
        with self.source.intake.custodian(rights.CUSTODIAN):
            grant.save(using="custody", force_insert=True)
        with self.assertRaises(Denied):
            self.submit(request, version)
        self.grant(version, rights.SUBMIT)
        self.grant(version, rights.SUBMIT, revoke=True)
        with self.assertRaises(Denied):
            self.submit(request, version)
        self.assertEqual(self.evidence(version)[0], [])

    def test_reviewer_may_submit_pending_claim_only_and_rejoin_preserves_maker(self):
        version = self.source.make_version()
        self.grant(version, rights.SUBMIT, actor="reviewer")
        request = self.source.request("reviewer")
        with self.assertRaises(Denied):
            self.submit(request, version, preparer_membership_id=self.actors["owner"].pk)
        self.reviewer_case_access(version)
        self.submit(request, version, preparer_membership_id=self.actors["owner"].pk)
        history = provenance._history(version)
        owner = self.actors["owner"]
        Membership.objects.using("custody").filter(pk=owner.pk).update(status="REMOVED")
        rejoined = Membership.objects.using("custody").create(
            organization_id=owner.organization_id, user_id=owner.user_id, role="REVIEWER", status="ACTIVE",
        )
        self.assertNotEqual(rejoined.pk, history.observed_membership_id)
        self.assertEqual(rejoined.user_id, history.observed_actor_id)
        equivalence = uuid4()
        maker = Actor(history.observed_actor_id, equivalence, "QUALIFIED")
        self.assertFalse(independent_people(maker, Actor(rejoined.user_id, uuid4(), "QUALIFIED")))
        self.assertFalse(independent_people(maker, Actor(self.actors["reviewer"].user_id, equivalence, "QUALIFIED")))
        self.assertFalse(independent_people(maker, Actor(self.actors["reviewer"].user_id, None, "UNKNOWN")))
        self.assertEqual(provenance._history(version), history)
        self.assertIsNone(history.qualified_maker_set_revision)
        self.assertEqual(self.evidence(version)[0][0]["state"], ProvenanceClaim.PENDING)

    def test_reconcile_same_intent_stale_and_conflicting_intents(self):
        version = self.source.make_version()
        self.grant(version, rights.SUBMIT)
        request = self.source.request()
        key = str(uuid4())
        with self.assertRaises(UnresolvedIntent):
            self.submit(request, version, key=key, reconcile_only=True)
        self.assertIsNone(self.submit(request, version, key=key))
        after = self.evidence(version)
        self.assertIsNone(self.submit(request, version, key=key, reconcile_only=True))
        self.assertEqual(self.evidence(version), after)
        for args in ({}, {"key": key, "preparer_membership_id": self.actors["owner"].pk},
                     {"expected_revision": 2}):
            with self.assertRaises(IntentConflict):
                self.submit(request, version, **args)
        self.grant(version, rights.SUBMIT, revoke=True)
        with self.assertRaises(Denied):
            self.submit(request, version, key=key, reconcile_only=True)
        self.assertEqual(self.evidence(version), after)

    def test_conflicting_submissions_wait_on_real_lock_and_commit_once(self):
        version = self.source.make_version()
        request = self.source.request()
        self.grant(version, rights.SUBMIT)
        ready = [Event(), Event()]
        pids = [None, None]

        def submit(index, preparer):
            try:
                pids[index] = self.source.pid(connection)
                ready[index].set()
                try:
                    self.submit(request, version, preparer_membership_id=self.actors[preparer].pk)
                except IntentConflict:
                    return "STALE"
                return "COMMITTED"
            finally:
                connections.close_all()

        before = self.evidence(version)
        db = connections["custody"]
        with ThreadPoolExecutor(max_workers=2) as pool:
            with transaction.atomic(using="custody"):
                locked_org(version.organization_id, using="custody")
                holder = self.source.pid(db)
                first = pool.submit(submit, 0, "reviewer")
                self.assertTrue(ready[0].wait(5))
                self.source.wait_for_blocker(db, pids[0], holder, first)
                second = pool.submit(submit, 1, "owner")
                self.assertTrue(ready[1].wait(5))
                self.source.wait_for_blocker(db, pids[1], pids[0], second)
            self.assertEqual(sorted((first.result(9), second.result(9))), ["COMMITTED", "STALE"])
        after = self.evidence(version)
        self.assertEqual([len(new) - len(old) for new, old in zip(after, before)], [1, 1, 1])
        self.assertEqual(after[0][0]["revision"], 2)
        print(json.dumps({"case": "concurrent_stale_claim", "org_lock_holder": holder, "waiters": pids,
                          "commits": 1, "stale": 1}), flush=True)

    def test_waiting_metadata_observes_revocation_before_probing(self):
        version = self.source.make_version()
        self.source.grant(version)
        self.grant(version, rights.METADATA)
        request = self.source.request()
        ready, pids = Event(), []

        def read():
            try:
                pids.append(self.source.pid(connection))
                ready.set()
                with self.assertRaises(Denied):
                    self.read(request, version)
            finally:
                connections.close_all()

        db = connections["custody"]
        with patch.object(provenance, "verify", wraps=provenance.verify) as verify:
            with ThreadPoolExecutor(max_workers=1) as pool:
                with self.source.intake.custodian(rights.CUSTODIAN):
                    self.grant(version, rights.METADATA, revoke=True)
                    holder = self.source.pid(db)
                    future = pool.submit(read)
                    self.assertTrue(ready.wait(5))
                    self.source.wait_for_blocker(db, pids[0], holder, future)
                future.result(9)
            verify.assert_not_called()
        print(json.dumps({"case": "metadata_revocation_first", "holder": holder, "waiter": pids[0],
                          "source_probed": False}), flush=True)

    @contextmanager
    def reject_insert(self, table):
        db = connections["custody"]
        with db.cursor() as cursor:
            cursor.execute(f"ALTER TABLE {table} ADD CONSTRAINT provenance_test_failure CHECK (false) NOT VALID")
        try:
            yield
        finally:
            with db.cursor() as cursor:
                cursor.execute(f"ALTER TABLE {table} DROP CONSTRAINT provenance_test_failure")

    def test_claim_audit_and_receipt_failures_are_atomic(self):
        version = self.source.make_version()
        self.grant(version, rights.SUBMIT)
        request = self.source.request()
        before = self.evidence(version)
        key = str(uuid4())
        for table in ("identity_provenanceclaim", "identity_auditdecisionrecord", "identity_committedintent"):
            with self.subTest(table=table), self.reject_insert(table):
                with self.assertRaises(Unavailable):
                    self.submit(request, version, key=key)
                self.assertEqual(self.evidence(version), before)
        self.assertIsNone(self.submit(request, version, key=key))
        print("Real PostgreSQL constraint failures rolled back claim, APPLIED audit, and receipt at each insert",
              flush=True)

    def test_append_only_privileges_and_tenant_qualified_foreign_keys(self):
        version = self.source.make_version()
        grant = self.grant(version, rights.SUBMIT)
        request = self.source.request()
        self.submit(request, version)
        before = self.evidence(version)
        with self.assertRaises(Denied):
            rights.provision(**self.source.grant_args(version), action=rights.SUBMIT)
        statements = [f"SET ROLE {rights.CUSTODIAN}",
                      "INSERT INTO identity_provenancegrant SELECT * FROM identity_provenancegrant WHERE false"]
        for table in ("identity_provenancegrant", "identity_provenanceclaim"):
            statements.extend((f"UPDATE {table} SET revision=revision", f"DELETE FROM {table}", f"TRUNCATE {table}"))
        for statement in statements:
            with self.subTest(statement=statement), self.assertRaises(DatabaseError) as failure:
                with transaction.atomic(), connection.cursor() as cursor:
                    cursor.execute(statement)
            self.assertEqual(failure.exception.__cause__.sqlstate, "42501")
        claim = ProvenanceClaim.objects.get(version_id=version.pk)
        claim.pk, claim.revision = uuid4(), 3
        foreign = self.actors["foreign"]
        for field, value, constraint in (
            ("preparer_membership_id", foreign.pk, "provenance_preparer_fk"),
            ("case_id", self.source.sibling.pk, "provenance_claim_version_fk"),
            ("document_id", uuid4(), "provenance_claim_version_fk"),
        ):
            with self.subTest(constraint=constraint), patch.object(claim, field, value):
                claim.claimant_actor_id, claim.claimant_membership_id = self.actors["reviewer"].user_id, self.actors["reviewer"].pk
                claim.evidence_grant_id = self.grant(version, rights.SUBMIT, actor="reviewer")
                with self.assertRaises(IntegrityError) as failure:
                    with transaction.atomic():
                        claim.save(force_insert=True)
                self.assertEqual(failure.exception.__cause__.sqlstate, "23503")
                self.assertEqual(failure.exception.__cause__.diag.constraint_name, constraint)
        self.assertEqual(self.evidence(version), before)
        self.assertTrue(ProvenanceGrant.objects.filter(pk=grant, revoked=False).exists())
        with override_settings(PROVENANCE_AUTHORITY_KEY=""), self.assertRaises(Denied):
            self.submit(request, version)
        print("Append-only runtime DML and SET ROLE rejected with 42501; tenant/scope FK rejected with 23503",
              flush=True)
