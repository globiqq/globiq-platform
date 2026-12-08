import { isFlowPath } from '../config/auth.js'

export const PUBLIC_THEME_KEY = 'globiq-theme'
export const APPEARANCE_KEY = 'globiq-appearance'
export const FONT_SCALES = { 'A−': 0.9, A: 1, 'A+': 1.15 }

export function isPublicPath(pathname) {
  const path = pathname.toLowerCase().replace(/\/+$/, '')
  return !isFlowPath(path) && path !== '/get-started' && !/^\/dashboard(?:\/|$)/.test(path)
}

export function isThemedPath() { return true }

export function readAppearancePreference() {
  let stored = {}, legacy = 'light'
  try {
    const value = JSON.parse(localStorage.getItem(APPEARANCE_KEY))
    if (value && typeof value === 'object' && !Array.isArray(value)) stored = value
    legacy = localStorage.getItem(PUBLIC_THEME_KEY)
  } catch { /* Use defaults when storage is unavailable or invalid. */ }
  return {
    ...stored,
    theme: ['light', 'dark', 'system'].includes(stored.theme) ? stored.theme : ['light', 'dark', 'system'].includes(legacy) ? legacy : 'light',
    fontSize: Object.hasOwn(FONT_SCALES, stored.fontSize) ? stored.fontSize : 'A',
  }
}

export function readPublicPreference() { return readAppearancePreference().theme }

export function resolveTheme(preference, systemDark = window.matchMedia('(prefers-color-scheme: dark)').matches) {
  return preference === 'system' ? (systemDark ? 'dark' : 'light') : preference === 'dark' ? 'dark' : 'light'
}

export function saveAppearancePreference(preference) {
  try {
    localStorage.setItem(APPEARANCE_KEY, JSON.stringify(preference))
    localStorage.setItem(PUBLIC_THEME_KEY, preference.theme)
  } catch { /* Settings still work for this visit if storage is blocked. */ }
}

export function applyAppearance(pathname, preference, appearance = readAppearancePreference()) {
  const theme = resolveTheme(preference)
  const root = document.documentElement
  root.toggleAttribute('data-public-site', isPublicPath(pathname))
  root.dataset.theme = theme
  root.dataset.themePreference = appearance.theme
  root.dataset.fontSize = appearance.fontSize
  root.style.setProperty('--gq-font-scale', FONT_SCALES[appearance.fontSize] || 1)
  root.style.colorScheme = theme
  document.querySelector('meta[name="theme-color"]')?.setAttribute('content', theme === 'dark' ? '#151217' : '#fbf5f1')
}
