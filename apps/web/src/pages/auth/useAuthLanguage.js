import { useCallback, useEffect, useRef, useState } from 'react'

import { AUTH_TEXT } from './authI18n.js'

// ------------------------------------------------------------
// Current language of the auth / onboarding screens.
// It is remembered, and while one of these screens is open the page
// follows it (right-to-left for Arabic). The rest of the site is
// left-to-right, so everything is put back when the screen is left.
// ------------------------------------------------------------

const LANG_KEY = 'globiq-auth-lang'

function readSavedLanguage() {
  try {
    const saved = window.localStorage.getItem(LANG_KEY)
    return AUTH_TEXT[saved] ? saved : 'en'
  } catch (error) {
    return 'en'
  }
}

export function useAuthLanguage() {
  const [lang, setLangState] = useState(readSavedLanguage)
  const text = AUTH_TEXT[lang]
  const originalRef = useRef(null)

  const setLang = useCallback((next) => {
    if (!AUTH_TEXT[next]) return
    setLangState(next)

    try {
      window.localStorage.setItem(LANG_KEY, next)
    } catch (error) {
      // The choice just will not be remembered.
    }
  }, [])

  useEffect(() => {
    const root = document.documentElement

    if (!originalRef.current) {
      originalRef.current = { lang: root.getAttribute('lang'), dir: root.getAttribute('dir') }
    }

    root.setAttribute('lang', lang)
    root.setAttribute('dir', text.dir)
  }, [lang, text.dir])

  useEffect(
    () => () => {
      const root = document.documentElement
      const original = originalRef.current

      root.setAttribute('lang', (original && original.lang) || 'en')

      if (original && original.dir) root.setAttribute('dir', original.dir)
      else root.removeAttribute('dir')
    },
    [],
  )

  return { lang, setLang, text }
}
