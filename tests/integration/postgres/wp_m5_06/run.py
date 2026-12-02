"""Hosted, disposable PostgreSQL proof for the frozen M5-06 fixtures."""
import argparse
import hashlib
import importlib
from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path
import secrets
import sys
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
spec = spec_from_file_location("wp_m2_02_runner", HERE.parent / "wp_m2_02/run.py")
identity_runner = module_from_spec(spec)
spec.loader.exec_module(identity_runner)
database_for = identity_runner.database_for
verify_connection = identity_runner.verify_connection
from wp_m2_01 import IMAGE, MIGRATOR, RUNNER, ProofError, docker, lifecycle, need, verify_environment

INVENTORY = "a840cbec5979055e8be6c8fc23d3fd38f6d3712e190d147d6e98ae1268f65cac"
SCOPE = "WP-M5-06_DISPOSABLE_POSTGRESQL_TEST_ONLY"


def fixtures():
    inventory = (HERE / "fixture_inventory.json").read_bytes()
    need(hashlib.sha256(inventory).hexdigest() == INVENTORY, "Unqualified fixture inventory")
    manifest = json.loads(inventory)
    ledger = (ROOT / "docs/10-backend-implementation/source-of-truth/APPROVAL_LEDGER.md").read_text(encoding="utf-8")
    approvals = [line for line in ledger.splitlines() if line.startswith("| L-039 | ")]
    need(manifest["source_owner"] == "Globiq" and manifest["proposed_scope"] == SCOPE
         and len(approvals) == 1 and "**QUALIFIED_FOR_SCOPE**" in approvals[0]
         and SCOPE in approvals[0] and INVENTORY in approvals[0]
         and "a39ac5ca3e48c01e7447868bfd17b586eda334ef55a34340f3d3ada249b9b07f" in approvals[0],
         "Missing exact L-039 qualification")
    result = {}
    for row in manifest["inputs"]:
        name = row["fixture_id"]
        need(name not in result and row["path"] == f"fixtures/{name}.json", "Invalid fixture inventory entry")
        raw = (HERE / row["path"]).read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        need(digest == row["sha256"] and len(raw) == row["bytes"]
             and name + " " + chr(96) + digest + chr(96) in approvals[0]
             and json.loads(raw)["fixture_id"] == name, "Unqualified fixture bytes")
        result[name] = raw
        print(json.dumps({"fixture": name, "sha256": digest}), flush=True)
    need(len(result) == 7, "Expected two snapshots and five rejection deltas")
    return result


def proof(cluster, inputs):
    import django
    from django.conf import settings
    from django.core.management import call_command
    from django.db import connection

    cluster.provision()
    migrator, endpoint = database_for(cluster, MIGRATOR)
    runtime, runtime_endpoint = database_for(cluster, RUNNER)
    os.environ["GLOBIQ_SECRET_KEY"] = secrets.token_urlsafe(64)
    os.environ["GLOBIQ_ALLOWED_HOSTS"] = "testserver"
    config = importlib.import_module("globiq.config.settings")
    settings.configure(**{
        **{key: value for key, value in vars(config).items() if key.isupper()},
        "DATABASES": {"default": dict(migrator)},
    })
    django.setup()
    from publication_cases import PublicationCases, provision_identities

    def switch(database):
        connection.close()
        connection.settings_dict.update(database)
        settings.DATABASES["default"] = connection.settings_dict

    try:
        switch(migrator)
        verify_connection(connection, cluster, MIGRATOR, endpoint)
        call_command("makemigrations", check_changes=True, dry_run=True, interactive=False)
        call_command("migrate", interactive=False, verbosity=0)
        actors = provision_identities()
        cluster.admin(f"""
            SET search_path TO proof, pg_catalog;
            GRANT SELECT ON auth_user, identity_accountsecurity, identity_membership,
                identity_organization TO {RUNNER};
            GRANT UPDATE (last_login) ON auth_user TO {RUNNER};
            GRANT SELECT, INSERT ON identity_auditdecisionrecord, identity_committedintent TO {RUNNER};
            CREATE SCHEMA wp_m5_06 AUTHORIZATION {MIGRATOR};
        """, database=cluster.name)
        with cluster.connect(MIGRATOR, autocommit=False) as db:
            db.execute((HERE / "fixture_schema.sql").read_text(encoding="utf-8"))
        switch(runtime)
        verify_connection(connection, cluster, RUNNER, runtime_endpoint)
        PublicationCases.cluster = cluster
        PublicationCases.inputs = inputs
        PublicationCases.actors = actors
        result = unittest.TextTestRunner(verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(PublicationCases),
        )
        print(json.dumps({"passed": result.testsRun - len(result.failures) - len(result.errors) - len(result.skipped),
                          "failed": len(result.failures) + len(result.errors), "skipped": len(result.skipped)}), flush=True)
        need(result.wasSuccessful() and result.testsRun == 15 and not result.skipped,
             "Mandatory PG-C01 through PG-C15 proof failed or did not run")
    finally:
        connection.close()
        os.environ.pop("GLOBIQ_SECRET_KEY", None)


