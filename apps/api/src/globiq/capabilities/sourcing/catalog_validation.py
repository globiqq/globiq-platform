"""Pure validation of the separately qualified first-party catalog fixture envelope."""

from dataclasses import dataclass
from hashlib import sha256
import json
import re


MAX_MANIFEST_BYTES = 4096
MAX_ARTIFACT_BYTES = 8192
MAX_DEPTH = 8
MAX_RECORDS = 8
ARTIFACT = "cards.json"
PASS, FAIL, NOT_ASSESSED = "PASS", "FAIL", "NOT_ASSESSED"

_IDENTIFIER = re.compile(r"[a-z0-9][a-z0-9-]{0,79}")
_DIGEST = re.compile(r"[0-9a-f]{64}")


@dataclass(frozen=True)
class ValidationResult:
    integrity: str = NOT_ASSESSED
    structure: str = NOT_ASSESSED
    semantics: str = NOT_ASSESSED
    source_rights: str = NOT_ASSESSED
    producer_authority: str = NOT_ASSESSED
    publication_eligibility: str = NOT_ASSESSED
    reason: str | None = None


class _Invalid(ValueError):
    """A stable rejection code without untrusted payload data."""


def _require(condition, code):
    if not condition:
        raise _Invalid(code)


def _depth_guard(text):
    depth = 0
    in_string = False
    escaped = False
    for char in text:
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
        elif char == '"':
            in_string = True
        elif char in "[{":
            depth += 1
            _require(depth <= MAX_DEPTH, "nesting_limit")
        elif char in "]}":
            depth -= 1
            _require(depth >= 0, "invalid_json")


def _unique_object(pairs):
    obj = {}
    for key, value in pairs:
        _require(key not in obj, "duplicate_key")
        obj[key] = value
    return obj


def _reject_constant(_value):
    raise _Invalid("non_finite_number")


def _reject_float(_value):
    # This envelope has one integer field and admits no decimal/exponent forms.
    # Reject the token before conversion, including overflowing exponents.
    raise _Invalid("unsupported_number")


def _parse_int(token):
    # Only byte counts are integers in this envelope.
    _require(len(token) <= 10, "unsupported_number")
    return int(token)


def _decode(raw):
    _require(not raw.startswith(b"\xef\xbb\xbf"), "bom")
    try:
        text = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        raise _Invalid("invalid_utf8") from None
    _depth_guard(text)
    try:
        return json.loads(text, object_pairs_hook=_unique_object, parse_int=_parse_int,
                          parse_constant=_reject_constant, parse_float=_reject_float)
    except json.JSONDecodeError:
        raise _Invalid("invalid_json") from None


def _matches(value, pattern):
    return type(value) is str and pattern.fullmatch(value) is not None


def _fields(value, **expected):
    _require(type(value) is dict and value.keys() == expected.keys(), "object_fields")
    for key, expected_type in expected.items():
        allowed_types = expected_type if isinstance(expected_type, tuple) else (expected_type,)
        _require(type(value[key]) in allowed_types, "field_type")


def _check_manifest(manifest):
    _fields(manifest, artifacts=list, catalog_release_id=str, dataset_kind=str,
            dataset_version=str, derivation_method_version=str, fixture_schema_version=str,
            intended_use=str, is_synthetic=bool, provenance=dict)
    _require(manifest["fixture_schema_version"] == "1", "fixture_schema_version")
    _require(len(manifest["artifacts"]) == 1, "artifact_count")
    entry = manifest["artifacts"][0]
    _fields(entry, name=str, byte_count=int, sha256=str)
    _require(entry["name"] == ARTIFACT, "artifact_name")
    _require(0 < entry["byte_count"] <= MAX_ARTIFACT_BYTES, "declared_byte_count")
    _require(_matches(entry["sha256"], _DIGEST), "declared_artifact_digest")
    _fields(manifest["provenance"], authorship=str, external_trade_observations=bool,
            origin=str, publisher_records_used=bool, trade_derivation_status=str)
    return entry


def _collection(items):
    _require(1 <= len(items) <= MAX_RECORDS, "collection_limit")
    return items


def _check_cards(cards):
    _fields(cards, associations=list, catalog_release_id=str, products=list, suppliers=list)
    for item in _collection(cards["suppliers"]):
        _fields(item, fictional_label=str, is_synthetic=bool, supplier_location_country=str,
                supplier_market=str, synthetic_supplier_id=str, synthetic_supplier_name=str,
                verified_supplier=bool)
    for item in _collection(cards["products"]):
        _fields(item, fictional_label=str, goods_origin_country=(str, type(None)),
                is_synthetic=bool, origin_data_status=str, product_name=str, synthetic_product_id=str)
    for item in _collection(cards["associations"]):
        _fields(item, catalog_release_id=str, synthetic_product_id=str, synthetic_supplier_id=str)


def _verify_artifact(raw, entry):
    _require(len(raw) == entry["byte_count"], "artifact_size_mismatch")
    _verify_artifact_digest(raw, entry)


def _verify_artifact_digest(raw, entry):
    _require(sha256(raw).hexdigest() == entry["sha256"], "artifact_digest_mismatch")


