"""Run O12/O13 against real PostgreSQL and an exact read-only fixture bundle."""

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
import unittest

HERE = Path(__file__).resolve().parent
spec = spec_from_file_location("wp_m3_01_runner", HERE.parent / "wp_m3_01/run.py")
case_runner = module_from_spec(spec)
spec.loader.exec_module(case_runner)
identity_runner = case_runner.identity_runner

from wp_m2_01 import IMAGE, MIGRATOR, RUNNER, ProofError, docker, lifecycle, need, verify_environment

TABLES = ("identity_document", "identity_documentversion", "identity_uploadintent", "identity_documentgrant")
MIGRATION = "0005_document_intake"
PREDECESSOR = "0004_trade_case"


def setup_role(cluster, role):
    result = cluster.admin(f"""
        CREATE ROLE {role} NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS NOINHERIT;
        GRANT {role} TO {MIGRATOR} WITH INHERIT FALSE, SET TRUE;
        GRANT USAGE ON SCHEMA proof TO {role};
        GRANT SELECT ON proof.identity_organization, proof.identity_membership, proof.identity_tradecase TO {role};
        GRANT SELECT, INSERT ON proof.identity_documentgrant TO {role};
        GRANT USAGE ON SEQUENCE proof.identity_documentgrant_id_seq TO {role};
        GRANT SELECT, INSERT ON proof.identity_document, proof.identity_documentversion, proof.identity_uploadintent
            TO {RUNNER};
        GRANT SELECT ON proof.identity_documentgrant TO {RUNNER};
        SELECT oid FROM pg_roles WHERE rolname='{role}';
    """, database=cluster.name)
    need(result.isdecimal(), "Unverified document custodian role")
    return result


def remove_role(cluster, role, oid):
    cluster.verify_receipt(cluster.receipt)
    need(cluster.admin(f"SELECT oid FROM pg_roles WHERE rolname='{role}'") == oid,
         "Document custodian role identity changed")
    result = cluster.admin(f"""
        REVOKE SELECT ON proof.identity_organization, proof.identity_membership, proof.identity_tradecase FROM {role};
        REVOKE SELECT, INSERT ON proof.identity_documentgrant FROM {role};
        REVOKE USAGE ON SEQUENCE proof.identity_documentgrant_id_seq FROM {role};
        REVOKE USAGE ON SCHEMA proof FROM {role};
        REVOKE {role} FROM {MIGRATOR};
        DROP ROLE {role};
        SELECT count(*) FROM pg_roles WHERE rolname='{role}';
    """, database=cluster.name)
    need(result == "0", "Document custodian role remains")


