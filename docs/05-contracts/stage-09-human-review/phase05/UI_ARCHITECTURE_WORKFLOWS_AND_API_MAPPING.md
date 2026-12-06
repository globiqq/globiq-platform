# Phase 05 — Review Workspace: architecture, workflows, API mapping, states

**Status: IMPLEMENTED (read-only reviewer interface); verified by build and 58 automated frontend tests; NOT verified in a real browser, with real assistive technology, or against a running Backend.** It is not a review system: it adds no decision, annotation, clarification, disposition or write of any kind, and it creates no second source of review authority. The Backend remains the owner of reviews, links, comparison runs, findings, freshness and reliance. Nothing here is a verification, an approval or a risk acceptance.

## 1. Where it lives
Route `/dashboard/documents/review` ("Review Workspace", a new tab of the existing Document Agent area, built on `PageHead`, the dashboard styles and the Globiq tokens).

| File | Responsibility |
|---|---|
| `apps/web/src/config/review.js` | `REVIEW_API_URL` (null by default: no Backend configured) and the list of capabilities that are **unavailable**, with reasons |
| `apps/web/src/services/reviewApi.js` | the only network code: five GET reads, identifier validation before any request, status mapping, exact-shape response checks |
| `.../documents/review/loadWorkspace.js` | requests only the parts the supplied identifiers allow; each read independent |
| `.../review/reviewModel.js` | pure logic: address selectors, state wording, **advisory preview validation and view model** |
| `.../review/ReviewParts.jsx` | presentational cards (every state renderable without a network) |
| `.../review/ReviewWorkspace.jsx` | the page: form, reads, local advisory preview |
| `.../review/review.css` | styles (solid green edge = Backend record; dashed gold edge = machine advice) |
| `.../documents/DocValidation.jsx` | existing sample page: a clear "Sample data" notice and a link here were added; its behavior is unchanged |

## 2. What the page shows, and where each part comes from
| Section | Source | Never |
|---|---|---|
| **Backend comparison** (outcome, freshness, reliance, lot, compared versions, field differences) | `GET /api/v1/comparison-runs/<run>/revisions/<n>/detail` (O25) and `.../lifecycle-summary` (O26) | an outcome shown as approval; a historical `MATCHED` as current safety; freshness other than `CURRENT`; reliance other than `UNKNOWN` |
| **Backend finding** | `GET /api/v1/findings/<id>/revisions/<n>` (O28) | a closed or resolved finding; any control to close one |
| **Document versions and link** | `GET .../versions/<ver>/metadata` (O31) and `.../version-scope-links?...` (O22) | a preview, path or evidence locator; "verified relationship" (the link is described as *synthetic test scope, not proof of a real shipment*) |
| **Stage 08 machine advice** | *not connected*: the page says so. Optionally, a **local file preview** of a `stage09-advisory/1` document, entirely in the browser | any upload, storage or Backend call; presenting the preview as Backend data; "verified", "approved" |
| **Not available yet** | a fixed list: document inventory, field-level review values, evidence preview/highlighting, approve/reject/clarify/comment | a button for any of them |

The page opens a case by **exact identifiers** (form or deep link `?run=&rev=&finding=&frev=&case=&invdoc=&invver=&pkdoc=&pkver=`), because the Backend offers no authorized list yet.

## 3. User workflows
1. **Open a comparison:** enter the run id and revision (or follow a link), press *Read from the Backend*. Only the filled parts are requested; each card shows its own state. The page is read-only throughout.
2. **Read the Backend result correctly:** outcome (the Backend rule on reviewed values), freshness `CURRENT` at read time, reliance `UNKNOWN`, the caution that a historical outcome is not an approval, and the field differences (invoice value, packing-list value, unit).
3. **Check the exact documents:** supply the case and the two document and version ids to read each version's metadata and whether a qualified link exists.
4. **Understand the machine's suggestion:** load a Stage 09 advisory file; the preview shows, field by field, the machine result in the machine's own vocabulary (`Machine: values differ`), raw values (absent and ambiguous shown as such), unit status (`no unit stated`), evidence **identifiers** and block locations (no preview), the mapping status of the document family (for example *Blocked by policy* for a packing slip) and the open decisions. It is always labelled *Machine advice, not a review result*, *not verified*, *not linked to any Backend document version*.
5. **See what is missing:** the *Not available yet* panel lists what cannot be done and why.

## 4. API integration mapping
| UI read | Request | Accepted response (anything else is `bad-response`, not displayed) |
|---|---|---|
| comparison detail | `GET {base}/comparison-runs/{run}/revisions/{n}/detail` | exactly the 9 fields; outcome `MATCHED` or `POTENTIAL_DISCREPANCY`; freshness `CURRENT`; reliance `UNKNOWN`; every difference exactly 4 keys |
| lifecycle summary | `.../lifecycle-summary` | exactly 2 fields; `COMPLETED`; `CURRENT` |
| finding | `GET {base}/findings/{id}/revisions/{n}` | exactly 4 fields; field `quantity`; disposition `OPEN` |
| version metadata | `GET {base}/trade-cases/{case}/documents/{doc}/versions/{ver}/metadata` | exactly 5 fields; availability `AVAILABLE` or `UNAVAILABLE` |
| link state | `GET {base}/trade-cases/{case}/version-scope-links?invoice_document=&invoice_version=&packing_document=&packing_version=` | exactly 3 fields; disposition `QUALIFIED` |

Every request: `GET`, no body, `Accept: application/json`, credentials included, `cache: no-store`. Identifiers are validated first (UUID, positive revision up to 2,147,483,647); an invalid identifier **sends nothing**. These shapes mirror the Phase 03 Backend allowlists, so a server that starts returning an extra or a different value does not reach the screen.

## 5. Authorization and error states (what the reviewer sees)
| Client state | Cause | Message principle |
|---|---|---|
| `idle` | nothing requested for this part | "Enter the identifiers" |
| `not-configured` | no Backend URL | says plainly no Backend is configured; **no sample values are shown instead** |
| `invalid` | identifiers invalid (nothing sent) or HTTP 400 | "Check the identifiers" |
| `unauthenticated` | HTTP 401/403 | "Sign-in required" |
| `denied` | HTTP 404 | "Not available to you": the Backend answers identically for a wrong organization, wrong role, unknown id, wrong revision or an out-of-date run, so the page **never says which** and never reveals existence |
| `unavailable` | HTTP 429/5xx | "Temporarily unavailable; nothing was changed" |
| `network-error`, `bad-response` | no response; unexpected status or shape | "Could not reach the Backend" / "Unexpected response, nothing is displayed" |
| `ok` | 200 with the exact shape | the data, with its caveats |

Authorization itself is **not** performed in the browser: the page never hides or shows data by role; it displays only what the Backend chose to return. Session sign-in is not part of this slice (the existing auth screens run in demo mode until the Backend auth API is configured), so against a real Backend the reads answer "Sign-in required" until a session exists.

## 6. Accessibility and responsiveness (designed; not browser-verified)
Every field has a visible label and a hint (`aria-describedby`), fieldsets with legends, a labelled form, tables with captions and column/row headers, `role="status"` / `aria-live="polite"` on read states and `role="alert"` on a rejected file, no colour-only meaning (every state has text), focus outlines, a single-column layout below 1100 px that becomes two columns above it, scrollable tables, wrapping of long identifiers. These are asserted in markup by automated tests; **no real browser, screen reader or visual check was run.**
