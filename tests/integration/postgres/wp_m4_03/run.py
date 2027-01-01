"""WP-M4-03 late provenance proof on the pinned disposable PostgreSQL, with in-memory mutation checks.

Exit 0: every mandatory case passed and every mutant was killed. Exit 1: a case or
mutant check failed, or cleanup failed. Exit 2: BLOCKED_ENV (never a pass).
"""

import argparse
from contextlib import ExitStack
import csv
from hashlib import sha256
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

WP_DIR = Path(__file__).resolve().parent
POSTGRES_DIR = WP_DIR.parent
sys.path.insert(0, str(POSTGRES_DIR))
from wp_m3_08.run import extraction_runner, identity_runner, qualified_inputs, qualified_oracles
from wp_m2_01 import IMAGE, MIGRATOR, RUNNER, ProofError, docker, lifecycle, need, verify_environment

# Unchanged L-018 content fixtures this task may use (DEC-05). Never modified here.
FIXTURE_DIR = "tests/fixtures/synthetic/invoice_pl"
INVENTORY = (f"{FIXTURE_DIR}/FIXTURE_INVENTORY.csv",
             "5b70456a100657514991da6f83e9258b7e011ac66efb32d4c4d52491512788ee")
CONTENT_PINS = {
    "IV-01": "1302f028f0fca6467d082422ae2e7e13f390b2227548bc1017059da438e87b26",
    "PV-01": "f40e5d173f197f84f920a21594bd2815756b2a6229561cde8cb9fefb7538f6da",
    "IV-02": "ed36d27597a2413a7548333059bec2b68e958ee9860c0e087d9435e4e5d1f963",
}


def qualified_content():
    """The committed bytes and their inventory qualification must both match."""
    def pinned(path, digest):
        data = (identity_runner.ROOT / path).read_bytes()
        need(sha256(data).hexdigest() == digest, f"Changed approved fixture pin: {path}")
        return data

    rows = {row["fixture_id"]: row for row in csv.DictReader(
        pinned(*INVENTORY).decode("utf-8-sig").splitlines()
    )}
    for fixture_id, digest in CONTENT_PINS.items():
        path = f"{FIXTURE_DIR}/{fixture_id}.content.json"
        pinned(path, digest)
        row = rows.get(f"{fixture_id}-content", {})
        need((row.get("path"), row.get("sha256"), row.get("rights_status"), row.get("permitted_operations"),
              row.get("ledger_ref")) == (path, digest, "QUALIFIED_FOR_SCOPE", "BACKEND_TEST_AND_INTERFACE_ONLY",
                                         "L-018"), f"Fixture inventory qualification differs: {fixture_id}")


def qualified_field_review():
    """The unchanged L-040 artifacts, checked by their own WP-M3-06 qualification code."""
    spec = spec_from_file_location("wp_m3_06_runner", POSTGRES_DIR / "wp_m3_06/run.py")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.pinned_fixtures(), {"inventory": module.INVENTORY,
                                      **{name: pin for name, (_, pin) in module.PINS.items()}}


def text_mutation(module, function, old, new):
    """Swap one function's code for a weakened compile of its own source, in memory only."""
    def apply(stack):
        target = getattr(importlib.import_module(module), function)
        source = Path(sys.modules[module].__file__).read_text(encoding="utf-8")
        need(source.count(old) == 1, f"Mutant anchor is not unique: {module}.{function}")
        namespace = {"__name__": module, "__package__": module.rpartition(".")[0],
                     "__file__": sys.modules[module].__file__}
        exec(compile(source.replace(old, new), f"{namespace['__file__']}::mutant", "exec"), namespace)
        original = target.__code__
        weakened = namespace[function].__code__
        need((weakened.co_code, weakened.co_consts, weakened.co_names)
             != (original.co_code, original.co_consts, original.co_names),
             f"Mutant did not change the guard: {module}.{function}")
        # Module globals stay live, so a case's own fault injection still applies.
        target.__code__ = weakened
        stack.callback(setattr, target, "__code__", original)
    return apply


