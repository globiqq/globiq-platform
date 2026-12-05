"""WP-M4-01 O36 freshness proof on the pinned disposable PostgreSQL, with in-memory mutation checks.

Exit 0: every mandatory case passed and every mutant was killed. Exit 1: a case or
mutant check failed, or cleanup failed. Exit 2: BLOCKED_ENV (never a pass).
"""

import argparse
from contextlib import ExitStack
from hashlib import sha256
import importlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import secrets
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

POSTGRES_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(POSTGRES_DIR))
from wp_m3_08.run import extraction_runner, identity_runner, qualified_inputs as qualified_s1_inputs, qualified_oracles
from wp_m2_01 import IMAGE, MIGRATOR, RUNNER, ProofError, docker, lifecycle, need, verify_environment

# Pinned approved fixture bytes this proof depends on (L-018 / L-050). Never modified here.
FIXTURE_PINS = {
    "tests/fixtures/synthetic/invoice_pl/IV-01.content.json":
        "1302f028f0fca6467d082422ae2e7e13f390b2227548bc1017059da438e87b26",
    "tests/fixtures/synthetic/invoice_pl/IV-02.content.json":
        "ed36d27597a2413a7548333059bec2b68e958ee9860c0e087d9435e4e5d1f963",
    "tests/fixtures/synthetic/invoice_pl/PV-01.content.json":
        "f40e5d173f197f84f920a21594bd2815756b2a6229561cde8cb9fefb7538f6da",
    "tests/fixtures/synthetic/invoice_pl/scenarios.json":
        "88b407ad6946f2fd79c2d73ecf095ef203b2bfebd4b6cd59907476cbb703580f",
}

# Each mutant weakens one guard in memory only; the committed product is never changed.
FALSE_CURRENT = (
    "    if not 1 <= number <= len(history) or (history[number - 1].pk, history[number - 1].digest) != (\n"
    "        version_id, digest,\n"
    "    ):\n"
    "        raise _unknown()\n",
    "    if not 1 <= number <= len(history) or (history[number - 1].pk, history[number - 1].digest) != (\n"
    "        version_id, digest,\n"
    "    ):\n"
    "        return False\n",
)
NO_RECEIPT = ("    receipts = list(", "    return\n    receipts = list(")
NO_O36_PREDECESSOR = ("not lineage_qualified(predecessor_id, version.fixture_id)", "False")
MUTANTS = (
    ("false_current_fallback", FALSE_CURRENT, "S1", "test_mismatched_exact_original_version_is_unavailable"),
    ("removed_receipt_qualification", NO_RECEIPT, "S1", "test_custody_only_successor_without_receipt_is_unavailable"),
    ("removed_o36_predecessor_qualification", NO_O36_PREDECESSOR, "S2", "test_iv02_on_iv03_lineage_is_unavailable"),
    ("removed_intake_predecessor_qualification", None, "S2", "test_iv02_intake_onto_iv03_is_denied_before_any_effect"),
)


def apply_mutant(stack, replacement):
    from globiq.capabilities.trade_execution.comparison import freshness, services
    from globiq.capabilities.trade_execution.documents import services as intake_services

    if replacement is None:
        stack.enter_context(patch.object(intake_services, "lineage_qualified", return_value=True))
        return
    old, new = replacement
    source = Path(freshness.__file__).read_text(encoding="utf-8")
    need(source.count(old) == 1, "Mutant anchor is not unique in the O36 source")
    namespace = {"__name__": freshness.__name__, "__package__": freshness.__package__,
                 "__file__": freshness.__file__}
    exec(compile(source.replace(old, new), f"{freshness.__file__}::mutant", "exec"), namespace)
    stack.enter_context(patch.object(services, "_assess_freshness", namespace["_assess"]))
    stack.enter_context(patch.object(freshness, "assess_freshness", namespace["assess_freshness"]))