def run_probe(run_id, mode):
    observed = []

    def work(cluster):
        cluster.provision()
        observed.append((cluster, cluster.container, cluster.network))
        cluster.admin(f"CREATE SCHEMA wp_m5_06 AUTHORIZATION {MIGRATOR}", database=cluster.name)
        with cluster.connect(MIGRATOR) as db:
            db.execute("CREATE TABLE wp_m5_06.cleanup_probe (id integer PRIMARY KEY)")
        with cluster.connect(RUNNER) as db:
            need(db.execute("SELECT 1").fetchone() == (1,), "Unverified probe connection")
        if mode == "work":
            raise ProofError("Injected work failure after provisioning")

    def cleanup(cluster):
        if mode == "cleanup":
            raise ProofError("Injected cleanup failure before owned teardown")
        cluster.close()

    errors = lifecycle(run_id, work, cleanup=cleanup)
    expected = [] if mode == "success" else [(mode, "ProofError", None)]
    need(len(observed) == 1 and errors == expected, "Unexpected cleanup probe result")
    cluster, container, network = observed[0]
    need(not cluster.receipt and not cluster.role_ids and not cluster.container and not cluster.network,
         "Owned database, roles or container still tracked")
    need(container not in docker("ps", "--all", "--quiet", "--no-trunc").splitlines()
         and network not in docker("network", "ls", "--quiet", "--no-trunc").splitlines(),
         "Owned container or network still present")
    print(f"probe {mode}: run-owned resources removed", flush=True)
    return int(bool(errors))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--probe", choices=("success", "work", "cleanup"))
    arguments = parser.parse_args()
    try:
        verify_environment(arguments.run_id)
        if arguments.probe:
            return run_probe(arguments.run_id, arguments.probe)
        inputs = fixtures()
        docker("pull", IMAGE, timeout=180)
    except ProofError as error:
        print(error, flush=True)
        return 2
    print(json.dumps({"image": IMAGE, "inventory_sha256": INVENTORY, "scope": SCOPE,
                      "fixture_schema_sha256": hashlib.sha256((HERE / "fixture_schema.sql").read_bytes()).hexdigest(),
                      "lock_sha256": hashlib.sha256((ROOT / "apps/api/requirements.lock").read_bytes()).hexdigest()}),
          flush=True)
    errors = lifecycle(arguments.run_id, lambda cluster: proof(cluster, inputs))
    cleanup_ok = not any(stage in ("cleanup", "rescue") for stage, *_ in errors)
    print(json.dumps({"cleanup_and_run_errors": errors, "cleanup_verified": cleanup_ok,
                      "evidence": "FAILED" if errors else "EXECUTED_TEST_FIXTURE",
                      "actual_o37_o38_o39_o40": "NOT_RUN", "marketplace": "BLOCKED_POLICY"}), flush=True)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
