"""Offline product-component tests using only the exact WP-M5-05 GQ-02 fixtures."""

import ast
import builtins
from contextlib import ExitStack
from dataclasses import dataclass
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import socket
import sqlite3
import sys
import unittest
from unittest.mock import patch

from globiq.capabilities.sourcing import catalog_validation as validator


ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "tests/fixtures/synthetic/wp_m5_05"
PACKAGE = "wp-m5-05-manual-release-v1"
PINS = {
    "manifest.json": (744, "76bb06f07fdff98e561ca68b1b9ab87a94ac247b174d4770f9a4a72986a21e2d"),
    "cards.json": (889, "1bb16ab2ee9e1b98afff74a59b90f94b2f9b576d60f11e080b189e5c47425176"),
    "fixture_inventory.json": (1749, "d705553d1d22cbac6b50cfb7ddbf9801e40ca9a1293ed6916927e910f7d4758b"),
}
BASE_PIN = PINS["manifest.json"][1]
PASS, FAIL, NA = "PASS", "FAIL", "NOT_ASSESSED"
GOOD = (PASS, PASS, PASS, None)
EARLY_STRUCTURE = (NA, FAIL, NA)
ARTIFACT_STRUCTURE = (PASS, FAIL, NA)
INTEGRITY = (FAIL, NA, NA)
SEMANTICS = (PASS, PASS, FAIL)


def frozen_files():
    data = {}
    for name, pin in PINS.items():
        raw = (FIXTURES / name).read_bytes()
        if (len(raw), sha256(raw).hexdigest()) != pin or b"\r" in raw or raw.startswith(b"\xef\xbb\xbf"):
            raise AssertionError(f"Exact qualified fixture mismatch: {name}")
        data[name] = raw
    return data


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")


def outcomes(result):
    return result.integrity, result.structure, result.semantics, result.reason


@dataclass(frozen=True)
class Variant:
    identity: str
    transformation: str
    requirement: str
    manifest: bytes
    artifacts: dict
    expected_pin: str
    expected_release: str
    expected: tuple
    pin_kind: str

    def validate(self):
        return validator.validate_catalog(self.manifest, self.artifacts, self.expected_pin, self.expected_release)


