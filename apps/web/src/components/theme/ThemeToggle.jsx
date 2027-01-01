import { useEffect, useRef } from 'react'
import { flushSync } from 'react-dom'
import { useTheme } from '../../context/ThemeContext.jsx'
import './ThemeToggle.css'

// Six points between each pair of spokes give the expanding edge its scalloped shape.
const edge = Array.from({ length: 18 }, (_, index) => ({
  angle: index / 18 * 2 * Math.PI + Math.sin(index * 7.31) * 0.09,
  length: 1 + Math.sin(index * 3.17) * 0.07,
})).flatMap((start, index, spokes) => {
  const end = spokes[(index + 1) % spokes.length]
  const angle = end.angle + (index === spokes.length - 1 ? 2 * Math.PI : 0)
  return Array.from({ length: 6 }, (_, step) => {
    const t = step / 6
    const radius = (start.length + (end.length - start.length) * t) * (1 - 0.2 * Math.sin(Math.PI * t))
    const a = start.angle + (angle - start.angle) * t
    return [radius * Math.cos(a), radius * Math.sin(a)]
  })
})

function outline(x, y, radius) {
  const points = edge.map(([dx, dy]) => `${(x + dx * radius).toFixed(1)}px ${(y + dy * radius).toFixed(1)}px`)
  return `polygon(${points.join(',')})`
}

async function warmArtwork(night) {
  const hero = document.querySelector('.public-site [data-night-src]')
  if (!hero) return
  const src = night ? hero.dataset.nightSrc : hero.querySelector('img:not([data-theme-img="dark"])')?.currentSrc
  if (!src) return
  const image = new Image()
  image.src = src
  let timer
  try {
    await Promise.race([image.decode(), new Promise(resolve => { timer = window.setTimeout(resolve, 450) })])
  } catch {
    // A missing image must never prevent switching theme.
  } finally {
    clearTimeout(timer)
  }
}

export default function ThemeToggle() {
  const { isDark, toggleTheme } = useTheme()
  const active = useRef(null)
  useEffect(() => () => { active.current?.skipTransition() }, [])

  async function switchFrom(event) {
    const button = event.currentTarget
    const root = document.documentElement
    if (root.classList.contains('public-theme-switching')) return
    if (!document.startViewTransition || window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      toggleTheme()
      return
    }
    root.classList.add('public-theme-switching')
    let applied = false
    const commit = () => {
      if (!applied && button.isConnected) {
        applied = true
        flushSync(toggleTheme)
      }
    }
    try {
      await warmArtwork(!isDark)
      if (!button.isConnected) return
      const box = button.getBoundingClientRect()
      const x = box.left + box.width / 2
      const y = box.top + box.height / 2
      const radius = 1.45 * Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y))
      const transition = document.startViewTransition(commit)
      active.current = transition
      await transition.ready
      root.animate({ clipPath: [outline(x, y, 0), outline(x, y, radius)] }, {
        duration: 650, easing: 'cubic-bezier(.5, 0, .3, 1)', fill: 'both',
        pseudoElement: '::view-transition-new(root)',
      })
      await transition.finished
    } catch {
      active.current?.skipTransition()
      commit()
    } finally {
      root.classList.remove('public-theme-switching')
      active.current = null
    }
  }

  return (
    <button type="button" className="theme-toggle" aria-label="Night mode" aria-pressed={isDark}
      title={isDark ? 'Switch to light mode' : 'Switch to night mode'} onClick={switchFrom}>
      <svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor">
        <path d="M11.2 2.1a10 10 0 1 0 10.7 13.2A8.2 8.2 0 0 1 11.2 2.1Z" />
      </svg>
    </button>
  )
}
