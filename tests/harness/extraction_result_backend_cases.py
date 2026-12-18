"""Shared corpus for the Backend extraction_result/1 validator (WP-M5-03 S3b). Test-only, no authority.

One source of truth for two suites: the parity test (Backend validator against the S1 reference oracle) and the
in-memory mutation check. NOT_INDEPENDENT: every positive example is a projection of a hand-authored L-018
expectation. The contract is PROPOSED and NOT FROZEN until the AI owner agrees in writing.

Each case states, by hand, whether the Backend must accept it. The oracle's verdict is read live. They must agree unless
the case carries a DIFFERENCE: a deliberate Backend restriction (the oracle accepts, the Backend rejects).
"""

from copy import deepcopy
from dataclasses import dataclass, replace
import os
import sys

API_SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "apps", "api", "src")
if API_SRC not in sys.path:
    sys.path.append(API_SRC)

import extraction_interface_v1 as reference  # noqa: E402
import extraction_result_v1 as oracle  # noqa: E402
import test_extraction_result as base  # noqa: E402
from globiq.capabilities.trade_execution.documents import extraction_result as backend  # noqa: E402
from globiq.capabilities.trade_execution.documents import mock_extractor  # noqa: E402

Q3 = "Q3: the Backend stores plain non-negative integers only (strict converter)"
Q4 = "Q4: the Backend accepts only the evidence reason the database stores"
Q8 = "Q8: UNSUPPORTED_INPUT and PRODUCER_FAILURE are not storable until the AI owner decides"
PIPELINE = "pipeline: only the code-constant allow-list entry is accepted"
OTHER = "other-pipeline-v1"
LONG_DIGEST = "a" * 64


@dataclass(frozen=True)
class Case:
    name: str
    accept: bool
    build: object          # () -> (oracle Expected, message)
    difference: str = ""   # non-empty: the oracle accepts and the Backend rejects, on purpose


def cand(message, key):
    return next(c for c in message["field_candidates"] if c["field_key"] == key)


def edit(change, fixture="IV-01"):
    def build():
        expected, message = base.projected(fixture)
        result = change(message, expected)
        if type(result) is tuple:
            return result
        return (result if type(result) is oracle.Expected else expected), message
    return build


def _set(key, **changes):
    return edit(lambda m, e: cand(m, key).update(changes))


def _number(field, value):
    return edit(lambda m, e: cand(m, field).update(normalized_value=value))


def _evidence(**changes):
    return edit(lambda m, e: cand(m, "supplier_name")["evidence"].update(changes))


def _failed(code):
    return edit(lambda m, e: (e, base.failed(e, code)))


def _status(value):
    return edit(lambda m, e: m.update(processing_status=value))


def _message(value):
    return edit(lambda m, e: (e, value))


def _with_key(holder, key, value=True):
    def change(m, e):
        target = {"message": m, "candidate": cand(m, "quantity"),
                  "evidence": cand(m, "quantity")["evidence"]}[holder]
        target[key] = value
    return edit(change)


def _echo(key):
    def change(m, e):
        _, other = base.projected("IV-02")
        m[key] = other[key] if other[key] != m[key] else "x-other"
    return edit(change)


def _drop(key):
    return edit(lambda m, e: m.pop(key))


def _digest(value):
    def change(m, e):
        m["source_digest"] = value
        return replace(e, source_digest=value)
    return edit(change)


def _pipeline(value):
    def change(m, e):
        m["pipeline_version"] = value
        return replace(e, pipeline_version=value)
    return edit(change)


def _fields(change):
    def apply(m, e):
        m["field_candidates"] = change(deepcopy(m["field_candidates"]))
    return edit(apply)


def _swap(first, second):
    def change(fields):
        fields[0]["field_key"], fields[1]["field_key"] = first, second
        return fields
    return _fields(change)


def _raw_state(key, **changes):
    return edit(lambda m, e: cand(m, key).update(changes))


def _failed_with(**extra):
    def change(m, e):
        message = base.failed(e)
        message.update(deepcopy(extra))
        return e, message
    return edit(change)