def variants(frozen):
    manifest, cards = frozen["manifest.json"], frozen["cards.json"]
    cases = {}

    def add(identity, note, stage, reason=None, *, m=manifest, a=None, pin="variant",
            release=PACKAGE, source):
        supplied = BASE_PIN if pin == "original" else sha256(m).hexdigest()
        if pin == "wrong":
            supplied = "0" * 64
        mapping = {"cards.json": cards} if a is None else a
        cases[identity] = Variant(identity, note, source, m, mapping, supplied, release,
                                  (*stage, reason), pin)

    def change(raw, path, value):
        parsed = json.loads(raw)
        obj = parsed
        for key in path[:-1]:
            obj = obj[key]
        if value is DELETE:
            del obj[path[-1]]
        else:
            obj[path[-1]] = value
        return encode(parsed)

    def bind_cards(raw):
        parsed = json.loads(manifest)
        parsed["artifacts"][0].update(byte_count=len(raw), sha256=sha256(raw).hexdigest())
        return encode(parsed)

    def manifest_case(identity, path, value, stage, reason, source="AR-11"):
        location = ".".join(map(str, path))
        note = f"delete manifest {location}" if value is DELETE else f"manifest {location} = {value!r}"
        add(identity, note, stage, reason, m=change(manifest, path, value), source=source)

    def cards_case(identity, path, value, stage, reason, source="AR-11"):
        location = ".".join(map(str, path))
        note = f"delete cards {location}" if value is DELETE else f"cards {location} = {value!r}"
        raw = change(cards, path, value)
        add(identity, note + "; rebind manifest", stage, reason, m=bind_cards(raw),
            a={"cards.json": raw}, source=source)

    tampered = cards.replace(b"Paper", b"Papor", 1)
    add("I01", "zero expected manifest SHA-256", INTEGRITY, "manifest_digest_mismatch", pin="wrong", source="AR-04")
    add("I02", "manifest dataset_version v1 to v2", INTEGRITY, "manifest_digest_mismatch", pin="original",
        m=manifest.replace(b'"dataset_version": "manual-fixture-v1"', b'"dataset_version": "manual-fixture-v2"'),
        source="AR-04")
    add("I03", "cards Paper to Papor, same length", INTEGRITY, "artifact_digest_mismatch",
        a={"cards.json": tampered}, pin="original", source="AR-04")
    add("I04", "cards Paper to Papor and rebind manifest", INTEGRITY, "manifest_digest_mismatch",
        m=bind_cards(tampered), a={"cards.json": tampered}, pin="original", source="AR-04")
    manifest_case("I05", ("artifacts", 0, "byte_count"), len(cards) + 1, INTEGRITY, "artifact_size_mismatch", "AR-04")
    add("I06", "remove cards.json", INTEGRITY, "artifact_membership", a={}, pin="original", source="AR-03")
    add("I07", "add extra.json with exact cards bytes", INTEGRITY, "artifact_membership",
        a={"cards.json": cards, "extra.json": cards}, pin="original", source="AR-03")
    manifest_case("I08", ("artifacts", 0, "name"), "other.json", EARLY_STRUCTURE, "artifact_name", "AR-03")
    manifest_case("I09", ("artifacts", 0, "name"), "../cards.json", EARLY_STRUCTURE, "artifact_name", "AR-03")
    add("I10", "replace supplied artifact identifier with ../cards.json", INTEGRITY, "artifact_membership",
        a={"../cards.json": cards}, pin="original", source="AR-03")

    for identity, description, raw, reason in (
        ("P01", "replace manifest opening byte with FF", b"\xff" + manifest[1:], "invalid_utf8"),
        ("P02", "prepend UTF-8 BOM to manifest", b"\xef\xbb\xbf" + manifest, "bom"),
        ("P03", "remove final manifest closing brace", manifest[:-2] + b"\n", "invalid_json"),
        ("P04", "insert duplicate root is_synthetic", manifest.replace(b"{", b'{"is_synthetic":true,', 1), "duplicate_key"),
        ("P05", "insert duplicate nested provenance origin", manifest.replace(b'"provenance": {',
          b'"provenance": {"origin":"FIRST_PARTY_FICTIONAL_TEST_SCENARIO",', 1), "duplicate_key"),
    ):
        add(identity, description, EARLY_STRUCTURE, reason, m=raw, source="AR-10")
    for identity, token, reason in (
        ("P06", b"NaN", "non_finite_number"), ("P07", b"Infinity", "non_finite_number"),
        ("P08", b"-Infinity", "non_finite_number"), ("P09", b"1e999", "unsupported_number"),
        ("P10", b"889.0", "unsupported_number"),
    ):
        add(identity, f"manifest byte_count token {token.decode()}", EARLY_STRUCTURE, reason,
            m=manifest.replace(b'"byte_count": 889', b'"byte_count": ' + token, 1), source="AR-10")
    for identity, length, stage, reason in (
        ("P11", 4096, GOOD[:3], None), ("P12", 4097, INTEGRITY, "manifest_byte_limit"),
    ):
        add(identity, f"pad manifest with trailing ASCII spaces to {length} bytes", stage, reason,
            m=manifest.ljust(length, b" "), source="AR-10")
    for identity, length, stage, reason in (
        ("P13", 8192, GOOD[:3], None), ("P14", 8193, INTEGRITY, "artifact_byte_limit"),
    ):
        raw = cards.ljust(length, b" ")
        add(identity, f"pad cards with trailing ASCII spaces to {length} bytes; rebind manifest",
            stage, reason, m=bind_cards(raw), a={"cards.json": raw}, source="AR-10")
    for identity, arrays, reason in (("P15", 7, "object_fields"), ("P16", 8, "nesting_limit")):
        raw = b'{"probe":' + b"[" * arrays + b"0" + b"]" * arrays + b"," + manifest[1:]
        add(identity, f"insert manifest probe with {arrays} nested arrays (root included in depth)",
            EARLY_STRUCTURE, reason, m=raw, source="AR-10")
    cards_case("P17", ("products", 0, "product_name"), 'Fictional "' + "[" * 12 + "\\" + "]" * 12,
               GOOD[:3], None, "AR-10")
    for number, key in enumerate(("suppliers", "products", "associations"), start=18):
        for offset, count in enumerate((8, 9)):
            duplicate = {"suppliers": "duplicate_supplier", "products": "duplicate_product",
                         "associations": "duplicate_association"}
            raw = change(cards, (key,), json.loads(cards)[key] * count)
            add(f"P{number + offset * 3:02}", f"repeat original {key} entry to count {count}; rebind manifest",
                SEMANTICS if count == 8 else ARTIFACT_STRUCTURE,
                duplicate[key] if count == 8 else "collection_limit", m=bind_cards(raw),
                a={"cards.json": raw}, source="AR-10")

    for identity, value, reason in (
        ("S01", "889", "field_type"), ("S02", True, "field_type"), ("S03", 0, "declared_byte_count"),
        ("S04", -1, "declared_byte_count"), ("S05", DELETE, "object_fields"),
    ):
        manifest_case(identity, ("artifacts", 0, "byte_count"), value, EARLY_STRUCTURE, reason, "AR-10")
    manifest_case("S06", ("fixture_schema_version",), "2", EARLY_STRUCTURE, "fixture_schema_version")
    manifest_case("S07", ("unexpected",), True, EARLY_STRUCTURE, "object_fields")
    cards_case("S08", ("suppliers", 0, "is_synthetic"), "true", ARTIFACT_STRUCTURE, "field_type")

    add("R01", "change independently expected release identity to wp-m5-05-manual-release-v2", SEMANTICS,
        "manifest_release_identity", release="wp-m5-05-manual-release-v2", pin="original", source="AR-09")
    cards_case("R02", ("catalog_release_id",), "wp-m5-05-manual-release-v2", SEMANTICS, "artifact_release_identity", "AR-09")
    cards_case("R03", ("associations", 0, "catalog_release_id"), "wp-m5-05-manual-release-v2", SEMANTICS,
               "association_release_identity", "AR-09")
    for identity, key, reason in (("R04", "suppliers", "duplicate_supplier"), ("R05", "products", "duplicate_product")):
        raw = change(cards, (key,), json.loads(cards)[key] * 2)
        add(identity, f"duplicate original {key} entry; rebind manifest", SEMANTICS, reason, m=bind_cards(raw),
            a={"cards.json": raw}, source="AR-11")
    cards_case("R06", ("associations", 0, "synthetic_supplier_id"), "syn-supplier-m505-missing", SEMANTICS, "supplier_reference")
    cards_case("R07", ("associations", 0, "synthetic_product_id"), "syn-product-m505-missing", SEMANTICS, "product_reference")

    cards_case("F01", ("suppliers", 0, "fictional_label"), DELETE, ARTIFACT_STRUCTURE, "object_fields", "S4-I23")
    cards_case("F02", ("suppliers", 0, "fictional_label"), "", SEMANTICS, "fictional_label", "S4-I23")
    cards_case("F03", ("products", 0, "is_synthetic"), False, SEMANTICS, "synthetic_flag", "S4-I23")
    cards_case("F04", ("suppliers", 0, "verified_supplier"), True, SEMANTICS, "verified_supplier", "S4-I23")
    cards_case("F05", ("suppliers", 0, "offer_price"), 1, ARTIFACT_STRUCTURE, "object_fields", "S4-I23")
    manifest_case("F06", ("provenance", "external_trade_observations"), True, SEMANTICS, "external_trade_observations", "S4-I24")
    manifest_case("F07", ("provenance", "publisher_records_used"), True, SEMANTICS, "publisher_records_used", "S4-I24")
    manifest_case("F08", ("provenance", "origin"), "EXTERNAL", SEMANTICS, "provenance_origin", "S4-I24")
    manifest_case("F09", ("provenance", "trade_derivation_status"), "PERFORMED", SEMANTICS, "trade_derivation", "S6-T051")
    manifest_case("F10", ("intended_use",), "PUBLICATION", SEMANTICS, "intended_use")
    cards_case("F11", ("products", 0, "goods_origin_country"), "NZ", SEMANTICS, "goods_origin", "S4-I24")
    cards_case("F12", ("suppliers", 0, "supplier_market"), "NZ", SEMANTICS, "supplier_geography", "S4-I24")
    manifest_case("F13", ("source_rights_status",), "QUALIFIED", EARLY_STRUCTURE, "object_fields", "AR-01")
    return cases