DOCUMENTS = "globiq.capabilities.trade_execution.documents"
PROVENANCE, SIGNAL = f"{DOCUMENTS}.provenance", f"{DOCUMENTS}.provenance_signal"
REQUALIFY = "_requalify_submission(request, member, version, grant, preparer)\n"
MUTANTS = (
    ("removed_committed_receipt_qualification", text_mutation(
        SIGNAL, "_qualify_receipts",
        '    """Exactly one committed receipt per claim effect, and no claim audit without one."""\n',
        "    return {claim.pk: None for claim in claims}\n",
    ), "test_missing_committed_receipt_is_unavailable"),
    ("removed_revision_gap_qualification", text_mutation(
        SIGNAL, "_qualify_revisions",
        '        raise Unavailable("Provenance revision history is incomplete")\n', "        pass\n",
    ), "test_revision_gap_is_unavailable"),
    ("case_wide_instead_of_exact_version_references", text_mutation(
        SIGNAL, "_references",
        'exact = {**_selectors(version), "source_digest": version.digest}',
        'exact = {"organization_id": version.organization_id, "case_id": version.case_id}',
    ), "test_real_chain_then_late_claim_derives_exact_signal_and_preserves_history"),
    ("removed_post_lock_requalification", text_mutation(
        PROVENANCE, "submit",
        f"        receipt = locked_receipt(intent)\n        {REQUALIFY}",
        "        receipt = locked_receipt(intent)\n",
    ), "test_expiry_during_replay_lock_wait_denies"),
    ("removed_post_audit_requalification", text_mutation(
        PROVENANCE, "submit",
        f"        # A raise here rolls back the claim, its audit and its receipt together.\n        {REQUALIFY}", "",
    ), "test_expiry_after_audit_rolls_back"),
    ("removed_source_byte_verification", text_mutation(
        PROVENANCE, "submit",
        "        try:\n            _verify_source(version)\n        except CustodyUnavailable:\n"
        '            raise Unavailable("Exact source evidence is unavailable") from None\n', "",
    ), "test_altered_source_denies_submission"),
    ("removed_expected_revision_guard", text_mutation(
        PROVENANCE, "submit",
        'raise IntentConflict("Stale provenance revision")', "pass",
    ), "test_ahead_expected_revision_conflicts"),
    ("reliance_guard_ignores_claim_revision", text_mutation(
        "globiq.platform.decision_qualification.services", "_version_scope",
        "provenance or 1, dependency", "1, dependency",
    ), "test_existing_reliance_guard_sees_the_claim_revision"),
    ("removed_historical_attribution_on_replay", text_mutation(
        PROVENANCE, "submit", "qualified_claim(version, claim).pk", "_committed_receipt(version, claim).pk",
    ), "test_inconsistent_original_grant_defeats_replay_despite_a_valid_current_grant"),
    ("removed_claim_audit_timing_qualification", text_mutation(
        PROVENANCE, "_qualify_recording_time",
        'raise Unavailable("Provenance claim timing is inconsistent")', "pass",
    ), "test_impossible_claim_and_audit_timing_is_unavailable"),
)


