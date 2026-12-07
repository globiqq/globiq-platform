# Phase 02 — contract test results

**Status: RECORD OF WHAT WAS RUN. Not a verification, approval or risk acceptance.** Environment: Windows 11, Python 3.14.6 (system and the isolated venv; outside the repository's supported 3.12-3.13), `jsonschema` 4.25.1. No database is involved: the contract is pure code.

| Suite | Command | Result |
|---|---|---|
| Advisory contract tests | `python -m unittest discover -s tests/contracts/stage09_advisory -v` (also run with `-W error::ResourceWarning`, and under the venv interpreter) | **44 tests, OK** |
| Phase 01 readiness tool (updated for the new routes) | `python -m unittest discover -s scripts/stage09_readiness/tests` | **32 tests, OK** (30 before, 2 added for the HTTP-surface check) |
| Stage 08 suite (unchanged; compatibility baseline) | `python -m pytest ragab_nlp/tests/comparison -q` from `services/document-processor/` | 144 passed, **1 failed: the known, deferred stage-hash snapshot regression**, not touched |
| Demonstration | `python tests/contracts/stage09_advisory/demo_ip03.py` | runs; output reviewed |

## Coverage of the required contract cases
| Required case | Where tested | Result |
|---|---|---|
| Valid synthetic comparison | all 7 real fixtures adapt, validate against `advisory-boundary.schema.json` | pass |
| Invalid source schema | `None`, `[]`, `"x"`, `{}`, `{"schema": {}}` | rejected, no advisory |
| Unknown source contract version | `cmp-0.2`, `cmp-1.0`, empty, null; wrong contract name | `UNKNOWN_SOURCE_VERSION` / `UNKNOWN_SOURCE_CONTRACT` |
| Missing or malformed digest | null, short, uppercase, non-hex, 63 chars, non-string, removed key | `MISSING_DIGEST` / `MALFORMED_DIGEST` |
| Unsupported family mapping | credit note, GRN, PO, shipping order | `UNSUPPORTED` |
| Policy-blocked family | `packing_slip` | `POLICY_BLOCKED`, never `PACKING_LIST`, in the table **and** in a real result |
| Unknown field mapping | `quantity_shipped`, `quantity_ordered`, `item_code`, `sales_order_number`, empty, null | `UNMAPPED` |
| Missing unit | `UNITS_NOT_STATED`, `UNIT_DIFFERENT`, `UNIT_ON_ONE_SIDE_ONLY`, weight without flag | `POLICY_BLOCKED` / `UNSUPPORTED` / `REQUIRES_DECISION`; no unit invented; non-unit fields have `units = null` |
| Ambiguous quantity | a real finding mutated to `AMBIGUOUS` | `quantity_semantics.ambiguous = true`; state preserved; value-state mapping `REQUIRES_DECISION`, never `MAPPED` |
| Missing is not zero | an absent side | `raw_value`, `normalized_value` stay `null`; no `"0"` |
| Synthetic assumed relationship | `ip01` | mode preserved, `independently_verified = false`, `NOT_A_BACKEND_LINK` |
| Unresolved relationship | `g13` | advisory with `not_run`, no findings, `result_category` null |
| Refused comparison | `g11` | advisory with `not_run`, no findings, blocking issue kept |
| Invalid evidence reference | `ev_xyz`, wrong case/length, number, empty | `BAD_EVIDENCE_ID`, no advisory |
| Missing evidence | an evidence id removed | stays `null`, mapping `UNMAPPED`; none invented |
| Unsupported Backend outcome mapping | every finding of every fixture; unknown outcome | `UNSUPPORTED` / `UNMAPPED`; no Backend outcome name appears in any finding |
| Deterministic output | repeated calls, order of calls, changed digest | identical bytes; id depends on content only; no clock, path or randomness in the output |
| Rejection of approval-like attributes | 8 keys in the source (top level and in a side); 9 keys in the advisory (root, finding, side, document) | `APPROVAL_LIKE_KEY`; schema rejects every one |
| Fabricated authority or verification | `backend_finding`, `backend_comparison_run`, `human_review_completed`, `granted_authority`, `independently_verified`, `backend_link` | schema rejects |
| Generated Backend version id | any non-null `document_version_id`, status `BOUND` | schema rejects; no UUID appears in any adapter output |
| Unknown advisory versions, bad ids, extra properties, unknown statuses | `stage09-advisory/2`, `adv_xyz`, extra keys, `MAPPED_TO_MATCHED` | schema rejects |
| Use real fixtures, not only mocks | 7 real Stage 08 results (6 Phase 01 + IP03) | yes |

## Cross-checks that keep the contract honest
* **Real Stage 08 schema:** all seven fixtures pass both the real `cmp-0.1` JSON Schema and the contract's validator; every negative mutation the real schema rejects is also rejected by the validator.
* **Backend vocabulary cannot drift silently:** a test parses the Backend source (`Family`, `FIELD_KEYS`, `VALUE_STATES`, `OUTCOMES`, the `quantity`-only finding constraint) and compares it with the contract constants; another compares the Stage 08 outcome, relationship and status enums and the Stage 07 field states with the real configuration files.
* **Purity:** the package imports no network, database, Django, OS, clock, randomness or Backend module (AST test).
* **Every taxonomy status is exercised** by the real fixtures, and the per-document mapping counts add up to the summary.

## Mutation check
Seven defects were injected into the contract code one at a time and restored: `packing_slip` mapped to `PACKING_LIST`; an outcome translated to a Backend outcome; a verified relationship accepted; a missing digest accepted; a Backend version id generated; approval-like keys ignored; an unknown source version accepted. **All seven were caught** by the suite.

## Not covered here
The contract is not wired into any Backend path, so there is nothing to test against PostgreSQL; ingestion (a protected write) is not implemented. The IP03 fixture has one redacted field (`inputs.second.output_file`), documented in `tests/contracts/stage09_advisory/README.md`.
