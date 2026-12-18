"""In-memory mutation check of the Backend extraction_result/1 validator (WP-M5-03 S3b).

REFERENCE ONLY. Each mutant is an exact source-text patch applied in memory; the file on disk never changes. For every
mutant the unmutated validator must first pass every shared check (the positive control), then at least one check must
fail. An equivalent mutant is declared with a reason and must still change no verdict, so a stale declaration fails.
One generated test per mutant: no subTest.
"""

import unittest

import extraction_result_backend_cases as shared
import extraction_result_backend_mutants as mutants
from reporting import p0


class BackendMutants(unittest.TestCase):
    def test_every_anchor_is_unique_and_the_control_passes(self):
        self.assertEqual(shared.failing(mutants.load(())), [])
        for name, _rule, edits, _equivalent in mutants.MUTANTS:
            source = open(mutants.SOURCE_PATH, encoding="utf-8").read()
            for old, _new in edits:
                self.assertEqual(source.count(old), 1, f"{name}: anchor is not unique")

    def test_there_are_mutants_for_every_rule_family(self):
        rules = " ".join(rule for _name, rule, _edits, _equivalent in mutants.MUTANTS)
        for family in ("recheck", "allow-list", "decision-key", "echo", "digest", "error", "candidate", "evidence",
                       "converter", "NOT_APPLICABLE", "UNREADABLE", "twelve"):
            self.assertIn(family, rules)


def _mutant_test(mutant):
    def test(self):
        self.assertEqual(shared.failing(mutants.load(())), [], "positive control: the unmutated validator must pass")
        failed = mutants.trial(mutant)
        if mutant[3]:
            self.assertEqual(failed, [], f"{mutant[0]} was declared equivalent but a check now differs: {failed}")
        else:
            self.assertTrue(failed, f"{mutant[0]} survived: no check detected the mutation")
    return test


for _mutant in mutants.MUTANTS:
    _test = _mutant_test(_mutant)
    if _mutant[3]:
        setattr(BackendMutants, f"test_equivalent_mutant_{_mutant[0]}", _test)
    else:
        setattr(BackendMutants, f"test_neg_mutant_{_mutant[0]}", p0(_test))


if __name__ == "__main__":
    unittest.main()
