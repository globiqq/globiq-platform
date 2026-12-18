"""Product PostgreSQL oracles for the COMPLETED receiving function (WP-M5-03 S3c-1).

Reuses the WP-M5-02 worker setup (roles, signed grants, leases, managed custody). Only the tests defined here run: the
inherited WorkerCases tests are disabled below. Every rejection asserts the exact exception class, because the 0008 and
0011 triggers share SQLSTATEs, and a rejection test records a failure (never an error) so a mutant cannot hide behind a
crash. Every rejection also asserts that nothing was written: the attempt, job, candidates, audit records, receipts and
execution evidence are compared before and after.
"""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Barrier
from time import sleep
import unittest
from uuid import UUID, uuid4

from django.db import IntegrityError, connection
from django.test import override_settings
from django.urls import Resolver404, resolve

from globiq.capabilities.trade_execution.documents import extraction, extraction_jobs as jobs
from globiq.capabilities.trade_execution.documents import extraction_receive as rx, extraction_result, mock_extractor
from globiq.capabilities.trade_execution.documents import extraction_models, services, storage_lifecycle
from globiq.capabilities.trade_execution.documents.extraction_job_models import ExtractionJob
from globiq.capabilities.trade_execution.documents.extraction_models import (
    PRODUCER, STORE, SUBMIT, ExtractionAttempt, FieldCandidate,
)
from globiq.capabilities.trade_execution.documents.models import DocumentVersion
from globiq.capabilities.trade_execution.documents.staging import FIXTURES, CustodyUnavailable
from globiq.platform.audit.intents import IntentConflict
from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent, ExtractionExecutionEvidence
from globiq.platform.identity.membership.services import Denied
from worker_cases import WorkerCases
from worker_transport import EXECUTOR, WORKER

LEASE = override_settings(EXTRACTION_WORKER_LEASE_SECONDS=50)
LOST = "Extraction lease lost"
CONFLICT = "Intent does not match"
UNAUTHORISED = ("", "x", PRODUCER.upper(), PRODUCER + " ", " " + PRODUCER, PRODUCER[:-1], None, 5)