def _packing():
    expected, message = base.projected_packing_list()
    return expected, message


def _positive_states():
    cases = []
    for state in ("AMBIGUOUS", "MISSING", "UNREADABLE", "UNAVAILABLE"):
        def change(m, e, state=state):
            target = cand(m, "quantity")
            target.update(value_state=state, normalized_value=None, uom=None,
                          raw_value=target["raw_value"] if state == "AMBIGUOUS" else None,
                          value_reason=oracle.UNREADABLE if state == "UNREADABLE" else "")
        cases.append(Case(f"legal_state_{state.lower()}", True, edit(change)))
    return cases


def _cases():
    cases = [
        Case("positive_iv01", True, edit(lambda m, e: None)),
        Case("positive_iv02", True, edit(lambda m, e: None, "IV-02")),
        Case("positive_partial_result_error", True, _failed("PARTIAL_RESULT")),
        *_positive_states(),
        Case("positive_numeric_zero_and_bound", True, edit(lambda m, e: (
            cand(m, "quantity").update(normalized_value="0"),
            cand(m, "total_value").update(normalized_value="1000000000000"))[0])),
        Case("positive_non_numeric_present_text", True, _set("supplier_name", raw_value="x" * 256,
                                                             normalized_value="y" * 256)),
        Case("positive_uom_bounded", True, _set("quantity", uom="u" * 32)),
        Case("positive_uom_null", True, _set("quantity", uom=None)),
        # Deliberate Backend restrictions: the oracle accepts, the Backend rejects.
        Case("q8_unsupported_input", False, _failed("UNSUPPORTED_INPUT"), Q8),
        Case("q8_producer_failure", False, _failed("PRODUCER_FAILURE"), Q8),
        Case("q4_reason_backend_cannot_bind_locator", False, _evidence(reason="BACKEND_CANNOT_BIND_LOCATOR"), Q4),
        Case("q4_reason_producer_has_no_location", False, _evidence(reason="PRODUCER_HAS_NO_LOCATION"), Q4),
        Case("q3_fraction_quantity", False, _number("quantity", "100.5"), Q3),
        Case("q3_fraction_zero_decimal_quantity", False, _number("quantity", "100.0"), Q3),
        Case("q3_fraction_six_decimals_quantity", False, _number("quantity", "100.000000"), Q3),
        Case("q3_fraction_total_value", False, _number("total_value", "2500.50"), Q3),
        Case("q3_fraction_net_weight", False, _number("net_weight", "1000.5"), Q3),
        Case("q3_fraction_gross_weight", False, _number("gross_weight", "1080.25"), Q3),
        Case("q3_negative_quantity", False, _number("quantity", "-1"), Q3),
        Case("q3_negative_zero_quantity", False, _number("quantity", "-0"), Q3),
        Case("q3_above_bound_thirteen_digits", False, _number("quantity", "1000000000001"), Q3),
        Case("q3_above_bound_eighteen_digits", False, _number("total_value", "999999999999999999"), Q3),
        Case("pipeline_not_allow_listed", False, _pipeline(OTHER), PIPELINE),
        # Rejected by both.
        Case("decimal_json_number_int", False, _number("quantity", 101)),
        Case("decimal_json_number_float", False, _number("quantity", 1.25)),
        Case("decimal_json_bool", False, _number("quantity", True)),
        Case("decimal_none_when_present", False, _number("quantity", None)),
        *[Case(f"decimal_text_{i}", False, _number("quantity", text)) for i, text in enumerate((
            "", " 100", "100 ", "+100", "1e2", "1E2", "1_0", "007", "00", "١٠٠", "nan", "inf", "100\n", "1,250", "-",
            "1.", ".5", "01", "1.2345678", "9" * 19, "0x10", "１００"))],
        *[Case(f"decimal_text_field_{field}", False, _number(field, "1.5e3")) for field in
          ("total_value", "net_weight", "gross_weight")],
        *[Case(f"decision_key_{key}_in_{holder}", False, _with_key(holder, key))
          for key in ("approved", "matched", "verified", "confidence", "score", "review_approved")
          for holder in ("message", "candidate", "evidence")],
        *[Case(f"producer_identity_key_{key}", False, edit(lambda m, e, key=key: m.update({key: PRODUCER_VALUE})))
          for key in ("producer", "producer_id", "grant", "organization_id", "tenant_id")],
        *[Case(f"evidence_{name}", False, _evidence(**changes)) for name, changes in (
            ("page", {"page": 1}), ("snippet", {"snippet": "x"}), ("box", {"bounding_box": [0, 0, 1, 1]}),
            ("available", {"status": "AVAILABLE"}), ("free_reason", {"reason": "BECAUSE_I_SAY_SO"}),
            ("null_reason", {"reason": None}), ("null_status", {"status": None}))],
        Case("evidence_missing", False, edit(lambda m, e: cand(m, "supplier_name").pop("evidence"))),
        Case("evidence_not_an_object", False, _set("supplier_name", evidence="UNAVAILABLE")),
        *[Case(f"echo_mismatch_{key}", False, _echo(key)) for key in (
            "attempt_id", "document_version_id", "source_digest", "family_profile_revision", "pipeline_version",
            "document_type", "contract_version")],
        *[Case(f"echo_missing_{key}", False, _drop(key)) for key in oracle.ECHO_KEYS],
        Case("digest_uppercase", False, _digest(LONG_DIGEST.upper())),
        Case("digest_mixed_case", False, _digest("aA" * 32)),
        Case("digest_63_characters", False, _digest("a" * 63)),
        Case("digest_65_characters", False, _digest("a" * 65)),
        Case("digest_trailing_newline", False, _digest(LONG_DIGEST + "\n")),
        Case("digest_not_hex", False, _digest("g" * 64)),
        Case("digest_empty", False, _digest("")),
        *[Case(f"partial_payload_{name}", False, _fields(change)) for name, change in (
            ("eleven", lambda f: f[:-1]), ("one", lambda f: f[:1]), ("none", lambda f: []),
            ("thirteen", lambda f: f + f[:1]))],
        Case("candidates_as_tuple", False, edit(lambda m, e: m.update(
            field_candidates=tuple(m["field_candidates"])))),
        Case("candidates_as_object", False, edit(lambda m, e: m.update(field_candidates={"supplier_name": {}}))),
        Case("partial_rides_inside_error", False, _failed_with(field_candidates=[{"field_key": "supplier_name"}])),
        Case("error_with_delivered_fields", False, edit(lambda m, e: (e, {
            **base.failed(e), "error": {"code": "PARTIAL_RESULT", "delivered_fields": ["supplier_name"]}}))),
        Case("result_carries_an_error", False, edit(lambda m, e: m.update(error={"code": "PARTIAL_RESULT"}))),
        Case("failed_without_error", False, edit(lambda m, e: (e, {
            key: value for key, value in base.failed(e).items() if key != "error"}))),
        Case("error_not_an_object", False, edit(lambda m, e: (e, {**base.failed(e), "error": "PARTIAL_RESULT"}))),
        *[Case(f"status_{name}", False, _status(value)) for name, value in (
            ("unknown", "UNKNOWN"), ("partial_upper", "PARTIAL"), ("partial_lower", "partial"), ("none", None),
            ("int", 1), ("list", ["COMPLETED"]), ("empty", ""))],
        Case("status_unknown_with_error_body", False, edit(lambda m, e: (e, {
            **base.failed(e), "processing_status": "UNKNOWN"}))),
        *[Case(f"error_code_{name}", False, _failed(code)) for name, code in (
            ("invalid_result", "INVALID_RESULT"), ("source_unavailable", "SOURCE_UNAVAILABLE"),
            ("lowercase", "partial_result"), ("empty", ""), ("none", None), ("list", ["PARTIAL_RESULT"]),
            ("padded", "PARTIAL_RESULT "))],
        *[Case(f"message_not_an_object_{i}", False, _message(value)) for i, value in enumerate(
            (None, [], "COMPLETED", 1))],
        Case("family_packing_list", False, _packing),
        Case("family_packing_list_in_message_only", False, edit(lambda m, e: m.update(document_type="PACKING_LIST"))),
        Case("not_applicable_invoice_field", False, _set("total_value", value_state="NOT_APPLICABLE", raw_value=None,
                                                         normalized_value=None, uom=None)),
        Case("not_applicable_non_numeric_field", False, _set("buyer_name", value_state="NOT_APPLICABLE",
                                                             raw_value=None, normalized_value=None, uom=None)),
        Case("state_guessed", False, _set("quantity", value_state="GUESSED", raw_value=None, normalized_value=None,
                                          uom=None)),
        Case("state_guessed_non_numeric", False, _set("supplier_name", value_state="GUESSED", raw_value=None,
                                                      normalized_value=None, uom=None)),
        Case("state_not_a_string", False, _set("supplier_name", value_state=["PRESENT"])),
        Case("state_missing_keeps_values", False, _set("quantity", value_state="MISSING")),
        Case("state_unavailable_keeps_values", False, _set("quantity", value_state="UNAVAILABLE")),
        Case("state_unreadable_without_reason", False, _set("quantity", value_state="UNREADABLE", raw_value=None,
                                                            normalized_value=None, uom=None)),
        Case("state_missing_with_normalized_only", False, _set("supplier_name", value_state="MISSING", raw_value=None,
                                                               normalized_value="5", uom=None)),
        Case("state_missing_with_uom_only", False, _set("supplier_name", value_state="MISSING", raw_value=None,
                                                        normalized_value=None, uom="kg")),
        Case("state_ambiguous_with_normalized", False, _set("supplier_name", value_state="AMBIGUOUS",
                                                            normalized_value="x", uom=None)),
        Case("state_ambiguous_with_uom", False, _set("supplier_name", value_state="AMBIGUOUS", normalized_value=None,
                                                     uom="kg")),
        Case("state_ambiguous_empty_raw", False, _set("supplier_name", value_state="AMBIGUOUS", raw_value="",
                                                      normalized_value=None, uom=None)),
        Case("state_missing_with_raw", False, _set("supplier_name", value_state="MISSING", normalized_value=None,
                                                   uom=None)),
        Case("present_null_raw", False, _set("quantity", raw_value=None)),
        Case("present_null_raw_non_numeric", False, _set("supplier_name", raw_value=None)),
        Case("present_empty_raw", False, _set("supplier_name", raw_value="")),
        Case("present_raw_too_long", False, _set("supplier_name", raw_value="x" * 257)),
        Case("present_raw_not_a_string", False, _set("supplier_name", raw_value=5)),
        Case("present_null_normalized_non_numeric", False, _set("supplier_name", normalized_value=None)),
        Case("present_empty_normalized_non_numeric", False, _set("supplier_name", normalized_value="")),
        Case("present_normalized_too_long", False, _set("supplier_name", normalized_value="y" * 257)),
        Case("present_normalized_json_number_non_numeric", False, _set("supplier_name", normalized_value=5)),
        Case("present_uom_too_long", False, _set("quantity", uom="u" * 33)),
        Case("present_uom_empty", False, _set("quantity", uom="")),
        Case("present_uom_not_a_string", False, _set("quantity", uom=5)),
        Case("reason_free_text", False, _set("quantity", value_reason="FREE_TEXT")),
        Case("reason_on_present_unreadable_text", False, _set("quantity", value_reason=oracle.UNREADABLE)),
        *[Case(f"field_order_{name}", False, _swap(first, second)) for name, first, second in (
            ("swapped", "buyer_name", "supplier_name"), ("duplicate", "supplier_name", "supplier_name"),
            ("unknown_key", "unsupported_field", "buyer_name"))],
        Case("candidate_extra_key", False, _set("quantity", extra=1)),
        Case("candidate_missing_key", False, edit(lambda m, e: cand(m, "quantity").pop("uom"))),
        Case("candidate_not_an_object", False, _fields(lambda f: ["supplier_name", *f[1:]])),
    ]
    return cases


