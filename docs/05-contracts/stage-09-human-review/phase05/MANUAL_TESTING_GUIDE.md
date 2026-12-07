# Phase 05 — manual testing guide

**Status: a guide for the Founder to inspect what was delivered; it records no verification.** Everything is synthetic.

## A. See the page with no Backend (works anywhere)
```
cd apps/web
npm install            # only if node_modules is missing
npm run dev            # then open http://localhost:5173/dashboard/documents/review
```
You should see: the banner *Synthetic internal slice*; a **Document Agent** tab *Review Workspace*; *No Backend configured*; the sections **Backend-owned review results** (green edge) and **Machine advice (not a review result)** (dashed gold edge), each saying *Not requested* or *Stage 08 advice is not connected*; the *Not available yet* list; and **one** button, *Read from the Backend*. There must be **no** Approve, Reject, Clarify, Comment or Close control, and **no** sample numbers presented as Backend data.

Try: enter any text in *Comparison run id* and press the button: the Backend sections say *No Backend configured* (for a valid UUID and revision) or *Check the identifiers* (for an invalid one). Nothing is sent in either case.

## B. Preview machine advice locally
In *Stage 08 machine advice*, choose one of the ready files in `apps/web/tests/review/fixtures/` (`advisory-ip03.json`, `advisory-ip04.json`, `advisory-refused.json`; each is the real output of the advisory adapter on a real Stage 08 result).
Check on screen: the label *Local preview of … not read from the Backend*; the paragraph saying it is not a Backend comparison, finding, review or approval and that the relationship is **not verified**; *Backend binding: Not linked to any Backend document version*; for `ip03` the row **quantity 10 versus 9**, *Machine: values differ*, *no unit stated*, *Blocked by policy*, evidence **identifiers** with block locations and the words *identifier only, no preview*; the family of the packing slip as *Blocked by policy*; *Review needed by the machine 1 of 9 findings*. For `advisory-refused.json`: *Nothing was compared*.
Try to break it: edit a copy and set `"independently_verified": true`, or add `"approved": true`, or change the version to `stage09-advisory/2`, or set a document's `backend_binding` to `BOUND`. Each file must be refused with a reason, as an alert. Nothing is uploaded: open the browser's network tab while loading a file and confirm **no request** is made.

## C. Read from a real Backend (needs a running synthetic Backend)
1. Set `REVIEW_API_URL` in `apps/web/src/config/review.js` to the Backend base, for example `https://<host>/api/v1`, and make sure the Backend allows your origin and cookies (this is Backend configuration, not part of this change).
2. Sign in to the Backend so the browser holds a session (the SPA's own sign-in is still in demo mode; use the Backend's `/auth/login/` flow or an existing session).
3. Open the page with identifiers, for example `/dashboard/documents/review?run=<uuid>&rev=1&finding=<uuid>&frev=1&case=<uuid>&invdoc=<uuid>&invver=<uuid>&pkdoc=<uuid>&pkver=<uuid>`, or fill the form.
4. In the network tab confirm every request is a `GET` with no body, to the five documented routes, and that **no request** is made for a part whose identifiers you left empty.
Expected states: a read you may see shows its data with `CURRENT`, `UNKNOWN`, the *not an approval* caution and (for a finding) *Open*; a read you may not see (another organization, wrong role, unknown id, wrong revision, out-of-date run) shows the **same** *Not available to you* text for every cause; without a session, *Sign-in required*; with the Backend down, *Temporarily unavailable*.
This was **not** executed by the author: no live Backend was available.

## D. Run the automated checks
```
cd apps/web && npm test            # 59 tests
cd apps/web && npm run build       # exit 0
```

## E. What to confirm about honesty (the points a reviewer should challenge)
* Nothing on the page reads *approved*, *verified*, *certified* or *compliant* as a status.
* A comparison result never appears without its freshness and reliance, and a *Matched* outcome is always accompanied by the caution.
* Machine advice and Backend records are never in the same card or under the same heading.
* The old *Validation Results* page now starts with *Sample data* and links here; its buttons record nothing.
