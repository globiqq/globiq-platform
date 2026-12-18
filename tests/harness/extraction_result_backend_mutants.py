"""In-memory mutation check for the Backend extraction_result/1 validator (WP-M5-03 S3b). Test-only, no authority.

Each mutant is an exact source-text patch of apps/api/.../extraction_result.py, executed in memory. The file on disk is
never changed. A patch whose anchor is not unique fails loudly, so reformatting a patched line breaks its mutant rather
than silently weakening the check. Run `python tests/harness/extraction_result_backend_mutants.py` for the table.
"""

import sys
import types

import extraction_result_backend_cases as cases

BACKEND = cases.backend
SOURCE_PATH = BACKEND.__file__
EQ_FLOAT = ("Equivalent: the pattern limits the text to 13 ASCII digits, which a float holds exactly, so int(float(x)) "
            "equals int(x) for every accepted text")
EQ_DIGITS = ("Equivalent: a 14-digit text is at least 10**13, which the value bound rejects, so the wider pattern "
             "changes no verdict")


def _drop(old):
    return ((old, ""),)


def _swap(old, new):
    return ((old, new),)


ECHO_KEYS = ("contract_version", "attempt_id", "document_version_id", "source_digest", "document_type",
             "family_profile_revision", "pipeline_version")

# (name, rule, edits as (exact old text, new text) pairs, reason the mutant is equivalent or "")
MUTANTS = (
    ("allow_list_gate_removed_from_validate", "pipeline allow-list in validate",
     _swap("            or expected.pipeline_version not in allowed_pipelines(synthetic)):", "            ):"), ""),
    ("allow_list_effective_in_every_environment", "allow-list only in CI-synthetic",
     _swap("    if synthetic is not True:\n        return frozenset()", "    if False:\n        return frozenset()"), ""),
    ("allow_list_gate_accepts_truthy", "allow-list gate is exactly True",
     _swap("    if synthetic is not True:\n        return frozenset()", "    if not synthetic:\n        return frozenset()"), ""),
    ("producer_binding_ignores_environment", "producer binding only in CI-synthetic",
     _swap("if synthetic is not True or type(producer) is not str:", "if type(producer) is not str:"), ""),
    ("producer_binding_type_check_removed", "producer must be a string",
     _swap("if synthetic is not True or type(producer) is not str:", "if synthetic is not True:"), ""),
    ("producer_binding_strips_whitespace", "producer matched exactly",
     _swap("return ALLOWED_PRODUCERS.get(producer)", "return ALLOWED_PRODUCERS.get(producer.strip())"), ""),
    ("producer_binding_folds_case", "producer matched exactly",
     _swap("return ALLOWED_PRODUCERS.get(producer)", "return ALLOWED_PRODUCERS.get(producer.casefold())"), ""),
    ("allow_list_gains_a_second_producer", "exactly one allow-list entry",
     _swap("ALLOWED_PRODUCERS = {PRODUCER: mock_extractor.PIPELINE}",
           'ALLOWED_PRODUCERS = {PRODUCER: mock_extractor.PIPELINE, "other": "other-pipeline-v1"}'), ""),
    ("expected_type_check_removed", "expected record is the Backend's own type",
     _swap("type(expected) is not Expected or ", ""), ""),
    ("expected_pipeline_type_check_removed", "pipeline must be a string",
     _swap("or type(expected.pipeline_version) is not str\n", "\n"), ""),
    ("message_type_check_removed", "message is an object", _swap("if type(message) is not dict:", "if False:"), ""),
    ("decision_scan_removed", "decision-key scan",
     _swap("if any(FORBIDDEN_KEY.search(key) for key in _walk_keys(message) if type(key) is str):", "if False:"), ""),
    ("decision_scan_not_recursive", "decision-key scan reaches nested keys",
     _swap("            yield key\n            yield from _walk_keys(value)\n", "            yield key\n"), ""),
    ("decision_scan_skips_lists", "decision-key scan reaches keys inside lists",
     _swap("    elif type(node) is list:", "    elif False:"), ""),
    ("closed_message_keys_removed", "closed key set of the message",
     _swap("if message.keys() != {*ECHO_KEYS, body}:", "if False:"), ""),
    ("family_check_removed", "only the specified family",
     _swap("if expected.document_type not in FAMILY_FIELDS:", "if False:"), ""),
    ("packing_list_family_enabled", "only the specified family",
     _swap('FAMILY_FIELDS = {"COMMERCIAL_INVOICE": mock_extractor.FIELD_KEYS}',
           'FAMILY_FIELDS = {"COMMERCIAL_INVOICE": mock_extractor.FIELD_KEYS, "PACKING_LIST": mock_extractor.FIELD_KEYS}'),
     ""),
    ("status_check_removed", "status is COMPLETED or FAILED", _swap("if status not in STATUSES:", "if False:"), ""),
    ("unknown_status_allowed", "UNKNOWN is never a producer claim",
     _swap('STATUSES = ("COMPLETED", "FAILED")', 'STATUSES = ("COMPLETED", "FAILED", "UNKNOWN")'), ""),
    ("echo_comparison_removed", "echo equals the Backend's record",
     _swap("any(message[key] != echo[key] for key in echo) or ", ""), ""),
    *[(f"echo_{key}_not_compared", f"echo {key} equals the Backend's record",
       _swap("for key in echo)", f'for key in echo if key != "{key}")'), "") for key in ECHO_KEYS],
    ("digest_accepts_uppercase", "digest is lowercase hex",
     _swap('DIGEST = re.compile(r"[0-9a-f]{64}")', 'DIGEST = re.compile(r"[0-9a-fA-F]{64}")'), ""),
    ("digest_accepts_63_characters", "digest is 64 characters",
     _swap('DIGEST = re.compile(r"[0-9a-f]{64}")', 'DIGEST = re.compile(r"[0-9a-f]{63,64}")'), ""),
    ("digest_prefix_match", "digest matches in full",
     _swap('DIGEST.fullmatch(message["source_digest"]) is None', 'DIGEST.match(message["source_digest"]) is None'), ""),
    ("digest_type_check_removed", "digest is a string",
     _swap(' or type(message["source_digest"]) is not str', ""), ""),
    ("error_type_check_removed", "error is an object", _swap("if type(error) is not dict or ", "if "), ""),
    ("error_payload_allowed", "error carries exactly one key", _swap(' or error.keys() != {"code"}', ""), ""),
    ("error_code_check_removed", "error code is on the storable list",
     _swap(' or error["code"] not in STORABLE_ERROR_CODES:', ":"), ""),
    ("unsupported_codes_storable", "UNSUPPORTED_INPUT and PRODUCER_FAILURE rejected",
     _swap('STORABLE_ERROR_CODES = ("PARTIAL_RESULT",)',
           'STORABLE_ERROR_CODES = ("PARTIAL_RESULT", "UNSUPPORTED_INPUT", "PRODUCER_FAILURE")'), ""),
    ("error_code_dropped_from_result", "the error code is carried", _swap('error_code=error["code"])', 'error_code="")'), ""),
    ("candidate_count_unchecked", "exactly twelve candidates", _swap(" or len(candidates) != len(keys):", ":"), ""),
    ("candidates_type_unchecked", "candidates is a list", _swap("type(candidates) is not list or ", ""), ""),
    ("candidate_type_unchecked", "candidate is an object", _swap("if type(candidate) is not dict or ", "if "), ""),
    ("candidate_keys_open", "closed key set of a candidate", _swap(" or candidate.keys() != CANDIDATE_KEYS", ""), ""),
    ("candidate_order_unchecked", "candidate order", _swap(' or candidate["field_key"] != key:', ":"), ""),
    ("state_set_unchecked", "value state is one of six", _swap("or state not in STATES or ", "or "), ""),
    ("state_type_unchecked", "state is a string", _swap("type(state) is not str or state not in STATES", "state not in STATES"), ""),
    ("not_applicable_allowed_for_invoice", "NOT_APPLICABLE illegal for an invoice",
     _swap(' or (state == "NOT_APPLICABLE") != excluded:', ":"), ""),
    ("evidence_type_unchecked", "evidence is an object", _swap("if (type(evidence) is not dict or ", "if ("), ""),
    ("evidence_keys_open", "evidence has exactly status and reason",
     _swap(' or evidence.keys() != {"status", "reason"}', ""), ""),
    ("evidence_status_unchecked", "evidence is UNAVAILABLE", _swap(' or evidence["status"] != "UNAVAILABLE"', ""), ""),
    ("evidence_reason_unchecked", "only the stored evidence reason",
     _swap(' or evidence["reason"] != EVIDENCE_REASON):', "):"), ""),
    ("evidence_reasons_widened", "only the stored evidence reason",
     _swap('evidence["reason"] != EVIDENCE_REASON', 'evidence["reason"] not in (EVIDENCE_REASON, '
           '"BACKEND_CANNOT_BIND_LOCATOR", "PRODUCER_HAS_NO_LOCATION")'), ""),
    ("present_raw_unchecked", "present raw value is bounded text", _swap("if not _text(raw, 256) or not _text(value, 256)", "if not _text(value, 256)"), ""),
    ("present_normalized_unchecked", "present normalized value is bounded text",
     _swap("if not _text(raw, 256) or not _text(value, 256)", "if not _text(raw, 256)"), ""),
    ("present_uom_unchecked", "present uom is bounded text or null",
     _swap(" or (unit is not None and not _text(unit, 32)):", ":"), ""),
    ("uom_bound_removed", "uom is at most 32 characters", _swap("not _text(unit, 32)", "not _text(unit, 10**9)"), ""),
    ("text_bound_removed", "text length bound", _swap("0 < len(value) <= limit", "0 < len(value)"), ""),
    ("text_empty_allowed", "text is non-empty", _swap("0 < len(value) <= limit", "0 <= len(value) <= limit"), ""),
    ("text_type_unchecked", "text is a string", _swap("return type(value) is str and 0 < len(value)", "return 0 < len(value)"), ""),
    ("numeric_converter_skipped", "numeric fields use the strict converter",
     _swap("        if key in NUMERIC_FIELDS:", "        if False:"), ""),
    ("numeric_converter_only_for_quantity", "all four numeric fields use the strict converter",
     _swap("        if key in NUMERIC_FIELDS:", '        if key == "quantity":'), ""),
    ("absent_state_value_unchecked", "absent states carry no normalized value",
     _swap("elif (value is not None or unit is not None", "elif (unit is not None"), ""),
    ("absent_state_unit_unchecked", "absent states carry no unit",
     _swap("elif (value is not None or unit is not None", "elif (value is not None"), ""),
    ("raw_allowed_in_any_state", "only AMBIGUOUS keeps a raw value",
     _swap('(state != "AMBIGUOUS" or not _text(raw, 256))', "not _text(raw, 256)"), ""),
    ("ambiguous_raw_unbounded", "AMBIGUOUS raw value is bounded text",
     _swap('(state != "AMBIGUOUS" or not _text(raw, 256))', '(state != "AMBIGUOUS")'), ""),
    ("value_reason_unchecked", "value reason is consistent with the state",
     _swap('if candidate["value_reason"] != (UNREADABLE_REASON if state == "UNREADABLE" else ""):', "if False:"), ""),
    ("unreadable_reason_not_required", "UNREADABLE carries its reason",
     _swap('(UNREADABLE_REASON if state == "UNREADABLE" else "")', '""'), ""),
    ("candidate_unit_dropped", "the stored candidate keeps its unit",
     _swap('Candidate(key, state, raw, value, unit, candidate["value_reason"])',
           'Candidate(key, state, raw, value, None, candidate["value_reason"])'), ""),
    ("converter_type_check_removed", "converter accepts only strings",
     _swap("if type(text) is not str or INTEGER.fullmatch(text) is None:", "if INTEGER.fullmatch(text) is None:"), ""),
    ("converter_accepts_leading_zeros", "converter rejects leading zeros",
     _swap('INTEGER = re.compile(r"0|[1-9][0-9]{0,12}")', 'INTEGER = re.compile(r"[0-9]{1,13}")'), ""),
    ("converter_accepts_a_sign", "converter rejects signs",
     _swap('INTEGER = re.compile(r"0|[1-9][0-9]{0,12}")', 'INTEGER = re.compile(r"[+-]?(0|[1-9][0-9]{0,12})")'), ""),
    ("converter_accepts_a_fraction", "converter rejects fractions",
     _swap('INTEGER = re.compile(r"0|[1-9][0-9]{0,12}")', 'INTEGER = re.compile(r"(0|[1-9][0-9]{0,12})(\\.[0-9]+)?")'), ""),
    ("converter_accepts_an_exponent", "converter rejects exponents",
     _swap('INTEGER = re.compile(r"0|[1-9][0-9]{0,12}")', 'INTEGER = re.compile(r"(0|[1-9][0-9]{0,12})([eE][0-9]+)?")'), ""),
    ("converter_digit_cap_removed", "converter caps the text length",
     _swap('INTEGER = re.compile(r"0|[1-9][0-9]{0,12}")', 'INTEGER = re.compile(r"0|[1-9][0-9]*")'), ""),
    ("converter_prefix_match", "converter matches the whole text", _swap("INTEGER.fullmatch(text)", "INTEGER.match(text)"), ""),
    ("converter_bound_removed", "converter bound", _swap("    if value > MAX_STORED_INTEGER:", "    if False:"), ""),
    ("converter_bound_exclusive", "converter bound is inclusive", _swap("if value > MAX_STORED_INTEGER:", "if value >= MAX_STORED_INTEGER:"), ""),
    ("converter_bound_raised", "converter bound is 10**12", _swap("MAX_STORED_INTEGER = 10**12", "MAX_STORED_INTEGER = 10**13"), ""),
    ("recheck_type_check_removed", "recheck accepts only a ValidatedResult",
     _swap("if (type(result) is not ValidatedResult or type(result.candidates)", "if (type(result.candidates)"), ""),
    ("recheck_candidate_type_unchecked", "recheck accepts only stored candidates",
     _swap("\n            or any(type(candidate) is not mock_extractor.Candidate for candidate in result.candidates)):", "):"),
     ""),
    ("recheck_equality_dropped", "recheck returns only what validation produces", _swap("if fresh != result:", "if False:"), ""),
    ("recheck_integer_not_written_as_text", "recheck writes numerics back as decimal strings",
     _swap("        value = str(value)\n", "        value = value\n"), ""),
    ("recheck_ignores_the_environment", "recheck keeps the CI-synthetic gate",
     _swap("fresh = validate(expected, message, synthetic=synthetic)", "fresh = validate(expected, message, synthetic=True)"), ""),
    ("converter_goes_through_float", "converter never builds a float", _swap("value = int(text)", "value = int(float(text))"), EQ_FLOAT),
    ("converter_pattern_allows_14_digits", "converter caps the text length",
     _swap('INTEGER = re.compile(r"0|[1-9][0-9]{0,12}")', 'INTEGER = re.compile(r"0|[1-9][0-9]{0,13}")'), EQ_DIGITS),
)
assert len({mutant[0] for mutant in MUTANTS}) == len(MUTANTS), "Duplicate mutant name"


