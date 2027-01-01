"""Verify the durable worker on disposable PostgreSQL and managed synthetic custody."""

import argparse
import hashlib
import importlib
from importlib.metadata import version
from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path
import secrets
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4
import unittest

HERE = Path(__file__).resolve().parent
spec = spec_from_file_location("wp_m5_01_runner", HERE.parent / "wp_m5_01/run.py")
storage_runner = module_from_spec(spec)
spec.loader.exec_module(storage_runner)
reliance_runner = storage_runner.reliance_runner
extraction_runner = reliance_runner.extraction_runner
provenance_runner = extraction_runner.provenance_runner
source_runner = provenance_runner.source_runner
identity_runner = source_runner.identity_runner
case_runner = source_runner.case_runner
intake_runner = source_runner.intake_runner

from wp_m2_01 import IMAGE, MIGRATOR, RUNNER, ProofError, docker, lifecycle, need, verify_environment

MIGRATION = "0011_extraction_jobs"
PREDECESSOR = "0010_evidence_read_authority"
TABLES = {"identity_extractionjob", "identity_extractionworker", "identity_extractionworkergrant",
          "identity_extractionexecutionevidence"}


def proof(cluster):
    with TemporaryDirectory(prefix="wp-m5-01-storage-") as temp:
        fixtures, staging = Path(temp) / "fixtures", Path(temp) / "staging"
        fixtures.mkdir(mode=0o700)
        staging.mkdir(mode=0o700)
        try:
            exercise(cluster, fixtures, staging)
        finally:
            fixtures.chmod(0o700)