PRODUCER_VALUE = "globiq.local.mock-syn-v1"
CASES = tuple(_cases())
assert len({case.name for case in CASES}) == len(CASES), "Duplicate corpus case name"


def backend_expected(expected, module=backend):
    return module.Expected(**vars(expected))


def oracle_accepts(case):
    expected, message = case.build()
    try:
        oracle.validate_message(expected, message)
    except oracle.InvalidResult:
        return False
    return True


def backend_accepts(module, case, *, synthetic=True):
    """True for accept, False for a clean rejection. Any other exception is a defect and propagates."""
    expected, message = case.build()
    try:
        module.validate(module.Expected(**vars(expected)), message, synthetic=synthetic)
    except module.InvalidResult:
        return False
    return True


# --- Checks beyond the corpus. Each takes a validator module (the real one, or a mutant) and raises on a defect. ---

def _must(condition, text):
    if not condition:
        raise AssertionError(text)


def _rejects(module, call, *args, **kwargs):
    try:
        call(*args, **kwargs)
    except module.InvalidResult:
        return
    raise AssertionError("Expected an InvalidResult rejection")


def check_corpus_case(case):
    def check(module):
        _must(backend_accepts(module, case) is case.accept, f"{case.name}: wrong Backend verdict")
    return check


def check_converter(module):
    for text, value in (("0", 0), ("1", 1), ("100", 100), ("2450", 2450), ("1000000000000", 10**12)):
        result = module.to_stored_integer(text)
        _must(type(result) is int and result == value, f"converter: {text!r}")
    for bad in ("", " 1", "1 ", "01", "00", "-0", "-1", "+1", "1.0", "1.", ".5", "1e3", "1E3", "1_0", "١٠٠", "１００",
                "nan", "inf", "0x1", "1000000000001", "9999999999999", "99999999999999999999", "1\n", "\n1", "1\u00a0",
                "9" * 5000):
        _rejects(module, module.to_stored_integer, bad)
    for bad in (100, 1.5, True, None, b"100", ["1"], 10**12):
        _rejects(module, module.to_stored_integer, bad)


