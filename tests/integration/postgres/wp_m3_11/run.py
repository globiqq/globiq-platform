"""Verify the partial O35 engineering slice on disposable PostgreSQL."""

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
spec = spec_from_file_location("wp_m3_05_runner", HERE.parent / "wp_m3_05/run.py")
extraction_runner = module_from_spec(spec)
spec.loader.exec_module(extraction_runner)
provenance_runner = extraction_runner.provenance_runner
source_runner = provenance_runner.source_runner
identity_runner = source_runner.identity_runner
case_runner = source_runner.case_runner
intake_runner = source_runner.intake_runner

from wp_m2_01 import IMAGE, MIGRATOR, RUNNER, ProofError, docker, lifecycle, need, verify_environment

MIGRATION = "0009_reliance_guard"
PREDECESSOR = "0008_document_extraction"
TABLE = "identity_reliancefact"
TEST_WRITER = "globiq_reliance_fixture_writer"


def setup_role(cluster, role):
    result = cluster.admin(f"""
        CREATE ROLE {role} NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS NOINHERIT;
        GRANT {role} TO {MIGRATOR} WITH INHERIT FALSE, SET TRUE;
        GRANT USAGE ON SCHEMA proof TO {role};
        GRANT SELECT ON proof.auth_user, proof.identity_sessiongrant, proof.identity_accountsecurity,
            proof.identity_membership, proof.identity_organization, proof.identity_casegrant, proof.identity_tradecase,
            proof.identity_document, proof.identity_documentversion, proof.identity_provenanceclaim TO {role};
        GRANT UPDATE (last_login) ON proof.auth_user TO {role};
        GRANT SELECT, INSERT ON proof.{TABLE}, proof.identity_auditdecisionrecord,
            proof.identity_committedintent TO {role};
        SELECT oid FROM pg_roles WHERE rolname='{role}';
    """, database=cluster.name)
    need(result.isdecimal(), "Unverified reliance test writer role")
    return result


def remove_role(cluster, role, oid):
    cluster.verify_receipt(cluster.receipt)
    need(cluster.admin(f"SELECT oid FROM pg_roles WHERE rolname='{role}'") == oid,
         "Reliance test writer role identity changed")
    result = cluster.admin(f"""
        REVOKE SELECT ON proof.auth_user, proof.identity_sessiongrant, proof.identity_accountsecurity,
            proof.identity_membership, proof.identity_organization, proof.identity_casegrant, proof.identity_tradecase,
            proof.identity_document, proof.identity_documentversion, proof.identity_provenanceclaim FROM {role};
        REVOKE UPDATE (last_login) ON proof.auth_user FROM {role};
        REVOKE SELECT, INSERT ON proof.{TABLE}, proof.identity_auditdecisionrecord,
            proof.identity_committedintent FROM {role};
        REVOKE USAGE ON SCHEMA proof FROM {role};
        REVOKE {role} FROM {MIGRATOR};
        DROP ROLE {role};
        SELECT count(*) FROM pg_roles WHERE rolname='{role}';
    """, database=cluster.name)
    need(result == "0", "Reliance test writer role remains")


def proof(cluster):
    with TemporaryDirectory(prefix="wp-m3-11-reliance-") as temp:
        root = Path(temp)
        try:
            exercise(cluster, root)
        finally:
            root.chmod(0o700)


