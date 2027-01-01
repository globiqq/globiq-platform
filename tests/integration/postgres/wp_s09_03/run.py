"""Stage 09 reviewer reads on sequential, independently owned PostgreSQL clusters."""

import argparse
from contextlib import ExitStack
from hashlib import sha256
import importlib
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

POSTGRES_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(POSTGRES_DIR))
from wp_m3_08.run import extraction_runner, identity_runner, qualified_oracles
from wp_m2_01 import IMAGE, MIGRATOR, RUNNER, ProofError, docker, lifecycle, need, verify_environment


S2 = (
    "test_authorized_comparison_commit_outage_is_503",
    "test_demonstration_advisory_artifact_is_separate_from_backend_records",
    "test_http_denials_are_one_identical_neutral_404",
    "test_http_detail_and_summary_equal_the_accepted_projection_oracles",
    "test_http_finding_read_is_open_only_and_role_scoped",
    "test_http_outage_after_the_run_was_found_is_the_neutral_404",
    "test_http_unauthenticated_get_requests_are_refused_without_data",
    "test_oracle_a_unauthenticated_non_get_is_401_without_data_or_execution",
    "test_oracle_b_authenticated_unsafe_without_valid_csrf_is_403_without_execution",
    "test_oracle_c_authenticated_valid_csrf_reaches_405_for_every_non_get_method",
)
S1 = (
    "test_o22_exact_s1_pair_is_read_internally_and_never_by_its_route",
    "test_o22_wrong_scope_or_link_read_authority_is_denied",
    "test_o31_authorized_unavailable_custody_is_truthful",
    "test_o31_exact_s1_versions_are_read_internally_and_never_by_their_route",
    "test_o31_wrong_scope_or_independent_grant_is_denied",
    "test_outage_after_the_lookup_is_the_refusal_of_a_missing_object",
)
METHODS = {"s2": S2, "s1": S1}
EXTRA_SCENARIO = "test_o31_wrong_scope_or_independent_grant_is_denied_metadata_absent"
RESULT = "S09 reviewer reads result "
SOURCE = "tests/fixtures/synthetic/invoice_pl"
WP = "tests/integration/postgres/wp_m3_07"
DOCS = "docs/10-backend-implementation/source-of-truth"
PINS = {
    f"{SOURCE}/IV-01.content.json": (2255, "1302f028f0fca6467d082422ae2e7e13f390b2227548bc1017059da438e87b26"),
    f"{SOURCE}/PV-01.content.json": (2255, "f40e5d173f197f84f920a21594bd2815756b2a6229561cde8cb9fefb7538f6da"),
    f"{WP}/fixtures/link_authority.json": (5196, "9e91e063e99f41c53e88808c8ebe609d348dc0b72994c83a948a094804bed587"),
    f"{WP}/fixtures/maker_review_authority.json": (8277, "acf3af680a7d76f6c11642e1eea7e71de51c575ec530f87ee548895501595421"),
    f"{WP}/fixtures/o35_pair_coverage.json": (6866, "ebe13d615dfd36e92d7ef8c027c6d3b3bb8719939116b80c6104c125896fa72a"),
    f"{WP}/fixtures/scope_review_evidence.json": (7382, "d9e1dadbc04047f0ec78c0b4f842f1e3e1e17718530c77eda250ed7c273358e3"),
    f"{WP}/fixtures/shipment_line_mapping.json": (4019, "4664f7fade681e241f2f2df82208c45923b3dc2837eeeca87cbc098fd1bae572"),
    f"{WP}/fixture_inventory.json": (11889, "71295b5bbac07d3fe5642825cf1e20f352f837adf83bf6cd49068530ed1aefe3"),
    f"{DOCS}/WP-M3-07_MAPPING_ATTESTATION_R1.md": (3476, "5c925c32f82f66f4c072d62a29691e4dde3f9ebff70c4d2c25ae266723ac6ce6"),
}


def verify_pins():
    for path, (size, digest) in PINS.items():
        raw = (identity_runner.ROOT / path).read_bytes()
        need((len(raw), sha256(raw).hexdigest()) == (size, digest), f"R-S09-1 pin mismatch: {path}")
    print("R-S09-1: all eight qualified inputs and the integrity index match", flush=True)


def helper(name, path):
    module = importlib.import_module(name)
    need(Path(module.__file__).resolve() == POSTGRES_DIR / path, f"Unexpected helper origin: {name}")
    return module


class RecordedResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.methods = []

    def startTest(self, test):
        self.methods.append(test.id().rsplit(".", 1)[-1])
        super().startTest(test)


