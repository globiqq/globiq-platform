# Robustness check (frozen rules, 1300 distinct cached documents)

| condition | outcome counts |
|---|---|
| normal | {"right": 1297, "unresolved": 3} |
| titles_masked | {"unresolved": 1300} |
| anchors_removed | {"unresolved": 1300} |
| wrong_declared | {"detected type unchanged": 1300, "declared-type check as expected": 1300} |
| correct_declared | {"agrees": 1297} |
| page1_removed | {"unresolved": 213} |

Wrong answers listed: none
