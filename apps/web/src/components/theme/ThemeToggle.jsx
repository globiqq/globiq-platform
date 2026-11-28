import { useId } from 'react'

import { useTheme } from '../../context/ThemeContext.jsx'

import './ThemeToggle.css'

// Rays of the sun, drawn once around the centre.
const RAYS = [0, 45, 90, 135, 180, 225, 270, 315]

export default function ThemeToggle() {
  const { isDark, toggleTheme } = useTheme()

  // Two toggles exist (desktop + mobile), so each needs its own mask id.
  const maskId = `theme-toggle-mask-${useId().replace(/:/g, '')}`

  return (
    <button
      type="button"
      className={`theme-toggle ${isDark ? 'is-dark' : 'is-light'}`}
      onClick={toggleTheme}
      aria-label={isDark ? 'Switch to light mode' : 'Switch to dark mode'}
      aria-pressed={isDark}
    >
      {/*
        One shape that turns into the other:
        a disc with a second disc cutting into it is the moon,
        the cutting disc slides away and rays appear for the sun.
      */}
      <svg className="theme-toggle__svg" viewBox="0 0 24 24" aria-hidden="true">
        <defs>
          <mask id={maskId}>
            <rect width="24" height="24" fill="#fff" />
            <circle className="theme-toggle__cut" cx="18" cy="7" r="7.5" fill="#000" />
          </mask>
        </defs>

        <circle
          className="theme-toggle__disc"
          cx="12"
          cy="12"
          r="8.2"
          fill="currentColor"
          mask={`url(#${maskId})`}
        />

        <g className="theme-toggle__rays" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round">
          {RAYS.map((angle) => (
            <line
              key={angle}
              x1="12"
              y1="2.4"
              x2="12"
              y2="4.6"
              transform={`rotate(${angle} 12 12)`}
            />
          ))}
        </g>
      </svg>
    </button>
  )
}
