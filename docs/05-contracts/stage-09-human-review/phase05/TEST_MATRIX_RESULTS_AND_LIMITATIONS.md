# Phase 05 — test matrix, results and known limitations

**Status: RECORD OF WHAT WAS ACTUALLY RUN. Not a verification, approval or risk acceptance.** Environment: Windows 11, Node 24.14.1, npm 11.12.1, the repository's existing dependencies (no dependency was added; the test runner uses Vite's own SSR loader and Node's built-in test runner).

## 1. Executed
| Check | Command (in `apps/web`) | Result |
|---|---|---|
| Frontend tests | `npm test` (`node --test "tests/**/*.test.mjs"`) | **59 tests in 15 suites, all pass** (about 1 s) |
| Production build | `npm run build` | **exit 0**, 276 modules; the existing "chunks larger than 500 kB" warning is unchanged in kind |
| Type-check | none exists | **NOT APPLICABLE**: the app is plain JavaScript (no TypeScript, no `tsc` script) |
| Lint | none configured | **NOT APPLICABLE** |
| Real browser, screen reader, visual and responsive check | none | **NOT RUN** |
| Run against a live Backend (any response) | none available | **NOT RUN** |

Mutation check: eleven defects that would make the interface misleading were injected one at a time and the files restored. **All eleven were caught**: the client sending a write; a stale freshness displayed; a closed finding displayed; sample data shown when no Backend is configured; invalid identifiers still requested; a verified advisory accepted; a decision-like key ignored; an *Approve* button appearing on the page; the machine-advice label removed; the reliance caveat removed; a denial that explains itself.

## 2. Test matrix
| Area | File | Tests | What is asserted |
|---|---|---|---|
| API client | `reviewApi.test.mjs` | 22 | exact URL, `GET`, no body, credentials, no cache for every route; trimming and case-folding of identifiers; **no request** when no Backend is configured or any identifier is invalid (11 malformed identifiers, 13 malformed revisions); every status mapped (400, 401, 403, 404, 405, 409, 429, 500, 503, 302, 204) and never thrown; network failure and unreadable body reported; different denial causes indistinguishable; any extra, missing or out-of-contract field refused (stale freshness, other reliance, `APPROVED`, closed finding, other field, link `VERIFIED`, other availability, differences rows with extra keys) |
| Model and advisory preview | `reviewModel.test.mjs` | 11 | address selectors bounded and normalized; every state has honest wording and a denial does not say why; **real adapter outputs** (IP03, IP04, a refused comparison) preview correctly (9 findings, 1 review-required, `MISMATCH` 10 versus 9, units *blocked by policy*, outcome *not supported*, pair not displayable, open decision Q8); eleven ways to pass advice off as authority are rejected (unknown version, verified relationship, authority flags, granted authority, decision-like keys at root and deep, claimed Backend binding, bad digest, wrong document count, missing findings); unreadable input rejected; an invalid evidence id is never shown as one; machine wording never says approved/verified/certified |
| Orchestration (integration with the client) | `loadWorkspace.test.mjs` | 6 | nothing requested without identifiers; only parts with valid identifiers; an incomplete document set is not requested; a full request is six read-only GETs and nothing else; no Backend means no request and no data; one failed read never hides the others |
| Components and page | `components.test.mjs` | 20 | Backend outcome shown with freshness, reliance and the *not an approval* caution; historical `MATCHED` caveat; **every unavailable state** explains itself and shows no values; open finding with no control; link described as synthetic test scope; advice **not connected** statement; local-preview labelling (*not verified*, *not linked to any Backend document version*, *identifier only, no preview*); refused comparison; absent and ambiguous values; tables with captions and scoped headers; unavailable capabilities as disabled items, not controls; whole page: no Backend configured and no sample values, **the only button is "Read from the Backend"**, Backend results and machine advice visibly and textually separate, labels/hints/unique ids/fieldsets/headings, form prefilled from the address, the old sample page labelled as sample data |

## 3. Honest boundaries of this evidence
* Components are rendered to static HTML (server-side); **event handling, effects, focus movement, the file-reading path and the live page flow are not exercised** by an automated test (the orchestration logic they call is). No jsdom or browser was available without adding dependencies.
* Accessibility is asserted from markup (labels, roles, structure), not from a browser or assistive technology; contrast and keyboard behavior are unverified.
* The client mirrors the Backend allowlists; it has **not** been run against the real routes (those themselves have not run on PostgreSQL in CI).
* The advisory preview validates the structure the page depends on; it is not the full JSON Schema validator, and it is not an authority check.

## 4. Known limitations
1. **No Stage 08 advice from the Backend.** No advisory is persisted or served; the preview is a local aid and says so.
2. **Open by identifiers only.** There is no inventory or list read, so a reviewer must already know the ids (or follow a link).
3. **Sign-in is not wired.** The existing auth screens are in demo mode; against a real Backend the reads report *Sign-in required* until a session exists. `REVIEW_API_URL` is `null` in the build.
4. **Field-level review values and history are unavailable** (the existing Backend read needs internal revision selectors).
5. **Evidence is shown as identifiers and block locations only**; no preview, highlight or coordinates, by design (no authorized dereference exists).
6. **Decisions are not available**: no approve, reject, clarify, comment or close, anywhere on the page (finding disposition is blocked by policy, WP-G-01).
7. **The existing sample pages** (`Validation Results`, overview, history) still show design-sample values; only the validation page was labelled as sample data. The others were not changed.
8. The link route serves the Backend's default profile only (a limitation of the Phase 03 route), so a Mapping-B (S2) link reads as *not available*.
9. Bundle size warning (about 1.1 MB JavaScript) is pre-existing.
