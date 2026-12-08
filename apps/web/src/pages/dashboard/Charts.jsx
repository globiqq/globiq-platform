import { useMemo } from 'react'

import { WORLD_DOTS } from '../../data/worldDots.js'

const chartColor = (color) => /^#[0-9a-f]{6}$/i.test(color) ? `var(--db-chart-${color.slice(1).toLowerCase()}, ${color})` : color

// ------------------------------------------------------------
// Small charts drawn with SVG (no chart library needed).
// Every chart draws itself in with a short animation (see dashboard.css).
// ------------------------------------------------------------

// ---------- Donut with the total in the middle ----------
export function Donut({ data, size = 168, thickness = 24 }) {
  const sum = data.parts.reduce((total, part) => total + part.value, 0)
  const r = (size - thickness) / 2
  const c = 2 * Math.PI * r
  const gap = data.parts.length > 1 ? 2.2 : 0

  let offset = 0
  const arcs = data.parts.map((part, index) => {
    const length = (part.value / sum) * c
    const arc = { ...part, dash: Math.max(length - gap, 0.5), offset, index }
    offset += length
    return arc
  })

  return (
    <div className="db-donut" style={{ width: size, height: size }}>
      <svg viewBox={`0 0 ${size} ${size}`} role="img" aria-label={`${data.total} ${data.label}`}>
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="#efe9e2" strokeWidth={thickness} />
        {arcs.map((arc) => (
          <circle
            key={arc.label}
            className="db-donut__arc"
            cx={size / 2}
            cy={size / 2}
            r={r}
            fill="none"
            stroke={chartColor(arc.color)}
            strokeWidth={thickness}
            strokeDasharray={`${arc.dash} ${c}`}
            strokeDashoffset={-arc.offset}
            transform={`rotate(-90 ${size / 2} ${size / 2})`}
            style={{ '--len': arc.dash, '--d': `${arc.index * 0.18}s` }}
          />
        ))}
      </svg>

      <span className="db-donut__center">
        <strong>{data.total}</strong>
        <small>{data.label}</small>
      </span>
    </div>
  )
}

// Legend next to a donut: colour dot, label, value (percent)
export function Legend({ data }) {
  const sum = data.parts.reduce((total, part) => total + part.value, 0)

  return (
    <ul className="db-legend">
      {data.parts.map((part) => (
        <li key={part.label}>
          <i style={{ background: chartColor(part.color) }} />
          <span>{part.label}</span>
          <b>{part.text || `${part.value} (${((part.value / sum) * 100).toFixed(1)}%)`}</b>
        </li>
      ))}
    </ul>
  )
}

// ---------- Line chart with a soft green area ----------
export function LineChart({ data, height = 200, width = 480, label }) {
  const left = 44
  const right = 26
  const top = 16
  const bottom = 30
  const innerW = width - left - right
  const innerH = height - top - bottom

  const x = (i) => left + (i * innerW) / (data.values.length - 1)
  const y = (v) => top + innerH - (v / data.max) * innerH
  const ticks = []
  for (let v = 0; v <= data.max; v += data.step) ticks.push(v)

  const points = data.values.map((v, i) => [x(i), y(v)])
  const line = points.map(([px, py], i) => `${i ? 'L' : 'M'}${px.toFixed(1)} ${py.toFixed(1)}`).join(' ')
  const area = `${line} L${x(data.values.length - 1)} ${top + innerH} L${left} ${top + innerH} Z`
  const last = points[points.length - 1]

  // x labels are spread evenly under the chart
  const labelX = (i) => left + (i * innerW) / (data.labels.length - 1)

  return (
    <svg className="db-line" viewBox={`0 0 ${width} ${height}`} role="img" aria-label={label}>
      <defs>
        <linearGradient id="db-line-fill" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="var(--db-chart-line, #6f9a3c)" stopOpacity="0.32" />
          <stop offset="1" stopColor="var(--db-chart-line, #6f9a3c)" stopOpacity="0.02" />
        </linearGradient>
      </defs>

      {ticks.map((v) => (
        <g key={v}>
          <line x1={left} x2={width - right} y1={y(v)} y2={y(v)} className="db-line__grid" />
          <text x={left - 10} y={y(v) + 4} textAnchor="end" className="db-line__tick">
            {v.toLocaleString('en-US')}
          </text>
        </g>
      ))}

      {data.labels.map((text, i) => (
        <text key={text} x={labelX(i)} y={height - 8} textAnchor="middle" className="db-line__tick">
          {text}
        </text>
      ))}

      <path d={area} fill="url(#db-line-fill)" className="db-line__area" />
      <path d={line} className="db-line__path" pathLength="1" />

      {points.map(([px, py], i) => (
        <circle key={i} cx={px} cy={py} r="4.2" className="db-line__dot" style={{ '--d': `${0.6 + i * 0.04}s` }} />
      ))}

      {data.highlight && (
        <g transform={`translate(${last[0] - 30} ${last[1] - 34})`} className="db-line__bubble">
          <rect width="60" height="24" rx="7" />
          <text x="30" y="16.5" textAnchor="middle">
            {data.highlight}
          </text>
        </g>
      )}
    </svg>
  )
}

