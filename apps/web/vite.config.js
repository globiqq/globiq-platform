import { existsSync, readFileSync } from 'node:fs'

import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'

// ------------------------------------------------------------
// "dp" = one pixel of the supplied auth design (1672 x 941).
// In src/pages/auth/*.css, write sizes like `font-size: 22dp`;
// this turns them into `calc(22 * var(--u))`, so the whole screen
// scales together with the window (see the --u variable in auth.css).
// ------------------------------------------------------------
const dpUnit = {
  postcssPlugin: 'globiq-dp-unit',
  Declaration(decl) {
    const file = decl.source && decl.source.input && decl.source.input.file

    if (!file || !/[\\/]auth[\\/]/.test(file) || !decl.value.includes('dp')) {
      return
    }

    decl.value = decl.value.replace(
      /(-?\d*\.?\d+)dp\b/g,
      (_, number) => `calc(${number} * var(--u))`,
    )
  },
}

// ------------------------------------------------------------
// Local session server (apps/api/SESSION_API.md). The session cookies are
// __Host- cookies, so the page must be served over HTTPS on the same origin.
// The certificate is read from .devenv/web-tls/ (ignored by Git), see README.md.
// ------------------------------------------------------------
const tlsFile = (name) => new URL(`../../.devenv/web-tls/${name}`, import.meta.url)
const https = existsSync(tlsFile('key.pem')) && existsSync(tlsFile('cert.pem'))
  ? { key: readFileSync(tlsFile('key.pem')), cert: readFileSync(tlsFile('cert.pem')) }
  : undefined

// Only the API routes are proxied: the pictures of the auth pages also live under /auth/.
const proxy = {
  '^/auth/(csrf|login|session|logout|context)/': {
    target: 'http://127.0.0.1:8000',
    changeOrigin: false,
    xfwd: false,
    configure(server) {
      server.on('proxyReq', (out, req) => {
        for (const name of out.getHeaderNames()) {
          if (name === 'forwarded' || name.startsWith('x-forwarded-')) out.removeHeader(name)
        }
        out.setHeader('X-Forwarded-For', req.socket.remoteAddress)
        out.setHeader('X-Forwarded-Proto', req.socket.encrypted ? 'https' : 'http')
      })
    },
  },
}

// ------------------------------------------------------------
// Content-Security-Policy for the built site: scripts only from our own origin,
// and requests only to it (plus the optional API addresses the build was given).
// The dev server is left alone, its hot reload needs inline scripts.
// A <meta> policy cannot set frame-ancestors: the web server has to (README).
// ------------------------------------------------------------
function contentSecurityPolicy(env) {
  const originOf = (value) => (/^https?:\/\//.test(value || '') ? new URL(value).origin : null)
  const agent = originOf(env.VITE_LOCAL_AGENT_URL)
  const list = (...sources) => sources.filter(Boolean).join(' ')

  const policy = [
    "default-src 'self'",
    "script-src 'self'",
    "style-src 'self' 'unsafe-inline'",
    list("img-src 'self' data: blob:", agent),
    "font-src 'self' data:",
    list("connect-src 'self'", originOf(env.VITE_AUTH_API_URL), originOf(env.VITE_CONTACT_API_URL), agent),
    list("frame-src 'self' blob:", agent),
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self'",
  ].join('; ')

  return {
    name: 'globiq-csp',
    apply: 'build',
    transformIndexHtml: () => [
      { tag: 'meta', attrs: { 'http-equiv': 'Content-Security-Policy', content: policy }, injectTo: 'head-prepend' },
    ],
  }
}

export default defineConfig(({ mode }) => ({
  plugins: [react(), contentSecurityPolicy(loadEnv(mode, process.cwd(), 'VITE_'))],
  css: {
    postcss: {
      plugins: [dpUnit],
    },
  },
  server: {
    // This machine only: the proxy reaches a synthetic server meant for one developer.
    host: 'localhost',
    port: 5173,
    https,
    proxy,
  },
}))
