# Phase 01 — test results

**Status: RECORD OF WHAT WAS ACTUALLY RUN. A suite that did not run is listed as not run, with the reason; none is counted as passed.** Baseline `2ea8f5e5ca13aeb23c514afd9ddb02ef4b77e113`, working tree = baseline plus untracked Phase 01 files (nothing staged or committed).

Environment: Windows 11, Python 3.14.6, PowerShell/Git Bash, repository under a non-ASCII (Arabic) folder name; temp folder set to an ASCII path (`TEMP=TMP=D:/gq_tmp`) so tests that echo temp paths do not fail on encoding. Bytecode writing disabled (`PYTHONDONTWRITEBYTECODE=1`, `python -B`).

## 1. Executed

| # | Suite | Command (from the repository root unless noted) | Result |
|---|---|---|---|
| 1 | **Readiness tool self-tests (new)** | `python -m unittest discover -s scripts/stage09_readiness/tests -v` | **30 tests, OK** (about 7 s) |
| 2 | Docs-integrity checker self-tests (existing) | `python -m unittest discover -s scripts/docs_integrity/tests` | **29 tests, OK** |
| 3 | Pre-push integrity checks (existing) on `HEAD` | `python scripts/docs_integrity/check_<name>.py --root .` for `source_inventory`, `embedded_manifests`, `source_pins`, `links`, `secrets`, `files` | **6 of 6 OK** |
| 4 | The same six checks **including every new file** | run with `GIT_INDEX_FILE` pointing at a temporary index (`git read-tree HEAD` + `git add` of the new folders); the real index was verified unchanged | **6 of 6 OK** after one fix (see §4) |
| 5 | NLP suite incl. Stage 08 (existing) | from `services/document-processor/`: `python -m pytest ragab_nlp/tests -p no:cacheprovider -q` | **1073 passed, 1 skipped, 1 failed** (141 s). The one failure is the **known, deferred** Stage 08 snapshot test (below) |

### 1.1 The 30 self-tests (what they prove)
Expected contracts identified in the real repository · missing or corrupt schemas reported without crashing (empty repository, bad JSON) · NLP root discovered under either folder name · policy gates stay blocked, a changed gate status is never read as permission, a ledger row naming a gate sends the check to `NOT_VERIFIED`, a missing gate table is never a pass (WP-G-01, G-03, G-04, G-07) · unsupported document mappings detected (`packing_slip` declined, no pair fully mapped) · unknown document versions are never valid (no "VALID" state exists) · synthetic relationships are never reported verified, and a tampered `independently_verified: true` is rejected · missing evidence is reported and the inspected object is not modified · decision-like keys are rejected · refused results say nothing was compared · reports are deterministic (in-process and byte-identical across two CLI runs) · the report validates against its schema (and against `readiness_report.schema.json` with `jsonschema` when installed) · the validator rejects a dishonest report (false `all_checks_pass`, a status outside the vocabulary, an absolute evidence path) · not every check passes and every non-PASS check explains itself · no absolute paths or timestamps in the report · **the protected trees (`apps/api/src`, `apps/web/src`, `tests/fixtures`, the NLP root, `docs/05-contracts`, `docs/10-backend-implementation`) hash identically before and after a full CLI run, and only the two requested files are written** · the tool imports no network, database or AI library.

### 1.2 Do the tests fail when the tool is wrong? (mutation check)
Four defects were injected into the tool one at a time (in place, then restored byte for byte) and the suite was run each time. **All four were caught:**
* an unknown document version treated as `VALID` → caught by 2 tests;
* the `independently_verified` guard removed → caught;
* a changed gate status read as `PASS` → caught;
* `packing_slip` silently mapped to `PACKING_LIST` → caught.
These mutation runs were done before the last small edits to the tool (the ledger check for `GATE-04`, a corrected mock-producer check, and a file rename); the 30-test suite was re-run after those edits and passed.

### 1.3 The failing test (known, deferred, **not modified**)
`ragab_nlp/tests/comparison/test_boundaries_and_regression.py::test_the_seven_stages_and_their_configuration_are_unchanged` fails with "stage files differ from the snapshot" (`changed=[config/comparison_pairs.json, config/document_types.json, …]`). This is the Stage 08 stage-hash snapshot regression that the Founder explicitly deferred. On this checkout the pinned-hash file lists 56 files, 3 of them absent (the legacy-experiment model bundle). Per the instruction, the test, the pinned hashes and every NLP file are untouched, the cause was **not investigated**, and nothing was refreshed to hide it. The remaining 1073 NLP tests pass.

## 2. Not run, with the actual reason

| Suite | Why it did not run |
|---|---|
| Backend PostgreSQL product tests (`tests/integration/postgres/**`) | Not run here: no PostgreSQL, `psql`, `pg_ctl` or Docker on this machine, no `.venv`, and `django` is not importable. Under the repository rules this is `BLOCKED_ENV`, **never a pass**. The Phase 01 tool therefore cannot say that anything in the Backend *works*, only what exists. |
| Backend test/contract harness (`tests/harness/run.py`) | Attempted twice (directly, and through a temporary ASCII drive alias that was removed afterwards). It crashed **before any suite ran**: its `gitdata.Index` calls `git -C <path>` with the real, non-ASCII repository path and git exits 128. This is an environment/encoding limit of the existing harness; it needs the repository on an ASCII path or a harness fix (out of scope, not attempted). Exit code was `1` (a crash), not a pass and not a reported `BLOCKED_ENV (2)`. |
| Frontend tests, Backend unit tests | Not applicable: no Frontend or Backend file was changed. |
| Stage 08 regeneration of its golden/snapshot files | Deliberately not done (deferred). |

## 3. Facts about the generated evidence
* Six synthetic `cmp-0.1` fixtures were produced by running the existing, unchanged Stage 08 command line against committed golden Stage 07 outputs, writing **outside** the repository; re-running one produced a byte-identical file. They are bundled in `scripts/stage09_readiness/fixtures/cmp/` with their hashes.
* `PHASE01_READINESS_REPORT.json` and `.md` were regenerated and compared: **byte-identical** across two runs with `--git-commit 2ea8f5e5ca13aeb23c514afd9ddb02ef4b77e113`.
* No tracked file changed (`git diff` empty, nothing staged); the 12 original package documents have identical SHA-256 to the start of the task.

## 4. Defects found while testing the tool itself (fixed before delivery)
1. `BASE-01` first reported "ledger shows WP-M4-02 FOUNDER_VERIFIED: False": a regex expected one extra `|`, so the drift was understated. Fixed; the check now finds L-080.
2. `GATE-04` first said "no ledger row names WP-G-03/07" without having looked at the ledger. The tool now checks the ledger for all four gates, with a test.
3. A "local mock producer" check looked in the wrong file and reported `False`. It now reads `PRODUCER = "globiq.local.mock-syn-v1"` from `extraction_models.py`.
4. The first file name for the baseline record contained "manifest", which the repository's `check_embedded_manifests` rejects; the file is `PHASE01_BASELINE_RECORD.md`.

## 5. What these results do and do not establish
They establish that the readiness tool behaves as specified, is deterministic and read-only, and that the existing NLP suite and the documentation guards are in the state described. They do **not** establish that the Backend review lifecycle works end to end on this baseline (its PostgreSQL tests were not run), and they are not a verification, an approval or a risk acceptance.