class ReceiveCases(WorkerCases):
    def ready(self, fixture="IV-01"):
        version, attempt = self.pending(version=self.storage.managed(fixture))
        with self.connection_as():
            lease = self.claim()
            source = jobs.read_input(lease)
        self.assertEqual(lease.job_id, attempt)
        return version, attempt, lease, source

    def wire(self, source, version, attempt):
        row = ExtractionAttempt.objects.get(pk=attempt)
        fields = []
        for item in self.candidates(source):
            value = item.normalized_value
            if item.field_key in ("total_value", "quantity", "net_weight", "gross_weight") and type(value) is int:
                value = str(value)
            fields.append({"field_key": item.field_key, "value_state": item.value_state, "raw_value": item.raw_value,
                           "normalized_value": value, "uom": item.uom, "value_reason": item.value_reason,
                           "evidence": {"status": item.evidence_status, "reason": item.evidence_reason}})
        return {"contract_version": "extraction_result/1", "attempt_id": str(attempt),
                "document_version_id": str(version.pk), "source_digest": version.digest,
                "document_type": str(version.document.family), "family_profile_revision": row.profile,
                "pipeline_version": row.pipeline, "processing_status": "COMPLETED", "field_candidates": fields}

    def expected(self, version, attempt):
        row = ExtractionAttempt.objects.get(pk=attempt)
        return extraction_result.Expected(str(attempt), str(version.pk), version.digest, str(version.document.family),
                                          row.profile, row.pipeline)

    def validated(self, version, attempt, message):
        return extraction_result.validate(self.expected(version, attempt), message, synthetic=True)

    def snap(self, attempt):
        row, job = ExtractionAttempt.objects.get(pk=attempt), ExtractionJob.objects.get(pk=attempt)
        return {
            "attempt": (row.state, row.revision, row.source_state, row.failure_code, row.result_digest,
                        row.result_grant_id),
            "job": (job.state, job.generation, job.lease_owner, job.receipt_id, job.failure),
            "candidates": FieldCandidate.objects.filter(attempt_id=attempt).count(),
            "intents": CommittedIntent.objects.filter(effect_id=attempt).count(),
            "audits": AuditDecisionRecord.objects.filter(resource_id=attempt).count(),
            "evidence": ExtractionExecutionEvidence.objects.using("custody").filter(audit__resource_id=attempt).count(),
        }

    def untouched(self, attempt):
        """The state of a REQUESTED attempt under a live lease with only its request receipt."""
        snapshot = self.snap(attempt)
        self.assertEqual(snapshot["attempt"], ("REQUESTED", 1, "UNCHECKED", "", "", None))
        self.assertEqual(snapshot["job"][0], "LEASED")
        self.assertIsNone(snapshot["job"][3])
        self.assertEqual((snapshot["candidates"], snapshot["intents"], snapshot["audits"], snapshot["evidence"]),
                         (0, 1, 1, 0))
        return snapshot

    def rejected(self, expected, call, *args, message_is=None, **kwargs):
        try:
            call(*args, **kwargs)
        except expected as exc:
            if message_is is not None and str(exc) != message_is:
                self.fail(f"right exception, wrong message: {str(exc)!r} != {message_is!r}")
            return
        except Exception as exc:
            self.fail(f"wrong exception {type(exc).__module__}.{type(exc).__name__}: {exc}")
        self.fail("the call was accepted")

    def receive(self, lease, result, producer=PRODUCER):
        with self.connection_as():
            return rx.receive(lease, result, producer=producer)

    # --- Positive controls ---------------------------------------------------------------------------------------

    @LEASE
    def test_receive_stores_what_accept_stores_and_reconcile_verifies_it(self):
        version, attempt, lease, source = self.ready()
        second_version, second, second_lease, second_source = self.ready()
        result = self.validated(version, attempt, self.wire(source, version, attempt))
        self.receive(lease, result)
        with self.connection_as():
            jobs.accept(second_lease, second_source, self.candidates(second_source))
            self.assertEqual(jobs.reconcile(attempt), "COMPLETED")
            self.assertEqual(jobs.reconcile(second), "COMPLETED")
        received, accepted = ExtractionAttempt.objects.get(pk=attempt), ExtractionAttempt.objects.get(pk=second)
        self.assertEqual((received.state, received.revision, received.source_state, received.failure_code),
                         ("COMPLETED", 2, "VERIFIED", ""))
        self.assertEqual(received.result_digest, extraction.result_payload(self.candidates(source))[1])
        self.assertEqual(received.result_digest, accepted.result_digest)
        stored = {row.field_key: row.normalized_value for row in FieldCandidate.objects.filter(attempt_id=attempt)}
        self.assertEqual(stored, {item.field_key: item.normalized_value for item in self.candidates(source)})
        self.assertIs(type(stored["quantity"]), int)
        self.assertEqual(self.snap(attempt)["candidates"], 12)
        job = ExtractionJob.objects.select_related("receipt__audit").get(pk=attempt)
        self.assertEqual(job.state, "COMPLETED")
        self.assertEqual((job.receipt.audit.operation, job.receipt.audit.actor_id, job.receipt.audit.membership_id),
                         (jobs.RESULT, self.service.audit_actor_id, None))
        evidence = ExtractionExecutionEvidence.objects.using("custody").get(pk=job.receipt_id)
        self.assertEqual(evidence.generation, job.generation)
        self.assertEqual(self.snap(attempt)["evidence"], 1)
        self.assertEqual(self.snap(attempt)["intents"], 2)

    @LEASE
    def test_neg_replay_duplicate_and_conflicting_delivery_have_no_second_effect(self):
        version, attempt, lease, source = self.ready()
        message = self.wire(source, version, attempt)
        result = self.validated(version, attempt, message)
        self.receive(lease, result)
        done = self.snap(attempt)
        self.receive(lease, result)
        with self.connection_as():
            jobs.accept(lease, source, self.candidates(source))
        self.assertEqual(self.snap(attempt), done)
        message["field_candidates"][0]["normalized_value"] = "Conflicting synthetic result"
        altered = self.validated(version, attempt, message)
        with self.connection_as():
            self.rejected(IntentConflict, rx.receive, lease, altered, producer=PRODUCER, message_is=CONFLICT)
            self.rejected(IntentConflict, rx.receive, replace(lease, owner=uuid4()), result, producer=PRODUCER,
                          message_is=LOST)
            self.rejected(IntentConflict, rx.receive, replace(lease, generation=lease.generation + 1), result,
                          producer=PRODUCER, message_is=LOST)
            self.rejected(Denied, rx.receive, replace(lease, job_id=uuid4()), result, producer=PRODUCER)
        self.assertEqual(self.snap(attempt), done)

    # --- The interim rule: FAILED is rejected whole --------------------------------------------------------------

    @LEASE
    def test_neg_failed_and_partial_result_are_rejected_whole(self):
        version, attempt, lease, source = self.ready()
        expected = self.expected(version, attempt)
        failed = {key: value for key, value in self.wire(source, version, attempt).items() if key != "field_candidates"}
        failed.update(processing_status="FAILED", error={"code": "PARTIAL_RESULT"})
        partial = extraction_result.validate(expected, failed, synthetic=True)
        self.assertEqual((partial.processing_status, partial.candidates), ("FAILED", ()))
        for code in ("UNSUPPORTED_INPUT", "PRODUCER_FAILURE", "INVALID_RESULT", "SOURCE_UNAVAILABLE"):
            self.rejected(extraction_result.InvalidResult, extraction_result.validate, expected,
                          {**failed, "error": {"code": code}}, synthetic=True)
        forged = [replace(partial, error_code=code) for code in ("PARTIAL_RESULT", "UNSUPPORTED_INPUT", "", "x")]
        good = self.validated(version, attempt, self.wire(source, version, attempt))
        forged += [replace(good, processing_status="FAILED"), replace(good, error_code="PARTIAL_RESULT")]
        before = self.untouched(attempt)
        for item in (partial, *forged, self.wire(source, version, attempt), None, "COMPLETED"):
            with self.connection_as():
                self.rejected(extraction_result.InvalidResult, rx.receive, lease, item, producer=PRODUCER)
        interim = "Only a validated COMPLETED result is storable until S3c-2"
        for item in (partial, replace(good, processing_status="FAILED"), self.wire(source, version, attempt), None,
                     "COMPLETED"):
            with self.connection_as():
                self.rejected(extraction_result.InvalidResult, rx.receive, lease, item, producer=PRODUCER,
                              message_is=interim)
        self.assertEqual(self.snap(attempt), before)
        self.receive(lease, good)
        self.assertEqual(self.snap(attempt)["attempt"][0], "COMPLETED")

    # --- Identity, environment and echo --------------------------------------------------------------------------

    @LEASE
    def test_neg_identity_in_the_body_and_unlisted_producers(self):
        version, attempt, lease, source = self.ready()
        message = self.wire(source, version, attempt)
        for key in ("producer", "producer_id", "organization_id", "tenant_id", "grant"):
            self.rejected(extraction_result.InvalidResult, self.validated, version, attempt, {**message, key: PRODUCER})
        result = self.validated(version, attempt, message)
        before = self.untouched(attempt)
        for producer in UNAUTHORISED:
            with self.connection_as():
                self.rejected(Denied, rx.receive, lease, result, producer=producer)
        self.assertEqual(self.snap(attempt), before)
        self.receive(lease, result)

    @LEASE
    def test_neg_unknown_pipeline_and_non_synthetic_environment(self):
        version, attempt, lease, source = self.ready()
        message = self.wire(source, version, attempt)
        other = replace(self.expected(version, attempt), pipeline_version="other-pipeline-v1")
        self.rejected(extraction_result.InvalidResult, extraction_result.validate, other,
                      {**message, "pipeline_version": "other-pipeline-v1"}, synthetic=True)
        self.rejected(extraction_result.InvalidResult, extraction_result.validate, self.expected(version, attempt),
                      message, synthetic=False)
        result = self.validated(version, attempt, message)
        before = self.untouched(attempt)
        with self.connection_as():
            self.rejected(extraction_result.InvalidResult, rx.receive, lease,
                          replace(result, pipeline_version="other-pipeline-v1"), producer=PRODUCER)
        with override_settings(SYNTHETIC_ORG_BOOTSTRAP=False), self.connection_as():
            self.rejected(Denied, rx.receive, lease, result, producer=PRODUCER)
        self.assertEqual(self.snap(attempt), before)

    @LEASE
    def test_neg_echo_mismatch_and_bad_digest(self):
        version, attempt, lease, source = self.ready()
        message = self.wire(source, version, attempt)
        for key, value in (("attempt_id", str(uuid4())), ("document_version_id", str(uuid4())),
                           ("source_digest", "0" * 64), ("source_digest", version.digest.upper()),
                           ("source_digest", version.digest[:-1]), ("source_digest", version.digest + "\n"),
                           ("document_type", "PACKING_LIST"), ("family_profile_revision", "profile-syn-pl-r1"),
                           ("contract_version", "extraction_result/2")):
            self.rejected(extraction_result.InvalidResult, self.validated, version, attempt, {**message, key: value})
        result = self.validated(version, attempt, message)
        before = self.untouched(attempt)
        for field in ("attempt_id", "document_version_id", "source_digest", "document_type",
                      "family_profile_revision", "pipeline_version"):
            for value in (str(uuid4()), "0" * 64, "x", "", None):
                with self.connection_as():
                    self.rejected(extraction_result.InvalidResult, rx.receive, lease, replace(result, **{field: value}),
                                  producer=PRODUCER)
        self.assertEqual(self.snap(attempt), before)

    @LEASE
    def test_neg_unstorable_numbers_evidence_and_forged_results(self):
        version, attempt, lease, source = self.ready()
        message = self.wire(source, version, attempt)

        def numeric(value):
            changed = {**message, "field_candidates": [dict(item) for item in message["field_candidates"]]}
            next(item for item in changed["field_candidates"] if item["field_key"] == "quantity")[
                "normalized_value"] = value
            return changed

        for value in ("100.5", "100.0", "-1", "-0", "+100", "1e2", " 100", "007", "1000000000001", 100, 100.5, True):
            self.rejected(extraction_result.InvalidResult, self.validated, version, attempt, numeric(value))
        for reason in ("BACKEND_CANNOT_BIND_LOCATOR", "PRODUCER_HAS_NO_LOCATION", "FREE_TEXT"):
            changed = {**message, "field_candidates": [dict(item) for item in message["field_candidates"]]}
            changed["field_candidates"][0]["evidence"] = {"status": "UNAVAILABLE", "reason": reason}
            self.rejected(extraction_result.InvalidResult, self.validated, version, attempt, changed)
        result = self.validated(version, attempt, message)
        items = list(result.candidates)
        at = next(i for i, item in enumerate(items) if item.field_key == "quantity")

        def with_quantity(**changes):
            return replace(result, candidates=tuple(replace(item, **changes) if i == at else item
                                                    for i, item in enumerate(items)))

        forged = (with_quantity(normalized_value="100.5"), with_quantity(normalized_value="100"),
                  with_quantity(normalized_value=-1), with_quantity(normalized_value=100.0),
                  with_quantity(normalized_value=True), with_quantity(normalized_value=10**12 + 1),
                  with_quantity(evidence_reason="BACKEND_CANNOT_BIND_LOCATOR"),
                  replace(result, candidates=result.candidates[:-1]), replace(result, candidates=list(items)),
                  replace(result, candidates=({},) * 12), replace(result, candidates=result.candidates + result.candidates[:1]))
        before = self.untouched(attempt)
        for item in forged:
            with self.connection_as():
                self.rejected(extraction_result.InvalidResult, rx.receive, lease, item, producer=PRODUCER)
        self.assertEqual(self.snap(attempt), before)

    @LEASE
    def test_neg_the_mock_source_copy_check_still_guards_a_valid_looking_result(self):
        version, attempt, lease, source = self.ready()
        message = self.wire(source, version, attempt)
        message["field_candidates"][0]["normalized_value"] = "Not what the verified source says"
        result = self.validated(version, attempt, message)
        before = self.untouched(attempt)
        with self.connection_as():
            self.rejected(mock_extractor.InvalidResult, rx.receive, lease, result, producer=PRODUCER)
        self.assertEqual(self.snap(attempt), before)

    # --- Authority, tenancy, lease and custody -------------------------------------------------------------------

    @LEASE
    def test_neg_revoked_authority_writes_nothing(self):
        for target in ("human-revoked", "worker-revoked"):
            version, attempt, lease, source = self.ready()
            result = self.validated(version, attempt, self.wire(source, version, attempt))
            if target == "human-revoked":
                self.human(version, SUBMIT, attempt=attempt, revoke=True)
            else:
                self.grant(version, attempt, STORE, revoke=True)
            before = self.untouched(attempt)
            with self.connection_as():
                self.rejected(Denied, rx.receive, lease, result, producer=PRODUCER)
            self.assertEqual(self.snap(attempt), before, target)

    @LEASE
    def test_neg_another_organizations_job_is_denied(self):
        domestic, attempt = self.pending()
        self.source.intake.allow(case=self.source.foreign, actor="foreign")
        foreign = self.source.request("foreign")
        upload, _ = storage_lifecycle.begin(
            foreign, case_id=self.source.foreign.pk, key=str(uuid4()), fixture_id="IV-01",
            family=FIXTURES["IV-01"].family,
        )
        with self.storage.storage_role():
            storage_lifecycle.seal(foreign, upload_id=upload, key=str(uuid4()))
        services.commit(foreign, upload_id=upload, key=str(uuid4()))
        version = DocumentVersion.objects.get(intent_id=upload)
        self.setup_request(version, "foreign")
        foreign_id = UUID(self.enqueue(version, request=foreign)["attempt_id"])
        foreign_dispatch, foreign_executor = self.worker_db.login(WORKER), self.worker_db.login(EXECUTOR)
        self.bind_identity(version.organization_id, foreign_dispatch, foreign_executor)
        with self.connection_as(WORKER, config=foreign_dispatch):
            foreign_lease = jobs.claim()
        self.assertEqual(foreign_lease.job_id, foreign_id)
        with self.connection_as():
            lease = self.claim()
            source = jobs.read_input(lease)
        self.assertEqual(lease.job_id, attempt)
        result = self.validated(domestic, attempt, self.wire(source, domestic, attempt))
        foreign_before = ExtractionAttempt.objects.get(pk=foreign_id).state, FieldCandidate.objects.filter(
            attempt_id=foreign_id).count()
        before = self.untouched(attempt)
        with self.connection_as():
            self.rejected(Denied, rx.receive, foreign_lease, result, producer=PRODUCER)
            self.rejected(Denied, rx.receive, replace(lease, job_id=foreign_id), result, producer=PRODUCER)
        self.assertEqual(self.snap(attempt), before)
        self.assertEqual((ExtractionAttempt.objects.get(pk=foreign_id).state,
                          FieldCandidate.objects.filter(attempt_id=foreign_id).count()), foreign_before)

    @override_settings(EXTRACTION_WORKER_LEASE_SECONDS=1, EXTRACTION_WORKER_MAX_ATTEMPTS=2)
    def test_neg_stale_generation_expired_lease_and_quarantined_job(self):
        version, attempt, first, source = self.ready()
        result = self.validated(version, attempt, self.wire(source, version, attempt))
        sleep(2.1)
        with self.connection_as():
            self.rejected(IntentConflict, rx.receive, first, result, producer=PRODUCER, message_is=LOST)
            second = self.claim()
            self.assertEqual(second.generation, first.generation + 1)
            self.rejected(IntentConflict, rx.receive, first, result, producer=PRODUCER, message_is=LOST)
            self.rejected(IntentConflict, rx.receive, replace(second, owner=uuid4()), result, producer=PRODUCER,
                          message_is=LOST)
        sleep(2.1)
        with self.connection_as():
            self.assertIsNone(self.claim())
            self.assertEqual(jobs.reconcile(attempt), "QUARANTINED")
            self.rejected(IntentConflict, rx.receive, second, result, producer=PRODUCER, message_is=LOST)
        snapshot = self.snap(attempt)
        self.assertEqual(snapshot["attempt"], ("REQUESTED", 1, "UNCHECKED", "", "", None))
        self.assertEqual((snapshot["candidates"], snapshot["intents"], snapshot["audits"], snapshot["evidence"]),
                         (0, 1, 1, 0))
        self.assertEqual(snapshot["job"][0], "QUARANTINED")

    @LEASE
    def test_neg_custody_check_failing_writes_nothing(self):
        for mode in ("missing", "byte-identical replacement"):
            version, attempt, lease, source = self.ready()
            result = self.validated(version, attempt, self.wire(source, version, attempt))
            path = self.storage.path(version.intent_id)
            parked = path.with_suffix(".parked")
            path.rename(parked)
            if mode != "missing":
                path.write_bytes(parked.read_bytes())
                path.chmod(0o400)
            before = self.untouched(attempt)
            with self.connection_as():
                self.rejected(CustodyUnavailable, rx.receive, lease, result, producer=PRODUCER)
            self.assertEqual(self.snap(attempt), before, mode)

    @LEASE
    def test_neg_storage_failure_rolls_back_fully_and_names_the_constraint(self):
        version, attempt, lease, source = self.ready()
        result = self.validated(version, attempt, self.wire(source, version, attempt))
        before = self.untouched(attempt)
        for table in ("identity_auditdecisionrecord", "identity_committedintent", "identity_extractionexecutionevidence"):
            with self.block_insert(table), self.connection_as():
                try:
                    rx.receive(lease, result, producer=PRODUCER)
                except IntegrityError as exc:
                    self.assertIn("worker_test_failure", str(exc), table)
                except Exception as exc:
                    self.fail(f"{table}: wrong exception {type(exc).__name__}: {exc}")
                else:
                    self.fail(f"{table}: the write was accepted")
            self.assertEqual(self.snap(attempt), before, table)
        self.receive(lease, result)
        self.assertEqual(self.snap(attempt)["attempt"][:3], ("COMPLETED", 2, "VERIFIED"))

    @LEASE
    def test_neg_accept_then_receive_is_a_replay_and_different_content_conflicts(self):
        version, attempt, lease, source = self.ready()
        message = self.wire(source, version, attempt)
        result = self.validated(version, attempt, message)
        with self.connection_as():
            jobs.accept(lease, source, self.candidates(source))
        done = self.snap(attempt)
        self.assertEqual(done["attempt"][:3], ("COMPLETED", 2, "VERIFIED"))
        self.receive(lease, result)
        self.assertEqual(self.snap(attempt), done)
        message["field_candidates"][0]["raw_value"] = "Conflicting synthetic result"
        altered = self.validated(version, attempt, message)
        with self.connection_as():
            self.rejected(IntentConflict, rx.receive, lease, altered, producer=PRODUCER, message_is=CONFLICT)
        self.assertEqual(self.snap(attempt), done)

    @LEASE
    def test_two_connections_deliver_the_same_result_and_one_effect_is_stored(self):
        version, attempt, lease, source = self.ready()
        result = self.validated(version, attempt, self.wire(source, version, attempt))
        start = Barrier(2)

        def deliver():
            with self.connection_as() as db:
                start.wait(timeout=5)
                rx.receive(lease, result, producer=PRODUCER)
                return self.source.pid(db)

        with ThreadPoolExecutor(max_workers=2) as pool:
            one, two = pool.submit(deliver), pool.submit(deliver)
            self.assertNotEqual(one.result(15), two.result(15))
        snapshot = self.snap(attempt)
        self.assertEqual((snapshot["candidates"], snapshot["intents"], snapshot["audits"], snapshot["evidence"]),
                         (12, 2, 2, 1))
        self.assertEqual(snapshot["attempt"][:3], ("COMPLETED", 2, "VERIFIED"))

    # --- Pins and surface ----------------------------------------------------------------------------------------

    @LEASE
    def test_producer_pins_and_no_ingress_route(self):
        self.assertEqual(extraction_result.PRODUCER, extraction_models.PRODUCER)
        self.assertEqual(extraction_result.ALLOWED_PRODUCERS, {extraction_models.PRODUCER: mock_extractor.PIPELINE})
        self.assertEqual(extraction_result.FAMILY_FIELDS["COMMERCIAL_INVOICE"], mock_extractor.FIELD_KEYS)
        with self.assertRaises(Resolver404):
            resolve("/api/v1/worker/extraction-results")
        self.assertFalse(connection.in_atomic_block)


for _name in unittest.defaultTestLoader.getTestCaseNames(WorkerCases):
    setattr(ReceiveCases, _name, None)
METHODS = tuple(sorted(name for name, value in vars(ReceiveCases).items() if name.startswith("test_") and value))
