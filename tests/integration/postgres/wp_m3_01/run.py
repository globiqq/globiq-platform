"""Run actual O09–O11 product requests on the disposable PostgreSQL foundation."""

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
import unittest

HERE = Path(__file__).resolve().parent
FIXTURE = HERE / "fixtures/cases.json"
spec = spec_from_file_location("wp_m2_02_runner", HERE.parent / "wp_m2_02/run.py")
identity_runner = module_from_spec(spec)
spec.loader.exec_module(identity_runner)

from wp_m2_01 import IMAGE, MIGRATOR, RUNNER, ProofError, docker, lifecycle, need, verify_environment

TABLES = {"identity_casegrant", "identity_tradecase"}


def setup_roles(cluster, custodian):
    setup = cluster.admin(f"""
        SET search_path TO proof, pg_catalog;
        CREATE ROLE {custodian} NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS NOINHERIT;
        GRANT {custodian} TO {MIGRATOR} WITH INHERIT FALSE, SET TRUE;
        GRANT USAGE ON SCHEMA proof TO {custodian};
        GRANT SELECT ON identity_organization, identity_membership, identity_tradecase TO {custodian};
        GRANT SELECT, INSERT ON identity_casegrant TO {custodian};
        GRANT USAGE ON identity_casegrant_id_seq TO {custodian};
        GRANT SELECT ON auth_user, identity_accountsecurity, identity_sessiongrant, identity_securityevent,
            identity_organization, identity_membership TO {RUNNER};
        GRANT UPDATE (last_login) ON auth_user TO {RUNNER};
        GRANT INSERT ON identity_sessiongrant, identity_securityevent TO {RUNNER};
        GRANT UPDATE (revoked_at) ON identity_sessiongrant TO {RUNNER};
        GRANT USAGE ON identity_securityevent_id_seq TO {RUNNER};
        GRANT SELECT ON identity_casegrant TO {RUNNER};
        GRANT SELECT, INSERT ON identity_tradecase, identity_committedintent, identity_auditdecisionrecord TO {RUNNER};
        SELECT oid FROM pg_roles WHERE rolname='{custodian}';
    """, database=cluster.name)
    need(setup.isdecimal(), "Unverified synthetic custodian role")
    return int(setup)


def remove_role(cluster, custodian, role_oid):
    cluster.verify_receipt(cluster.receipt)
    need(cluster.admin(f"SELECT oid FROM pg_roles WHERE rolname='{custodian}'") == str(role_oid),
         "Custodian role identity changed")
    result = cluster.admin(f"""
        REVOKE SELECT ON proof.identity_organization, proof.identity_membership, proof.identity_tradecase
            FROM {custodian};
        REVOKE SELECT, INSERT ON proof.identity_casegrant FROM {custodian};
        REVOKE USAGE ON SEQUENCE proof.identity_casegrant_id_seq FROM {custodian};
        REVOKE USAGE ON SCHEMA proof FROM {custodian};
        REVOKE {custodian} FROM {MIGRATOR};
        DROP ROLE {custodian};
        SELECT count(*) FROM pg_roles WHERE rolname='{custodian}';
    """, database=cluster.name)
    need(result == "0", "Synthetic custodian role remains")


def proof(cluster):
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
        "CASE_MANIFEST_PATH": str(FIXTURE),
    })
    django.setup()
    from case_cases import CaseCases, seed
    from globiq.capabilities.trade_execution.cases.models import CaseGrant, TradeCase
    from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
    from globiq.platform.authorization.case_authority import CUSTODIAN, MANIFEST_SHA256
    from globiq.platform.identity.membership.models import Membership, Organization

    def switch(database, role, endpoint):
        connection.close()
        connection.settings_dict.update(database)
        settings.DATABASES["default"] = connection.settings_dict
        identity_runner.verify_connection(connection, cluster, role, endpoint)

    def snapshot(*models):
        return tuple(list(model.objects.order_by("pk").values()) for model in models)

    role_oid = None
    try:
        need(hashlib.sha256(FIXTURE.read_bytes()).hexdigest() == MANIFEST_SHA256, "Unqualified fixture manifest")
        identity_runner.verify_connection(connection, cluster, MIGRATOR, migrator_endpoint)
        call_command("makemigrations", check_changes=True, dry_run=True, interactive=False)
        call_command("migrate", interactive=False, verbosity=0)
        CaseCases.fixtures = seed()
        CaseCases.cluster = cluster
        preserved = snapshot(Organization, Membership, AuditDecisionRecord, CommittedIntent)
        identity_runner.sign_in_fixture.clear()
        call_command("migrate", "identity", "0003_transactional_audit", interactive=False, verbosity=0)
        need(not TABLES & set(connection.introspection.table_names()), "Empty reversal left case tables")
        call_command("migrate", interactive=False, verbosity=0)
        need(TABLES <= set(connection.introspection.table_names()) and
             snapshot(Organization, Membership, AuditDecisionRecord, CommittedIntent) == preserved,
             "Case migration changed prerequisite rows")
        print("Migration 0004: clean apply, empty reversal and reapply preserved prerequisite state", flush=True)
        role_oid = setup_roles(cluster, CUSTODIAN)
        switch(runtime, RUNNER, runtime_endpoint)

        result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(CaseCases))
        need(result.wasSuccessful() and not result.skipped and result.testsRun == 12,
             "A mandatory Trade Case test failed, skipped or did not run")

        switch(migrator, MIGRATOR, migrator_endpoint)
        before = snapshot(TradeCase, CaseGrant, AuditDecisionRecord, CommittedIntent)
        need(all(before), "No committed data for populated reversal proof")
        identity_runner.sign_in_fixture.clear()
        try:
            call_command("migrate", "identity", "0003_transactional_audit", interactive=False, verbosity=0)
        except RuntimeError as exc:
            need(str(exc) == "Case state or authority evidence exists; reversal refused", "Wrong reversal failure")
        else:
            raise ProofError("Populated case migration reversed")
        need(snapshot(TradeCase, CaseGrant, AuditDecisionRecord, CommittedIntent) == before,
             "Populated reversal changed historical evidence")
        print("Migration 0004: populated reversal refused and case/grant/audit/receipt evidence preserved", flush=True)
        print(json.dumps({
            "wp": "WP-M3-01", "evidence_class": "EXECUTED_PRODUCT", "scope": "synthetic O09/O10/O11",
            "passed": result.testsRun, "not_run": ["full Stage 11", "real data", "frontend integration",
                                                     "storage", "workers", "production RLS", "release testing"],
        }), flush=True)
    finally:
        connections.close_all()
        os.environ.pop("GLOBIQ_SECRET_KEY", None)
        if role_oid is not None:
            remove_role(cluster, CUSTODIAN, role_oid)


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
        "python": sys.version.split()[0], "django": version("Django"), "drf": version("djangorestframework"),
        "psycopg": version("psycopg"), "image": IMAGE, "fixture_sha256": digest(FIXTURE),
        "migration_sha256": digest(api / "src/globiq/platform/identity/migrations/0004_trade_case.py"),
        "cases_sha256": digest(HERE / "case_cases.py"), "lock_sha256": digest(api / "requirements.lock"),
    }), flush=True)
    docker("pull", IMAGE, timeout=180)
    errors = lifecycle(args.run_id, proof)
    print(json.dumps({"wp": "WP-M3-01", "cleanup_and_run_errors": errors}), flush=True)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
