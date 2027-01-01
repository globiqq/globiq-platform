import { useEffect, useRef } from 'react'
import './HeroVoyage.css'

// Pins the home hero while the ship sails toward the visitor.
const W = 2560, H = 2150
const clamp = (v) => Math.min(1, Math.max(0, v))
const ease = (t) => t * t * (3 - 2 * t)

export default function HeroVoyage({ children }) {
  const root = useRef(null)

  useEffect(() => {
    const el = root.current
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return undefined
    el.classList.add('is-live')
    let frame = 0, p = 0

    const loop = (now) => {
      const hero = el.querySelector('.hero')
      const art = hero.querySelector('.hero__night-image:not(.hero__ship)')
      const ship = hero.querySelector('.hero__ship')
      const text = hero.querySelector('.hero__content')
      const vh = window.innerHeight, run = vh * 1.1
      const stick = Math.min(0, vh - hero.offsetHeight)
      hero.style.top = `${stick}px`
      el.style.height = `${hero.offsetHeight + run}px`

      p += (clamp((stick - el.getBoundingClientRect().top) / run) - p) * 0.06
      const near = ease(p)

      if (art && ship) {
        const { offsetWidth: w, offsetHeight: h } = ship
        const s = Math.max(w / W, h / H)
        const origin = `${(w - W * s) / 2 + 0.51 * W * s}px ${h - H * s + 0.96 * H * s}px`
        const swell = Math.sin(now / 1100) * 1.5
        art.style.transformOrigin = ship.style.transformOrigin = origin
        art.style.transform = `scale(${1 + 0.14 * near})`
        ship.style.transform = `translateY(${swell}px) scale(${1 + 1.15 * near})`
      }
      const gone = ease(clamp(p / 0.45))
      text.style.opacity = 1 - gone
      text.style.transform = `translateY(${-70 * gone}px)`
      text.style.visibility = gone > 0.98 ? 'hidden' : ''
      frame = requestAnimationFrame(loop)
    }
    frame = requestAnimationFrame(loop)
    return () => cancelAnimationFrame(frame)
  }, [])

  return <div className="hero-voyage" ref={root}>{children}</div>
}
