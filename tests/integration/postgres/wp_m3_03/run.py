"""Exercise the internal source reader on real PostgreSQL and private fixtures."""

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
spec = spec_from_file_location("wp_m3_02_runner", HERE.parent / "wp_m3_02/run.py")
intake_runner = module_from_spec(spec)
spec.loader.exec_module(intake_runner)
identity_runner = intake_runner.identity_runner
case_runner = intake_runner.case_runner

from wp_m2_01 import IMAGE, MIGRATOR, RUNNER, ProofError, docker, lifecycle, need, verify_environment

MIGRATION = "0006_document_read_authority"
PREDECESSOR = "0005_document_intake"
TABLE = "identity_documentreadgrant"


def setup_role(cluster, role):
    result = cluster.admin(f"""
        CREATE ROLE {role} NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS NOINHERIT;
        GRANT {role} TO {MIGRATOR} WITH INHERIT FALSE, SET TRUE;
        GRANT USAGE ON SCHEMA proof TO {role};
        GRANT SELECT ON proof.identity_organization, proof.identity_membership,
            proof.identity_document, proof.identity_documentversion TO {role};
        GRANT SELECT, INSERT ON proof.{TABLE} TO {role};
        GRANT USAGE ON SEQUENCE proof.{TABLE}_id_seq TO {role};
        GRANT SELECT ON proof.{TABLE} TO {RUNNER};
        SELECT oid FROM pg_roles WHERE rolname='{role}';
    """, database=cluster.name)
    need(result.isdecimal(), "Unverified document read custodian role")
    return result


def remove_role(cluster, role, oid):
    cluster.verify_receipt(cluster.receipt)
    need(cluster.admin(f"SELECT oid FROM pg_roles WHERE rolname='{role}'") == oid,
         "Document read custodian role identity changed")
    result = cluster.admin(f"""
        REVOKE SELECT ON proof.identity_organization, proof.identity_membership,
            proof.identity_document, proof.identity_documentversion FROM {role};
        REVOKE SELECT, INSERT ON proof.{TABLE} FROM {role};
        REVOKE USAGE ON SEQUENCE proof.{TABLE}_id_seq FROM {role};
        REVOKE USAGE ON SCHEMA proof FROM {role};
        REVOKE {role} FROM {MIGRATOR};
        DROP ROLE {role};
        SELECT count(*) FROM pg_roles WHERE rolname='{role}';
    """, database=cluster.name)
    need(result == "0", "Document read custodian role remains")


