<img src="../../.github/assets/header-web.png" alt="Globiq Frontend" width="100%">

# Globiq Frontend (public pages)

React 18 + Vite 5 + react-router 6, plain CSS.

    npm install
    npm run dev      # http://localhost:5173
    npm run build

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
- The forms are validated on the screen. They are not connected to a Backend yet:
  set `AUTH_API_URL` in `src/config/auth.js` and the forms will call the endpoints
  listed in `src/services/authApi.js`.

## Pictures
- `public/img/r/` holds AVIF + WebP versions (several widths) of the big photos; `src/components/common/Picture.jsx` picks the right one.
  The list lives in `src/data/imageManifest.js`. Small pictures (products, articles, avatars) are only as sharp as their originals.
- The auth screens have a 50/50 layout, a floating form card and an animated dotted world map (`src/pages/auth/TradeMap.jsx`).

## After sign up (onboarding)
`src/pages/auth/onboarding/`: verify e-mail (6-digit code) -> company setup (create / join) -> complete profile -> all set.
They share one frame (header, progress bar, card). Without a Backend the code `472961` is accepted (any other code shows the
"wrong code" shake); see `DEMO_VERIFY_CODE` in `src/config/auth.js` and the endpoints listed in `src/services/authApi.js`.