def check_converter_bound_is_exact(module):
    _must(module.to_stored_integer("1000000000000") == 10**12, "bound is inclusive")
    _rejects(module, module.to_stored_integer, "1000000000001")


def check_allow_list(module):
    _must(module.allowed_pipelines(True) == frozenset({mock_extractor.PIPELINE}), "allow-list entry")
    for flag in (False, None, 1, "True", 0, "ci-synthetic", (), [True]):
        _must(module.allowed_pipelines(flag) == frozenset(), f"allow-list effective for {flag!r}")
    _must(module.pipeline_for(module.PRODUCER, synthetic=True) == mock_extractor.PIPELINE, "producer binding")
    for producer in (module.PRODUCER.upper(), module.PRODUCER + " ", " " + module.PRODUCER, "", "x", None, 5,
                     [module.PRODUCER], b"globiq.local.mock-syn-v1"):
        _must(module.pipeline_for(producer, synthetic=True) is None, f"producer {producer!r} must not bind")
    for flag in (False, None, 1, "True"):
        _must(module.pipeline_for(module.PRODUCER, synthetic=flag) is None, f"producer bound for {flag!r}")
    _must(set(module.ALLOWED_PRODUCERS) == {"globiq.local.mock-syn-v1"}, "exactly one producer entry")