DELETE = object()


def variant_register(cases):
    lines = [
        "| ID | Transformation | Manifest bytes / SHA-256 | Supplied manifest pin | Artifact mapping bytes / SHA-256 | Expected (I/S/M; reason) | Basis |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for case in cases.values():
        manifest_pin = sha256(case.manifest).hexdigest()
        mapping = ", ".join(f"{name}: {len(raw)} / `{sha256(raw).hexdigest()}`"
                            for name, raw in case.artifacts.items()) or "empty"
        supplied = f"{case.pin_kind.upper()} / same as raw manifest" if case.pin_kind == "variant" else (
            f"{case.pin_kind.upper()} / `{case.expected_pin}`")
        value = "/".join(case.expected[:3]) + (f"; `{case.expected[3]}`" if case.expected[3] else "")
        lines.append(f"| {case.identity} | {case.transformation} | {len(case.manifest)} / `{manifest_pin}` "
                     f"| {supplied} | {mapping} | {value} | {case.requirement} |")
    return "\n".join(lines)


class CatalogValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frozen = frozen_files()
        cls.cases = variants(cls.frozen)
        evidence = (ROOT / "evidence/product-runtime/wp-m5-05-first-party-catalog-validation.md").read_text(
            encoding="utf-8")
        if variant_register(cls.cases) not in evidence:
            raise AssertionError("Concrete variant register differs from the checked-in evidence")

    def positive(self):
        return self.frozen["manifest.json"], {"cards.json": self.frozen["cards.json"]}, BASE_PIN, PACKAGE

    def assert_authority_unassessed(self, result):
        self.assertEqual((result.source_rights, result.producer_authority, result.publication_eligibility),
                         (NA, NA, NA))

    def test_qualified_raw_bytes_and_review_bindings(self):
        inventory = json.loads(self.frozen["fixture_inventory.json"])
        manifest = json.loads(self.frozen["manifest.json"])
        self.assertEqual((inventory["package_id"], inventory["revision"], inventory["qualification_status"]),
                         (PACKAGE, 1, "PENDING"))
        self.assertEqual({a["name"]: (a["byte_count"], a["sha256"]) for a in inventory["artifacts"]},
                         {name: PINS[name] for name in ("manifest.json", "cards.json")})
        self.assertEqual(manifest["artifacts"], [{
            "name": "cards.json", "byte_count": PINS["cards.json"][0], "sha256": PINS["cards.json"][1],
        }])
        self.assertEqual(manifest["catalog_release_id"], PACKAGE)
        print("Exact qualified raw fixtures and inventory bindings verified", flush=True)

    def test_positive_deterministic_and_input_bytes_unchanged(self):
        args = self.positive()
        before = dict(args[1])
        result = validator.validate_catalog(*args)
        self.assertEqual(outcomes(result), GOOD)
        self.assert_authority_unassessed(result)
        self.assertEqual(validator.validate_catalog(*args), result)
        self.assertEqual(args[1], before)
        self.assertIs(args[1]["cards.json"], self.frozen["cards.json"])

    def check_case(self, case):
        result = case.validate()
        self.assertEqual(outcomes(result), case.expected, f"{case.identity}: {case.expected[3]}")
        self.assert_authority_unassessed(result)

    def test_registered_variants_reach_their_targeted_guards(self):
        for case in self.cases.values():
            with self.subTest(case=case.identity):
                self.check_case(case)
        print(f"Registered targeted variants: {len(self.cases)}", flush=True)

    def test_offline_purity_during_real_invocation(self):
        source = Path(validator.__file__).read_text(encoding="utf-8")
        imports = {name.name for node in ast.walk(ast.parse(source)) if isinstance(node, ast.Import)
                   for name in node.names}
        imports |= {node.module for node in ast.walk(ast.parse(source)) if isinstance(node, ast.ImportFrom)}
        self.assertEqual(imports, {"dataclasses", "hashlib", "json", "re"})
        args = self.positive()
        targets = ((builtins, "open"), (io, "open"), (os, "open"), (os, "listdir"),
                   (socket, "socket"), (socket, "create_connection"), (sqlite3, "connect"))
        with ExitStack() as stack:
            stack.enter_context(patch.dict(sys.modules, {"django": None, "psycopg": None}))
            for module, attribute in targets:
                stack.enter_context(patch.object(module, attribute, side_effect=AssertionError(attribute)))
            result = validator.validate_catalog(*args)
            invalid = self.cases["I03"].validate()
        self.assertEqual(outcomes(result), GOOD)
        self.assertEqual(outcomes(invalid), self.cases["I03"].expected)
        self.assert_authority_unassessed(result)
        self.assert_authority_unassessed(invalid)
        print("Purity guards passed: file open, directory listing, socket construction/connection, SQLite connect; "
              "Django and psycopg imports blocked during invocation", flush=True)

    def kill_mutant(self, identity, target, variant):
        case = self.cases[variant]
        self.check_case(case)
        original = getattr(validator, target)
        with patch.object(validator, target, return_value=None):
            self.assertEqual(outcomes(case.validate()), GOOD)
            with self.assertRaisesRegex(AssertionError, f"{case.identity}: {case.expected[3]}"):
                self.check_case(case)
        self.assertIs(getattr(validator, target), original)
        self.check_case(case)
        self.assertEqual(outcomes(validator.validate_catalog(*self.positive())), GOOD)
        print(f"{identity} KILLED by {variant}: {case.expected[3]}; original restored", flush=True)

    def test_m01_artifact_digest_comparison(self):
        self.kill_mutant("M01", "_verify_artifact_digest", "I03")

    def test_m02_same_release_association(self):
        self.kill_mutant("M02", "_verify_association_release", "R03")

    def test_m03_false_provenance(self):
        self.kill_mutant("M03", "_verify_derivation", "F09")


if __name__ == "__main__" and sys.argv[1:] == ["--variant-register"]:
    print(variant_register(variants(frozen_files())))
