import { useEffect } from 'react'
import './HeroVoyage.css'

// Calm scroll motion for every inner-page hero (home has its own, pinned).
// scene -> where the ship sits in the 2560x2150 picture (x, waterline)
export const BOATS = {
  'how-it-works': [0.674, 0.962],
  solutions: [0.792, 0.962],
  explore: [0.648, 0.929],
  about: [0.714, 0.957],
}
const W = 2560, H = 2150
const clamp = (v) => Math.min(1, Math.max(0, v))

export default function useHeroMotion(contentRef, scene) {
  useEffect(() => {
    const content = contentRef.current
    if (!content || scene === 'home' || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return undefined
    const hero = content.closest('.hero')
    let frame = 0, p = 0

    const loop = (now) => {
      p += (clamp(window.scrollY / hero.offsetHeight) - p) * 0.07
      const art = hero.querySelector('.hero__night-image:not(.hero__ship)')
      const ship = hero.querySelector('.hero__ship')
      if (art) {
        const [ox, oy] = BOATS[scene] || [0.5, 1]
        const { offsetWidth: w, offsetHeight: h } = art
        const s = Math.max(w / W, h / H)
        const origin = `${(w - W * s) / 2 + ox * W * s}px ${h - H * s + oy * H * s}px`
        art.style.transformOrigin = origin
        art.style.transform = `scale(${1 + 0.12 * p})`
        if (ship) {
          ship.style.transformOrigin = origin
          ship.style.transform = `translateY(${Math.sin(now / 1100) * 1.5}px) scale(${1 + 0.45 * p})`
        }
      }
      const gone = clamp((p - 0.2) / 0.6)
      content.style.opacity = 1 - gone
      content.style.transform = `translateY(${-60 * p}px)`
      frame = requestAnimationFrame(loop)
    }
    frame = requestAnimationFrame(loop)
    return () => cancelAnimationFrame(frame)
  }, [contentRef, scene])
}
