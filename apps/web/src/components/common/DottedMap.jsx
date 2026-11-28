import { WORLD_DOTS } from '../../data/worldDots.js'

// ------------------------------------------------------------
// A dotted world map drawn as vector shapes, so it stays sharp at any
// size and on any screen (it replaces a small bitmap picture).
// Pins and dashed routes are placed with real longitude / latitude.
//
//   hub:  where every route starts (the exporter)
//   pins: the markets it sells to
// ------------------------------------------------------------

// The dot map is 1440 x 560: x = (lon + 180) * 4, y = (82 - lat) * 4
const project = ([lon, lat]) => [(lon + 180) * 4, (82 - lat) * 4]

const DEFAULT_HUB = [55.3, 25.2] // Dubai
const DEFAULT_PINS = [
  [-95, 45], // North America
  [-52, -12], // South America
  [104, 35], // China
  [134, -25], // Australia
]

function Pin({ x, y, hub = false }) {
  return (
    <g transform={`translate(${x} ${y})`} className={hub ? 'dotted-map__hub' : 'dotted-map__pin'}>
      <ellipse cx="0" cy="0" rx="9" ry="3.5" className="dotted-map__shadow" />
      <path d="M0 0C-9-14-14-21-14-29a14 14 0 0 1 28 0c0 8-5 15-14 29Z" className="dotted-map__drop" />
      <circle cx="0" cy="-29" r="5.2" className="dotted-map__eye" />
    </g>
  )
}

export default function DottedMap({
  hub = DEFAULT_HUB,
  pins = DEFAULT_PINS,
  label = 'World map',
  className = '',
}) {
  const [hx, hy] = project(hub)

  return (
    <svg
      className={`dotted-map ${className}`}
      viewBox="40 20 1400 490"
      role="img"
      aria-label={label}
      preserveAspectRatio="xMidYMid meet"
    >
      <path d={WORLD_DOTS} className="dotted-map__dots" />

      {pins.map((pin, index) => {
        const [x, y] = project(pin)
        const mx = (x + hx) / 2
        const my = (y + hy) / 2 - Math.hypot(x - hx, y - hy) * 0.22

        return (
          <path
            key={index}
            d={`M${hx} ${hy}Q${mx} ${my} ${x} ${y}`}
            className="dotted-map__route"
          />
        )
      })}

      {pins.map((pin, index) => {
        const [x, y] = project(pin)
        return <Pin key={index} x={x} y={y} />
      })}

      <Pin x={hx} y={hy} hub />
    </svg>
  )
}