// ---------- Bars (values on top) ----------
export function BarChart({ data, max = 600, step = 100, label }) {
  const width = 420
  const height = 215
  const left = 36
  const top = 14
  const bottom = 40
  const innerW = width - left - 6
  const innerH = height - top - bottom
  const slot = innerW / data.length
  const barW = slot * 0.78
  const y = (v) => top + innerH - (v / max) * innerH
  const shades = ['#4d7326', '#86a856', '#a7c07a', '#b7cc8f', '#c8d8a8', '#d6e2bf']

  const ticks = []
  for (let v = 0; v <= max; v += step) ticks.push(v)

  return (
    <svg className="db-bars" viewBox={`0 0 ${width} ${height}`} role="img" aria-label={label}>
      {ticks.map((v) => (
        <g key={v}>
          <line x1={left} x2={width} y1={y(v)} y2={y(v)} className="db-line__grid" />
          <text x={left - 8} y={y(v) + 4} textAnchor="end" className="db-line__tick">
            {v}
          </text>
        </g>
      ))}

      {data.map((bar, i) => {
        const bx = left + i * slot + (slot - barW) / 2
        const words = bar.label.split(' ')

        return (
          <g key={bar.label}>
            <rect
              className="db-bars__bar"
              x={bx}
              y={y(bar.value)}
              width={barW}
              height={top + innerH - y(bar.value)}
              rx="3"
              fill={chartColor(shades[i % shades.length])}
              style={{ '--d': `${i * 0.08}s` }}
            />
            <text x={bx + barW / 2} y={y(bar.value) - 6} textAnchor="middle" className="db-bars__value">
              {bar.value}
            </text>
            {words.length > 1 && bar.label.length > 7 ? (
              <text x={bx + barW / 2} y={height - 22} textAnchor="middle" className="db-line__tick">
                <tspan x={bx + barW / 2}>{words[0]}</tspan>
                <tspan x={bx + barW / 2} dy="12">
                  {words.slice(1).join(' ')}
                </tspan>
              </text>
            ) : (
              <text x={bx + barW / 2} y={height - 22} textAnchor="middle" className="db-line__tick">
                {bar.label}
              </text>
            )}
          </g>
        )
      })}
    </svg>
  )
}

// ---------- Dotted globe (sidebar decoration) ----------
// The flat dotted world map is projected onto a sphere seen from space.
export function DotGlobe({ lon0 = 18, lat0 = 22, className = '' }) {
  const path = useMemo(() => {
    const R = 100
    const toRad = Math.PI / 180
    const sin0 = Math.sin(lat0 * toRad)
    const cos0 = Math.cos(lat0 * toRad)
    const parts = []
    const re = /M(\d+) (\d+)h0/g
    let m

    while ((m = re.exec(WORLD_DOTS))) {
      const lon = Number(m[1]) / 4 - 180
      const lat = 82 - Number(m[2]) / 4
      const dl = (lon - lon0) * toRad
      const phi = lat * toRad
      const cosc = sin0 * Math.sin(phi) + cos0 * Math.cos(phi) * Math.cos(dl)
      if (cosc <= 0.02) continue

      const px = 110 + R * Math.cos(phi) * Math.sin(dl)
      const py = 110 - R * (cos0 * Math.sin(phi) - sin0 * Math.cos(phi) * Math.cos(dl))
      const r = 0.55 + cosc * 0.75
      parts.push(`M${(px - r).toFixed(1)} ${py.toFixed(1)}a${r.toFixed(2)} ${r.toFixed(2)} 0 1 0 ${(2 * r).toFixed(2)} 0a${r.toFixed(2)} ${r.toFixed(2)} 0 1 0 ${(-2 * r).toFixed(2)} 0`)
    }

    return parts.join('')
  }, [lon0, lat0])

  return (
    <svg className={`db-globe ${className}`} viewBox="0 0 220 220" aria-hidden="true">
      <defs>
        <radialGradient id="db-globe-shade" cx="38%" cy="32%" r="70%">
          <stop offset="0" stopColor="#fff" stopOpacity="0.16" />
          <stop offset="1" stopColor="#fff" stopOpacity="0" />
        </radialGradient>
      </defs>
      <circle cx="110" cy="110" r="102" fill="url(#db-globe-shade)" />
      <circle cx="110" cy="110" r="101" fill="none" stroke="rgba(255,255,255,0.18)" />
      <path d={path} fill="rgba(255, 236, 232, 0.72)" />
      <g className="db-globe__route" fill="#ffd17a">
        <path d="M25 98Q106 24 193 92" fill="none" stroke="#e9a441" strokeWidth="1.5" />
        {[ [25,98], [70,65], [113,59], [157,69], [193,92] ].map(([cx,cy]) => <g key={cx}><circle cx={cx} cy={cy} r="7" opacity=".16" /><circle cx={cx} cy={cy} r="2.5" /></g>)}
      </g>
    </svg>
  )
}
