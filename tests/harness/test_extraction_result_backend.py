"""Parity of the Backend extraction_result/1 validator with the S1 reference oracle (WP-M5-03 S3b).

REFERENCE ONLY: it runs the pure validator in apps/api against the test oracle on one shared corpus. It exercises no
database, no command path and no producer, and it is not a product pass. NOT_INDEPENDENT: positive examples are
projections of hand-authored L-018 expectations. The contract is PROPOSED and NOT FROZEN.

Every case gets the same accept/reject decision from both validators, except the declared Backend restrictions
(Q3 numerics, Q4 evidence reason, Q8 error codes, the pipeline allow-list). A declared difference must still differ,
so a stale entry cannot hide drift. One generated test per case: no subTest.
"""

import ast
import unittest

import extraction_result_backend_cases as shared
from reporting import p0

BACKEND = shared.backend
ORACLE = shared.oracle


class BackendParity(unittest.TestCase):
    def test_corpus_is_large_and_every_difference_is_a_known_restriction(self):
        self.assertGreaterEqual(len(shared.CASES), 150)
        self.assertEqual({case.difference for case in shared.CASES if case.difference},
                         {shared.Q3, shared.Q4, shared.Q8, shared.PIPELINE})

    def test_the_real_validator_passes_every_shared_check(self):
        self.assertEqual(shared.failing(BACKEND), [])

    def test_validator_imports_only_the_standard_library_and_the_mock(self):
        tree = ast.parse(open(BACKEND.__file__, encoding="utf-8").read())
        modules = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                modules.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                modules.add(("." * node.level) + (node.module or ""))
                modules.update(("." * node.level) + alias.name for alias in node.names if node.level)
        self.assertEqual(modules, {"dataclasses", "re", ".", ".mock_extractor"})

    def test_the_validator_has_no_framework_state(self):
        self.assertFalse(any(name == "django" or name.startswith("django.") for name in __import__("sys").modules))

    @p0
    def test_neg_a_hand_built_validated_result_proves_nothing_about_validation(self):
        # The type is a plain frozen dataclass: its constructor validates nothing, so a consumer must re-check it.
        forged = BACKEND.ValidatedResult("x", "x", "x", "x", "x", "x", "COMPLETED", (), "")
        self.assertEqual(forged.processing_status, "COMPLETED")
        self.assertEqual(forged.candidates, ())


def _parity(case):
    def test(self):
        oracle = shared.oracle_accepts(case)
        backend = shared.backend_accepts(BACKEND, case)
        self.assertEqual(backend, case.accept, f"{case.name}: Backend verdict")
        self.assertEqual(oracle, case.accept, f"{case.name}: the oracle disagrees without a declared difference")
    return test


def _declared_difference(case):
    def test(self):
        self.assertTrue(shared.oracle_accepts(case), f"{case.name}: the oracle no longer accepts it (stale entry)")
        self.assertFalse(shared.backend_accepts(BACKEND, case), f"{case.name}: the Backend accepted a restricted input")
        self.assertTrue(case.difference)
    return test


def _unsynthetic(case):
    def test(self):
        self.assertTrue(shared.backend_accepts(BACKEND, case, synthetic=True))
        self.assertFalse(shared.backend_accepts(BACKEND, case, synthetic=False),
                         "the pipeline allow-list must be empty outside the CI-synthetic environment")
    return test


for _case in shared.CASES:
    if _case.difference:
        _test = p0(_declared_difference(_case))
        setattr(BackendParity, f"test_neg_declared_difference_{_case.name}", _test)
    elif _case.accept:
        setattr(BackendParity, f"test_parity_accept_{_case.name}", _parity(_case))
    else:
        setattr(BackendParity, f"test_neg_parity_reject_{_case.name}", p0(_parity(_case)))

for _name in ("positive_iv01", "positive_iv02", "positive_partial_result_error"):
    _case = next(case for case in shared.CASES if case.name == _name)
    setattr(BackendParity, f"test_neg_environment_gate_{_name}", p0(_unsynthetic(_case)))

for _fn in shared.EXTRA_CHECKS:
    def _make(fn):
        def test(self):
            fn(BACKEND)
        return test
    _label = _fn.__name__.removeprefix("check_")
    _test = _make(_fn)
    if _label in ("recheck_rejects_a_forged_result", "converter", "converter_bound_is_exact", "allow_list", "synthetic_gate_in_validate",
                  "expected_is_the_backends_own_type", "decision_scan_rejects_alone"):
        setattr(BackendParity, f"test_neg_{_label}", p0(_test))
    else:
        setattr(BackendParity, f"test_{_label}", _test)


if __name__ == "__main__":
    unittest.main()
