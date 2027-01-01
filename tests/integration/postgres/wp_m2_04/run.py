"""Exercise BE-M02 on the real disposable PostgreSQL foundation."""

import argparse
import hashlib
import importlib
from importlib.util import module_from_spec, spec_from_file_location
from importlib.metadata import version
import json
import os
from pathlib import Path
import secrets
import sys
import unittest

IDENTITY_RUNNER = Path(__file__).resolve().parents[1] / "wp_m2_02/run.py"
spec = spec_from_file_location("wp_m2_02_runner", IDENTITY_RUNNER)
identity_runner = module_from_spec(spec)
spec.loader.exec_module(identity_runner)

from wp_m2_01 import IMAGE, MIGRATOR, RUNNER, ProofError, docker, lifecycle, need, verify_environment


def proof(cluster):
    import django
    from django.conf import settings
    from django.core.management import call_command
    from django.db import connection, connections

    cluster.provision()
    database, endpoint = identity_runner.database_for(cluster, MIGRATOR)
    os.environ["GLOBIQ_SECRET_KEY"] = secrets.token_urlsafe(64)
    os.environ["GLOBIQ_ALLOWED_HOSTS"] = "testserver"
    config = importlib.import_module("globiq.config.settings")
    settings.configure(**{
        **{key: getattr(config, key) for key in vars(config) if key.isupper()},
        "DATABASES": {"default": dict(database), "custody": dict(database)},
    })
    django.setup()
    try:
        identity_runner.verify_connection(connection, cluster, MIGRATOR, endpoint)
        call_command("makemigrations", check_changes=True, dry_run=True, interactive=False)
        call_command("migrate", interactive=False, verbosity=0)
        from authorization_cases import AuthorizationCases, provision_identities

        AuthorizationCases.actors = provision_identities()
        AuthorizationCases.cluster = cluster
        runtime, endpoint = identity_runner.database_for(cluster, RUNNER)
        cluster.admin(f"""
            SET search_path TO proof, pg_catalog;
            GRANT SELECT ON auth_user, identity_accountsecurity, identity_sessiongrant,
                identity_securityevent, identity_organization, identity_membership,
                identity_admingrant, identity_membershipevent TO {RUNNER};
            GRANT UPDATE (last_login) ON auth_user TO {RUNNER};
            GRANT INSERT ON identity_sessiongrant, identity_securityevent, identity_membershipevent TO {RUNNER};
            GRANT UPDATE (revoked_at) ON identity_sessiongrant TO {RUNNER};
            GRANT UPDATE (status, role, revision) ON identity_membership TO {RUNNER};
            GRANT USAGE ON identity_securityevent_id_seq, identity_membershipevent_id_seq TO {RUNNER};

            CREATE TABLE wp_m2_04_resource (
                id uuid PRIMARY KEY, org uuid NOT NULL, case_id uuid NOT NULL,
                source_id uuid NOT NULL, source_org uuid NOT NULL, source_case uuid NOT NULL,
                revision integer NOT NULL, rights_revision integer NOT NULL, policy_revision integer NOT NULL,
                eligible boolean NOT NULL, rights jsonb NOT NULL, fields jsonb NOT NULL
            );
            CREATE TABLE wp_m2_04_effect (resource_id uuid NOT NULL);
            CREATE TABLE wp_m2_04_audit (resource_id uuid NOT NULL);
            GRANT SELECT, INSERT, UPDATE ON wp_m2_04_resource TO {RUNNER};
            GRANT SELECT, INSERT ON wp_m2_04_effect, wp_m2_04_audit TO {RUNNER};
        """, database=cluster.name)
        connection.close()
        connection.settings_dict.update(runtime)
        settings.DATABASES["default"] = connection.settings_dict
        identity_runner.verify_connection(connection, cluster, RUNNER, endpoint)
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(AuthorizationCases)
        outcome = unittest.TextTestRunner(verbosity=2).run(suite)
        need(outcome.wasSuccessful() and not outcome.skipped and outcome.testsRun == 12,
             "A mandatory authorization-port test failed, skipped or did not run")
        print(json.dumps({
            "wp": "WP-M2-04", "evidence_class": "EXECUTED_PRODUCT",
            "scope": "BE-M02 port, VS-001 trusted context resolver and product identity/membership; synthetic owner and audit adapters",
            "passed": outcome.testsRun,
            "end_to_end_document_authorization_and_worker_effects": "NOT_RUN",
            "production_rls_and_generalized_audit": "NOT_RUN",
            "full_stage11_suite": "NOT_RUN",
        }), flush=True)
    finally:
        connections.close_all()
        os.environ.pop("GLOBIQ_SECRET_KEY", None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    try:
        verify_environment(args.run_id)
    except ProofError as exc:
        print(exc)
        return 2
    from psycopg import pq

    fixture = Path(__file__).with_name("fixtures") / "authorization.json"
    lock = identity_runner.API / "requirements.lock"
    print(json.dumps({
        "python": sys.version.split()[0], "django": version("Django"), "drf": version("djangorestframework"),
        "libpq": pq.version(), "image": IMAGE, "fixture_sha256": hashlib.sha256(fixture.read_bytes()).hexdigest(),
        "fixture_adapter_sha256": hashlib.sha256(fixture.parents[1].joinpath("fixture_adapter.py").read_bytes()).hexdigest(),
        "lock_sha256": hashlib.sha256(lock.read_bytes()).hexdigest(),
    }), flush=True)
    docker("pull", IMAGE, timeout=180)
    errors = lifecycle(args.run_id, proof)
    print(json.dumps({"wp": "WP-M2-04", "cleanup_and_run_errors": errors}), flush=True)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