def proof(cluster):
    with TemporaryDirectory(prefix="wp-m3-02-custody-") as temp:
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
    migrator, migrator_endpoint = identity_runner.database_for(cluster, MIGRATOR)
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
        "DOCUMENT_FIXTURE_ROOT": str(root),
    })
    django.setup()
    from globiq.capabilities.trade_execution.cases.models import CaseGrant, TradeCase
    from globiq.capabilities.trade_execution.documents.models import Document, DocumentGrant, DocumentVersion, UploadIntent
    from globiq.capabilities.trade_execution.documents.staging import FIXTURES, verify
    from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
    from globiq.platform.authorization import case_authority, document_authority
    from globiq.platform.identity.membership.models import Membership, Organization
    from globiq.platform.identity.models import AccountSecurity
    from intake_cases import IntakeCases, seed

    local_sources = identity_runner.ROOT / "tests/fixtures/synthetic/invoice_pl"
    for fixture_id in FIXTURES:
        name = f"{fixture_id}.content.json"
        (root / name).write_bytes((local_sources / name).read_bytes())
        (root / name).chmod(0o400)
    root.chmod(0o500)
    fixture_digests = {key: verify(key, item.family).digest for key, item in FIXTURES.items()}
    print(json.dumps({"fixture_sha256": fixture_digests, "custody": "verified read-only structured JSON"}), flush=True)

    def switch(database, role, endpoint):
        connection.close()
        connection.settings_dict.update(database)
        settings.DATABASES["default"] = connection.settings_dict
        identity_runner.verify_connection(connection, cluster, role, endpoint)

    def snapshot(*models):
        return tuple(list(model.objects.order_by("pk").values()) for model in models)

    predecessors = (Organization, Membership, AccountSecurity, TradeCase, CaseGrant, AuditDecisionRecord, CommittedIntent)
    case_oid = doc_oid = None
    try:
        identity_runner.verify_connection(connection, cluster, MIGRATOR, migrator_endpoint)
        call_command("makemigrations", check_changes=True, dry_run=True, interactive=False)
        call_command("migrate", interactive=False, verbosity=0)
        IntakeCases.fixtures = seed()
        IntakeCases.cluster = cluster
        IntakeCases.root = root
        preserved = snapshot(*predecessors)
        identity_runner.sign_in_fixture.clear()
        call_command("migrate", "identity", PREDECESSOR, interactive=False, verbosity=0)
        need(not set(TABLES) & set(connection.introspection.table_names()), "Empty reversal left intake tables")
        call_command("migrate", interactive=False, verbosity=0)
        need(set(TABLES) <= set(connection.introspection.table_names()) and snapshot(*predecessors) == preserved,
             "Intake migration altered prerequisite records")
        print("Migration 0005: clean apply, empty reversal and reapply preserved predecessor data", flush=True)

        case_oid = case_runner.setup_roles(cluster, case_authority.CUSTODIAN)
        doc_oid = setup_role(cluster, document_authority.CUSTODIAN)
        switch(runtime, RUNNER, runtime_endpoint)
        outcome = unittest.TextTestRunner(verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(IntakeCases),
        )
        need(outcome.wasSuccessful() and not outcome.skipped and outcome.testsRun == 11,
             "A mandatory document intake case failed, skipped or did not run")

        switch(migrator, MIGRATOR, migrator_endpoint)
        models = (*predecessors, Document, DocumentGrant, DocumentVersion, UploadIntent)
        historical = snapshot(*models)
        need(all(historical[-4:]), "No populated evidence for reversal proof")
        identity_runner.sign_in_fixture.clear()
        try:
            call_command("migrate", "identity", PREDECESSOR, interactive=False, verbosity=0)
        except RuntimeError as exc:
            need(str(exc) == "Document intake or authority evidence exists; reversal refused", "Wrong reversal failure")
        else:
            raise ProofError("Populated document migration reversed")
        need(snapshot(*models) == historical, "Populated reversal changed immutable history")
        print("Migration 0005: populated reversal refused and immutable evidence preserved", flush=True)
        print(json.dumps({
            "wp": "WP-M3-02", "evidence_class": "EXECUTED_PRODUCT", "passed": outcome.testsRun,
            "not_run": ["O14/O15", "WP-M3-03 storage/retrieval", "WP-M3-04 provenance registry",
                        "PDF/scanning", "OCR/providers", "production RLS", "workers", "full Stage 11"],
        }), flush=True)
    finally:
        connections.close_all()
        os.environ.pop("GLOBIQ_SECRET_KEY", None)
        if doc_oid is not None:
            remove_role(cluster, document_authority.CUSTODIAN, doc_oid)
        if case_oid is not None:
            case_runner.remove_role(cluster, case_authority.CUSTODIAN, case_oid)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    try:
        verify_environment(args.run_id)
    except ProofError as exc:
        print(exc)
        return 2

    def digest(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    api = identity_runner.API
    print(json.dumps({
        "python": sys.version.split()[0], "django": version("Django"), "psycopg": version("psycopg"), "image": IMAGE,
        "migration_sha256": digest(api / f"src/globiq/platform/identity/migrations/{MIGRATION}.py"),
        "cases_sha256": digest(HERE / "intake_cases.py"), "lock_sha256": digest(api / "requirements.lock"),
    }), flush=True)
    docker("pull", IMAGE, timeout=180)
    errors = lifecycle(args.run_id, proof)
    print(json.dumps({"wp": "WP-M3-02", "cleanup_and_run_errors": errors}), flush=True)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
