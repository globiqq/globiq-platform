# N-3: Frontend auth contract

**PROPOSED, pending Founder signature.** Prepared 2026-12-18 on `main` at `016e573`.

## Question
Should the frontend auth client (`apps/web/src/services/authApi.js`) be changed to match the Backend's existing `/auth/*` and `/membership/*` contract, instead of the Backend growing to match the frontend?

## Founder input (session message, 2026-12-18; not a signature)
Yes: the frontend moves to the Backend contract. Self-signup stays out of the MVP path (admin invites only) until the Founder changes this formally. The Founder's message cited "D1.30" for this policy; in `D1_.../registers/DECISION_REGISTER.csv` the matching accepted decisions are **BE-D1-DEC-02 to 04** (onboarding = create organization and invite members; the Workspace Admin alone issues invitations; the inviter assigns Viewer, Contributor or Reviewer, never Admin Grant). **BE-D1-DEC-30 is risk-qualified triage.** Please confirm which identifier you intend.

## Facts
- **[Verified]** Backend routes: `GET /auth/csrf/` -> `{csrfToken}`; `POST /auth/login/` takes exactly `{username, password}` and returns **204**; `GET /auth/session/` -> `{userId}`; `POST /auth/logout/` -> 204. Membership: `organizations`, `organizations/<id>/invitations`, `invitations/accept` (`{invitation_token}`), member `role` and `status`. Invitation recipients are numeric user ids.
- **[Verified]** Cookies are `__Host-globiq-session` and `__Host-globiq-csrf`, `Secure`, `HttpOnly`, `SameSite=Lax`; `SECURE_SSL_REDIRECT = True`; the CSRF cookie is not readable by JavaScript, so the token comes from the JSON body. No CORS handling exists.
- **[Verified]** The frontend client posts `{email, password, remember}` to un-prefixed paths without CSRF, and expects eight routes the Backend lacks (register, verify-email, password-reset, company, profile).
- **[Inferred]** Django's CSRF failure returns HTML, not JSON; the client must tolerate a non-JSON 403.

## Proposed contract
1. Same-origin `/auth` and `/membership` through a dev proxy over **HTTPS** (plain HTTP cannot log in).
2. `GET /auth/csrf/`, keep the token in memory, send it as `X-CSRFToken` on every write.
3. Login: `{username, password}`, `Content-Type: application/json`, `credentials: 'same-origin'`; success is 204 with no body. Session check: 200 with a positive integer `userId`; anything else is signed out. Logout: CSRF, 204.
4. Errors: read `detail` only from JSON bodies. 401 = authentication failed; 404 = not available (never show reason text); 409 = state conflict; 503 = try later. If N-1 is signed, read `error.message` instead.
5. Hide or flag off the screens that have no Backend route (register, verify-email, reset, profile, company create) until an explicit Backend WP exists.

## Options
A. Frontend moves to this contract (recommended, your input). B. Backend adds the frontend's routes: conflicts with BE-D1-DEC-02..04 and adds unaccepted account flows.

## Consequences
Registration, e-mail verification and reset remain demo-only. A reference implementation exists on the archived sprint branch (see N-4); it must be re-done as a normal frontend PR, not merged.

Founder signature: ____________________  Date: ____________
