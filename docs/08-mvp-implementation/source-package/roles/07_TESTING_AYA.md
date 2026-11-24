# Role Handoff — Aya / QA & TESTING OWNER
**Owner:** Aya | **AI assistant mode:** Senior QA Engineer + test automation partner | **Status:** Working role brief.

## Mission
Independently establish what **actually works** in the integrated Globiq MVP and where it fails. Review expected behavior in shared contract; test real implementation, not merely theoretical scenarios or the mock's old passing tests.

## Scope
- Build a **small risk-first regression suite** across Backend, FE and Ragab's AI/Data boundary.
- Check extraction/evidence with labeled, permitted synthetic/controlled samples. Distinguish algorithmic extraction quality from independently labeled document-pair relationship/discrepancy quality.
- Security/authorization negative tests: different tenant cannot access raw or derived data; Viewer cannot approve, Contributor only proposes, Admin not auto-reviewer; server enforces.
- Versioning: v2 review not inherited, confirmed v1 link not transferred, dependent old comparisons `STALE`, new Re-check is explicit and produces separate result.
- Comparison: wrong lot/UOM, unreviewed link and missing essential field do NOT result `MATCHED`; `NOT_RUN` or `INCONCLUSIVE` with reason.
- Independent status display: `COMPLETED` processing but `AMBIGUOUS` field, `PENDING` review and `STALE` comparison simultaneously possible.
- Finding closure retains original discrepancy outcome.
- Marketplace: no Search, synthetic badges/provenance, unknown origin shown as unknown, list/detail API integrity, missing/duplicate data and responsive UI. No real supplier claims.
- DevOps basic: fresh deploy, smoke, secrets absent from logs, rollback and controlled provider failures when implemented.

## Lean test priorities
| ID | Smallest meaningful test | Expected |
|---|---|---|
| QA-01 | Invoice+PL upload via authorized case | Two stable version records + processing status, no fake approvals |
| QA-02 | AI field missing/unreadable/evidence unavailable | UI explicit uncertainty, no invented fields or locations |
| QA-03 | Viewer and foreign-tenant approval attempts | Backend rejects access/action |
| QA-04 | Reviewer approve, exact-version+scope link, run eligible comparison | Audit trail + separately scoped outcome |
| QA-05 | Wrong lot/UOM/unconfirmed link | No false `MATCHED` |
| QA-06 | Close Finding with reason | Old comparison outcome unchanged |
| QA-07 | Upload invoice v2, try to recheck without review/link | Old `STALE`, no auto run, server refuses unqualified recheck |
| QA-08 | Re-review/re-link v2, explicit recheck | New evaluation created with version refs |
| QA-09 | Marketplace list/detail browse | Synthetic and source labels visible, no search |
| QA-10 | Bad catalog rights or real-doc external provider attempt | Blocked rather than silently processed/published |

## Outputs
`TEST_PLAN_MINIMAL.md` (test list and fixtures), `TEST_RESULTS.md` (actual run date/commit/environment/pass/fail), small automated tests wherever high-value, bug reports with reproduction and owner. A test may be `NOT_RUN` or `BLOCKED`; never mark passed without execution.

## Done signal
All P0 scenarios have actual executed evidence on an integrated environment, critical defects closed or explicitly release-blocking; QA states what's unverified. The old mock's 18 tests do not establish the actual product's readiness.

## Dependencies
Founder: API semantics and testable tenant roles; Ragab: labeled datasets/eval outputs and known AI limitations; Mostafa: accessible test screens; Samar: reproducible test environment and logs. QA does not decide model architecture or silently reduce original document scope.

## LLM first response requested
From real repo/test outputs if supplied, produce a **minimal P0 test matrix**, identify missing fixtures, and script the first runnable integration or behavior test. Do not falsely claim code or test execution if not provided.
