# Stage 09 Phases 04 + 05 — combined implementation report

**Status: `PHASE_04_05_PARTIALLY_IMPLEMENTED`.** Not a verification, approval or risk acceptance; no ledger entry, WP id, GQ-12 status or Founder verification is created or pre-filled.

* **Phase 05 (Review Workspace):** implemented and verified by build and 59 automated tests. Not verified in a real browser or against a live Backend.
* **Phase 04 (advisory persistence):** **only its independently safe component is committed** (pure pre-persistence validation). The persistence model, migration and PostgreSQL proof are a **draft held out of the commits** (a patch outside the repository), with database-level evidence on a local PostgreSQL 17.11. The **protected write service is not built**: FLV-7 evidence is incomplete, D-01 and the authority design are open, and the draft breaks accepted suites' database reset (F-P4-1).

## 1. Baseline and branch
| Item | Value |
|---|---|
| `origin/main` at start | `8c96705` (PRs #81 and #82 merged: M5-01 recovery tests, Phase 01 documents) |
| Phase 02/03 | on `origin/feat/stage-09-phase-02-03-contract-and-read-api` (`ecebc0f`), **not merged**; this work builds on it |
| Working branch | `feat/stage-09-phase-04-05-advisory-storage-and-review-ui`, created locally from `ecebc0f` |
| Other engineer's Phase 03 verification / F-1 / missing reads | no overlapping files were changed; no remote branch for it existed at the start |
| Preserved untouched | `globiq-brand-refresh.patch`, `report.json`, `report.md`; the other local branches; the Asmaa worktree |
| Not done | no push, merge or PR; no `reset --hard`, `clean`, force push or blind pull |

## 2. Phase 04 summary
See `phase04/`. Committed: `packages/contracts/stage09_advisory/storage.py` (+ tests). Draft (patch, not committed): `AdvisoryArtifact` with composite foreign keys onto the exact-version key, a digest-binding trigger, check constraints for non-authority and payload consistency, append-only and no-truncate triggers (for every role, including the owner and the administrator), a database-clock timestamp, reversal refused when history exists; 18 PostgreSQL cases, all passing locally; five protections each removed in turn and all caught, four of them by behavioral cases alone.

## 3. Phase 05 summary
See `phase05/`. Route `/dashboard/documents/review`: Backend-owned results (comparison, finding, versions, link) from the five existing GET routes, each with its own loading/empty/denied/unauthenticated/unavailable/error state; machine advice kept separate and labelled, with a local-file preview that never leaves the browser; an explicit list of unavailable capabilities (no decision control exists). The existing sample page is labelled as sample data.

## 4. Changed-file inventory
**Committed (3 commits, see the final response for SHAs):**
* Phase 04 pure component: `packages/contracts/stage09_advisory/storage.py` (new), `__init__.py` (+exports), `tests/contracts/stage09_advisory/test_storage_validation.py` (new), `demo_phase04_05.py` (new), `test_advisory_contract.py` (purity test made precise: identifiers may be parsed, never generated).
* Phase 05 UI: `apps/web/src/config/review.js`, `src/services/reviewApi.js`, `src/pages/dashboard/documents/review/` (5 files), edits to `App.jsx` (+2), `DashboardLayout.jsx` (+1 tab), `DocValidation.jsx` (+6, a sample-data notice), `package.json` (+1 `test` script), `apps/web/tests/` (helper, 4 test files, 3 fixtures).
* Documentation: `docs/05-contracts/stage-09-human-review/phase04/` (3), `phase05/` (3), this report and the architecture diagram.

**Not committed (outside the repository):** `_stage09_phase04_protected_draft/phase04-protected-draft.patch` (8 files: model, migration 0017, one line in `identity/models.py`, `wp_s09_04` runner and cases, the local PostgreSQL launcher) and its README.
**Untouched:** NLP and OCR code, Stage 08, every existing Backend model, service, authority and migration, the approval ledger, the protected plan folders, the existing PostgreSQL suites, the CI workflows.

## 5. Contracts and authorization decisions taken
* The persistence record stays **advice**: `ADVISORY_NON_AUTHORITATIVE`, never verified, never a `ComparisonRun`/`Finding`/link; enforced by constants and checks in the draft.
* Bindings to Backend versions are **supplied by the Backend, validated, never generated**; the payload keeps `UNRESOLVED` (identity of the payload is unchanged by binding).
* Columns are `first`/`second`, not `invoice`/`packing`: no family mapping is implied (Q8 preserved).
* **No authority was invented.** The write's grant model is described as an open design (§ gates), not implemented.
* The UI authorizes nothing: it displays what the Backend returns and refuses anything outside the Backend's own contract.

## 6. Tests actually run (commands in the phase documents)
| Suite | Result |
|---|---|
| Contract + storage (63) | pass; 7 earlier + 9 new injected defects, all caught |
| Phase 03 view-layer tests (23) | pass (unchanged) |
| Phase 01 readiness tool (32), docs-integrity unit tests (29) | pass |
| Frontend (59) + `npm run build` | pass; exit 0; 11 injected UI defects caught |
| Draft database proof `wp_s09_04` (18), local PostgreSQL 17.11 | pass; also from the saved patch on a clean checkout |
| Accepted suites (WP-M2-02, 03, 04, 05, 06, M3-01), same checkout, with and without the draft | **only WP-M2-03 changes (9 of 9 error with the draft)**: F-P4-1 |
| Type-check / lint | not applicable (no TypeScript, no lint configuration) |
| `manage.py check`, `makemigrations --check` on the committed tree | no issues, no drift |

## 7. PostgreSQL and CI status
* **Local real PostgreSQL 17.11** (conda-forge, Windows, isolated install) through a stand-in for the harness's Docker cluster; control: accepted WP-M2-02 passes on it unchanged. This is **real PostgreSQL evidence for the database level only, and it is local, not CI.**
* **CI: not run.** Nothing was pushed. **Pending, for the Founder:** push the branch and let the existing `backend-harness` workflow run (the draft is not in the branch, so it adds nothing to CI), and, separately, the unexecuted Phase 03 job `product-reviewer-reads-s09` on the Phase 02/03 branch.
* **Not runnable on this machine:** every suite that needs POSIX custody (the Phase 03 cases, the accepted O25/O26/O28 scenarios, `wp_m3_02` onwards): `O_NOFOLLOW`/`O_DIRECTORY`/`dir_fd` do not exist on Windows. Confirmed on the accepted `wp_m3_10` (8 of 8 errors, one cause).

## 8. Security and tenant-isolation findings
| ID | Finding | Status |
|---|---|---|
| F-P4-1 | the draft's foreign keys onto `identity_documentversion` break the `TRUNCATE`-based reset of accepted suites (`wp_m2_03` proven; `wp_m3_02/03`, `wp_m5_01` expected) | open; options in `phase04/OPEN_GATES_AND_MANUAL_VERIFICATION.md` |
| F-P4-2 | a PostgreSQL superuser can disable the draft's triggers; the database does not recompute the payload digest | by design of PostgreSQL; the service must compute the digest with the pure component |
| F-P5-1 | the UI cannot know why a read was denied, by design; it never infers or reveals | intentional |
| F-1 (Phase 03) | `get_finding` / `qualify_finding_run` dereference before the organization check | **not touched** (another engineer's scope) |
No cross-tenant disclosure, write, audit mutation or path acceptance was found in the code of this work package; that statement is limited to the evidence above.

## 9. Dependency and blocker matrix
| Capability | Needs | State |
|---|---|---|
| Persist an advisory (protected write) | D-01 decision; an authority design (who may submit, under what grant; D-11); service-level P0 tests and audit atomicity on PostgreSQL (CI); FLV-7 risk acceptance; resolution of F-P4-1; M4 closure position (D-12) | **blocked** |
| Read a stored advisory | a disclosure policy and a recipient-safe projection | **blocked** (nothing stored) |
| Show Stage 08 advice from the Backend in the UI | the two above | **not connected** |
| Field-level review values and history in the UI | a Backend DTO contract hiding internal revision selectors | not available |
| Document inventory in the UI | an authorized list read | not available |
| Evidence preview and highlighting | WP-M5-01/03 (storage, evidence contract) | not available |
| Review decisions, comments, clarification, disposition | WP-G-01 and the extension policies | **blocked by policy** |
| Real data | WP-G-03, WP-G-07 | blocked |

## 10. Known limitations
UI verified in static markup, not a browser; no live Backend run; sign-in not wired in the SPA; reads by exact identifiers only; Python 3.14 locally; Windows cannot run the custody-dependent suites; the local PostgreSQL is not the CI image.

## 11. Founder manual verification
`phase04/OPEN_GATES_AND_MANUAL_VERIFICATION.md` §5 and `phase05/MANUAL_TESTING_GUIDE.md`. The shortest path: `python3 tests/contracts/stage09_advisory/demo_phase04_05.py`, `cd apps/web && npm test && npm run dev`, then open `/dashboard/documents/review` and preview `apps/web/tests/review/fixtures/advisory-ip03.json`.

## 12. Recommended requirements before Phase 06
1. Decide D-01 (as a ledger event) and the persistence authority design (who submits, which grant, which transport: D-11).
2. Decide how to resolve F-P4-1 (recommended: a single test-only reset helper, edited into the four suites under their own GO).
3. Get CI evidence: run the Phase 02/03 branch's `product-reviewer-reads-s09` job and fix what it shows; then re-run the draft proof on the CI foundation.
4. Define the advisory read projection and its disclosure policy.
5. Provide a Backend DTO for field-level review and an authorized list read, so the workspace can stop depending on typed identifiers.
6. Wire sign-in and a configured `REVIEW_API_URL`, then exercise the workspace in a real browser (keyboard, screen reader, responsive).

## Combined Phases 04 + 05 — What We Actually Built

**Before.** The Backend could answer five read-only questions about a comparison it already owned; Stage 08 advice could be validated and shown as a file; the Backend had no place to keep advice, and the interface was a sample with working-looking decision buttons.

**Phase 04, what it actually added.** A small pure function that decides whether an advisory plus Backend-supplied bindings to two exact document versions is acceptable for storage and prepares the exact record, rejecting anything malformed, unbound, mismatched, duplicated or authoritative. **It stores nothing.** Separately, a **draft** database table was designed and proven on a real local PostgreSQL 17.11: it refuses cross-tenant or cross-case references, mismatched digests, authority escalation, duplicates, any update, delete or truncate (even by the owner), and it leaves every other table untouched; it behaves under eight concurrent submissions and rolls back as a unit. That draft is **not in the repository** because the write service, the authority, the decision and the FLV-7 evidence it needs do not exist, and because it breaks four accepted suites' reset.

**Phase 05, what it actually added.** A *Review Workspace* page. A reviewer opens a comparison by its identifiers and sees what the Backend holds: outcome with freshness `CURRENT` and reliance `UNKNOWN` and the caution that this is not an approval, the open finding, the two document versions and whether a qualified link exists. Each part shows its own honest state (not signed in, not available to you, temporarily unavailable). Separately and visibly different, the reviewer can load a Stage 09 advisory file to see the machine's field-by-field suggestion (values, absent or ambiguous markers, unit status, evidence identifiers, blocked mappings), clearly labelled as unverified machine advice. A list shows what is **not** available.

**What a reviewer can and cannot do.** Can: read, compare Backend facts with machine advice, see limits. Cannot: approve, reject, comment, request clarification, close a finding, preview source documents, browse a case's documents, or see Stage 08 advice *from the Backend*.

**Advice versus authority.** Backend results are records produced under human review and the Backend's own rule; advice is a machine's view of extracted values, never verified, never linked to a Backend version, never a finding.

**Verified by real tests.** 63 contract tests; 59 frontend tests and a successful build; 18 database cases on real PostgreSQL (local); six accepted suites run on the same database with and without the draft.
**Not verified.** Anything on the CI foundation; service-level authorization, tenancy, custody and audit atomicity (no service exists); the interface in a real browser or against a live Backend; the custody-dependent suites (they cannot run on Windows).

**How to test it yourself.** Run the demo script, `npm test`, `npm run dev`, and follow `phase05/MANUAL_TESTING_GUIDE.md`.

**What Phase 06 would add** (only after your decisions): the authority design and the protected write, the CI evidence, the advisory read projection, and then the interface's Stage 08 section reading from the Backend instead of a local file.
