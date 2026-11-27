# Stage6 exact-source contract experiments

- 13 JSON Schema Draft 2020-12 source files and 13 corresponding real synthetic examples copied byte-for-byte from Stage6.
- Each schema passed Draft202012 compilation and example validation.
- All 13 top-level unknown-property insertions were rejected.
- Six restricted Viewer property injections were rejected (outcome, finding count, supplier name, evidence, quantity, current reliance).
- Additional negative checks rejected AI `approved` key, a fictional supplier flagged `verified_supplier=true`, and contradictory origin claim when origin marked UNKNOWN.
- `catalog_release` has a relative `$ref` to `catalog_item.schema.json`; tests explicitly use an **offline referencing.Registry** based on the original source IDs. A naive standalone validator without registry cannot resolve the ref; this is resolver configuration, not a proven schema defect.
- The `XFAIL` proves a deliberately missing layer: a syntactically valid `review_confirmation` request **cannot** prove that caller is an authorized, independent Reviewer. Business guards are required in a real application.

**Limitations:** JSON Schema ensures request shape only, not `current rights`, human identity, source accuracy, or tenant context. These contracts remain Stage6 design candidates, not deployed endpoints.

**Evidence:** `evidence/pytest_run.log`, `evidence/pytest_results.xml`, `registers/ACTUAL_EXECUTED_TESTS.csv`, `evidence/source_snapshot_sha256.csv`.