def exercise(cluster, root, inputs):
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
        "CASE_MANIFEST_PATH": str(extraction_runner.case_runner.FIXTURE),
        "DOCUMENT_AUTHORITY_KEY": secrets.token_urlsafe(64),
        "DOCUMENT_READ_AUTHORITY_KEY": secrets.token_urlsafe(64),
        "PROVENANCE_AUTHORITY_KEY": secrets.token_urlsafe(64),
        "EXTRACTION_AUTHORITY_KEY": secrets.token_urlsafe(64),
        "DOCUMENT_FIXTURE_ROOT": str(root),
    })
    django.setup()
    for sibling in ("wp_m3_02", "wp_m3_03", "wp_m3_05"):
        sys.path.insert(0, str(POSTGRES_DIR / sibling))
    from globiq.capabilities.trade_execution.documents.staging import EXTRACTION_FIXTURES, SUCCESSORS
    from globiq.platform.authorization import case_authority, document_authority, document_read_authority
    from globiq.platform.authorization import extraction_authority, provenance_authority
    from s2.run_b2 import configure_suite
    from scope_review_cases import bind_people
    from source_cases import seed
    from wp_m4_01.freshness_cases import FreshnessCases, FreshnessS2Cases

    need(SUCCESSORS == {"IV-02": "IV-01"}, "Unapproved synthetic successor lineage")
    fixture_dir = identity_runner.ROOT / "tests/fixtures/synthetic/invoice_pl"
    for fixture_id in sorted({*EXTRACTION_FIXTURES, *FreshnessS2Cases.custody_fixtures}):
        name = f"{fixture_id}.content.json"
        (root / name).write_bytes((fixture_dir / name).read_bytes())
        (root / name).chmod(0o400)
    root.chmod(0o500)

    suites = {"S1": FreshnessCases, "S2": FreshnessS2Cases}
    names = {key: sorted(n for n in vars(suite) if n.startswith("test_")) for key, suite in suites.items()}
    mutant_keys = {name: f"{name}::{test}" for name, _, _, test in MUTANTS}

    def switch(database, role, observed_endpoint):
        connection.close()
        connection.settings_dict.update(database)
        settings.DATABASES["default"] = connection.settings_dict
        identity_runner.verify_connection(connection, cluster, role, observed_endpoint)

    with ExitStack() as cleanup:
        cleanup.callback(os.environ.pop, "GLOBIQ_SECRET_KEY", None)
        switch(migrator, MIGRATOR, endpoint)
        call_command("makemigrations", check_changes=True, dry_run=True, interactive=False)
        call_command("migrate", interactive=False, verbosity=0)
        # One isolated tenant per case, including each mutant re-run.
        fixtures = seed([*names["S1"], *names["S2"], *mutant_keys.values()])
        people = {key: bind_people(value) for key, value in fixtures.items() if key != "migration"}
        for role, runner, setup in (
            (case_authority.CUSTODIAN, extraction_runner.case_runner, extraction_runner.case_runner.setup_roles),
            (document_authority.CUSTODIAN, extraction_runner.intake_runner, extraction_runner.intake_runner.setup_role),
            (document_read_authority.CUSTODIAN, extraction_runner.source_runner,
             extraction_runner.source_runner.setup_role),
            (provenance_authority.CUSTODIAN, extraction_runner.provenance_runner,
             extraction_runner.provenance_runner.setup_role),
            (extraction_authority.CUSTODIAN, extraction_runner, extraction_runner.setup_role),
        ):
            cleanup.callback(runner.remove_role, cluster, role, setup(cluster, role))
        cleanup.callback(connections.close_all)
        cluster.admin(
            "GRANT SELECT, INSERT ON proof.identity_scopereviewcoverage, "
            "proof.identity_scopereviewfielddecision, proof.identity_versionscopelink, "
            f"proof.identity_comparisonrun TO {RUNNER};",
            database=cluster.name,
        )
        switch(runtime, RUNNER, runtime_endpoint)
        for key, suite in suites.items():
            suite.root, suite.fixture_dir, suite.cluster = root, fixture_dir, cluster
            suite.inputs = inputs[key]

        def run_cases(key, tests, *, mutant=None):
            suite = suites[key]
            lookup = {test: mutant_keys[mutant] if mutant else test for test in tests}
            suite.fixtures = {test: fixtures[value] for test, value in lookup.items()}
            suite.people = {test: people[value] for test, value in lookup.items()}
            with ExitStack() as adapters:
                if key == "S2":
                    configure_suite(adapters, inputs["S2"])
                if mutant:
                    apply_mutant(adapters, next(m[1] for m in MUTANTS if m[0] == mutant))
                result = unittest.TextTestRunner(verbosity=1 if mutant else 2).run(
                    unittest.TestSuite(suite(test) for test in tests)
                )
            return result

        ok = True
        for key in ("S1", "S2"):
            result = run_cases(key, names[key])
            passed = result.wasSuccessful() and not result.skipped and result.testsRun == len(names[key])
            print(json.dumps({"classification": key, "tests": result.testsRun, "failures": len(result.failures),
                              "errors": len(result.errors), "skips": len(result.skipped),
                              "names": names[key]}), flush=True)
            ok = ok and passed
        need(ok, "Mandatory WP-M4-01 case failed, skipped or did not run")

        killed = []
        for name, _, key, test in MUTANTS:
            result = run_cases(key, [test], mutant=name)
            outcome = result.testsRun == 1 and bool(result.failures) and not result.skipped
            first = result.failures[0][1].strip().splitlines()[-1][:300] if result.failures else None
            print(json.dumps({"mutant": name, "test": test, "killed": outcome, "failures": len(result.failures),
                              "errors": len(result.errors), "assertion": first}), flush=True)
            killed.append(outcome)
        need(all(killed), "A WP-M4-01 mutant survived; the targeted guard is not proven")
        print(json.dumps({"mutants": len(MUTANTS), "killed": sum(killed)}), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    try:
        verify_environment(args.run_id)
        sys.path.insert(0, str(POSTGRES_DIR / "wp_m3_07" / "s2"))
        from s2.run_b2 import qualified_inputs
        inputs = {"S1": qualified_s1_inputs(), "S2": qualified_inputs()}
        qualified_oracles()
        for path, digest in FIXTURE_PINS.items():
            need(sha256((identity_runner.ROOT / path).read_bytes()).hexdigest() == digest,
                 f"Changed approved fixture pin: {path}")
        print(json.dumps({"python": sys.version.split()[0], "django": version("Django"),
                          "psycopg": version("psycopg"), "image": IMAGE, "fixture_pins": FIXTURE_PINS}), flush=True)
    except ProofError as exc:
        print(exc)
        return 2

    def proof(cluster):
        with TemporaryDirectory(prefix="wp-m4-01-freshness-") as tmp:
            root = Path(tmp)
            try:
                exercise(cluster, root, inputs)
            finally:
                root.chmod(0o700)

    docker("pull", IMAGE, timeout=180)
    errors = lifecycle(args.run_id, proof)
    print(json.dumps({"wp": "WP-M4-01 O36", "cleanup_and_run_errors": errors}), flush=True)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