def exercise(cluster, root):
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
    })
    django.setup()
    sys.path.insert(0, str(HERE.parent / "wp_m3_02"))
    sys.path.insert(0, str(HERE.parent / "wp_m3_03"))
    from globiq.capabilities.trade_execution.cases.models import CaseGrant, TradeCase
    from globiq.capabilities.trade_execution.documents.models import (
        Document, DocumentGrant, DocumentReadGrant, DocumentVersion, UploadIntent,
    )
    from globiq.capabilities.trade_execution.documents.provenance_models import ProvenanceClaim, ProvenanceGrant
    from globiq.capabilities.trade_execution.documents import provenance
    from globiq.capabilities.trade_execution.documents.extraction_models import ExtractionAttempt, ExtractionGrant, FieldCandidate
    from globiq.capabilities.trade_execution.documents.staging import FIXTURES, read_verified
    from globiq.platform.decision_qualification.models import RelianceFact
    from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
    from globiq.platform.authorization import case_authority, document_authority, document_read_authority
    from globiq.platform.authorization import extraction_authority, provenance_authority
    from globiq.platform.identity.membership.models import Membership, Organization
    from globiq.platform.identity.models import AccountSecurity
    sys.path.insert(0, str(HERE.parent / "wp_m3_05"))
    from extraction_cases import ExtractionCases
    from reliance_cases import RelianceCases
    from source_cases import SourceCases, seed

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
                    AuditDecisionRecord, CommittedIntent, ExtractionGrant, ExtractionAttempt, FieldCandidate)
    roles = []
    try:
        identity_runner.verify_connection(connection, cluster, MIGRATOR, endpoint)
        call_command("makemigrations", check_changes=True, dry_run=True, interactive=False)
        call_command("migrate", interactive=False, verbosity=0)
        names = unittest.defaultTestLoader.getTestCaseNames(RelianceCases)
        RelianceCases.fixtures = seed(names)
        for role, runner, provision in (
            (case_authority.CUSTODIAN, case_runner, case_runner.setup_roles),
            (document_authority.CUSTODIAN, intake_runner, intake_runner.setup_role),
            (document_read_authority.CUSTODIAN, source_runner, source_runner.setup_role),
            (provenance_authority.CUSTODIAN, provenance_runner, provenance_runner.setup_role),
            (extraction_authority.CUSTODIAN, extraction_runner, extraction_runner.setup_role),
        ):
            roles.append((role, provision(cluster, role), runner.remove_role))
        switch(runtime, RUNNER, runtime_endpoint)
        baseline = SourceCases()
        baseline.bind(RelianceCases.fixtures["migration"])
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
        extraction.fixtures = {"runTest": RelianceCases.fixtures["migration"]}
        extraction.setUp()
        request, attempt = extraction.prepare(source_version)
        extraction.process(request, source_version, attempt)

        switch(migrator, MIGRATOR, endpoint)
        historical = snapshot(*predecessors)
        need(all(historical), "Predecessor preservation proof requires actual populated data")
        identity_runner.sign_in_fixture.clear()
        call_command("migrate", "identity", PREDECESSOR, interactive=False, verbosity=0)
        need(TABLE not in connection.introspection.table_names()
             and snapshot(*predecessors) == historical, "Empty reversal changed predecessor evidence")
        call_command("migrate", interactive=False, verbosity=0)
        need(TABLE in connection.introspection.table_names()
             and snapshot(*predecessors) == historical, "Reapplication changed predecessor evidence")
        print("Migration 0009: clean apply, no model drift, empty reversal/reapply, predecessor preservation",
              flush=True)

        role = TEST_WRITER
        roles.append((role, setup_role(cluster, role), remove_role))
        switch(runtime, RUNNER, runtime_endpoint)
        RelianceCases.cluster = cluster
        RelianceCases.signing_key = secrets.token_urlsafe(64)
        RelianceCases.writer_role = TEST_WRITER
        result = unittest.TextTestRunner(verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(RelianceCases),
        )
        need(result.wasSuccessful() and not result.skipped and result.testsRun == len(names),
             "A mandatory reliance case failed, skipped or did not run")

        switch(migrator, MIGRATOR, endpoint)
        models = (*predecessors, RelianceFact)
        historical = snapshot(*models)
        need(bool(historical[-1]), "Populated reversal proof requires technical facts")
        identity_runner.sign_in_fixture.clear()
        try:
            call_command("migrate", "identity", PREDECESSOR, interactive=False, verbosity=0)
        except RuntimeError as exc:
            need(str(exc) == "Reliance evidence exists; reversal refused", "Wrong reversal failure")
        else:
            raise ProofError("Populated reliance migration reversed")
        need(snapshot(*models) == historical, "Populated reversal changed historical evidence")
        print("Migration 0009: populated reversal refused and history preserved", flush=True)
        print(json.dumps({
            "wp": "WP-M3-11", "delivery": "PARTIAL_ENGINEERING_SLICE", "passed": result.testsRun,
            "evidence_classes": ["EXECUTED_PRODUCT", "EXECUTED_TEST_FIXTURE"],
            "not_run": ["human-qualified evidence, Maker Set and Hold resolution", "O32/O33/O34",
                        "Review, Link, Compare and human QA", "real data, full Stage 11"],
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
        "cases": HERE / "reliance_cases.py",
        "lock": api / "requirements.lock",
    }
    print(json.dumps({
        "python": sys.version.split()[0], "django": version("Django"), "psycopg": version("psycopg"),
        "image": IMAGE, **{f"{name}_sha256": hashlib.sha256(path.read_bytes()).hexdigest()
                           for name, path in paths.items()},
    }), flush=True)
    docker("pull", IMAGE, timeout=180)
    errors = lifecycle(args.run_id, proof)
    print(json.dumps({"wp": "WP-M3-11", "cleanup_and_run_errors": errors}), flush=True)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
