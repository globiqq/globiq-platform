import { useEffect, useRef } from 'react'
import { geoGraticule, geoOrthographic, geoPath } from 'd3-geo'
import { feature } from 'topojson-client'
import landTopology from 'world-atlas/land-110m.json'

import { TIMELINE } from './splashTimeline.js'

// ------------------------------------------------------------
// The globe of the intro: a real world map drawn on canvases.
//
// It spins in from the Pacific and slows down until Europe and Africa
// face the front, exactly where the logo shows them.
//
// To keep the intro smooth it is built from three layers:
//   bottom : halo + ocean            (drawn once)
//   middle : continents + grid       (the only part redrawn while it spins)
//   top    : shading, gloss, gold arc (drawn once)
// The fade of its lower part is a CSS mask (see LogoEmblem.css).
//
// Everything is drawn in "logo units": the same 832 x 584 box that
// all other layers of the logo use.
// ------------------------------------------------------------

const LAND = feature(landTopology, landTopology.objects.land)
const GRID = geoGraticule().step([30, 30])()

// Canvas box inside the logo box (logo units)
export const GLOBE_BOX = { x: 223, y: -15, size: 500 }

// Globe centre and radius, measured on the logo, relative to the canvas
const CX = 252
const CY = 262
const RADIUS = 222

// Where the spin starts and where it must end
const FROM = { lon: -150, lat: 4 }
const TO = { lon: -2, lat: 21 }

const easeOut = (t) => 1 - Math.pow(1 - t, 3.2)

function begin(canvas, scale) {
  const ctx = canvas.getContext('2d')
  ctx.setTransform(1, 0, 0, 1, 0, 0)
  ctx.clearRect(0, 0, canvas.width, canvas.height)
  ctx.setTransform(scale, 0, 0, scale, 0, 0)
  return ctx
}

function makeProjection(lon, lat) {
  return geoOrthographic()
    .translate([CX, CY])
    .scale(RADIUS)
    .rotate([-lon, -lat])
    .clipAngle(90)
    .precision(1)
}

// The lower part of the globe melts away, as it does in the logo (the ship and
// the truck sit in front of it). Baked into each layer, so no CSS mask has to be
// re-rendered while the globe grows.
function melt(ctx) {
  const fade = ctx.createLinearGradient(0, CY + 20, 0, CY + RADIUS + 6)
  fade.addColorStop(0, 'rgba(0, 0, 0, 0)')
  fade.addColorStop(1, 'rgba(0, 0, 0, 0.96)')

  ctx.globalCompositeOperation = 'destination-out'
  ctx.fillStyle = fade
  ctx.fillRect(0, 0, GLOBE_BOX.size, GLOBE_BOX.size)
  ctx.globalCompositeOperation = 'source-over'
}

// ---------- bottom: halo and ocean ----------
function drawBottom(canvas, scale) {
  const ctx = begin(canvas, scale)
  const path = geoPath(makeProjection(TO.lon, TO.lat), ctx)

  const dark = isDark()
  const halo = ctx.createRadialGradient(CX, CY, RADIUS * 0.96, CX, CY, RADIUS + 26)
  const haloRgb = dark ? '231, 201, 162' : '232, 196, 120'
  halo.addColorStop(0, `rgba(${haloRgb}, ${dark ? 0.6 : 0.55})`)
  halo.addColorStop(0.5, `rgba(${haloRgb}, ${dark ? 0.2 : 0.16})`)
  halo.addColorStop(1, `rgba(${haloRgb}, 0)`)
  ctx.fillStyle = halo
  ctx.beginPath()
  ctx.arc(CX, CY, RADIUS + 26, 0, Math.PI * 2)
  ctx.fill()

  // Ocean: warm cream, lighter towards the light source
  const ocean = ctx.createRadialGradient(CX - 70, CY - 80, 10, CX - 30, CY - 30, RADIUS * 1.25)
  // at night: a deep blue ocean lit from the top left
  ocean.addColorStop(0, dark ? '#3e5873' : '#fffefb')
  ocean.addColorStop(0.6, dark ? '#1e2f42' : '#fbf3e4')
  ocean.addColorStop(1, dark ? '#10161f' : '#eddcc0')

  ctx.beginPath()
  path({ type: 'Sphere' })
  ctx.fillStyle = ocean
  ctx.fill()

  melt(ctx)
}

// ---------- middle: continents and grid (changes while spinning) ----------
function drawLand(canvas, scale, land, lit, lon, lat) {
  const ctx = begin(canvas, scale)
  const path = geoPath(makeProjection(lon, lat), ctx)

  ctx.beginPath()
  path(LAND)
  ctx.fillStyle = land
  ctx.fill()

  // light catching the continents
  ctx.fillStyle = lit
  ctx.fill()

  const dark = isDark()
  ctx.strokeStyle = dark ? 'rgba(210, 235, 190, 0.45)' : 'rgba(255, 253, 240, 0.5)'
  ctx.lineWidth = 1.2
  ctx.stroke()

  // Cream grid lines cut through the continents, like the logo
  ctx.beginPath()
  path(GRID)
  ctx.strokeStyle = dark ? 'rgba(231, 201, 162, 0.3)' : 'rgba(254, 249, 242, 0.78)'
  ctx.lineWidth = 1.6
  ctx.stroke()

  melt(ctx)
}

