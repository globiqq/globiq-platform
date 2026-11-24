# Supporting-label check (1300 distinct cached documents, no configuration changed)

| scenario | A: titles + supporting | B: titles only |
|---|---|---|
| normal | {"right": 1297, "unresolved": 3} | {"right": 1297, "unresolved": 3} |
| title inline (synthetic, 1297 docs) | {"unresolved": 481, "right": 816} | {"unresolved": 1297} |

- Documents where a supporting label changed the top score: 1019
- Documents where the decision depends on supporting labels (normal scenario): 0
- Mean margin top vs runner-up: A 0.913 (381 docs with a runner-up), B 0.5 (16)
