"""WP-M4-02 O24 explicit recheck proof on the pinned disposable PostgreSQL.

Exit 0: every mandatory case passed and every mutant was killed. Exit 1: a case
or mutant check failed, or cleanup failed. Exit 2: BLOCKED_ENV (never a pass).

The approved eight R2 artifact byte pins and the two issued governance record
hashes are verified from the working tree before any database is created. The
product's M402 attestation digest must equal the issued L-078 record hash, not
the preserved draft hash.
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

HERE = Path(__file__).resolve().parent
POSTGRES_DIR = HERE.parent
sys.path.insert(0, str(POSTGRES_DIR))
from wp_m3_08.run import extraction_runner, identity_runner, qualified_oracles
from wp_m2_01 import IMAGE, MIGRATOR, RUNNER, ProofError, docker, lifecycle, need, verify_environment

SCOPE = "WP-M4-02_DISPOSABLE_POSTGRESQL_TEST_ONLY"
PACKAGE = "syn-m402-recheck-package-r1"
DOCS = "docs/10-backend-implementation/source-of-truth"
# GQ-02 qualified R2 package (L-077). Eight artifacts, 81952 raw bytes.
ARTIFACT_PINS = {
    "fixtures/shipment_line_mapping.json":
        "0dc06c0f03a427eec084338330dc025f7474cb82f318f17852d2d4b93d778dc1",
    "fixtures/scope_review_evidence.json":
        "6389b91b4c19767336783830492e03ff3356bc6363de6a3a07619fa79f888646",
    "fixtures/maker_review_authority.json":
        "af3cc56211da8d220ab189e0025d3d22517fe9c8b3ca12a4ab927a1d5fdc2fad",
    "fixtures/link_recheck_authority.json":
        "124c7cf540f94755325a6a9b70e1ca87de2dae3ed08f47c5e38692c6552fae45",
    "fixtures/o35_pair_coverage.json":
        "2b53ed9b688afa2e4d77232f047eb2c012a16d07334b49ced183065a487628a2",
    "fixture_inventory.json":
        "be9bc991d4e37bcffff87dda5157353acb23e57a3a2e38a101425f33097c55c1",
}
# Preserved draft records. Their hashes never substitute for an issued record.
DRAFT_PINS = {
    f"{DOCS}/WP-M4-02_MAPPING_ATTESTATION_R1.md":
        "66e24e981d1bfebf3f54f4729b8b70efdf6356c7b1b50e6611af266ac3d79290",
    f"{DOCS}/WP-M4-02_GQ02_QUALIFICATION.md":
        "9fb64dac338cf4379dee703d42c66cc1c98632ccd6a3ebf77d829a0187dcfa37",
}
# Issued Founder records. The product pins the attestation record's raw hash.
ISSUED_PINS = {
    f"{DOCS}/WP-M4-02_GQ02_QUALIFICATION_L-077.md":
        "470452fb42e67eaf43986e4bab686c6be38aa905a02786fa5d84c796a6d73b7b",
    f"{DOCS}/WP-M4-02_MAPPING_ATTESTATION_R1_L-078.md":
        "644a2a6b3e4341a36dd0e95f725720e4bb1b754099086d7613b3bf6e2bae6fd5",
}
ATTESTATION = ISSUED_PINS[f"{DOCS}/WP-M4-02_MAPPING_ATTESTATION_R1_L-078.md"]
QUALIFICATION = ISSUED_PINS[f"{DOCS}/WP-M4-02_GQ02_QUALIFICATION_L-077.md"]
TOTAL_BYTES = 81952
# Approved synthetic source bytes (L-018 / L-073). Never modified here.
SOURCE_PINS = {
    "tests/fixtures/synthetic/invoice_pl/IV-01.content.json":
        "1302f028f0fca6467d082422ae2e7e13f390b2227548bc1017059da438e87b26",
    "tests/fixtures/synthetic/invoice_pl/IV-02.content.json":
        "ed36d27597a2413a7548333059bec2b68e958ee9860c0e087d9435e4e5d1f963",
    "tests/fixtures/synthetic/invoice_pl/PV-01.content.json":
        "f40e5d173f197f84f920a21594bd2815756b2a6229561cde8cb9fefb7538f6da",
}
FIXTURE_KEYS = {"shipment_line_mapping", "scope_review_evidence", "maker_review_authority",
                "link_recheck_authority", "o35_pair_coverage"}

# Each mutant weakens exactly one load-bearing guard in memory. The committed
# product is never changed and no weakened logic is ever committed.
NO_DISCLOSURE_AUDIT = (
    "services",
    "    record_applied(intent, AppliedDecision(event_id, member.revision, grant.policy_revision,\n",
    "    return result\n"
    "    record_applied(intent, AppliedDecision(event_id, member.revision, grant.policy_revision,\n",
)
NO_HOLD_CLEARANCE = (
    "recheck",
    "                reliance.require_recheck_clearance(\n",
    "                None and reliance.require_recheck_clearance(\n",
)
NO_SHARED_REFERENCE_GUARD = (
    "recheck",
    "    if disclose is not None and disclose.reference == execute.reference:\n"
    "        raise Denied\n"
    "    return member, link, profile, execute, disclose\n",
    "    return member, link, profile, execute, disclose\n",
)
NO_COVERAGE_RECEIPT = (
    "services",
    "                        effect_revision=1, payload=canonical_digest(1, fields))\n",
    "                        effect_revision=1, payload=canonical_digest(1, fields)) if False else None\n",
)
NO_PRIOR_RECEIPT = (
    "services",
    '    _projection_receipt(effect=run, actor_id=run.actor_id, membership_id=run.membership_id,\n'
    '                        membership_revision=run.membership_revision, operation=OPERATION, purpose=PURPOSE,\n'
    '                        resource_id=link.pk, resource_revision=link.revision, effect_revision=run.revision,\n'
    '                        payload=canonical_digest(schema, fields))\n'
    '    qualified = ("MATCHED", [])\n',
    '    None and _projection_receipt(effect=run, actor_id=run.actor_id, membership_id=run.membership_id,\n'
    '                        membership_revision=run.membership_revision, operation=OPERATION, purpose=PURPOSE,\n'
    '                        resource_id=link.pk, resource_revision=link.revision, effect_revision=run.revision,\n'
    '                        payload=canonical_digest(schema, fields))\n'
    '    qualified = ("MATCHED", [])\n',
)
NO_SUCCESSOR_LINEAGE = (
    "recheck",
    "            != (link.invoice_document_id, link.packing_document_id, link.packing_version_id)):\n",
    "            != (prior.invoice_document_id, prior.packing_document_id, prior.packing_version_id)):\n",
)
NO_SUCCESSOR_LINK_RECEIPT = (
    "recheck",
    "    comparison._exact_link_effect(link, coverage, profile)\n",
    "    None and comparison._exact_link_effect(link, coverage, profile)\n",
)
NO_GRANT_FIELD_SET = (
    "recheck",
    "            or type(grant.fields) is not frozenset or grant.fields != fields\n",
    "",
)
EXECUTE_ONLY_DISCLOSES = (
    "recheck",
    "                    return dict(authority.ACKNOWLEDGEMENT)\n",
    "                    return comparison.project(run)\n",
)
NO_VERSION_NUMBER = (
    "links",
    "    if ((version.fixture_id, version.digest, version.number, version.document.family)\n",
    "    if ((version.fixture_id, version.digest, number, version.document.family)\n",
)
NO_SEQUENCE_REQUALIFY = (
    "recheck",
    "            # immediately before the new effect.\n"
    "            requalify()\n",
    "            # immediately before the new effect.\n",
)
NO_SEQUENCE_CLEARANCE = (
    "recheck",
    "            # immediately before the new effect.\n"
    "            requalify()\n",
    "            # immediately before the new effect.\n"
    "            requalify_authority()\n",
)
REUSED_DISCLOSURE_AUDIT = (
    "services",
    "    event_id = uuid4()\n",
    "    if CommittedIntent.objects.filter(audit__resource_id=run.pk, audit__operation=operation).exists():\n"
    "        return result\n"
    "    event_id = uuid4()\n",
)
NO_SOURCE_RIGHTS = ("services", "    if rights.sources != sources:\n        raise Denied\n", "")
NO_DERIVATIVE_RIGHTS = (
    "services",
    "    if (rights.derivations, rights.prohibited) != (recheck_authority.DERIVATIONS, "
    "recheck_authority.PROHIBITED):\n        raise Denied\n",
    "",
)
NO_NESTED_REPRESENTATION = (
    "services",
    "    if (rights.representation != recheck_authority.REPRESENTATION\n            or grant.fields",
    "    if (grant.fields",
)
COUNT_ONLY_EVIDENCE = (
    "services",
    '        *_words(qualification), *_words({"encoding": _SNAPSHOT_ENCODING, "result": result}),\n',
    "        len(grant.fields),\n",
)
NO_DECISION_VALUE = (
    "services",
    "        if (type(decision.confirmed_value) is not type(candidate.normalized_value)\n"
    "                or decision.confirmed_value != candidate.normalized_value):\n"
    "            raise Denied\n",
    "",
)
# The first five approved checks are: prior O23 receipt, successor lineage,
# profile operation gate, O24 result field set and per-endpoint version number.
MUTANTS = (
    ("prior_o23_receipt_unchecked", NO_PRIOR_RECEIPT, "test_missing_original_comparison_receipt_denies"),
    ("successor_lineage_unchecked", NO_SUCCESSOR_LINEAGE,
     "test_prior_run_from_another_invoice_document_is_denied"),
    ("profile_operation_gate_removed", "permits", "test_wrong_profile_operation_is_denied_for_both_pairs"),
    ("grant_field_set_unchecked", NO_GRANT_FIELD_SET,
     "test_missing_or_revoked_execution_rights_deny_without_effect"),
    ("execute_only_discloses", EXECUTE_ONLY_DISCLOSES,
     "test_execute_only_recheck_returns_the_non_disclosing_acknowledgement"),
    ("version_number_unqualified", NO_VERSION_NUMBER,
     "test_endpoint_version_number_must_match_the_registered_pair"),
    ("disclosure_audit_not_committed", NO_DISCLOSURE_AUDIT,
     "test_disclosure_audit_is_committed_before_the_protected_result"),
    ("hold_clearance_removed", NO_HOLD_CLEARANCE, "test_held_and_unknown_o35_deny_the_recheck"),
    ("shared_grant_reference_allowed", NO_SHARED_REFERENCE_GUARD,
     "test_shared_reference_and_foreign_recipient_disclosure_deny"),
    ("coverage_receipt_unchecked", NO_COVERAGE_RECEIPT, "test_missing_committed_coverage_receipt_denies"),
    ("successor_link_receipt_unchecked", NO_SUCCESSOR_LINK_RECEIPT,
     "test_missing_successor_link_receipt_denies"),
    ("post_sequence_lock_requalification_removed", NO_SEQUENCE_REQUALIFY,
     "test_revocation_while_blocked_on_the_sequence_lock_is_requalified"),
    ("historical_reconstruction_skipped", "qualify_original_run",
     "test_missing_or_inconsistent_historical_custody_denies"),
    # Added for the advisory review corrections.
    ("previous_disclosure_audit_reused", REUSED_DISCLOSURE_AUDIT,
     "test_each_protected_o24_response_event_is_separately_audited"),
    ("source_disclosure_rights_unqualified", NO_SOURCE_RIGHTS,
     "test_missing_source_disclosure_rights_deny"),
    ("derivative_result_rights_unqualified", NO_DERIVATIVE_RIGHTS,
     "test_missing_derivative_result_right_denies"),
    ("nested_representation_unqualified", NO_NESTED_REPRESENTATION,
     "test_unauthorized_nested_representation_denies"),
    ("count_only_disclosure_evidence", COUNT_ONLY_EVIDENCE,
     "test_disclosure_evidence_is_reconstructable_from_qualified_facts"),
    ("post_sequence_lock_o35_removed", NO_SEQUENCE_CLEARANCE,
     "test_hold_expiring_during_the_sequence_lock_wait_denies"),
    ("committed_decision_value_unchecked", NO_DECISION_VALUE, "test_wrong_review_decision_value_denies"),
)


def verify(path, expected):
    raw = path.read_bytes()
    need(sha256(raw).hexdigest() == expected, f"Changed pinned bytes: {path}")
    return raw


def qualified_inputs():
    """Verify every approved artifact and issued record before any database use."""
    root = identity_runner.ROOT
    # The eight approved artifacts are the five fixtures, the inventory and
    # the two preserved drafts. The issued records are separate and are not
    # part of the qualified R2 byte total.
    total = sum(len(verify(HERE / name, digest)) for name, digest in ARTIFACT_PINS.items())
    total += sum(len(verify(root / name, digest)) for name, digest in DRAFT_PINS.items())
    need(total == TOTAL_BYTES, f"Approved R2 package is not {TOTAL_BYTES} raw bytes")
    issued = {name: len(verify(root / name, digest)) for name, digest in ISSUED_PINS.items()}
    docs = root / DOCS
    ledger = (docs / "APPROVAL_LEDGER.md").read_text(encoding="utf-8").splitlines()
    rows = {row.split(" | ")[0][2:]: row for row in ledger if row.startswith("| L-07")}
    need(all(key in rows for key in ("L-077", "L-078", "L-079")), "Missing WP-M4-02 ledger events")
    qualification = verify(docs / "WP-M4-02_GQ02_QUALIFICATION_L-077.md", QUALIFICATION).decode()
    attestation = verify(docs / "WP-M4-02_MAPPING_ATTESTATION_R1_L-078.md", ATTESTATION).decode()
    need(QUALIFICATION in rows["L-077"] and ATTESTATION in rows["L-078"],
         "Issued record hashes are not pinned in the Approval Ledger")
    need(all(digest in rows["L-077"] and digest in qualification for digest in ARTIFACT_PINS.values()),
         "L-077 does not pin every approved artifact")
    need("FOUNDER_MAPPING_ATTESTATION_APPROVED_FOR_SYNTHETIC_TEST_ONLY" in attestation
         and SCOPE in qualification and PACKAGE in attestation,
         "Issued records do not carry the Founder's scoped decision")
    # No circular hash dependency: neither issued record contains its own hash.
    need(QUALIFICATION not in qualification and ATTESTATION not in attestation,
         "An issued record contains its own hash")
    inventory = json.loads(verify(HERE / "fixture_inventory.json", ARTIFACT_PINS["fixture_inventory.json"]))
    need(inventory["package_ref"] == PACKAGE and inventory["requested_qualification"] == SCOPE,
         "Unbound WP-M4-02 fixture inventory")
    inputs = {}
    for row in inventory["fixtures"]:
        path, fixture_id, digest = (row[key] for key in ("path", "fixture_id", "sha256"))
        need(ARTIFACT_PINS.get(path) == digest, f"Inventory pin is not the approved pin: {path}")
        fixture = json.loads(verify(HERE / path, digest))
        need(fixture["fixture_id"] == fixture_id and fixture["requested_qualification"] == SCOPE
             and fixture["package_ref"] == PACKAGE, f"Unbound WP-M4-02 fixture: {path}")
        inputs[Path(path).stem] = fixture
    need(set(inputs) == FIXTURE_KEYS, "Unexpected WP-M4-02 fixture set")
    for pin in inventory["preserved_unchanged"]:
        verify(root / pin["path"], pin["sha256"])
    draft = inventory["draft_attestation"]
    need(DRAFT_PINS[draft["path"]] == draft["sha256"] and draft["sha256"] != ATTESTATION,
         "The preserved draft hash must never be the issued attestation hash")
    for path, digest in SOURCE_PINS.items():
        verify(root / path, digest)
    print(json.dumps({"image": IMAGE, "scope": SCOPE, "package": PACKAGE,
                      "artifact_sha256": ARTIFACT_PINS, "draft_sha256": DRAFT_PINS,
                      "issued_sha256": ISSUED_PINS, "approved_raw_bytes": total,
                      "issued_raw_bytes": issued,
                      "source_sha256": SOURCE_PINS}), flush=True)
    return inputs


def qualified_product():
    """The product must pin the issued attestation record, never the draft."""
    from globiq.capabilities.trade_execution.documents.staging import EXTRACTION_FIXTURES, SUCCESSORS
    from globiq.platform.authorization import link_authority, recheck_authority
    from globiq.platform.authorization import scope_review_authority as review

    need(SUCCESSORS == {"IV-02": "IV-01"}, "Unapproved synthetic successor lineage")
    need({"IV-01", "IV-02", "PV-01"} <= set(EXTRACTION_FIXTURES), "Missing approved intake scope")
    need(review.M402_ATTESTATION_DIGEST == ATTESTATION,
         "The product's M402 attestation digest is not the issued L-078 record hash")
    need(review.M402_ATTESTATION_DIGEST not in DRAFT_PINS.values(), "The product pins a draft hash")
    package = review.resolve_package(review.M402)
    need(package is not None and package.reference == PACKAGE, "M402 package is not registered")
    need(review.resolve_package("unregistered") is None, "Unregistered package references resolve")
    need(link_authority.profile_for(link_authority.M402_MAPPING) is None,
         "The shared M402 mapping reference resolves a profile ambiguously")
    original, successor = link_authority.M402_ORIGINAL, link_authority.M402_RECHECK
    need(original.permits("O23") and not original.permits("O24"), "Original pair permits O24")
    need(successor.permits("O24") and not successor.permits("O23"), "Successor pair permits O23")
    need((original.version_numbers, successor.version_numbers) == ((1, 1), (2, 1)),
         "Unapproved exact version numbers")
    need(recheck_authority.qualified_grant(None, None) is None
         and recheck_authority.qualified_disclosure(None, None) is None
         and recheck_authority.original_execution(None) is None,
         "Live O24 authority, disclosure facts or historical custody is commissioned in the product")
    print(json.dumps({"m402_attestation_digest": review.M402_ATTESTATION_DIGEST,
                      "pairs": {original.pair_ref: original.operations,
                                successor.pair_ref: successor.operations}}), flush=True)


def apply_mutant(stack, spec):
    from globiq.capabilities.trade_execution.comparison import recheck, services
    from globiq.capabilities.trade_execution.links import services as links
    from globiq.platform.authorization import link_authority

    if spec == "permits":
        stack.enter_context(patch.object(link_authority.LinkProfile, "permits",
                                         lambda self, operation: True))
        return
    if spec == "qualify_original_run":
        stack.enter_context(patch.object(services, "qualify_original_run", return_value=None))
        return
    target, old, new = spec
    module = {"recheck": recheck, "services": services, "links": links}[target]
    source = Path(module.__file__).read_text(encoding="utf-8")
    need(source.count(old) == 1, f"Mutant anchor is not unique in {target}")
    namespace = {"__name__": module.__name__, "__package__": module.__package__,
                 "__file__": module.__file__}
    exec(compile(source.replace(old, new), f"{module.__file__}::mutant", "exec"), namespace)
    for name, value in namespace.items():
        if callable(value) and getattr(value, "__module__", None) == module.__name__:
            stack.enter_context(patch.object(module, name, value))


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
    for sibling in ("wp_m3_02", "wp_m3_03", "wp_m3_05", "wp_m3_07"):
        sys.path.insert(0, str(POSTGRES_DIR / sibling))
    from globiq.platform.authorization import case_authority, document_authority, document_read_authority
    from globiq.platform.authorization import extraction_authority, provenance_authority
    from source_cases import seed
    from wp_m4_02.recheck_cases import RecheckCases, bind_people

    qualified_product()
    fixture_dir = identity_runner.ROOT / "tests/fixtures/synthetic/invoice_pl"
    for fixture_id in ("IV-01", "IV-02", "PV-01"):
        name = f"{fixture_id}.content.json"
        (root / name).write_bytes((fixture_dir / name).read_bytes())
        (root / name).chmod(0o400)
    root.chmod(0o500)

    names = sorted(name for name in vars(RecheckCases) if name.startswith("test_"))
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
        cluster.admin(
            "GRANT SELECT, INSERT ON proof.identity_scopereviewcoverage, "
            "proof.identity_scopereviewfielddecision, proof.identity_versionscopelink, "
            f"proof.identity_comparisonrun TO {RUNNER};",
            database=cluster.name,
        )
        switch(runtime, RUNNER, runtime_endpoint)
        RecheckCases.root, RecheckCases.fixture_dir, RecheckCases.cluster = root, fixture_dir, cluster
        RecheckCases.inputs = inputs

        def run_cases(tests, *, mutant=None):
            lookup = {test: mutant_keys[mutant] if mutant else test for test in tests}
            RecheckCases.fixtures = {test: fixtures[value] for test, value in lookup.items()}
            RecheckCases.people = {test: people[value] for test, value in lookup.items()}
            with ExitStack() as adapters:
                if mutant:
                    apply_mutant(adapters, next(m[1] for m in MUTANTS if m[0] == mutant))
                return unittest.TextTestRunner(verbosity=1 if mutant else 2).run(
                    unittest.TestSuite(RecheckCases(test) for test in tests)
                )

        result = run_cases(names)
        print(json.dumps({"classification": "M402", "tests": result.testsRun,
                          "failures": len(result.failures), "errors": len(result.errors),
                          "skips": len(result.skipped), "names": names}), flush=True)
        need(result.wasSuccessful() and not result.skipped and result.testsRun == len(names),
             "Mandatory WP-M4-02 case failed, skipped or did not run")

        killed = []
        for name, spec, test in MUTANTS:
            outcome = run_cases([test], mutant=name)
            # Only an assertion failure counts. An unrelated error never kills a mutant.
            dead = (outcome.testsRun == 1 and not outcome.skipped and bool(outcome.failures)
                    and not outcome.errors)
            detail = (outcome.failures or outcome.errors)
            first = detail[0][1].strip().splitlines()[-1][:300] if detail else None
            print(json.dumps({"mutant": name, "test": test, "killed": dead,
                              "failures": len(outcome.failures), "errors": len(outcome.errors),
                              "assertion": first}), flush=True)
            killed.append(dead)
        need(all(killed), "A WP-M4-02 mutant survived; the targeted guard is not proven")
        print(json.dumps({"mutants": len(MUTANTS), "killed": sum(killed)}), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    try:
        verify_environment(args.run_id)
        qualified_oracles()
        inputs = qualified_inputs()
        print(json.dumps({"python": sys.version.split()[0], "django": version("Django"),
                          "psycopg": version("psycopg"), "image": IMAGE}), flush=True)
    except (ProofError, OSError, ValueError, KeyError) as exc:
        print(f"Blocked WP-M4-02 inputs or environment: {exc}", flush=True)
        return 2

    def proof(cluster):
        with TemporaryDirectory(prefix="wp-m4-02-recheck-") as directory:
            root = Path(directory)
            try:
                exercise(cluster, root, inputs)
            finally:
                root.chmod(0o700)

    docker("pull", IMAGE, timeout=180)
    errors = lifecycle(args.run_id, proof)
    print(json.dumps({"wp": "WP-M4-02 O24", "cleanup_and_run_errors": errors}), flush=True)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
