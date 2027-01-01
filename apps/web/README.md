<img src="../../.github/assets/header-web.png" alt="Globiq Frontend" width="100%">

# Globiq Frontend (public pages)

React 18 + Vite 5 + react-router 6, plain CSS.

    npm install
    npm run dev      # http://localhost:5173
    npm run build
    npm test         # every tests/**/*.test.mjs (node:test, no extra packages)

Node 22 (see `.nvmrc`).

Splash plays once per tab. Add `?splash=1` to replay it.

## Where to change things
- `src/config/brand.js`    brand name, splash name (Glopiq), contact details
- `src/config/features.js` feature flags (search, verified badges, ask bar, supplier actions) and CONTACT_API_URL
- `src/styles/tokens.css`  all light / dark colors
- `src/data/`              placeholder data (stats, suppliers)

## Sign in / Sign up / Password reset
Four screens that share one split layout (`src/pages/auth/`):

| Path | Page |
| --- | --- |
| `/sign-in` | Sign In |
| `/sign-up` | Create account (`/get-started` redirects here) |
| `/forgot-password` | Send reset link |
| `/reset-password?token=...` | Set a new password |

- Moving between them plays the plane + smoke animation (`planeTransition.js`).
  It is skipped when the visitor prefers reduced motion.
- Sizes in `auth.css` are written in `dp` (one pixel of the 1672 x 941 design);
  `vite.config.js` turns them into `calc(N * var(--u))` so the screen scales with the window.
- The left picture (sky, map, routes, logo, port) is baked into `public/auth/bg-*.webp`;
  headline, paragraph and highlights are live text so they can be translated.
- Text is in `authI18n.js` (English + Arabic with RTL). Add a language by adding a key there.
- **Sign in and sign out are real** (VS-001, IC-EP01-SESSION v3.1.0, `src/services/sessionApi.js`).
  "Keep me signed in" and the social buttons are not part of the contract and do nothing.
- Sign up and password reset are not connected yet: set `AUTH_API_URL` in `src/config/auth.js`
  and they will call the endpoints listed in `src/services/authApi.js`.

## Sign in locally
Needs the session server (`apps/api/SESSION_API.md`) and HTTPS. Once, from the repository root:

    mkdir -p .devenv/web-tls
    openssl req -x509 -newkey rsa:2048 -nodes -days 30 -subj "/CN=localhost" \
      -addext "subjectAltName=DNS:localhost" \
      -keyout .devenv/web-tls/key.pem -out .devenv/web-tls/cert.pem

(or make a trusted one with `mkcert -key-file .devenv/web-tls/key.pem -cert-file .devenv/web-tls/cert.pem localhost`).
Then run `python scripts/dev/identity_server.py --port 8000` and, in `apps/web`, `npm run dev`,
and open https://localhost:5173/sign-in. The synthetic accounts are in
`.devenv/identity-server-vs001/accounts.json`.

## What opens after sign-in
`src/auth/WorkspaceGate.jsx` guards everything under `/dashboard`. It reads session, then context,
then session, and shows organization facts only when the three answers carry one session binding and
one user (IC-EP05-073). The screens:

| Context answer | Screen |
| --- | --- |
| `ACTIVE` | `WorkspaceShell`: organization, operational role, Admin Grant. No role and no grant shows a restricted notice |
| `NO_ACTIVE_MEMBERSHIP` | No workspace yet; contact the organization administrator |
| 403 `CONTEXT_ACCESS_DENIED` with the session's binding | Access is restricted |
| Anything else, or no answer in 10 s | The workspace could not be loaded; try again |

Every answer of the five `/auth/` routes must carry `Cache-Control` with `no-store` and `Vary` with
`Cookie`, errors included. `src/services/sessionApi.js` does not read an answer without them: the
workspace closes, and nothing that was on the screen stays. A proxy in front of the Backend must pass
both headers through.

No dashboard page is rendered, on purpose: they still hold mock data, including the local Document
Agent and review screens. Open one only when it reads real data that its own API authorizes.

## Pictures
- `public/img/r/` holds AVIF + WebP versions (several widths) of the big photos; `src/components/common/Picture.jsx` picks the right one.
  The list lives in `src/data/imageManifest.js`. Small pictures (products, articles, avatars) are only as sharp as their originals.
- The auth screens have a 50/50 layout, a floating form card and an animated dotted world map (`src/pages/auth/TradeMap.jsx`).

## After sign up (onboarding)
`src/pages/auth/onboarding/`: verify e-mail (6-digit code) -> company setup (create / join) -> complete profile -> all set.
They share one frame (header, progress bar, card). Without a Backend the code `472961` is accepted (any other code shows the
"wrong code" shake); see `DEMO_VERIFY_CODE` in `src/config/auth.js` and the endpoints listed in `src/services/authApi.js`.

## Continuous integration

[`.github/workflows/frontend-ci.yml`](../../.github/workflows/frontend-ci.yml), job `frontend-ci`.
It runs on every pull request, every push to `main`, and by hand (`workflow_dispatch`).
To run the same checks here, in `apps/web`, with the Node version in `.nvmrc`:

    npm ci --no-audit --no-fund
    npm test
    npm run build

It does not lint or type-check (neither is configured), audit dependencies, or open a browser.
The credential and large-file scans stay in the Docs integrity workflow.

When it fails, open the failed step in the run:

- **Install**: `package.json` and `package-lock.json` disagree (run `npm install` and commit both), or the registry could not be reached (re-run the job).
- **Tests**: run `npm test` locally. Fix the code, or the test if the intended behaviour changed. Do not skip or delete a test to get a green run.
- **Build**: run `npm run build` locally.

## Before this goes on a real server

The built site carries a Content-Security-Policy `<meta>` tag (see `vite.config.js`). The web
server still has to add what a tag cannot do:

| Response header | Value |
|---|---|
| `Content-Security-Policy` | `frame-ancestors 'none'` |
| `Strict-Transport-Security` | `max-age=31536000; includeSubDomains` |
| `X-Content-Type-Options` | `nosniff` |
| `Referrer-Policy` | `same-origin` |

Forward only `/auth/{csrf,login,session,logout,context}/` to the Backend. The rest of `/auth/`
holds the pictures of the sign-in pages. Never set `secure: false` on a proxy.

