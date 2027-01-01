"""Product PostgreSQL oracles for the five-fixture extraction slice."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import replace
from datetime import timedelta
import json
from threading import Event
import unittest
from unittest.mock import patch
from uuid import UUID, uuid4

from django.db import DatabaseError, IntegrityError, connection, connections, transaction
from django.test import Client, override_settings
from django.urls import Resolver404, resolve
from django.utils import timezone
from rest_framework.renderers import JSONRenderer

from globiq.capabilities.trade_execution.cases.services import UnresolvedIntent
from globiq.capabilities.trade_execution.documents import extraction, mock_extractor, provenance
from globiq.capabilities.trade_execution.documents.extraction_models import (
    CANDIDATES, REQUEST, SOURCE, STATUS, STORE, SUBMIT, ExtractionAttempt, ExtractionGrant, FieldCandidate,
)
from globiq.capabilities.trade_execution.documents.models import DocumentVersion
from globiq.capabilities.trade_execution.documents.staging import EXTRACTION_FIXTURES
from globiq.platform.audit.intents import IntentConflict
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
from globiq.platform.audit.services import Unavailable
from globiq.platform.authorization import case_authority, extraction_authority as rights
from globiq.platform.identity.membership.models import Membership
from globiq.platform.identity.membership.services import Denied, locked_org
from globiq.platform.identity.services import revoke_all
from sign_in_fixture import answer_lost, rejected_insert, evidence_count, twice_at_once
from source_cases import SourceCases


class ExtractionCases(unittest.TestCase):
    def setUp(self):
        self.source = SourceCases()
        self.source.root, self.source.fixture_dir = self.root, self.fixture_dir
        self.source.bind(self.fixtures[self._testMethodName])
        self.actors = self.source.actors

    def version(self, fixture="IV-01", *, document=None):
        self.source.intake.allow(fixture)
        extra = None if document is None else {"document_id": str(document), "expected_version": 1}
        upload = self.source.intake.opened(fixture, family=EXTRACTION_FIXTURES[fixture].family, extra=extra)
        self.assertEqual(self.source.intake.finish(upload).status_code, 204)
        return DocumentVersion.objects.get(intent_id=upload)

    def grant(self, version, action, *, actor="owner", attempt=None, fields=None, revoke=False, expires=None):
        with self.source.intake.custodian(rights.CUSTODIAN):
            return rights.provision(
                **self.source.grant_args(version, actor, expires), action=action, attempt_id=attempt,
                fields=fields, revoke=revoke, using="custody",
            )

    def allow_request(self, version, *, actor="owner"):
        for action in (REQUEST, SOURCE, STATUS):
            self.grant(version, action, actor=actor)

    def input(self, version, **refs):
        return self.source.args(version, **refs)

    def start(self, request, version, *, key=None, **options):
        return extraction.request_extraction(request, **self.input(version), key=key or str(uuid4()), **options)

    def prepare(self, version, *, actor="owner"):
        self.allow_request(version, actor=actor)
        request = self.source.request(actor)
        status = self.start(request, version)
        attempt = UUID(status["attempt_id"])
        self.assertEqual(status, {"attempt_id": str(attempt), "state": "REQUESTED", "revision": 1, "failure_code": None})
        for action in (SOURCE, STORE, SUBMIT):
            self.grant(version, action, actor=actor, attempt=attempt)
        return request, attempt

    def process(self, request, version, attempt, *, key=None, revision=1, **options):
        return extraction.process(
            request, **self.input(version), attempt_id=attempt, expected_revision=revision,
            key=key or str(uuid4()), **options,
        )

    def status(self, request, version, attempt):
        return extraction.attempt_status(request, **self.input(version), attempt_id=attempt)

    def candidates(self, request, version, attempt):
        return extraction.field_candidates(request, **self.input(version), attempt_id=attempt)

    def field_rows(self, attempt):
        return FieldCandidate.objects.filter(attempt_id=attempt)

    def test_five_source_copy_oracles_and_immutable_lineage(self):
        invoice = self.version()
        versions = (invoice, self.version("IV-02", document=invoice.document_id), self.version("IV-05"),
                    self.version("PV-01"), self.version("PV-05"))
        before = list(DocumentVersion.objects.order_by("pk").values())
        collected = {}
        for version in versions:
            with self.subTest(fixture=version.fixture_id):
                request, attempt = self.prepare(version)
                self.process(request, version, attempt)
                row = ExtractionAttempt.objects.get(pk=attempt)
                raw = (self.fixture_dir / f"{version.fixture_id}.content.json").read_bytes()
                fixture = json.loads(raw)
                self.assertEqual((row.version_id, row.digest, row.profile, row.pipeline, row.state, row.source_state),
                                 (version.pk, version.digest, fixture["family_profile_revision"], "mock-syn-v1",
                                  "COMPLETED", "VERIFIED"))
                self.assertEqual(version.digest, EXTRACTION_FIXTURES[version.fixture_id].digest)
                candidates = self.field_rows(attempt)
                self.assertEqual(candidates.count(), 12)
                self.assertEqual(set(candidates.values_list("version_id", flat=True)), {version.pk})
                self.assertEqual(set(candidates.values_list("evidence_status", "evidence_reason")),
                                 {("UNAVAILABLE", "FICTIONAL_FIXTURE_NO_SOURCE_PDF")})
                projected = {c.field_key: {"state": c.value_state, "raw_value": c.raw_value,
                                          "normalized_value": c.normalized_value, "uom": c.uom} for c in candidates}
                self.assertEqual(projected, fixture["fields"])
                collected[version.fixture_id] = projected
                audits = AuditDecisionRecord.objects.filter(
                    committedintent__effect_id=attempt,
                ).values_list("resource_id", "operation", "decision", "before_revision", "after_revision")
                self.assertCountEqual(audits, [
                    (attempt, "request_extraction", "APPLIED", 1, 1),
                    (attempt, "accept_local_extraction_result", "APPLIED", 1, 2),
                ])
                self.assertEqual(self.status(request, version, attempt)["revision"], 2)
        self.assertEqual(collected["IV-05"]["invoice_number"]["state"], "AMBIGUOUS")
        self.assertEqual(collected["PV-05"]["quantity"]["state"], "MISSING")
        gross = collected["PV-05"]["gross_weight"]
        self.assertEqual((gross["state"], gross["normalized_value"], gross["uom"]), ("PRESENT", 1080, "kg"))
        self.assertEqual((collected["IV-01"]["total_value"]["normalized_value"],
                          collected["IV-02"]["total_value"]["normalized_value"]), (2500, 2450))
        self.assertEqual(list(DocumentVersion.objects.order_by("pk").values()), before)
        # Review tables now exist, but extraction cannot write either output.
        for table in ("identity_correctionproposal", "identity_reviewevent"):
            with connection.cursor() as cursor:
                cursor.execute("SELECT has_table_privilege(current_user, %s, 'INSERT')", (table,))
                self.assertEqual(cursor.fetchone(), (False,))
            with connections["custody"].cursor() as cursor:
                cursor.execute(f"SELECT count(*) FROM {table}")
                self.assertEqual(cursor.fetchone(), (0,))
        print("UNRESOLVED_REFERENCE_DISCREPANCY: PV-05 source gross weight PRESENT, 1080 kg; reference preserved",
              flush=True)

    def test_bound_result_is_deterministic_across_authorized_attempts(self):
        version = self.version()
        request, first = self.prepare(version)
        self.process(request, version, first)
        request, second = self.prepare(version)
        self.process(request, version, second)
        rows = ExtractionAttempt.objects.filter(pk__in=(first, second))
        self.assertEqual(rows.count(), 2)
        self.assertEqual(len(set(rows.values_list("result_digest", flat=True))), 1)
        self.assertEqual(self.field_rows(first).count(), self.field_rows(second).count())

    def test_simulated_unreadable_field_after_verified_source(self):
        version = self.version()
        request, attempt = self.prepare(version)
        original = mock_extractor.decode_field

        def fault(key, field):
            if key == "invoice_number":
                raise mock_extractor.UnreadableField
            if key == "gross_weight":
                return mock_extractor.Candidate(key, "UNAVAILABLE", None, None, None, "")
            return original(key, field)

        with patch.object(mock_extractor, "decode_field", side_effect=fault):
            self.process(request, version, attempt)
        field = self.field_rows(attempt).get(field_key="invoice_number")
        self.assertEqual((field.value_state, field.value_reason, field.normalized_value, field.evidence_status),
                         ("UNREADABLE", "FIELD_DECODER_UNREADABLE", None, "UNAVAILABLE"))
        unavailable = self.field_rows(attempt).get(field_key="gross_weight")
        self.assertEqual((unavailable.value_state, unavailable.normalized_value), ("UNAVAILABLE", None))
        self.assertEqual(ExtractionAttempt.objects.get(pk=attempt).source_state, "VERIFIED")
        self.assertEqual(self.status(request, version, attempt)["state"], "COMPLETED")
        print("SIMULATED_FAULT: field UNREADABLE and value UNAVAILABLE on IV-01 after digest verification", flush=True)

    def test_missing_and_corrupt_custody_fail_without_candidates(self):
        version = self.version()
        for substitute in (lambda path: None, lambda path: self.source.replace_bytes(path, b"x" * version.byte_count)):
            request, attempt = self.prepare(version)
            with self.source.substitute(substitute), patch.object(mock_extractor, "extract") as mock:
                self.process(request, version, attempt)
                mock.assert_not_called()
            status = self.status(request, version, attempt)
            self.assertEqual((status["state"], status["failure_code"]), ("FAILED", "SOURCE_UNAVAILABLE"))
            self.assertEqual(ExtractionAttempt.objects.get(pk=attempt).source_state, "UNAVAILABLE")
            self.assertFalse(self.field_rows(attempt).exists())

    def test_producer_identity_and_fault_cannot_be_supplied_by_caller(self):
        version = self.version()
        request, attempt = self.prepare(version)
        for argument in ("producer", "result", "simulated_fault", "profile", "digest"):
            with self.subTest(argument=argument), self.assertRaises(TypeError):
                self.process(request, version, attempt, **{argument: "FORGED"})
        with self.assertRaises(Denied):
            rights.provision(
                **self.source.grant_args(version), action=SUBMIT, attempt_id=attempt,
            )
        self.grant(version, SUBMIT, attempt=attempt, revoke=True)
        with patch.object(extraction, "read_extraction_source") as read, self.assertRaises(Denied):
            self.process(request, version, attempt)
        read.assert_not_called()
        self.assertEqual(self.status(request, version, attempt)["state"], "REQUESTED")
        self.assertFalse(self.field_rows(attempt).exists())
        with self.assertRaises(Resolver404):
            resolve(f"/api/v1/document-versions/{version.pk}/extraction-attempts")

    def test_invalid_field_result_and_profile_are_rejected(self):
        version = self.version()
        family = EXTRACTION_FIXTURES["IV-01"].family
        data = (self.fixture_dir / "IV-01.content.json").read_bytes()
        with self.assertRaises(mock_extractor.InvalidResult):
            mock_extractor.extract(data, fixture_id="IV-01", family=family, profile="unsupported")
        good = mock_extractor.extract(data, fixture_id="IV-01", family=family, profile="profile-syn-inv-r1")
        for candidate in (replace(good[0], field_key="forged"), replace(good[0], value_state="MISSING"),
                          replace(good[0], evidence_status="AVAILABLE"), {"page": 1, "confidence": 1}):
            request, attempt = self.prepare(version)
            with patch.object(mock_extractor, "extract", return_value=(candidate, *good[1:])):
                self.process(request, version, attempt)
            self.assertEqual(self.status(request, version, attempt)["failure_code"], "INVALID_RESULT")
            self.assertFalse(self.field_rows(attempt).exists())

    def test_source_status_and_candidate_rights_do_not_imply_each_other(self):
        version = self.version()
        request, attempt = self.prepare(version)
        self.process(request, version, attempt)
        self.source.grant(version)
        with self.assertRaises(Denied):
            self.candidates(request, version, attempt)
        self.grant(version, CANDIDATES, fields=["quantity"])
        result = json.loads(JSONRenderer().render(self.candidates(request, version, attempt)))
        self.assertEqual(result, [{"field_key": "quantity", "value_state": "PRESENT", "normalized_value": 100,
                                  "uom": "carton", "evidence_status": "UNAVAILABLE",
                                  "evidence_reason": "FICTIONAL_FIXTURE_NO_SOURCE_PDF"}])
        self.grant(version, STATUS, revoke=True)
        with self.assertRaises(Denied):
            self.status(request, version, attempt)
        self.assertEqual(self.candidates(request, version, attempt), result)
        self.grant(version, CANDIDATES, revoke=True)
        with self.assertRaises(Denied):
            self.candidates(request, version, attempt)
        reviewer = self.source.request("reviewer")
        self.grant(version, CANDIDATES, actor="reviewer", fields=["net_weight"])
        with self.assertRaises(Denied):
            self.candidates(reviewer, version, attempt)
        with self.source.intake.custodian(case_authority.CUSTODIAN):
            case_authority.provision(
                organization_id=version.organization_id, action=case_authority.READ, recipient_id=None,
                case_id=version.case_id, expires_at=timezone.now() + timedelta(minutes=15), using="custody",
            )
        self.assertEqual([row["field_key"] for row in self.candidates(reviewer, version, attempt)], ["net_weight"])

    def test_revoked_identity_and_inactive_or_ineligible_membership(self):
        version = self.version()
        request, attempt = self.prepare(version)
        bad = Client().get("/auth/session/", secure=True).wsgi_request
        for denied in (bad, self.source.request("viewer"), self.source.request("admin")):
            with self.assertRaises(Denied):
                self.start(denied, version)
            with self.assertRaises(Denied):
                self.process(denied, version, attempt)
        membership = Membership.objects.using("custody").filter(pk=self.actors["owner"].pk)
        for state in ("SUSPENDED", "REMOVED"):
            membership.update(status=state)
            with self.assertRaises(Denied):
                self.process(request, version, attempt)
        membership.update(status="ACTIVE")
        revoke_all(self.actors["owner"].user_id)
        with self.assertRaises(Denied):
            self.process(request, version, attempt)
        self.assertFalse(self.field_rows(attempt).exists())

    def test_missing_expired_forged_and_revoked_processing_rights(self):
        version = self.version()
        self.source.grant(version)
        request = self.source.request()
        with self.assertRaises(Denied):
            self.start(request, version)
        self.allow_request(version)
        attempt = UUID(self.start(request, version)["attempt_id"])
        self.grant(version, SOURCE, attempt=attempt)
        self.grant(version, SUBMIT, attempt=attempt)
        with self.assertRaises(Denied):
            self.process(request, version, attempt)
        expiry = timezone.now() + timedelta(minutes=1)
        old = self.grant(version, STORE, attempt=attempt, expires=expiry)
        with patch.object(timezone, "now", return_value=expiry), self.assertRaises(Denied):
            self.process(request, version, attempt)
        forged = ExtractionGrant.objects.get(pk=old)
        forged.pk = None
        forged.revision += 1
        forged.expires_at += timedelta(minutes=3)
        with self.source.intake.custodian(rights.CUSTODIAN):
            forged.save(using="custody", force_insert=True)
        with self.assertRaises(Denied):
            self.process(request, version, attempt)
        self.grant(version, STORE, attempt=attempt)
        self.grant(version, SOURCE, attempt=attempt, revoke=True)
        with self.assertRaises(Denied):
            self.process(request, version, attempt)
        self.assertFalse(self.field_rows(attempt).exists())

    def test_new_fixture_activation_does_not_widen_previous_rights(self):
        intake = self.source.intake
        self.assertEqual(intake.start("PV-05", family="PACKING_LIST").status_code, 404)
        intake.case_read()
        self.assertEqual(intake.start("IV-03", family="COMMERCIAL_INVOICE").status_code, 404)
        with override_settings(EXTRACTION_AUTHORITY_KEY=""):
            self.assertEqual(intake.start("IV-05", family="COMMERCIAL_INVOICE").status_code, 404)
        version = self.version("PV-05")
        with self.assertRaises(Denied):
            self.source.grant(version)
        with self.assertRaises(Denied):
            provenance.metadata(self.source.request(), **self.input(version))

    def test_foreign_wrong_version_and_stale_attempt_do_not_open_source(self):
        first = self.version()
        second = self.version("IV-02", document=first.document_id)
        request, attempt = self.prepare(first)
        self.allow_request(second)
        foreign = self.source.make_version(case=self.source.foreign, actor="foreign")
        with patch.object(extraction, "read_extraction_source") as reader:
            for version, attempt_id in ((second, attempt), (first, uuid4()), (foreign, attempt)):
                with self.assertRaises(Denied):
                    self.process(request, version, attempt_id)
            for change in ({"case_id": self.source.sibling.pk}, {"document_id": uuid4()}, {"version_id": uuid4()}):
                with self.assertRaises(Denied):
                    extraction.process(request, **self.input(first, **change), attempt_id=attempt,
                                       expected_revision=1, key=str(uuid4()))
            with self.assertRaises(IntentConflict):
                self.process(request, first, attempt, revision=2)
            reader.assert_not_called()
        self.process(request, first, attempt)
        self.assertEqual(set(self.field_rows(attempt).values_list("version_id", flat=True)), {first.pk})

    def test_request_and_result_reconciliation_do_not_repeat_effect(self):
        version = self.version()
        self.allow_request(version)
        request = self.source.request()
        start_key, result_key = str(uuid4()), str(uuid4())
        with self.assertRaisesRegex(UnresolvedIntent, "UNKNOWN"):
            self.start(request, version, key=start_key, reconcile_only=True)
        status = self.start(request, version, key=start_key)
        self.assertEqual(self.start(request, version, key=start_key, reconcile_only=True), status)
        attempt = UUID(status["attempt_id"])
        from sign_in_fixture import assert_trade_evidence
        assert_trade_evidence(self, attempt, "extraction.request", "O16", "request_extraction")
        for action in (SOURCE, STORE, SUBMIT):
            self.grant(version, action, attempt=attempt)
        with self.assertRaisesRegex(UnresolvedIntent, "UNKNOWN"):
            self.process(request, version, attempt, key=result_key, reconcile_only=True)
        self.process(request, version, attempt, key=result_key)
        with patch.object(extraction, "read_extraction_source") as read:
            self.process(request, version, attempt, key=result_key, reconcile_only=True)
            with self.assertRaises(IntentConflict):
                self.process(request, version, attempt, key=result_key, revision=2)
            with self.assertRaises(IntentConflict):
                self.process(request, version, attempt)
            read.assert_not_called()
        self.assertEqual(ExtractionAttempt.objects.filter(version_id=version.pk).count(), 1)
        self.assertEqual(self.field_rows(attempt).count(), 12)
        self.assertEqual(CommittedIntent.objects.filter(effect_id=attempt).count(), 2)

    def requested(self, version):
        """The effect, audit, receipt and evidence of O16 for this version."""
        attempts = ExtractionAttempt.objects.filter(version_id=version.pk)
        audits = AuditDecisionRecord.objects.filter(organization_id=version.organization_id, operation="request_extraction")
        return (attempts.count(), audits.count(), CommittedIntent.objects.filter(audit__in=audits).count(),
                evidence_count(version.organization_id, "extraction.request"))

    def test_lost_answer_of_a_request_is_reconciled(self):
        version = self.version()
        self.allow_request(version)
        request, key = self.source.request(), str(uuid4())
        with answer_lost(extraction), self.assertRaises(Unavailable):
            self.start(request, version, key=key)
        self.assertEqual(self.requested(version), (1, 1, 1, 1))
        status = self.start(request, version, key=key, reconcile_only=True)
        self.assertEqual(status["state"], "REQUESTED")
        self.assertEqual(self.start(request, version, key=key), status)
        self.assertEqual(self.requested(version), (1, 1, 1, 1))

    def test_concurrent_identical_requests_have_one_effect(self):
        version = self.version()
        self.allow_request(version)
        requests, key = (self.source.request(), self.source.request()), str(uuid4())
        first, second = twice_at_once(self, extraction, *(
            lambda request=request: self.start(request, version, key=key) for request in requests))
        self.assertEqual(first, second)
        self.assertEqual(self.requested(version), (1, 1, 1, 1))

    def test_revocation_wins_over_waiting_producer(self):
        version = self.version()
        request, attempt = self.prepare(version)
        pending, pids = Event(), []

        def waiting():
            try:
                pids.append(self.source.pid(connection))
                pending.set()
                with self.assertRaises(Denied):
                    self.process(request, version, attempt)
            finally:
                connections.close_all()

        db = connections["custody"]
        with patch.object(extraction, "read_extraction_source") as read, ThreadPoolExecutor(max_workers=1) as pool:
            with self.source.intake.custodian(rights.CUSTODIAN):
                self.grant(version, STORE, attempt=attempt, revoke=True)
                holder = self.source.pid(db)
                future = pool.submit(waiting)
                self.assertTrue(pending.wait(5))
                self.source.wait_for_blocker(db, pids[0], holder, future)
            future.result(9)
            read.assert_not_called()
        self.assertFalse(self.field_rows(attempt).exists())
        print(json.dumps({"case": "revocation_before_effect", "holder": holder, "waiter": pids[0],
                          "source_opened": False}), flush=True)

    def test_processing_and_disclosure_recheck_expiry_at_effect(self):
        version = self.version()
        request, attempt = self.prepare(version)
        now = timezone.now()
        expiry = now + timedelta(minutes=1)
        grant = ExtractionGrant.objects.get(pk=self.grant(version, STORE, attempt=attempt, expires=expiry))
        extract = mock_extractor.extract
        with patch.object(timezone, "now", return_value=grant.effective_at) as clock:
            def result_then_expire(*args, **kwargs):
                result = extract(*args, **kwargs)
                clock.return_value = expiry
                return result

            with patch.object(mock_extractor, "extract", side_effect=result_then_expire), self.assertRaises(Denied):
                self.process(request, version, attempt)
        self.assertEqual(self.status(request, version, attempt)["state"], "REQUESTED")
        self.assertFalse(self.field_rows(attempt).exists())
        self.grant(version, STORE, attempt=attempt)
        self.process(request, version, attempt)
        read_grant = ExtractionGrant.objects.get(pk=self.grant(version, CANDIDATES, fields=["quantity"], expires=expiry))
        resolve_attempt = extraction._attempt
        with patch.object(timezone, "now", return_value=read_grant.effective_at) as clock:
            def attempt_then_expire(*args, **kwargs):
                row = resolve_attempt(*args, **kwargs)
                clock.return_value = expiry
                return row

            with patch.object(extraction, "_attempt", side_effect=attempt_then_expire), self.assertRaises(Denied):
                self.candidates(request, version, attempt)

    def test_concurrent_identical_results_have_one_effect(self):
        version = self.version()
        request, attempt = self.prepare(version)
        key = str(uuid4())
        ready, pids = [Event(), Event()], [None, None]

        def submit(index):
            try:
                pids[index] = self.source.pid(connection)
                ready[index].set()
                self.process(request, version, attempt, key=key)
            finally:
                connections.close_all()

        db = connections["custody"]
        with patch.object(mock_extractor, "extract", wraps=mock_extractor.extract) as mock, \
                ThreadPoolExecutor(max_workers=2) as pool:
            with transaction.atomic(using="custody"):
                locked_org(version.organization_id, using="custody")
                holder = self.source.pid(db)
                first = pool.submit(submit, 0)
                self.assertTrue(ready[0].wait(5))
                self.source.wait_for_blocker(db, pids[0], holder, first)
                second = pool.submit(submit, 1)
                self.assertTrue(ready[1].wait(5))
                self.source.wait_for_blocker(db, pids[1], pids[0], second)
            first.result(9)
            second.result(9)
            mock.assert_called_once()
        self.assertEqual(self.field_rows(attempt).count(), 12)
        self.assertEqual(CommittedIntent.objects.filter(effect_id=attempt).count(), 2)
        print(json.dumps({"case": "duplicate_result", "holder": holder, "waiters": pids,
                          "producer_executions": 1, "terminal_receipts": 1}), flush=True)

    @contextmanager
    def block_write(self, table, check="false"):
        db = connections["custody"]
        with db.cursor() as cursor:
            cursor.execute(f"ALTER TABLE {table} ADD CONSTRAINT extraction_test_failure CHECK ({check}) NOT VALID")
        try:
            yield
        finally:
            with db.cursor() as cursor:
                cursor.execute(f"ALTER TABLE {table} DROP CONSTRAINT extraction_test_failure")

    def test_real_database_failures_roll_back_attempt_audit_receipt_and_whole_result(self):
        version = self.version()
        self.allow_request(version)
        request = self.source.request()
        start_key, result_key = str(uuid4()), str(uuid4())
        for table in ("identity_extractionattempt", "identity_auditdecisionrecord", "identity_committedintent",
                      "identity_authorizationevidence"):
            with self.subTest(operation="O16", table=table):
                with self.block_write(table), rejected_insert(table, "extraction_test_failure"), self.assertRaises(Unavailable):
                    self.start(request, version, key=start_key)
                self.assertEqual(self.requested(version), (0, 0, 0, 0))
        attempt = UUID(self.start(request, version, key=start_key)["attempt_id"])
        for action in (SOURCE, STORE, SUBMIT):
            self.grant(version, action, attempt=attempt)
        for table, check in (("identity_fieldcandidate", "field_key <> 'gross_weight'"),
                             ("identity_extractionattempt", "state = 'REQUESTED'"),
                             ("identity_auditdecisionrecord", "false"), ("identity_committedintent", "false")):
            with self.subTest(table=table), self.block_write(table, check):
                with self.assertRaises(Unavailable):
                    self.process(request, version, attempt, key=result_key)
                self.assertFalse(self.field_rows(attempt).exists())
                self.assertEqual(AuditDecisionRecord.objects.filter(resource_id=attempt).count(), 1)
                self.assertEqual(CommittedIntent.objects.filter(effect_id=attempt).count(), 1)
                self.assertEqual(self.status(request, version, attempt)["state"], "REQUESTED")
        self.process(request, version, attempt, key=result_key)
        self.assertEqual(self.field_rows(attempt).count(), 12)
        print("Real PostgreSQL write failures preserved command, audit and receipt atomicity", flush=True)

    def test_runtime_cannot_rewrite_history_and_fk_rejects_cross_version_association(self):
        version = self.version()
        another = self.version("PV-01")
        request, attempt = self.prepare(version)
        for statement in (
            f"SET ROLE {rights.CUSTODIAN}",
            "UPDATE identity_extractiongrant SET revoked=true",
            "INSERT INTO identity_extractiongrant SELECT * FROM identity_extractiongrant WHERE false",
            "DELETE FROM identity_extractiongrant", "TRUNCATE identity_extractiongrant",
            "UPDATE identity_fieldcandidate SET raw_value='forged'", "DELETE FROM identity_fieldcandidate",
            "TRUNCATE identity_fieldcandidate", "UPDATE identity_extractionattempt SET digest='wrong'",
        ):
            with self.subTest(statement=statement), self.assertRaises(DatabaseError) as denied:
                with transaction.atomic(), connection.cursor() as cursor:
                    cursor.execute(statement)
            self.assertEqual(denied.exception.__cause__.sqlstate, "42501")
        row = ExtractionAttempt.objects.get(pk=attempt)
        with self.assertRaises(IntegrityError) as mismatch:
            with transaction.atomic():
                FieldCandidate.objects.create(
                    **rights.version_scope(another), attempt=row, field_key="quantity", value_state="MISSING",
                    value_reason="", evidence_status="UNAVAILABLE", evidence_reason=mock_extractor.EVIDENCE_REASON,
                )
        self.assertEqual((mismatch.exception.__cause__.sqlstate, mismatch.exception.__cause__.diag.constraint_name),
                         ("23503", "extract_candidate_attempt_fk"))
        self.process(request, version, attempt)
        with self.assertRaises(IntegrityError) as terminal:
            with transaction.atomic():
                ExtractionAttempt.objects.filter(pk=attempt).update(state="REQUESTED")
        self.assertEqual(terminal.exception.__cause__.sqlstate, "23514")
        self.assertEqual(self.field_rows(attempt).count(), 12)
        print("Runtime privilege 42501, exact-scope FK 23503, and terminal transition 23514 verified", flush=True)