def check_synthetic_gate_in_validate(module):
    expected, message = base.projected("IV-01")
    for flag in (False, None, 1, "True"):
        _rejects(module, module.validate, backend_expected(expected, module), message, synthetic=flag)
    module.validate(backend_expected(expected, module), message, synthetic=True)


def check_expected_is_the_backends_own_type(module):
    expected, message = base.projected("IV-01")
    for wrong in (None, expected, vars(expected), "x"):
        _rejects(module, module.validate, wrong, message, synthetic=True)
    _rejects(module, module.validate, replace(backend_expected(expected, module), pipeline_version=["mock-syn-v1"]),
             message, synthetic=True)
    bytes_digest = replace(backend_expected(expected, module), source_digest=b"a" * 64)
    _rejects(module, module.validate, bytes_digest, {**message, "source_digest": b"a" * 64}, synthetic=True)


def check_converted_result_is_the_stored_form(module):
    for fixture in ("IV-01", "IV-02"):
        expected, message = base.projected(fixture)
        scope, _ = base.expected_for(fixture)
        old = reference.fixture_result(scope, *reference.load_pair(fixture))
        result = module.validate(backend_expected(expected, module), message, synthetic=True)
        _must(type(result) is module.ValidatedResult, "result type")
        _must(result.processing_status == "COMPLETED" and result.error_code == "", "status and error code")
        _must((result.attempt_id, result.document_version_id, result.source_digest, result.document_type,
               result.family_profile_revision, result.pipeline_version) ==
              (expected.attempt_id, expected.document_version_id, expected.source_digest, expected.document_type,
               expected.family_profile_revision, expected.pipeline_version), "echo carried into the result")
        _must(type(result.candidates) is tuple and len(result.candidates) == 12, "twelve candidates")
        for stored, wire in zip(result.candidates, old["field_candidates"]):
            _must(type(stored) is mock_extractor.Candidate, "candidate type")
            _must((stored.field_key, stored.value_state, stored.raw_value, stored.uom, stored.value_reason) ==
                  (wire["field_key"], wire["value_state"], wire["raw_value"], wire["uom"], wire["value_reason"]),
                  f"{fixture} {wire['field_key']}: fields")
            _must(stored.normalized_value == wire["normalized_value"]
                  and type(stored.normalized_value) is type(wire["normalized_value"]),
                  f"{fixture} {wire['field_key']}: stored form differs from the Backend's own representation")
            _must((stored.evidence_status, stored.evidence_reason) == ("UNAVAILABLE", mock_extractor.EVIDENCE_REASON),
                  "evidence")
        mock_extractor.validate_result(result.candidates, expected.document_type)


