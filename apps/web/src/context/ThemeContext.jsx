import { flushSync } from 'react-dom'
import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
} from 'react'

const STORAGE_KEY = 'globiq-theme'

// How long (ms) the colour fade class stays on the page.
const FADE_MS = 600

const ThemeContext = createContext(null)

// Night mode is switched off for now: the site is always in day mode.
// Set NIGHT_MODE_ENABLED to true (and put the toggles back) to bring it back.
const NIGHT_MODE_ENABLED = false

function readInitialTheme() {
  if (!NIGHT_MODE_ENABLED) {
    document.documentElement.setAttribute('data-theme', 'light')
    try {
      localStorage.removeItem(STORAGE_KEY)
    } catch (error) {
      // ignore
    }
    return 'light'
  }

  const fromDom = document.documentElement.getAttribute('data-theme')
  return fromDom === 'dark' ? 'dark' : 'light'
}

function prefersReducedMotion() {
  return window.matchMedia('(prefers-reduced-motion: reduce)').matches
}

export function ThemeProvider({ children }) {
  const [theme, setTheme] = useState(readInitialTheme)
  const timerRef = useRef(0)

  // Remove the pending timer when the provider unmounts.
  useEffect(() => {
    return () => window.clearTimeout(timerRef.current)
  }, [])

  // The browser takes a picture of the old page and of the new page and
  // cross-fades the two on the graphics card. The page is never covered
  // and no element has to animate its own colours, so it stays smooth
  // even on slow computers. Browsers without this feature switch with a
  // short, light colour fade instead.
  const toggleTheme = useCallback(() => {
    if (!NIGHT_MODE_ENABLED) return

    const root = document.documentElement
    const next = theme === 'dark' ? 'light' : 'dark'

    const apply = () => {
      root.setAttribute('data-theme', next)

      try {
        localStorage.setItem(STORAGE_KEY, next)
      } catch (error) {
        // Storage can be blocked. The theme still works for this visit.
      }

      flushSync(() => setTheme(next))
    }

    if (prefersReducedMotion()) {
      apply()
      return
    }

    window.clearTimeout(timerRef.current)

    if (typeof document.startViewTransition === 'function') {
      root.classList.add('theme-switching')

      const transition = document.startViewTransition(apply)

      transition.finished.finally(() => {
        root.classList.remove('theme-switching')
      })

      return
    }

    root.classList.add('theme-fade')
    apply()

    timerRef.current = window.setTimeout(() => {
      root.classList.remove('theme-fade')
    }, FADE_MS)
  }, [theme])

  const value = useMemo(
    () => ({
      theme,
      isDark: theme === 'dark',
      toggleTheme,
    }),
    [theme, toggleTheme],
  )

  return <ThemeContext.Provider value={value}>{children}</ThemeContext.Provider>
}

export function useTheme() {
  const context = useContext(ThemeContext)

  if (!context) {
    throw new Error('useTheme must be used inside <ThemeProvider>')
  }

  return context
}