def _check_manifest_claims(manifest):
    _require(manifest["dataset_kind"] == "MANUALLY_AUTHORED_SYNTHETIC_FIXTURE"
             and manifest["dataset_version"] == manifest["derivation_method_version"] == "manual-fixture-v1",
             "manual_fixture_version")
    _require(manifest["is_synthetic"], "synthetic_flag")
    _require(manifest["intended_use"] == "OFFLINE_CATALOG_VALIDATION_TEST_ONLY", "intended_use")
    provenance = manifest["provenance"]
    _require(provenance["origin"] == "FIRST_PARTY_FICTIONAL_TEST_SCENARIO"
             and provenance["authorship"] == "CODEX_AI_ASSISTED_CANDIDATE", "provenance_origin")
    _require(not provenance["external_trade_observations"], "external_trade_observations")
    _require(not provenance["publisher_records_used"], "publisher_records_used")
    _verify_derivation(provenance)


def _verify_derivation(provenance):
    _require(provenance["trade_derivation_status"] == "NOT_PERFORMED", "trade_derivation")


def _verify_association_release(item, expected_release_identity):
    _require(item["catalog_release_id"] == expected_release_identity, "association_release_identity")


def _item_identities(items, id_key, name_key, prefix, duplicate_code):
    identities = set()
    for item in items:
        identity = item[id_key]
        _require(_matches(identity, _IDENTIFIER) and identity.startswith(prefix), "synthetic_identity")
        _require(identity not in identities, duplicate_code)
        identities.add(identity)
        _require(item["is_synthetic"], "synthetic_flag")
        _require(item["fictional_label"] == "DEMO / FICTIONAL"
                 and item[name_key].startswith("Fictional ")
                 and 10 < len(item[name_key]) <= 120, "fictional_label")
    return identities


def _check_claims(manifest, cards, expected_release_identity):
    _require(manifest["catalog_release_id"] == expected_release_identity, "manifest_release_identity")
    _require(cards["catalog_release_id"] == expected_release_identity, "artifact_release_identity")
    _check_manifest_claims(manifest)
    suppliers = _item_identities(cards["suppliers"], "synthetic_supplier_id", "synthetic_supplier_name",
                                "syn-supplier-", "duplicate_supplier")
    products = _item_identities(cards["products"], "synthetic_product_id", "product_name",
                               "syn-product-", "duplicate_product")
    for item in cards["suppliers"]:
        _require(not item["verified_supplier"], "verified_supplier")
        country, market = item["supplier_location_country"], item["supplier_market"]
        _require(_matches(market, _IDENTIFIER) and market.startswith("syn-market-")
                 and re.fullmatch(r"[A-Z]{2}", country) is not None, "supplier_geography")
    for item in cards["products"]:
        _require(item["goods_origin_country"] is None and item["origin_data_status"] == "UNKNOWN",
                 "goods_origin")
    associations = set()
    for item in cards["associations"]:
        _verify_association_release(item, expected_release_identity)
        supplier, product = item["synthetic_supplier_id"], item["synthetic_product_id"]
        _require(supplier in suppliers, "supplier_reference")
        _require(product in products, "product_reference")
        _require((supplier, product) not in associations, "duplicate_association")
        associations.add((supplier, product))


def validate_catalog(manifest_bytes, artifacts, expected_manifest_sha256, expected_release_identity):
    """Check bounded raw input against trusted caller pins. Assess no authority."""
    try:
        _require(type(manifest_bytes) is bytes and 0 < len(manifest_bytes) <= MAX_MANIFEST_BYTES,
                 "manifest_byte_limit")
        _require(type(artifacts) is dict and artifacts.keys() == {ARTIFACT}, "artifact_membership")
        raw_cards = artifacts[ARTIFACT]
        _require(type(raw_cards) is bytes and 0 < len(raw_cards) <= MAX_ARTIFACT_BYTES,
                 "artifact_byte_limit")
        _require(_matches(expected_manifest_sha256, _DIGEST)
                 and sha256(manifest_bytes).hexdigest() == expected_manifest_sha256,
                 "manifest_digest_mismatch")
        _require(_matches(expected_release_identity, _IDENTIFIER), "expected_release_identity")
    except _Invalid as exc:
        return ValidationResult(integrity=FAIL, reason=str(exc))

    try:
        manifest = _decode(manifest_bytes)
        entry = _check_manifest(manifest)
    except _Invalid as exc:
        return ValidationResult(structure=FAIL, reason=str(exc))

    try:
        _verify_artifact(raw_cards, entry)
    except _Invalid as exc:
        return ValidationResult(integrity=FAIL, reason=str(exc))

    try:
        cards = _decode(raw_cards)
        _check_cards(cards)
    except _Invalid as exc:
        return ValidationResult(integrity=PASS, structure=FAIL, reason=str(exc))

    try:
        _check_claims(manifest, cards, expected_release_identity)
    except _Invalid as exc:
        return ValidationResult(integrity=PASS, structure=PASS, semantics=FAIL, reason=str(exc))
    return ValidationResult(integrity=PASS, structure=PASS, semantics=PASS)
