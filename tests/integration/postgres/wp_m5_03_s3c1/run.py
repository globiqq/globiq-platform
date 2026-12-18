"""Verify the COMPLETED receiving function on disposable PostgreSQL and managed synthetic custody (WP-M5-03 S3c-1).

Exit 0: every mandatory case passed and every mutant was killed. Exit 1: a case, a mutant check or cleanup failed.
Exit 2: BLOCKED_ENV, never a pass. Nothing here stores a FAILED outcome: that is S3c-2 and needs a migration.
"""

import argparse
from contextlib import ExitStack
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
from unittest.mock import patch
import unittest

HERE = Path(__file__).resolve().parent
spec = spec_from_file_location("wp_m5_02_runner", HERE.parent / "wp_m5_02/run.py")
worker_runner = module_from_spec(spec)
spec.loader.exec_module(worker_runner)
storage_runner = worker_runner.storage_runner
reliance_runner = worker_runner.reliance_runner
extraction_runner = worker_runner.extraction_runner
provenance_runner = worker_runner.provenance_runner
source_runner = worker_runner.source_runner
identity_runner = worker_runner.identity_runner
case_runner = worker_runner.case_runner
intake_runner = worker_runner.intake_runner

from wp_m2_01 import IMAGE, MIGRATOR, RUNNER, ProofError, docker, lifecycle, need, verify_environment

MODULE = "extraction_receive"
RESULT = "test_neg_failed_and_partial_result_are_rejected_whole"
IDENTITY = "test_neg_identity_in_the_body_and_unlisted_producers"
ECHO = "test_neg_echo_mismatch_and_bad_digest"
CUSTODY = "test_neg_custody_check_failing_writes_nothing"
COPY = "test_neg_the_mock_source_copy_check_still_guards_a_valid_looking_result"
STALE = "test_neg_stale_generation_expired_lease_and_quarantined_job"
REPLAY = "test_neg_replay_duplicate_and_conflicting_delivery_have_no_second_effect"

# (name, edits as (exact old text, new text) pairs, the one test that must fail). Source-text patches, in memory only.
MUTANTS = (
    ("producer_allow_list_removed",
     (("if producer != PRODUCER or pipeline is None or pipeline != attempt.pipeline:", "if False:"),), IDENTITY),
    ("recheck_removed",
     (("candidates = extraction_result.recheck(expected, result, synthetic=synthetic).candidates",
       "candidates = result.candidates"),), ECHO),
    ("expected_taken_from_the_message",
     (("str(attempt.pk), str(version.pk), version.digest,",
       "result.attempt_id, result.document_version_id, result.source_digest,"),), ECHO),
    ("custody_reread_removed",
     (("source = jobs._read_input(version, attempt)", "source = None"),
      ('fields = json.loads(source.data)["fields"]',
       'fields = {c.field_key: {"state": c.value_state, "raw_value": c.raw_value, '
       '"normalized_value": c.normalized_value, "uom": c.uom} for c in candidates}')), CUSTODY),
    ("source_copy_check_removed", (("            raise mock_extractor.InvalidResult\n", "            pass\n"),), COPY),
    ("failed_result_gate_removed", ((' or result.processing_status != "COMPLETED":', ":"),), RESULT),
    ("result_type_check_removed",
     (("type(result) is not extraction_result.ValidatedResult or ", ""),), RESULT),
    ("owner_and_generation_check_removed",
     (("if (job.lease_owner, job.generation) != (lease.owner, lease.generation):", "if False:"),), REPLAY),
    ("fences_removed",
     (('        if job.state != "COMPLETED":\n            jobs._assert_fence(job, lease, jobs._now())\n',
       "        if False:\n            pass\n"),
      ("        jobs._assert_fence(job, lease, jobs._now())\n        extraction.persist_result",
       "        extraction.persist_result")), STALE),
)
# Guards the suite cannot reach deterministically, so they have no mutant here (stated in the evidence file):
# the second requalification just before the write (a race between two statements), the
# pipeline equality with the attempt record (pinned by extract_attempt_profile), the attempt-state gate (a LEASED job
# with a non-REQUESTED attempt needs a privileged bypass), and the CI-synthetic flag (service.principal() enforces it too).


def apply_mutant(stack, edits):
    from globiq.capabilities.trade_execution.documents import extraction_receive

    path = Path(extraction_receive.__file__)
    source = path.read_text(encoding="utf-8")
    for old, new in edits:
        need(source.count(old) == 1, f"Mutant anchor is not unique: {old!r}")
        source = source.replace(old, new)
    namespace = {"__name__": extraction_receive.__name__, "__package__": extraction_receive.__package__,
                 "__file__": str(path)}
    exec(compile(source, f"{path}::mutant", "exec"), namespace)
    for name, value in namespace.items():
        if callable(value) and getattr(value, "__module__", None) == extraction_receive.__name__:
            stack.enter_context(patch.object(extraction_receive, name, value))