function makeLandPaints(ctx) {
  const land = ctx.createLinearGradient(CX - 200, CY - 220, CX + 200, CY + 220)
  const dark = isDark()
  land.addColorStop(0, dark ? '#8fbf57' : '#587a2a')
  land.addColorStop(0.5, dark ? '#5f8f33' : '#3b5a1b')
  land.addColorStop(1, dark ? '#3f6a22' : '#2b4413')

  const lit = ctx.createRadialGradient(CX - 90, CY - 100, 10, CX - 40, CY - 40, RADIUS * 1.1)
  lit.addColorStop(0, 'rgba(190, 220, 120, 0.4)')
  lit.addColorStop(0.55, 'rgba(120, 160, 60, 0.1)')
  lit.addColorStop(1, 'rgba(0, 0, 0, 0)')

  return { land, lit }
}

// ---------- top: depth, gloss and the gold crescent ----------
function drawTop(canvas, scale) {
  const ctx = begin(canvas, scale)
  const path = geoPath(makeProjection(TO.lon, TO.lat), ctx)

  const shade = ctx.createRadialGradient(CX - 50, CY - 60, RADIUS * 0.35, CX, CY, RADIUS)
  const shadeRgb = isDark() ? '2, 6, 24' : '60, 40, 10'
  shade.addColorStop(0, `rgba(${shadeRgb}, 0)`)
  shade.addColorStop(0.72, `rgba(${shadeRgb}, 0.06)`)
  shade.addColorStop(1, `rgba(${shadeRgb}, ${isDark() ? 0.45 : 0.18})`)
  ctx.beginPath()
  path({ type: 'Sphere' })
  ctx.fillStyle = shade
  ctx.fill()

  // Glossy highlight: it makes the flat map read as a ball
  const gloss = ctx.createRadialGradient(CX - 84, CY - 104, 2, CX - 84, CY - 104, 120)
  gloss.addColorStop(0, 'rgba(255, 255, 255, 0.5)')
  gloss.addColorStop(0.5, 'rgba(255, 255, 255, 0.13)')
  gloss.addColorStop(1, 'rgba(255, 255, 255, 0)')
  ctx.beginPath()
  path({ type: 'Sphere' })
  ctx.fillStyle = gloss
  ctx.fill()

  melt(ctx)

  // Thin gold crescent over the top of the globe, like in the logo
  const toRad = (deg) => (deg * Math.PI) / 180
  const start = toRad(-158)
  const end = toRad(8)

  const gradient = ctx.createLinearGradient(40, 40, 470, 250)
  gradient.addColorStop(0, 'rgba(201, 160, 96, 0)')
  gradient.addColorStop(0.2, '#c99f5e')
  gradient.addColorStop(0.65, '#e6c68b')
  gradient.addColorStop(1, '#b98c4a')

  ctx.beginPath()
  ctx.arc(248, 239, 214, start, end, false)
  ctx.arc(244, 244, 204, end, start, true)
  ctx.closePath()
  ctx.fillStyle = gradient
  ctx.fill()
}

function isDark() {
  return typeof document !== 'undefined' && document.documentElement.getAttribute('data-theme') === 'dark'
}

export default function GlobeCanvas({ reducedMotion = false }) {
  const bottomRef = useRef(null)
  const landRef = useRef(null)
  const topRef = useRef(null)

  useEffect(() => {
    const bottom = bottomRef.current
    const middle = landRef.current
    const top = topRef.current

    // Sharp on retina screens, but never more than 1.5x (keeps it light).
    const pixelRatio = Math.min(window.devicePixelRatio || 1, 1.5)
    const cssSize = middle.parentElement.getBoundingClientRect().width || GLOBE_BOX.size
    const side = Math.round(cssSize * pixelRatio)

    ;[bottom, middle, top].forEach((canvas) => {
      canvas.width = side
      canvas.height = side
    })

    const scale = side / GLOBE_BOX.size

    drawBottom(bottom, scale)
    drawTop(top, scale)

    const paints = makeLandPaints(middle.getContext('2d'))
    const paintLand = (lon, lat) => drawLand(middle, scale, paints.land, paints.lit, lon, lat)

    paintLand(FROM.lon, FROM.lat)

    if (reducedMotion) {
      paintLand(TO.lon, TO.lat)
      return undefined
    }

    const startAt = performance.now() + TIMELINE.globeStart * 1000
    const duration = (TIMELINE.globeDuration + 0.4) * 1000
    let frame = 0
    let lastDrawn = -1

    const tick = (now) => {
      const progress = Math.min(Math.max((now - startAt) / duration, 0), 1)

      // Redraw only when the globe has really turned a visible amount
      const eased = easeOut(progress)
      const step = Math.round(eased * 240)

      if (step !== lastDrawn || progress >= 1) {
        lastDrawn = step
        paintLand(
          FROM.lon + (TO.lon - FROM.lon) * eased,
          FROM.lat + (TO.lat - FROM.lat) * eased,
        )
      }

      // Stop drawing once the globe has settled.
      if (progress < 1) {
        frame = window.requestAnimationFrame(tick)
      }
    }

    frame = window.requestAnimationFrame(tick)

    return () => window.cancelAnimationFrame(frame)
  }, [reducedMotion])

  return (
    <div
      className="emblem__globe emblem__globe-canvas"
      style={{
        left: `${(GLOBE_BOX.x / 832) * 100}%`,
        top: `${(GLOBE_BOX.y / 584) * 100}%`,
        width: `${(GLOBE_BOX.size / 832) * 100}%`,
      }}
      aria-hidden="true"
    >
      <canvas ref={bottomRef} />
      <canvas ref={landRef} />
      <canvas ref={topRef} />
    </div>
  )
}