def check_partial_result_shape(module):
    expected, _ = base.projected("IV-01")
    result = module.validate(backend_expected(expected, module), base.failed(expected, "PARTIAL_RESULT"), synthetic=True)
    _must((result.processing_status, result.candidates, result.error_code) == ("FAILED", (), "PARTIAL_RESULT"),
          "PARTIAL_RESULT shape")
    try:
        result.error_code = "x"
    except AttributeError:
        pass
    else:
        raise AssertionError("ValidatedResult is not frozen")


def _relaxed_decision_scan(module, holder_name, constant, key):
    expected, message = base.projected("IV-01")
    # Every candidate carries the key, so the relaxed closed key set accepts all twelve and only the scan can reject.
    for holder in ([message] if holder_name == "message" else message["field_candidates"]):
        holder[key] = True
    original = getattr(module, constant)
    setattr(module, constant, (*original, key) if holder_name == "message" else original | {key})
    try:
        _rejects(module, module.validate, backend_expected(expected, module), message, synthetic=True)
    finally:
        setattr(module, constant, original)


def check_decision_scan_rejects_alone(module):
    for key in ("approved", "matched", "verified", "confidence"):
        _relaxed_decision_scan(module, "message", "ECHO_KEYS", key)
        _relaxed_decision_scan(module, "candidate", "CANDIDATE_KEYS", key)