def proof(cluster):
    with TemporaryDirectory(prefix="wp-m5-03-s3c1-") as temp:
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
    for name in ("wp_m3_02", "wp_m3_03", "wp_m3_05", "wp_m5_01", "wp_m5_02"):
        sys.path.insert(0, str(HERE.parent / name))
    sys.path.insert(0, str(HERE))
    from globiq.capabilities.trade_execution.documents import storage_lifecycle
    from globiq.capabilities.trade_execution.documents.staging import FIXTURES, read_verified
    from globiq.platform.authorization import case_authority, document_authority, document_read_authority
    from globiq.platform.authorization import evidence_authority, extraction_authority, provenance_authority
    from source_cases import seed
    from worker_transport import transport
    import receive_cases
    from receive_cases import ReceiveCases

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

    names = list(receive_cases.METHODS)
    need(names, "No receiving case is defined")
    mutant_keys = {name: f"{name}::{test}" for name, _, test in MUTANTS}
    roles = []
    try:
        identity_runner.verify_connection(connection, cluster, MIGRATOR, endpoint)
        call_command("makemigrations", check_changes=True, dry_run=True, interactive=False)
        call_command("migrate", interactive=False, verbosity=0)
        print("makemigrations --check: no model drift; no migration was added by S3c-1", flush=True)
        fixtures = seed([*names, *mutant_keys.values()])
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
        ReceiveCases.cluster, ReceiveCases.root, ReceiveCases.staging = cluster, root, staging
        with transport(cluster) as worker_db:
            ReceiveCases.worker_db = worker_db

            def run_cases(tests, *, mutant=None):
                lookup = {test: mutant_keys[mutant] if mutant else test for test in tests}
                ReceiveCases.fixtures = {test: fixtures[value] for test, value in lookup.items()}
                with ExitStack() as adapters:
                    if mutant:
                        apply_mutant(adapters, next(m[1] for m in MUTANTS if m[0] == mutant))
                    return unittest.TextTestRunner(verbosity=1 if mutant else 2).run(
                        unittest.TestSuite(ReceiveCases(test) for test in tests))

            result = run_cases(names)
            need(result.wasSuccessful() and not result.skipped and result.testsRun == len(names),
                 "A mandatory receiving case failed, skipped or did not run")
            killed = []
            for name, edits, test in MUTANTS:
                outcome = run_cases([test], mutant=name)
                # Only an assertion failure counts. An unrelated error never kills a mutant.
                dead = outcome.testsRun == 1 and not outcome.skipped and bool(outcome.failures) and not outcome.errors
                detail = outcome.failures or outcome.errors
                first = detail[0][1].strip().splitlines()[-1][:300] if detail else None
                print(json.dumps({"mutant": name, "test": test, "killed": dead, "failures": len(outcome.failures),
                                  "errors": len(outcome.errors), "assertion": first}), flush=True)
                killed.append(dead)
            need(all(killed), "A WP-M5-03 S3c-1 mutant survived; the targeted guard is not proven")
        print(json.dumps({
            "wp": "WP-M5-03-S3c-1", "passed": result.testsRun, "mutants_killed": sum(killed),
            "evidence_class": "EXECUTED_PRODUCT",
            "not_run": ["the FAILED / PARTIAL_RESULT path (S3c-2, needs migration 0018, not authorized)",
                        "any transport or HTTP route, non-mock producers, providers, real data, production"],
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
        "receive": api / "src/globiq/capabilities/trade_execution/documents/extraction_receive.py",
        "validator": api / "src/globiq/capabilities/trade_execution/documents/extraction_result.py",
        "cases": HERE / "receive_cases.py",
        "lock": api / "requirements.lock",
    }
    print(json.dumps({
        "python": sys.version.split()[0], "django": version("Django"), "psycopg": version("psycopg"),
        "image": IMAGE, **{f"{name}_sha256": hashlib.sha256(path.read_bytes()).hexdigest()
                           for name, path in paths.items()},
    }), flush=True)
    docker("pull", IMAGE, timeout=180)
    errors = lifecycle(args.run_id, proof)
    print(json.dumps({"wp": "WP-M5-03-S3c-1", "cleanup_and_run_errors": errors}), flush=True)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
