import { createContext, useCallback, useContext, useEffect, useLayoutEffect, useMemo, useState } from 'react'
import { useLocation } from 'react-router-dom'
import { APPEARANCE_KEY, applyAppearance, FONT_SCALES, PUBLIC_THEME_KEY, readAppearancePreference, resolveTheme, saveAppearancePreference } from './publicAppearance.js'

const ThemeContext = createContext(null)

export function ThemeProvider({ children }) {
  const { pathname } = useLocation()
  const [appearance, setPreference] = useState(readAppearancePreference)
  const [systemDark, setSystemDark] = useState(() => window.matchMedia('(prefers-color-scheme: dark)').matches)
  const theme = resolveTheme(appearance.theme, systemDark)

  useLayoutEffect(() => { applyAppearance(pathname, theme, appearance) }, [pathname, theme, appearance])

  useEffect(() => {
    const media = window.matchMedia('(prefers-color-scheme: dark)')
    const follow = event => setSystemDark(event.matches)
    const sync = event => {
      if ([PUBLIC_THEME_KEY, APPEARANCE_KEY, null].includes(event.key)) setPreference(readAppearancePreference())
    }
    media.addEventListener('change', follow)
    window.addEventListener('storage', sync)
    return () => { media.removeEventListener('change', follow); window.removeEventListener('storage', sync) }
  }, [])

  const setAppearance = useCallback(patch => {
    setPreference(current => {
      const next = { ...current, ...patch }
      if (!['light', 'dark', 'system'].includes(next.theme)) next.theme = current.theme
      if (!Object.hasOwn(FONT_SCALES, next.fontSize)) next.fontSize = current.fontSize
      saveAppearancePreference(next)
      return next
    })
  }, [])
  const setTheme = useCallback(next => setAppearance({ theme: next }), [setAppearance])
  const toggleTheme = useCallback(() => setTheme(theme === 'dark' ? 'light' : 'dark'), [theme, setTheme])
  const value = useMemo(() => ({ theme, isDark: theme === 'dark', toggleTheme, setTheme, appearance, setAppearance }), [theme, toggleTheme, setTheme, appearance, setAppearance])
  return <ThemeContext.Provider value={value}>{children}</ThemeContext.Provider>
}

export function useTheme() {
  const context = useContext(ThemeContext)
  if (!context) throw new Error('useTheme must be used inside <ThemeProvider>')
  return context
}