def check_constants_match_the_oracle_and_the_mock(module):
    _must(module.CONTRACT_VERSION == oracle.CONTRACT_VERSION, "contract version")
    _must(module.ECHO_KEYS == oracle.ECHO_KEYS, "echo keys")
    _must(module.CANDIDATE_KEYS == oracle.CANDIDATE_KEYS, "candidate keys")
    _must(module.FAMILY_FIELDS == oracle.FAMILY_FIELDS, "family fields")
    _must(module.NOT_APPLICABLE_FIELDS == oracle.NOT_APPLICABLE_FIELDS, "not-applicable fields")
    _must(module.STATES == frozenset(oracle.STATES), "value states")
    _must(module.STATUSES == oracle.STATUSES, "statuses")
    _must(module.NUMERIC_FIELDS == oracle.NUMERIC_FIELDS, "numeric fields")
    _must(module.FORBIDDEN_KEY.pattern == oracle.FORBIDDEN_KEY.pattern
          and module.FORBIDDEN_KEY.flags == oracle.FORBIDDEN_KEY.flags, "decision-key stems")
    _must(module.UNREADABLE_REASON == oracle.UNREADABLE and module.EVIDENCE_REASON == oracle.EVIDENCE_REASONS[0],
          "reasons")
    _must(module.STORABLE_ERROR_CODES == ("PARTIAL_RESULT",) and set(module.STORABLE_ERROR_CODES) <= set(
        oracle.ERROR_CODES), "storable error codes")
    _must(module.DIGEST.pattern == "[0-9a-f]{64}", "digest pattern")
    _expected, message = base.projected("IV-01")
    _must(module.ALLOWED_PRODUCERS == {"globiq.local.mock-syn-v1": message["pipeline_version"]},
          "allow-list pins the harness fixture pipeline")


def check_recheck_rejects_a_forged_result(module):
    expected, message = base.projected("IV-01")
    wire = backend_expected(expected, module)
    result = module.validate(wire, message, synthetic=True)
    _must(module.recheck(wire, result, synthetic=True) == result, "recheck keeps a validated result")
    failed = module.validate(wire, base.failed(expected), synthetic=True)
    _must(module.recheck(wire, failed, synthetic=True) == failed, "recheck keeps a validated error")
    items = list(result.candidates)
    at = next(i for i, item in enumerate(items) if item.field_key == "quantity")

    def with_candidate(**changes):
        return replace(result, candidates=tuple(replace(item, **changes) if i == at else item
                                                for i, item in enumerate(items)))

    forged = (
        with_candidate(normalized_value=100.0), with_candidate(normalized_value="100.5"),
        with_candidate(normalized_value="100"), with_candidate(normalized_value=True),
        with_candidate(normalized_value=-1), with_candidate(normalized_value=10**12 + 1),
        with_candidate(evidence_reason="BACKEND_CANNOT_BIND_LOCATOR"), with_candidate(evidence_status="AVAILABLE"),
        with_candidate(value_state="GUESSED"), with_candidate(field_key="buyer_name"),
        replace(result, candidates=result.candidates[:-1]), replace(result, candidates=list(result.candidates)),
        replace(result, candidates=({},) * 12), replace(result, error_code="PARTIAL_RESULT"),
        replace(result, attempt_id="not-the-attempt"), replace(result, source_digest=result.source_digest.upper()),
        replace(result, pipeline_version="other-pipeline-v1"), replace(result, processing_status="UNKNOWN"),
        replace(failed, error_code="UNSUPPORTED_INPUT"), replace(failed, candidates=result.candidates),
    )
    for item in forged:
        _rejects(module, module.recheck, wire, item, synthetic=True)
    for wrong in (None, message, vars(result), "x"):
        _rejects(module, module.recheck, wire, wrong, synthetic=True)
    _rejects(module, module.recheck, wire, result, synthetic=False)


EXTRA_CHECKS = (
    check_converter, check_converter_bound_is_exact, check_allow_list, check_synthetic_gate_in_validate,
    check_expected_is_the_backends_own_type, check_converted_result_is_the_stored_form, check_partial_result_shape,
    check_decision_scan_rejects_alone, check_constants_match_the_oracle_and_the_mock,
    check_recheck_rejects_a_forged_result,
)
CHECKS = (*[(f"case:{case.name}", check_corpus_case(case)) for case in CASES],
          *[(f"check:{fn.__name__}", fn) for fn in EXTRA_CHECKS])


def failing(module):
    """The names of every check that does not hold for this validator module."""
    failed = []
    for name, check in CHECKS:
        try:
            check(module)
        except Exception:  # a crash is a defect too: a mutant must not turn a rejection into a different exception
            failed.append(name)
    return failed