def exercise(cluster, root, inputs, profile, report):
    import django
    from django.conf import settings
    from django.core.management import call_command
    from django.db import connection, connections

    cluster.provision()
    cluster.verify_receipt(cluster.receipt)
    receipt = cluster.receipt
    need(len(set(cluster.passwords.values())) == len(cluster.passwords), "Database credentials are not distinct")
    report.update(pid=os.getpid(), container=receipt.container, network=cluster.network,
                  system_identifier=receipt.cluster, database=receipt.database, owner=receipt.owner,
                  database_oid=receipt.oid, base_roles=receipt.roles, custody=root.name,
                  credential_dir=cluster.directory.name, verified_receipt=True)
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
    from django.contrib.auth import get_user_model
    from globiq.platform.authorization import case_authority, document_authority, document_read_authority
    from globiq.platform.authorization import extraction_authority, provenance_authority
    from globiq.platform.identity.membership.models import Membership, Role
    from globiq.platform.identity.models import AccountSecurity, Person
    bind_people = helper("scope_review_cases", "wp_m3_07/scope_review_cases.py").bind_people
    seed = helper("source_cases", "wp_m3_03/source_cases.py").seed
    helper("intake_cases", "wp_m3_02/intake_cases.py")
    helper("extraction_cases", "wp_m3_05/extraction_cases.py")
    if profile == "s2":
        suite = helper("wp_s09_03.reader_cases", "wp_s09_03/reader_cases.py").ReaderApiCases
    else:
        helper("o22.link_cases", "wp_m3_07/o22/link_cases.py")
        suite = helper("wp_s09_03.s1_reader_cases", "wp_s09_03/s1_reader_cases.py").S1ReaderApiCases
        need("s2.run_b2" not in sys.modules, "S2 adapters loaded in S1")

    fixture_dir = identity_runner.ROOT / "tests/fixtures/synthetic/invoice_pl"
    for fixture_id in suite.custody_fixtures:
        name = f"{fixture_id}.content.json"
        (root / name).write_bytes((fixture_dir / name).read_bytes())
        (root / name).chmod(0o400)
    root.chmod(0o500)

    with ExitStack() as cleanup:
        cleanup.callback(os.environ.pop, "GLOBIQ_SECRET_KEY", None)
        if profile == "s2":
            helper("s2.run_b2", "wp_m3_07/s2/run_b2.py").configure_suite(cleanup, inputs)
        identity_runner.verify_connection(connection, cluster, MIGRATOR, endpoint)
        call_command("makemigrations", check_changes=True, dry_run=True, interactive=False)
        call_command("migrate", interactive=False, verbosity=0)
        names = METHODS[profile]
        need(tuple(sorted(name for name in vars(suite) if name.startswith("test_"))) == names
             and len(set(names)) == len(names), f"Unexpected {profile} inventory")
        scenarios = names + (EXTRA_SCENARIO,) if profile == "s1" else names
        fixtures = seed(scenarios)
        people = {name: bind_people(fixtures[name]) for name in scenarios}
        if profile == "s2":
            for name in names:
                actors = fixtures[name][3]
                AccountSecurity.objects.filter(user_id=actors["viewer"].user_id).update(
                    evidence="QUALIFIED", person=Person.objects.create(),
                )
                owner = actors["owner"]
                user = get_user_model().objects.create(username=f"projection-reviewer-{owner.user_id}",
                                                       password=owner.user.password)
                AccountSecurity.objects.create(user=user, evidence="QUALIFIED", person=Person.objects.create())
                actors["detail_reviewer"] = Membership.objects.create(
                    organization_id=owner.organization_id, user=user, status="ACTIVE", role=Role.REVIEWER,
                )
        for role, runner, setup in (
            (case_authority.CUSTODIAN, extraction_runner.case_runner, extraction_runner.case_runner.setup_roles),
            (document_authority.CUSTODIAN, extraction_runner.intake_runner, extraction_runner.intake_runner.setup_role),
            (document_read_authority.CUSTODIAN, extraction_runner.source_runner, extraction_runner.source_runner.setup_role),
            (provenance_authority.CUSTODIAN, extraction_runner.provenance_runner,
             extraction_runner.provenance_runner.setup_role),
            (extraction_authority.CUSTODIAN, extraction_runner, extraction_runner.setup_role),
        ):
            cleanup.callback(runner.remove_role, cluster, role, setup(cluster, role))
        cleanup.callback(connections.close_all)
        tables = "proof.identity_scopereviewcoverage, proof.identity_scopereviewfielddecision, proof.identity_versionscopelink"
        if profile == "s2":
            tables += ", proof.identity_comparisonrun, proof.identity_finding"
        cluster.admin(f"GRANT SELECT, INSERT ON {tables} TO {RUNNER};", database=cluster.name)
        connection.close()
        connection.settings_dict.update(runtime)
        settings.DATABASES["default"] = connection.settings_dict
        identity_runner.verify_connection(connection, cluster, RUNNER, runtime_endpoint)
        suite.root, suite.fixture_dir = root, fixture_dir
        suite.fixtures, suite.inputs = fixtures, inputs
        suite.people, suite.cluster = people, cluster
        result = unittest.TextTestRunner(verbosity=2, resultclass=RecordedResult).run(
            unittest.TestSuite(suite(name) for name in names)
        )
        report.update(methods=result.methods, tests=result.testsRun, failures=len(result.failures),
                      errors=len(result.errors), skips=len(result.skipped))
        need(result.wasSuccessful() and not result.skipped and result.testsRun == len(names)
             and tuple(result.methods) == names, "Mandatory reviewer-read case failed, skipped or did not run")