def load(edits, label="mutant"):
    patched = open(SOURCE_PATH, encoding="utf-8").read()
    for old, new in edits:
        assert patched.count(old) == 1, f"Mutant anchor is not unique: {old!r}"
        patched = patched.replace(old, new)
    name = f"{BACKEND.__name__}_{label}"
    module = types.ModuleType(name)
    module.__dict__.update(__package__=BACKEND.__package__, __file__=SOURCE_PATH)
    sys.modules[name] = module
    try:
        exec(compile(patched, f"{SOURCE_PATH}::{label}", "exec"), module.__dict__)
    finally:
        del sys.modules[name]
    return module


def trial(mutant):
    """The checks that fail for one mutant."""
    return cases.failing(load(mutant[2], mutant[0]))


def main():
    control = cases.failing(load(()))
    assert not control, f"The unmodified validator failed its own checks: {control}"
    print(f"| # | Rule | Mutation | Failing checks (first of N) | Result |\n|---|---|---|---|---|")
    survivors = []
    for number, mutant in enumerate(MUTANTS, 1):
        name, rule, edits, equivalent = mutant
        failed = trial(mutant)
        if equivalent:
            result = "equivalent (no check can differ)" if not failed else "STALE EQUIVALENT"
        else:
            result = "killed" if failed else "SURVIVED"
        if result in ("SURVIVED", "STALE EQUIVALENT"):
            survivors.append(name)
        first = f"{failed[0]} (of {len(failed)})" if failed else "none"
        print(f"| {number} | {rule} | `{name}` | {first} | {result} |")
    print(f"\n{len(MUTANTS)} mutants: {sum(1 for m in MUTANTS if not m[3])} to kill, "
          f"{sum(1 for m in MUTANTS if m[3])} declared equivalent; survivors: {survivors or 'none'}")
    return 1 if survivors else 0


if __name__ == "__main__":
    sys.exit(main())