def exercise(cluster, root, staging):
    import django
    from django.conf import settings
    from django.core.management import call_command
    from django.db import connection, connections

    cluster.provision()
    cluster.verify_receipt(cluster.receipt)
    migrator, endpoint = identity_runner.database_for(cluster, MIGRATOR)
    runtime, runtime_endpoint = identity_runner.database_for(cluster, RUNNER)
    os.environ["GLOBIQ_SECRET_KEY"] = secrets.token_urlsafe(64)
    config = importlib.import_module("globiq.config.settings")
    settings.configure(**{
        **{key: getattr(config, key) for key in vars(config) if key.isupper()},
        "DATABASES": {"default": dict(migrator), "custody": dict(migrator)},
        "ALLOWED_HOSTS": ["testserver"],
        "CASE_AUTHORITY_KEY": secrets.token_urlsafe(64),
        "CASE_MANIFEST_PATH": str(case_runner.FIXTURE),
        "DOCUMENT_AUTHORITY_KEY": secrets.token_urlsafe(64),
        "DOCUMENT_READ_AUTHORITY_KEY": secrets.token_urlsafe(64),
        "PROVENANCE_AUTHORITY_KEY": secrets.token_urlsafe(64),
        "EXTRACTION_AUTHORITY_KEY": secrets.token_urlsafe(64),
        "DOCUMENT_FIXTURE_ROOT": str(root),
        "PRIVATE_STORAGE_ROOT": str(staging),
        "EVIDENCE_AUTHORITY_KEY": secrets.token_urlsafe(64),
        "EXTRACTION_WORKER_AUTHORITY_KEY": secrets.token_urlsafe(64),
    })
    django.setup()
    sys.path.insert(0, str(HERE.parent / "wp_m3_02"))
    sys.path.insert(0, str(HERE.parent / "wp_m3_03"))
    from globiq.capabilities.trade_execution.cases.models import CaseGrant, TradeCase
    from globiq.capabilities.trade_execution.documents.models import (
        Document, DocumentGrant, DocumentReadGrant, DocumentVersion, EvidenceReadGrant, UploadIntent,
    )
    from globiq.capabilities.trade_execution.documents.provenance_models import ProvenanceClaim, ProvenanceGrant
    from globiq.capabilities.trade_execution.documents import provenance, storage_lifecycle
    from globiq.capabilities.trade_execution.documents.extraction_models import ExtractionAttempt, ExtractionGrant, FieldCandidate
    from globiq.capabilities.trade_execution.documents.staging import FIXTURES, read_verified
    from globiq.platform.decision_qualification.models import RelianceFact
    from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent, ExtractionExecutionEvidence
    from globiq.platform.authorization import case_authority, document_authority, document_read_authority
    from globiq.platform.authorization import evidence_authority, extraction_authority, provenance_authority
    from globiq.platform.identity.membership.models import Membership, Organization
    from globiq.platform.identity.models import AccountSecurity
    sys.path.insert(0, str(HERE.parent / "wp_m3_05"))
    from extraction_cases import ExtractionCases
    sys.path.insert(0, str(HERE.parent / "wp_m5_01"))
    from storage_cases import StorageCases
    from worker_cases import WorkerCases
    from worker_transport import transport
    from globiq.capabilities.trade_execution.documents.extraction_job_models import (
        ExtractionJob, ExtractionWorker, ExtractionWorkerGrant,
    )
    from source_cases import SourceCases, seed

    recovery = None
    if os.environ.get("GLOBIQ_WP_M5_04_NAMESPACE_PROOF") != "1":
        recovery_spec = spec_from_file_location("wp_m5_02_recovery_cases", HERE / "recovery_cases.py")
        recovery = module_from_spec(recovery_spec)
        recovery_spec.loader.exec_module(recovery)
        recovery.RecoveryCases.relay_module = recovery.verified_relay()
        print(json.dumps({"o18_commit_relay_sha256": recovery.RELAY_SHA256}), flush=True)

    fixture_dir = identity_runner.ROOT / "tests/fixtures/synthetic/invoice_pl"
    for fixture_id in FIXTURES:
        name = f"{fixture_id}.content.json"
        (root / name).write_bytes((fixture_dir / name).read_bytes())
        (root / name).chmod(0o400)
    root.chmod(0o500)
    print(json.dumps({"fixture_sha256": {
        name: {"sha256": read_verified(name, fixture.family)[0].digest, "bytes": fixture.byte_count}
        for name, fixture in sorted(FIXTURES.items())
    }}), flush=True)

    def switch(database, role, observed_endpoint):
        connection.close()
        connection.settings_dict.update(database)
        settings.DATABASES["default"] = connection.settings_dict
        identity_runner.verify_connection(connection, cluster, role, observed_endpoint)

    def snapshot(*models):
        return tuple(list(model.objects.order_by("pk").values()) for model in models)

    predecessors = (Organization, Membership, AccountSecurity, TradeCase, CaseGrant, Document, DocumentVersion,
                    UploadIntent, DocumentGrant, DocumentReadGrant, ProvenanceGrant, ProvenanceClaim,
                    AuditDecisionRecord, CommittedIntent, ExtractionGrant, ExtractionAttempt, FieldCandidate, EvidenceReadGrant)
    roles = []
    try:
        identity_runner.verify_connection(connection, cluster, MIGRATOR, endpoint)
        call_command("makemigrations", check_changes=True, dry_run=True, interactive=False)
        call_command("migrate", interactive=False, verbosity=0)
        names = unittest.defaultTestLoader.getTestCaseNames(WorkerCases)
        WorkerCases.fixtures = seed([*names, *recovery.METHODS] if recovery is not None else names)
        for role, runner, provision in (
            (case_authority.CUSTODIAN, case_runner, case_runner.setup_roles),
            (document_authority.CUSTODIAN, intake_runner, intake_runner.setup_role),
            (document_read_authority.CUSTODIAN, source_runner, source_runner.setup_role),
            (provenance_authority.CUSTODIAN, provenance_runner, provenance_runner.setup_role),
            (extraction_authority.CUSTODIAN, extraction_runner, extraction_runner.setup_role),
        ):
            roles.append((role, provision(cluster, role), runner.remove_role))
        for role in (storage_lifecycle.CUSTODIAN, evidence_authority.CUSTODIAN):
            roles.append((role, storage_runner.setup_role(cluster, role), storage_runner.remove_role))
        switch(runtime, RUNNER, runtime_endpoint)
        baseline = SourceCases()
        baseline.bind(WorkerCases.fixtures["migration"])
        source_version = baseline.make_version()
        baseline.grant(source_version)
        with baseline.intake.custodian(provenance_authority.CUSTODIAN):
            provenance_authority.provision(
                **baseline.grant_args(source_version), action=provenance_authority.SUBMIT, using="custody",
            )
        provenance.submit(
            baseline.request(), **baseline.args(source_version), preparer_membership_id=baseline.actors["reviewer"].pk,
            expected_revision=1, key=str(uuid4()),
        )

        extraction = ExtractionCases()
        extraction.root, extraction.fixture_dir = root, fixture_dir
        extraction.fixtures = {"runTest": WorkerCases.fixtures["migration"]}
        extraction.setUp()
        request, attempt = extraction.prepare(source_version)
        extraction.process(request, source_version, attempt)

        storage = StorageCases()
        storage.cluster, storage.root, storage.staging = cluster, root, staging
        storage.fixtures = {"runTest": WorkerCases.fixtures["migration"]}
        storage.setUp()
        storage.grant(storage.managed())
        switch(migrator, MIGRATOR, endpoint)
        historical = snapshot(*predecessors)
        need(all(historical), "Predecessor preservation proof requires actual populated data")
        identity_runner.sign_in_fixture.clear()
        call_command("migrate", "identity", PREDECESSOR, interactive=False, verbosity=0)
        need(not TABLES.intersection(connection.introspection.table_names())
             and snapshot(*predecessors) == historical, "Empty reversal changed predecessor evidence")
        call_command("migrate", interactive=False, verbosity=0)
        need(TABLES.issubset(connection.introspection.table_names())
             and snapshot(*predecessors) == historical, "Reapplication changed predecessor evidence")
        print("Migration 0011: clean apply, no model drift, empty reversal/reapply, predecessor preservation",
              flush=True)

        switch(runtime, RUNNER, runtime_endpoint)
        WorkerCases.cluster, WorkerCases.root, WorkerCases.staging = cluster, root, staging
        with transport(cluster) as worker_db:
            WorkerCases.worker_db = worker_db
            result = unittest.TextTestRunner(verbosity=2).run(
                unittest.defaultTestLoader.loadTestsFromTestCase(WorkerCases),
            )
            need(result.wasSuccessful() and not result.skipped and result.testsRun == len(names),
                 "A mandatory worker case failed, skipped or did not run")
            if recovery is not None:
                recovery_result = unittest.TextTestRunner(verbosity=2).run(
                    unittest.TestSuite(recovery.RecoveryCases(name) for name in recovery.METHODS),
                )
                need(recovery_result.wasSuccessful() and not recovery_result.skipped
                     and recovery_result.testsRun == len(recovery.METHODS),
                     "A mandatory O18 commit-fault case failed, skipped or did not run")

        switch(migrator, MIGRATOR, endpoint)
        models = (*predecessors, ExtractionJob, ExtractionWorker, ExtractionWorkerGrant, ExtractionExecutionEvidence,
                  RelianceFact)
        historical = snapshot(*models)
        need(all(historical[-5:-1]), "Populated reversal proof requires worker history")
        identity_runner.sign_in_fixture.clear()
        try:
            call_command("migrate", "identity", PREDECESSOR, interactive=False, verbosity=0)
        except RuntimeError as exc:
            need(str(exc) == "Worker or dispatch evidence exists; reversal refused", "Wrong reversal failure")
        else:
            raise ProofError("Populated worker migration reversed")
        need(snapshot(*models) == historical, "Populated reversal changed historical evidence")
        print("Migration 0011: populated reversal refused and history preserved", flush=True)
        print(json.dumps({
            "wp": "WP-M5-02", "delivery": "PARTIAL_ENGINEERING_SLICE", "passed": result.testsRun,
            **({"commit_fault_methods_passed": recovery_result.testsRun} if recovery is not None else {}),
            "evidence_class": "EXECUTED_PRODUCT",
            "not_run": ["providers, external queues, real data, production SLAs",
                        "public worker ingress, human QA, full Stage 11"],
        }), flush=True)
    finally:
        connections.close_all()
        os.environ.pop("GLOBIQ_SECRET_KEY", None)
        for role, oid, remove in reversed(roles):
            remove(cluster, role, oid)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    try:
        verify_environment(args.run_id)
    except ProofError as exc:
        print(exc)
        return 2

    api = identity_runner.API
    paths = {
        "migration": api / f"src/globiq/platform/identity/migrations/{MIGRATION}.py",
        "cases": HERE / "worker_cases.py",
        "lock": api / "requirements.lock",
    }
    print(json.dumps({
        "python": sys.version.split()[0], "django": version("Django"), "psycopg": version("psycopg"),
        "image": IMAGE, **{f"{name}_sha256": hashlib.sha256(path.read_bytes()).hexdigest()
                           for name, path in paths.items()},
    }), flush=True)
    docker("pull", IMAGE, timeout=180)
    errors = lifecycle(args.run_id, proof)
    print(json.dumps({"wp": "WP-M5-02", "cleanup_and_run_errors": errors}), flush=True)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
