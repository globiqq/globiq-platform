import { useLayoutEffect } from 'react'

// Preserve the reference positions, adding space only when actual text wraps.
export default function useHeroSpacing(contentRef, pathname, isDark) {
  useLayoutEffect(() => {
    const content = contentRef.current
    if (!content) return
    const units = Array.from(content.children)
    let frame
    let disposed = false

    function measure() {
      units.forEach(element => element.style.removeProperty('top'))
      if (innerWidth < 900) return
      const gap = Math.max(14, Math.min(24, innerWidth * .01))
      let bottom = -Infinity
      for (const element of units) {
        if (!element.getClientRects().length || !element.offsetHeight || getComputedStyle(element).visibility === 'hidden') continue
        const bounds = { top: element.offsetTop, bottom: element.offsetTop + element.offsetHeight }
        const correction = Math.max(0, bottom + gap - bounds.top)
        if (correction) element.style.top = element.offsetTop + correction + 'px'
        bottom = bounds.bottom + correction
      }
    }

    function schedule() {
      cancelAnimationFrame(frame)
      frame = requestAnimationFrame(measure)
    }

    measure()
    const observer = new ResizeObserver(schedule)
    units.forEach(element => observer.observe(element))
    window.addEventListener('resize', schedule)
    content.addEventListener('animationend', schedule)
    document.fonts.ready.then(() => { if (!disposed) schedule() })
    return () => {
      disposed = true
      cancelAnimationFrame(frame)
      observer.disconnect()
      window.removeEventListener('resize', schedule)
      content.removeEventListener('animationend', schedule)
      units.forEach(element => element.style.removeProperty('top'))
    }
  }, [contentRef, pathname, isDark])
}
