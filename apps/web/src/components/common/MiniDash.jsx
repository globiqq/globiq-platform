import Icon from './Icon.jsx'
import Reveal from './Reveal.jsx'

import './MiniDash.css'

// ------------------------------------------------------------
// A small drawing of the Globiq app, used as a "screenshot" on
// the Trade Teams and Security pages.
//   items:  sidebar entries  [{ icon, label }]
//   active: label of the selected entry
// ------------------------------------------------------------
export function MiniDash({ items, active, title, badge, children }) {
  return (
    <Reveal direction="zoom" className="minidash card">
      <aside className="minidash__side">
        <strong className="minidash__brand">
          <Icon name="leaf" size={18} /> Globiq
        </strong>

        <ul>
          {items.map((item) => (
            <li key={item.label} className={item.label === active ? 'is-active' : ''}>
              <Icon name={item.icon} size={15} />
              {item.label}
            </li>
          ))}
        </ul>
      </aside>

      <div className="minidash__main">
        <header className="minidash__head">
          <strong>{title}</strong>
          {badge && <span>{badge}</span>}
        </header>

        {children}
      </div>
    </Reveal>
  )
}

// Line chart with soft area (SVG, no library)
export function MiniLine({ points = [8, 12, 11, 15, 18, 17, 22, 21, 26, 30], height = 90 }) {
  const w = 320
  const max = Math.max(...points) + 4
  const step = w / (points.length - 1)
  const coords = points.map((p, i) => [i * step, height - (p / max) * (height - 8)])
  const line = coords.map(([x, y], i) => `${i ? 'L' : 'M'}${x.toFixed(1)} ${y.toFixed(1)}`).join(' ')

  return (
    <svg className="minidash__chart" viewBox={`0 0 ${w} ${height}`} preserveAspectRatio="none" aria-hidden="true">
      <path d={`${line} L${w} ${height} L0 ${height} Z`} fill="var(--green-bright)" opacity="0.14" />
      <path d={line} fill="none" stroke="var(--green-bright)" strokeWidth="2" strokeLinejoin="round" />
      {coords.map(([x, y], i) => (
        <circle key={i} cx={x} cy={y} r="2.6" fill="var(--bg-elevated)" stroke="var(--green-bright)" strokeWidth="1.6" />
      ))}
    </svg>
  )
}
