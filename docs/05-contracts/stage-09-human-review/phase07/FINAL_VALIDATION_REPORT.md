# Stage 09 Phase 07 - Final validation report

**Status: `LOCAL_DOCUMENT_AGENT_MVP_READY_FOR_FOUNDER_TESTING` for Track A (local, synthetic). Track B (Backend integration) is not done, was not attempted and is not claimed.** This report is the author's evidence, not a Founder verification, a risk acceptance or a ledger event. The author's own browser run does not replace the Founder's manual run.

Date of the runs: 2026-12-06. Machine: Windows 11, Python 3.14 (Anaconda, with PyMuPDF and scikit-learn), Node 24, headless Chrome.

## 1. Results by verification layer

| Layer | Command (from the repository root unless stated) | Result |
|---|---|---|
| Existing NLP regression suite | `pytest tests` in `services/document-processor/ragab_nlp` | **1073 passed, 1 skipped, 1 failed.** The failure is `test_the_seven_stages_and_their_configuration_are_unchanged` (Stage 08 snapshot): it compares file hashes of the stage and config files with a stored snapshot and reports every config file as "changed" plus three legacy-model files "removed" (the legacy model is not in the repository; the working copy has Windows line endings). It was already failing before this work and its repair is deferred by the Founder; **no NLP file was modified here** (`git status` shows none), and it was neither fixed nor refreshed. |
| Stage 08 comparison tests | part of the suite above (`tests/comparison`) | passed except the snapshot test above |
| Stage 09 advisory contract | `python -m unittest discover -s tests/contracts/stage09_advisory` | 63 passed |
| Stage 09 readiness tool | `python -m unittest discover -s scripts/stage09_readiness/tests` | 32 passed |
| Reviewer read routes (Django view layer, no database) | `PYTHONPATH=apps/api/src`, `D:\gq_venv` Python, `tests/integration/stage09_reviewer_reads` | 23 passed (regression: Phase 03 untouched) |
| **Local workflow: security and boundaries** | `local_agent/tests/test_security_and_boundaries.py` | **33 passed** |
| **Local workflow: end to end (real NLP)** | `local_agent/tests/test_workflow_e2e.py` | **20 passed, 1 skipped** (the gated sweep test; the same sweep ran through the acceptance runner) |
| **Fixture sweep** | `local_agent/tests/acceptance.py --sweep` | **34 of 34** bundled synthetic scenarios behave as the NLP engineer declared before running the engine |
| **Frontend tests** | `npm test` in `apps/web` | **109 passed** (59 existing + 50 new for the local workflow) |
| Frontend build | `npx vite build` | built (the usual 500 kB chunk-size warning only) |
| Type checks | the web app is plain JavaScript; there is no TypeScript or type-check step | not applicable |
| Documentation integrity | `scripts/docs_integrity/check_*.py --root .` (six checks) | see section 5 |
| Real browser, golden path and refusal path | headless Chrome through the DevTools Protocol, Vite dev server and the live agent | both flows completed, no console errors, no horizontal overflow at phone width |
| PostgreSQL / Backend | not applicable | **not performed and not required for Track A**: the workflow touches no Backend protected data. Test `ArchitecturalBoundaryTests` proves the agent imports no Django or database client and names no Backend table. The CI-only PostgreSQL suites remain unexecuted here. |

## 2. Scenario matrix

All 14 backend scenarios pass; the full matrix with inputs, digests, expectation, actual output, assertions and evidence paths is [`E2E_TEST_MATRIX.md`](E2E_TEST_MATRIX.md). S15 (UI loading, empty and error states) is covered by the frontend tests:

| Required scenario | Where proven |
|---|---|
| 1 matching values | S01, fixture sweep |
| 2 invoice 10 versus packing slip 9 | S02 golden path, HTTP and browser runs |
| 3 partial shipment | S03 |
| 4 missing or ambiguous field | S04 |
| 5 unsupported pair | S05 |
| 6 classifier refusal | S06 |
| 7 invalid PDF (not a PDF, corrupt, encrypted, empty, oversize, too many pages) | S07 |
| 8 missing evidence | S08 |
| 9 tampered digest (bundled sample, edited Stage 07 output) | S09 |
| 10 unresolved relationship | S10 |
| 11 different units of measure | S11 |
| 12 missing or malformed comparison output | S12 (stub engine, stated) |
| 13 repeat processing, deterministic | S13: equal output ids, comparison id, advisory and report digest |
| 14 failed processing stage | S14 (stub worker for a stage error and a crash; a real worker killed by a real timeout) |
| 15 UI loading, empty and error states | `apps/web/tests/local/localComponents.test.mjs`: every client state notice, empty local section, running view, refused, failed stage, missing files; browser run of the unreachable-agent path is in the manual guide (step 21) |

## 3. Security and upload boundary

Tested: loopback-only binding; Host and Origin guards; content-type, size and length rules; consumed-once staged uploads; sanitized display names; run and upload ids that cannot name a path; a fixed file allowlist (a planted file in a run folder is not served); sample ids that cannot name a path, a manifest that names a file outside the fixture folder, a manifest not declared synthetic, a tampered fixture; argument-list subprocesses with timeouts and no shell; no network or database imports; reports free of local paths; bounded and ephemeral workspace outside the repository. The full table is in [`../phase06/LOCAL_WORKFLOW_ARCHITECTURE.md`](../phase06/LOCAL_WORKFLOW_ARCHITECTURE.md#4-file-handling-and-security).

Findings (honest): no memory cap for the worker on Windows; no authentication on the local server (single user, loopback); no malware scanning or PDF sanitising; the 10 MB / 30-page / timeout limits are local choices, not an Intake change; PDF viewing relies on the browser's own viewer for a file the tester supplied.

## 4. Unresolved gaps and next steps

1. **Founder manual run** of [`FRONTEND_MANUAL_ACCEPTANCE_GUIDE.md`](FRONTEND_MANUAL_ACCEPTANCE_GUIDE.md) (not yet done by anyone but the author).
2. The pre-existing Stage 08 snapshot test (deferred by the Founder).
3. The whole Backend side in [`../phase06/BACKEND_HANDOFF_CONTRACT.md`](../phase06/BACKEND_HANDOFF_CONTRACT.md) section 4 (D-01 and the authority design, custody and version binding, authorization, links, worker deployment, real-data policy, PostgreSQL evidence, Human Review actions).
4. The Phase 04 held-back persistence draft and finding F-P4-1 are unchanged and still open.
5. Not exercised: real company documents (deliberately not enabled), real OCR, scanned PDFs, other browsers, large documents near the limits, more than one user.
6. CI: nothing was added to `.github/workflows`; the Python and web tests above are not wired into CI by this work.

## 5. Documentation-integrity checks

Run with this phase's files staged, from the repository root with `--root .` (the repository's tools break on this clone's non-ASCII path otherwise): `check_source_inventory`, `check_embedded_manifests`, `check_source_pins`, `check_links`, `check_secrets` and `check_files` all exited 0 (OK), and the 29 unit tests of `scripts/docs_integrity/tests` passed. `tests/harness/run.py` is `BLOCKED_ENV` on this machine for the same path reason and was **not run**; it is not reported as passed. The staged files were also scanned for the author's user name, e-mail addresses and local temp paths: none found.