def proof(cluster):
    with TemporaryDirectory(prefix="wp-m3-03-private-source-") as temp:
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
        "DOCUMENT_FIXTURE_ROOT": str(root),
    })
    django.setup()
    sys.path.insert(0, str(HERE.parent / "wp_m3_02"))
    from globiq.capabilities.trade_execution.cases.models import CaseGrant, TradeCase
    from globiq.capabilities.trade_execution.documents.models import (
        Document, DocumentGrant, DocumentReadGrant, DocumentVersion, UploadIntent,
    )
    from globiq.capabilities.trade_execution.documents.staging import FIXTURES, verify
    from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
    from globiq.platform.authorization import case_authority, document_authority, document_read_authority
    from globiq.platform.identity.membership.models import Membership, Organization
    from globiq.platform.identity.models import AccountSecurity
    from source_cases import SourceCases, seed

    fixture_dir = identity_runner.ROOT / "tests/fixtures/synthetic/invoice_pl"
    for fixture_id in FIXTURES:
        name = f"{fixture_id}.content.json"
        (root / name).write_bytes((fixture_dir / name).read_bytes())
        (root / name).chmod(0o400)
    root.chmod(0o500)
    print(json.dumps({
        "fixture_sha256": {name: verify(name, item.family).digest for name, item in FIXTURES.items()},
        "custody": "Linux private directory mode 0500 and regular files mode 0400",
    }), flush=True)

    def switch(database, role, observed_endpoint):
        connection.close()
        connection.settings_dict.update(database)
        settings.DATABASES["default"] = connection.settings_dict
        identity_runner.verify_connection(connection, cluster, role, observed_endpoint)

    def snapshot(*models):
        return tuple(list(model.objects.order_by("pk").values()) for model in models)

    predecessors = (Organization, Membership, AccountSecurity, TradeCase, CaseGrant, Document,
                    DocumentVersion, UploadIntent, DocumentGrant, AuditDecisionRecord, CommittedIntent)
    case_oid = intake_oid = read_oid = None
    try:
        identity_runner.verify_connection(connection, cluster, MIGRATOR, endpoint)
        call_command("makemigrations", check_changes=True, dry_run=True, interactive=False)
        call_command("migrate", interactive=False, verbosity=0)
        SourceCases.fixtures = seed()
        SourceCases.cluster, SourceCases.root, SourceCases.fixture_dir = cluster, root, fixture_dir
        case_oid = case_runner.setup_roles(cluster, case_authority.CUSTODIAN)
        intake_oid = intake_runner.setup_role(cluster, document_authority.CUSTODIAN)
        switch(runtime, RUNNER, runtime_endpoint)
        baseline = SourceCases()
        baseline.bind(SourceCases.fixtures["migration"])
        baseline.make_version()

        switch(migrator, MIGRATOR, endpoint)
        historical = snapshot(*predecessors)
        need(all(historical), "Predecessor preservation proof requires actual populated data")
        identity_runner.sign_in_fixture.clear()
        call_command("migrate", "identity", PREDECESSOR, interactive=False, verbosity=0)
        need(TABLE not in connection.introspection.table_names() and snapshot(*predecessors) == historical,
             "Empty reversal changed predecessor data")
        call_command("migrate", interactive=False, verbosity=0)
        need(TABLE in connection.introspection.table_names() and snapshot(*predecessors) == historical,
             "Reapplication changed predecessor data")
        print("Migration 0006: clean apply, empty reversal/reapply and predecessor preservation", flush=True)
        read_oid = setup_role(cluster, document_read_authority.CUSTODIAN)
        switch(runtime, RUNNER, runtime_endpoint)
        result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(SourceCases))
        need(result.wasSuccessful() and not result.skipped and result.testsRun == 11,
             "A mandatory private source case failed, skipped or did not run")

        switch(migrator, MIGRATOR, endpoint)
        models = (*predecessors, DocumentReadGrant)
        historical = snapshot(*models)
        need(bool(historical[-1]), "Populated read-grant reversal proof requires signed records")
        identity_runner.sign_in_fixture.clear()
        try:
            call_command("migrate", "identity", PREDECESSOR, interactive=False, verbosity=0)
        except RuntimeError as exc:
            need(str(exc) == "Document read authority evidence exists; reversal refused", "Wrong reversal failure")
        else:
            raise ProofError("Populated document read migration reversed")
        need(snapshot(*models) == historical, "Populated reversal changed historical evidence")
        print("Migration 0006: populated reversal refused and historical evidence preserved", flush=True)
        print(json.dumps({
            "wp": "WP-M3-03", "evidence_class": "EXECUTED_PRODUCT", "passed": result.testsRun,
            "not_run": ["O14/O15", "HTTP or download disclosure", "durable storage or recovery", "providers",
                        "WP-M3-04 provenance", "OCR", "production RLS", "workers", "full Stage 11"],
        }), flush=True)
    finally:
        connections.close_all()
        os.environ.pop("GLOBIQ_SECRET_KEY", None)
        if read_oid is not None:
            remove_role(cluster, document_read_authority.CUSTODIAN, read_oid)
        if intake_oid is not None:
            intake_runner.remove_role(cluster, document_authority.CUSTODIAN, intake_oid)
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
        "python": sys.version.split()[0], "django": version("Django"), "psycopg": version("psycopg"),
        "image": IMAGE, "migration_sha256": digest(api / f"src/globiq/platform/identity/migrations/{MIGRATION}.py"),
        "cases_sha256": digest(HERE / "source_cases.py"), "lock_sha256": digest(api / "requirements.lock"),
    }), flush=True)
    docker("pull", IMAGE, timeout=180)
    errors = lifecycle(args.run_id, proof)
    print(json.dumps({"wp": "WP-M3-03", "cleanup_and_run_errors": errors}), flush=True)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
