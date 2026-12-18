# N-1: Error body envelope

**PROPOSED, pending Founder signature.** Prepared 2026-12-18 on `main` at `016e573`.

## Question
Should Backend error responses change their **body** from `{"detail": "..."}` to `{"error": {"code", "message", "request_id"}}`, with **status codes unchanged**?

## Founder input (session message, 2026-12-18; not a signature)
Keep current statuses (404 for denial, 409 intent conflict, 503 unavailable). Change the body only. The frontend impact is the single function listed under Facts below (`authApi.js` `post()`).

## Facts
- **[Verified]** The code emits `{"detail": ...}` at 16 explicit sites: `cases/views.py` (5), `documents/views.py` (4), `membership/views.py` (3), `reviewer_reads/views.py` (2), `identity/views.py` (2). `REST_FRAMEWORK` in `config/settings.py` sets no `EXCEPTION_HANDLER`, so DRF's own 400, 401, 403 and 405 bodies are separate. Django's CSRF failure page is not JSON **[Inferred]**.
- **[Verified]** No request-id source exists in `apps/api`. The architecture taxonomy lists 20 error codes (`STAGE6_ERROR_TAXONOMY.csv`: 20 data rows, counted 2026-12-18); none of them is in the code (no code string was searched for individually: **[Unknown]**). The architecture documents the body as a candidate and leaves the HTTP mapping open.
- **[Verified]** Backend test files that read `detail` (`git grep -l detail origin/main -- tests`, the search also matches `tests/contracts/stage09_advisory/fixtures/ip03.cmp.json` and `tests/harness/run.py`, which are excluded because they do not read a response body; `wp_s09_03/s1_reader_cases.py` is included although it only compares against a constant neutral body): `wp_m3_01/case_cases.py`, `wp_m3_10/projection_cases.py`, `wp_s09_03/reader_cases.py`, `wp_s09_03/s1_reader_cases.py`, `tests/integration/stage09_reviewer_reads/test_reviewer_read_routes.py` (five files, four suites). They are evidence-bearing suites that run only in CI.
- **[Verified]** Frontend: `apps/web/src/services/authApi.js` `post()` reads `data.detail || data.message` and feeds 8 auth screens; `VerifyEmail.jsx` also branches on status 400. `reviewApi.js` reads status only. The local agent client uses its own `error` object.

## Options
1. New routes use the envelope; old routes keep `detail` (two styles for a while).
2. One dedicated WP changes every route: a custom `EXCEPTION_HANDLER`, a request-id middleware, the 16 sites and the four suites above.
3. Keep `detail` and amend the architecture candidate instead.

## Recommendation
Option 2, in its own governed WP. Because denial paths are security-sensitive (FLV-7), its tests must show that **every denial reason still yields the same status, the same `code` and the same `message`**, so the new `code` cannot reveal why a request was denied. Until then, add no new route with a third style.

## Consequences
Frontend: one function and one status branch change. Backend: 5 view modules, one settings entry, one middleware, 4 suites.

Founder signature: ____________________  Date: ____________
