// Some pages draw pictures that follow the theme, so they need the app's ThemeProvider
// around them, as in App.jsx. The provider reads the system colour scheme when it first
// renders. Node has no window, so these tests get one that only answers that question.
import { load } from './loader.mjs'

export async function loadThemeProvider() {
  globalThis.window ??= {
    matchMedia: () => ({ matches: false, addEventListener() {}, removeEventListener() {} }),
  }
  return (await load('/src/context/ThemeContext.jsx')).ThemeProvider
}
