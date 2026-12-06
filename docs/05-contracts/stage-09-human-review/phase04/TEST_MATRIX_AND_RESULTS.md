# Phase 04 — test matrix and results

**Status: RECORD OF WHAT WAS ACTUALLY RUN. Not a verification, approval or risk acceptance.** Environment: Windows 11; Python 3.14.6 (outside the repository's supported 3.12-3.13); PostgreSQL **17.11 from conda-forge** installed in an isolated environment on a local drive (the exact version the CI image pins, but **not** the pinned image, not Docker, not a hosted runner, not Linux). Every database result below is therefore **local PostgreSQL evidence, not CI evidence.**

## 1. Pure component (committed)
| Suite | Command | Result |
|---|---|---|
| Storage validation + the earlier contract tests | `python -m unittest discover -s tests/contracts/stage09_advisory -v` (also with `-W error::ResourceWarning`) | **63 tests OK** (19 new) |
| Injected defects (nil UUID, digest check, authority, duplicate version, approval-like keys, claimed binding, unknown source version, conflict as replay, extra binding keys) | one at a time, files restored | **all 9 caught** (the first run missed the nil-UUID *object* case; a test was added and the mutation then caught) |

## 2. Draft database proof (not committed; `wp_s09_04`, 18 cases)
Run on a local PostgreSQL 17.11 through a stand-in for the harness's Docker cluster (`local_pg`, in the patch) which replaces only the cluster layer; the suite file runs unmodified above it. **Control:** the accepted WP-M2-02 identity suite (12 tests) passes unchanged on the same stand-in.

| Cases (all executed, all passed) | What they prove at the database |
|---|---|
| valid insert read back exactly; every real fixture storable; **no version created** | the happy path; the table never invents a version |
| cross-tenant, cross-case, wrong-document and unknown-version bindings (6 shapes) | refused by the **foreign keys** |
| digest differing from the stored version, either side | refused by the **digest trigger** |
| authority class, verified relationship, unknown contract versions, unknown relationship mode, each authority flag in the payload (10 shapes) | refused by **check constraints** |
| payload disagreeing with columns (5 shapes), formats, zero revisions, same version or document twice | refused by checks and keys |
| exact duplicate and conflicting resubmission | both refused by **uniqueness**; the stored digest stays the original |
| another run of the same versions; the same comparison on other versions | accepted as **new history** |
| **8 concurrent identical submissions** | exactly **1 stored**, 7 `23505`, no hang |
| **6 concurrent different comparisons** | all stored, no deadlock |
| failed or rolled-back transaction | **nothing persisted** (a stand-in for "the audit write failed") |
| UPDATE / DELETE / TRUNCATE as the runtime role | `42501` (no privilege) |
| the same as the **owner** | `23000` from the **append-only trigger** |
| the same as the **cluster administrator** | still refused |
| deleting a bound document version | refused (`RESTRICT`) |
| storing advice | **row counts unchanged** in comparison runs, findings, links, committed intents, versions, documents, upload intents |
| runtime role has no `SELECT` on versions yet insertion still validates | the definer trigger and foreign keys do the work |
| stored payload equals the validated advisory byte for byte | no alteration |

Plus runner-level checks: `makemigrations --check` reports no drift; the expected constraints and exactly three triggers exist; **reversal on an empty table is clean and re-applies cleanly; reversal with history is refused and leaves the 25 stored rows unchanged**; teardown leaves no cluster, role or folder behind.

**Injected database defects:** each protection was removed from the migration in turn (append-only trigger, digest trigger, composite foreign keys, payload consistency, verified-relationship check). **All were caught**, and for four of them also by the *behavioral* cases alone (with the runner's structural pre-checks disabled).

**Reproduced from the saved patch:** applied to a pristine LF checkout of the Phase 02/03 tip, the suite passes again (18 of 18, 25 rows retained).

## 3. Regression against accepted suites (the draft present)
Accepted suites that do not need POSIX custody were run on the same local PostgreSQL, in the **same LF checkout**, with and without the draft:

| Suite | Without the draft | With the draft |
|---|---|---|
| WP-M2-02 identity | 12 OK | 12 OK |
| **WP-M2-03 membership/tenancy** | **9 OK** | **9 ERRORS** |
| WP-M2-04 | 11 OK | 11 OK |
| WP-M2-05 audit/command | 12 OK | 12 OK |
| WP-M2-06 isolation/product | 5 + 6 OK | 5 + 6 OK |
| WP-M3-01 trade cases | 12 OK | 12 OK |

**Finding F-P4-1 (caused by the draft, proven by the paired runs):** the accepted suites reset their database with `TRUNCATE` lists that include `identity_documentversion` and use no `CASCADE`. PostgreSQL refuses to truncate a table that foreign keys reference, so WP-M2-03 fails in `setUp`. Four accepted suites contain such a list (`wp_m2_03`, `wp_m3_02`, `wp_m3_03`, `wp_m5_01`); only the first can run on Windows, so the other three are expected to fail the same way in CI but this was **not** executed. Options are in the open-gates document. This is the reason the draft is not committed.

## 4. NOT RUN (and why)
| Item | Reason |
|---|---|
| The CI foundation (pinned Docker image, hosted runner) for any new suite | no Docker, no hosted runner in this environment; **no CI result is claimed** |
| Phase 03 PostgreSQL cases (`wp_s09_03`) and the accepted O25/O26/O28/custody scenarios (`wp_m3_02` to `wp_m3_12`, `wp_m4_*`, `wp_m5_*`) | the Backend's custody layer uses POSIX-only calls (`O_NOFOLLOW`, `O_DIRECTORY`, `dir_fd`); on Windows they fail with `AttributeError` before any case runs. Confirmed on the accepted `wp_m3_10` (8 of 8 errors, one cause). Not a product failure |
| Service-level authorization, tenancy, custody, audit atomicity of a write | **no service exists** |
| Reproduction of CI line-ending-sensitive checks on the main checkout | the Windows checkout rewrites line endings; the LF worktree was used |

## 5. What this evidence does and does not establish
It establishes that the **database layer** of the draft refuses scope violations, digest mismatches, authority escalation, duplicates, mutation and truncation, behaves under concurrency, rolls back as a unit, and does not touch any other table. It does **not** establish that a Backend caller is authorized, that tenancy holds for an HTTP caller, that custody or holds were checked, or that an audit event commits atomically with an artifact: those need the service, and the service needs decisions that are still open.
