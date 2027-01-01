import { useLayoutEffect } from 'react'

// These are the existing site's equivalents of the reference's headings,
// cards, proof strip and two footer rows.
const UNITS = '.page section:not(.hero):not(:has(.reveal, .stats-strip, .hero)), .reveal:not(.stats-strip), .stats-strip__stat, .stats-strip__quote, .site-footer__top, .site-footer__bottom'

export default function usePublicReveals(pathname, enabled) {
  useLayoutEffect(() => {
    const page = document.querySelector('.page')
    if (!enabled || !page) return undefined

    const motion = window.matchMedia('(prefers-reduced-motion: reduce)')
    const seen = new WeakSet()
    const pending = new Set()
    let frame = 0
    let nextStart = 0

    function finish(element) {
      pending.delete(element)
      delete element.dataset.publicReveal
      element.style.removeProperty('--public-reveal-delay')
    }

    function check() {
      frame = 0
      const height = window.innerHeight
      const atEnd = window.scrollY + height >= document.documentElement.scrollHeight - 4
      const now = performance.now()
      for (const element of pending) {
        if (!page.contains(element) || motion.matches) {
          finish(element)
          continue
        }
        const bounds = element.getBoundingClientRect()
        if (!bounds.height || bounds.top > height) continue
        if (bounds.bottom <= 0) {
          finish(element)
          continue
        }
        // Flow cards have a cell around the reveal wrapper. Use that cell
        // to determine their visual row on both wide and narrow layouts.
        const cell = element.parentElement.classList.contains('flow-row__cell') ? element.parentElement : element
        const row = Array.from(cell.parentElement.children).filter(sibling =>
          sibling.matches(UNITS + ', .flow-row__cell') && Math.abs(sibling.offsetTop - cell.offsetTop) < 24
        )
        const step = Math.min(0.1, 0.5 / Math.max(row.length - 1, 1))
        const trigger = height * (0.92 - Math.max(0, row.indexOf(cell)) * step)
        if (!atEnd && bounds.top > trigger) continue
        const delay = Math.min(Math.max(nextStart - now, 0), 900)
        nextStart = now + delay + 120
        element.style.setProperty('--public-reveal-delay', `${Math.round(delay)}ms`)
        element.dataset.publicReveal = 'in'
        pending.delete(element)
      }
    }

    function schedule() {
      if (!frame && pending.size) frame = requestAnimationFrame(check)
    }

    function register(element) {
      if (seen.has(element)) return
      seen.add(element)
      if (motion.matches) return
      element.dataset.publicReveal = 'wait'
      pending.add(element)
    }

    function collect(root) {
      if (!(root instanceof Element)) return
      if (root.matches(UNITS)) register(root)
      root.querySelectorAll(UNITS).forEach(register)
    }

    function showFocused(event) {
      for (let el = event.target.closest('[data-public-reveal]'); el; el = el.parentElement?.closest('[data-public-reveal]')) {
        finish(el)
      }
    }

    function showAll() {
      page.querySelectorAll('[data-public-reveal]').forEach(finish)
    }

    function settle(event) {
      if (event.animationName === 'public-night-rise') finish(event.target)
    }

    collect(page)
    check()
    const changes = new MutationObserver(records => {
      for (const record of records) record.addedNodes.forEach(collect)
      schedule()
    })
    changes.observe(page, { subtree: true, childList: true })
    const resized = window.ResizeObserver ? new ResizeObserver(schedule) : null
    resized?.observe(page)
    page.addEventListener('animationend', settle)
    page.addEventListener('focusin', showFocused)
    window.addEventListener('scroll', schedule, { passive: true })
    window.addEventListener('resize', schedule)
    window.addEventListener('beforeprint', showAll)
    motion.addEventListener('change', showAll)
    return () => {
      cancelAnimationFrame(frame)
      changes.disconnect()
      resized?.disconnect()
      page.removeEventListener('animationend', settle)
      page.removeEventListener('focusin', showFocused)
      window.removeEventListener('scroll', schedule)
      window.removeEventListener('resize', schedule)
      window.removeEventListener('beforeprint', showAll)
      motion.removeEventListener('change', showAll)
      showAll()
    }
  }, [pathname, enabled])
}
