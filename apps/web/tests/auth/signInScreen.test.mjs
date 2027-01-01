// What US-001 says about the sign-in fields and that does not change how the screen looks.
import assert from 'node:assert/strict'
import { createRequire } from 'node:module'
import { after, before, test } from 'node:test'

import { close, load } from '../helpers/loader.mjs'
import { loadThemeProvider } from '../helpers/theme.mjs'

const require = createRequire(import.meta.url)
const { createElement: h } = require('react')
const { renderToStaticMarkup } = require('react-dom/server')
const { MemoryRouter } = require('react-router-dom')

let html

before(async () => {
  // The session controller opens a channel between tabs; in Node it would keep the process alive.
  globalThis.BroadcastChannel = undefined
  const ThemeProvider = await loadThemeProvider()
  const { AuthContext } = await load('/src/pages/auth/authContext.jsx')
  const { AUTH_TEXT } = await load('/src/pages/auth/authI18n.js')
  const SignIn = (await load('/src/pages/auth/SignIn.jsx')).default
  const shell = { t: AUTH_TEXT.en, lang: 'en', setLang() {}, go() {} }

  html = renderToStaticMarkup(
    h(MemoryRouter, { initialEntries: ['/sign-in'] },
      h(ThemeProvider, null, h(AuthContext.Provider, { value: shell }, h(SignIn)))),
  )
})

after(close)

const input = (name) => html.match(new RegExp(`<input[^>]*name="${name}"[^>]*>`))[0].toLowerCase()

test('the fields are declared as the story says', () => {
  assert.ok(input('email').includes('type="email"'))
  assert.ok(input('email').includes('autocomplete="username"'))
  assert.ok(input('email').includes('autocapitalize="none"'))
  assert.ok(input('password').includes('type="password"'))
  assert.ok(input('password').includes('autocomplete="current-password"'))
})
