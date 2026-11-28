import { useEffect } from 'react'
import { useLocation } from 'react-router-dom'

import { glideTo, jumpTo } from '../scroll/smoothScroll.js'

// ------------------------------------------------------------
// - New page            -> scroll to the top
// - Link with #section  -> scroll smoothly to that section
// ------------------------------------------------------------
export default function ScrollToTop() {
  const { pathname, hash } = useLocation()

  useEffect(() => {
    if (!hash) {
      jumpTo(0)
      return undefined
    }

    // Wait one tick so the new page has rendered.
    const timer = window.setTimeout(() => {
      const target = document.getElementById(hash.slice(1))

      if (target) {
        glideTo(target)
      }
    }, 80)

    return () => window.clearTimeout(timer)
  }, [pathname, hash])

  return null
}