def run_profile(run_id, profile):
    if profile == "s2":
        sys.path.insert(0, str(POSTGRES_DIR / "wp_m3_07" / "s2"))
        inputs = helper("s2.run_b2", "wp_m3_07/s2/run_b2.py").qualified_inputs()
        qualified_oracles()
    else:
        verify_pins()
        inputs = helper("run", "wp_m3_07/run.py").qualified_inputs()
    report = {"profile": profile, "run_id": run_id, "image": IMAGE}

    def proof(cluster):
        with TemporaryDirectory(prefix=f"wp-s09-03-{profile}-") as tmp:
            root = Path(tmp)
            try:
                exercise(cluster, root, inputs, profile, report)
            finally:
                root.chmod(0o700)
        need(not root.exists(), "Temporary custody directory remains")
        report["custody_removed"] = True

    docker("pull", IMAGE, timeout=180)
    errors = lifecycle(run_id, proof)
    if not errors:
        need(report["container"] not in docker("ps", "--all", "--quiet", "--no-trunc").splitlines(),
             "Owned container remains")
        need(report["network"] not in docker("network", "ls", "--quiet", "--no-trunc").splitlines(),
             "Owned network remains")
        report.update(resources_removed=True, credential_dir_removed=True)
    report["cleanup_and_run_errors"] = errors
    print(RESULT + json.dumps(report), flush=True)
    return int(bool(errors))


def run_child(run_id, profile):
    print(f"Starting {profile} on verified GitHub run {run_id}", flush=True)
    child = subprocess.run(
        [sys.executable, str(Path(__file__).resolve()), "--run-id", run_id, "--profile", profile],
        stdout=subprocess.PIPE, encoding="utf-8", check=False,
    )
    print(child.stdout, end="", flush=True)
    records = [line.removeprefix(RESULT) for line in child.stdout.splitlines() if line.startswith(RESULT)]
    need(child.returncode == 0 and len(records) == 1, f"{profile} child failed or omitted its unique result")
    try:
        report = json.loads(records[0])
    except ValueError as exc:
        raise ProofError(f"Invalid {profile} child result JSON") from exc
    names = METHODS[profile]
    need(isinstance(report, dict) and report.get("profile") == profile and report.get("run_id") == run_id
         and report.get("image") == IMAGE and report.get("methods") == list(names)
         and report.get("tests") == len(names) and all(report.get(k) == 0 for k in ("failures", "errors", "skips"))
         and report.get("cleanup_and_run_errors") == []
         and all(report.get(k) is True for k in ("verified_receipt", "custody_removed", "resources_removed",
                                                "credential_dir_removed"))
         and all(report.get(k) for k in ("pid", "container", "network", "system_identifier", "database",
                                         "owner", "database_oid", "base_roles", "custody", "credential_dir")),
         f"Invalid counts, ownership or cleanup evidence for {profile}")
    print(f"Accepted {profile}: {len(names)} executed methods and verified teardown", flush=True)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--profile", choices=tuple(METHODS), help=argparse.SUPPRESS)
    args = parser.parse_args()
    try:
        verify_environment(args.run_id)
        if args.profile:
            return run_profile(args.run_id, args.profile)
        verify_pins()
        s2 = run_child(args.run_id, "s2")
        s1 = run_child(args.run_id, "s1")
        need(all(s1[key] != s2[key] for key in ("pid", "container", "network", "system_identifier",
                                               "custody", "credential_dir")),
             "Reviewer read profiles did not have independent resource identities")
        total = sum(map(len, METHODS.values()))
        print(f"SR-D11: distinct resources and sequential verified teardown; {total}/{total} methods passed", flush=True)
        return 0
    except ProofError as exc:
        print(exc, flush=True)
        return 2


if __name__ == "__main__":
    sys.exit(main())