def exercise(cluster, root, inputs, review_inputs):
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
    sys.path.append(str(POSTGRES_DIR / "wp_m3_08"))
    from globiq.capabilities.trade_execution.documents.staging import EXTRACTION_FIXTURES
    from globiq.platform.authorization import case_authority, document_authority, document_read_authority
    from globiq.platform.authorization import extraction_authority, provenance_authority
    from scope_review_cases import bind_people
    from source_cases import seed
    from wp_m4_03.expiry_boundary import killed_post_audit_mutant
    from wp_m4_03.late_provenance_cases import LateProvenanceCases as suite

    fixture_dir = identity_runner.ROOT / FIXTURE_DIR
    for fixture_id in sorted(EXTRACTION_FIXTURES):
        name = f"{fixture_id}.content.json"
        (root / name).write_bytes((fixture_dir / name).read_bytes())
        (root / name).chmod(0o400)
    root.chmod(0o500)

    names = sorted(n for n in vars(suite) if n.startswith("test_"))
    mutant_keys = {name: f"{name}::{test}" for name, _, test in MUTANTS}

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
        fixtures = seed([*names, *mutant_keys.values()])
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
        # Disposable test grants only; no deployment role is defined or changed.
        cluster.admin(
            "GRANT SELECT, INSERT ON proof.identity_scopereviewcoverage, "
            "proof.identity_scopereviewfielddecision, proof.identity_versionscopelink, "
            f"proof.identity_comparisonrun TO {RUNNER}; "
            f"GRANT SELECT, INSERT ON proof.identity_correctionproposal, proof.identity_reviewevent TO {RUNNER};",
            database=cluster.name,
        )
        switch(runtime, RUNNER, runtime_endpoint)
        suite.root, suite.fixture_dir, suite.cluster, suite.inputs = root, fixture_dir, cluster, inputs
        suite.review_inputs = review_inputs

        def run_cases(tests, *, mutant=None):
            lookup = {test: mutant_keys[mutant] if mutant else test for test in tests}
            suite.fixtures = {test: fixtures[value] for test, value in lookup.items()}
            suite.people = {test: people[value] for test, value in lookup.items()}
            with ExitStack() as weakened:
                if mutant:
                    next(apply for name, apply, _ in MUTANTS if name == mutant)(weakened)
                return unittest.TextTestRunner(verbosity=1 if mutant else 2).run(
                    unittest.TestSuite(suite(test) for test in tests)
                )

        result = run_cases(names)
        print(json.dumps({"classification": "WP-M4-03", "tests": result.testsRun,
                          "failures": len(result.failures), "errors": len(result.errors),
                          "skips": len(result.skipped), "names": names}), flush=True)
        need(result.wasSuccessful() and not result.skipped and result.testsRun == len(names),
             "Mandatory WP-M4-03 case failed, skipped or did not run")

        killed = []
        for name, _, test in MUTANTS:
            result = run_cases([test], mutant=name)
            # Only an assertion failure kills: an error would be an infrastructure fault.
            outcome = (result.testsRun == 1 and bool(result.failures) and not result.errors
                       and not result.skipped)
            first = result.failures[0][1].strip().splitlines()[-1][:300] if result.failures else None
            if name == "removed_post_audit_requalification":
                # An early timeout, fixture failure or unrelated denial must never kill this mutant.
                outcome = outcome and killed_post_audit_mutant(result)
            error = result.errors[0][1].strip().splitlines()[-1][:300] if result.errors else None
            print(json.dumps({"mutant": name, "test": test, "killed": outcome, "failures": len(result.failures),
                              "errors": len(result.errors), "assertion": first, "error": error}), flush=True)
            killed.append(outcome)
        need(all(killed), "A WP-M4-03 mutant survived; the targeted guard is not proven")
        print(json.dumps({"mutants": len(MUTANTS), "killed": sum(killed)}), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    try:
        verify_environment(args.run_id)
        inputs = qualified_inputs()
        qualified_oracles()
        qualified_content()
        review_inputs, review_pins = qualified_field_review()
        print(json.dumps({"python": sys.version.split()[0], "django": version("Django"),
                          "psycopg": version("psycopg"), "image": IMAGE, "content_pins": CONTENT_PINS,
                          "inventory_sha256": INVENTORY[1], "l040_sha256": review_pins}), flush=True)
    except ProofError as exc:
        print(exc)
        return 2

    def proof(cluster):
        with TemporaryDirectory(prefix="wp-m4-03-late-provenance-") as tmp:
            root = Path(tmp)
            try:
                exercise(cluster, root, inputs, review_inputs)
            finally:
                root.chmod(0o700)

    docker("pull", IMAGE, timeout=180)
    errors = lifecycle(args.run_id, proof)
    print(json.dumps({"wp": "WP-M4-03 O31", "cleanup_and_run_errors": errors}), flush=True)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
