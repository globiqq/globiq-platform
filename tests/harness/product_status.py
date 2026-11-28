"""Product test status (WP-M0-03): honest NOT_RUN reporting until a product exists.

The planned product tests are the 103 Stage 11 runtime test candidates in
TEST_TO_WORK_PACKAGE.csv. No product suite is registered yet (framework
selection is open until M1), so every planned test is reported as
DESIGNED_NOT_RUN and the product state is NOT_RUN.

When M1/M2 adds a real product runner, it registers a command in
PRODUCT_COMMAND. Until then this module refuses to report anything but NOT_RUN.
"""
from collections import Counter

import sources as s

PRODUCT_COMMAND = None          # NOT_IMPLEMENTED: no Backend product exists yet
# The two "designed, not run" values the register uses: 92 plain, 11 policy-gated negatives.
EXPECTED_PLANNED = ('DESIGNED_NOT_RUN', 'GATED_NEGATIVE_TEST_DESIGNED_NOT_RUN')
EXPECTED_SOURCE = 'NOT_RUN_ON_PRODUCT'


def status(rows=None, command=PRODUCT_COMMAND):
    """Return (summary dict, violations list)."""
    rows = s.read_csv(s.PRODUCT_TESTS) if rows is None else rows
    violations = []
    if not rows:
        violations.append('product test register is empty or missing')
    for r in rows:
        if r.get('planned_status') not in EXPECTED_PLANNED or r.get('source_execution_status') != EXPECTED_SOURCE:
            violations.append(f'{r.get("test_id")}: claims {r.get("planned_status")}/'
                              f'{r.get("source_execution_status")} but no product suite has run')
    if command is not None:
        violations.append('a product command is registered, but this harness version cannot run it; '
                          'update the harness in a reviewed PR')
    by_ms = Counter(r.get('milestone', '') for r in rows)
    by_prio = Counter(r.get('priority', '') for r in rows)
    by_planned = Counter(r.get('planned_status', '') for r in rows)
    summary = {
        'state': 'NOT_RUN',
        'evidence_class': 'DESIGNED_NOT_RUN',
        'runner': 'NOT_IMPLEMENTED',
        'planned_tests': len(rows),
        'by_milestone': dict(sorted(by_ms.items())),
        'by_priority': dict(sorted(by_prio.items())),
        'by_planned_status': dict(sorted(by_planned.items())),
    }
    return summary, sorted(violations)
