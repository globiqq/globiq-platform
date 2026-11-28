import { useEffect, useRef } from 'react'

import { WORLD_DOTS } from '../../data/worldDots.js'

// ------------------------------------------------------------
// Background of the auth screens: a world map made of thousands of
// dots, tilted like a table seen in perspective, with trade routes
// that draw themselves between cities. A small plane follows each
// route, turns with the curve, and a pulse marks the arrival.
//
//   - dots are drawn ONCE on a hidden canvas, every frame only copies it
//   - two depth layers (dots / routes) move a little with the pointer
//   - it pauses when the tab is hidden or the map is off screen
//   - with "reduce motion" it shows the dots and a few still routes
// ------------------------------------------------------------

const MAP_W = 1440
const MAP_H = 560

// Dot positions: the generated path is a list of "M x yh0" points.
const DOTS = (() => {
  const points = []
  const pattern = /M(\d+) (\d+)h0/g
  let match = pattern.exec(WORLD_DOTS)

  while (match) {
    points.push([Number(match[1]), Number(match[2])])
    match = pattern.exec(WORLD_DOTS)
  }

  return points
})()

const toMap = (lon, lat) => [(lon + 180) * 4, (82 - lat) * 4]

const CITIES = {
  newYork: toMap(-74, 40.7),
  losAngeles: toMap(-118.2, 34),
  saoPaulo: toMap(-46.6, -23.5),
  rotterdam: toMap(4.5, 51.9),
  istanbul: toMap(29, 41),
  cairo: toMap(31.2, 30),
  lagos: toMap(3.4, 6.5),
  johannesburg: toMap(28, -26),
  dubai: toMap(55.3, 25.2),
  mumbai: toMap(72.9, 19),
  singapore: toMap(103.8, 1.3),
  shanghai: toMap(121.5, 31.2),
  tokyo: toMap(139.7, 35.7),
  sydney: toMap(151.2, -33.9),
}

// [from, to]. Some pairs also fly back the other way later on.
const ROUTES = [
  ['rotterdam', 'newYork'],
  ['dubai', 'shanghai'],
  ['singapore', 'sydney'],
  ['losAngeles', 'tokyo'],
  ['saoPaulo', 'lagos'],
  ['cairo', 'mumbai'],
  ['newYork', 'saoPaulo'],
  ['shanghai', 'losAngeles'],
  ['mumbai', 'rotterdam'],
  ['istanbul', 'dubai'],
  ['johannesburg', 'cairo'],
  ['tokyo', 'singapore'],
  ['newYork', 'rotterdam'],
  ['sydney', 'dubai'],
].map(([from, to]) => ({ from: CITIES[from], to: CITIES[to] }))

const FLIGHT_SECONDS = 5.6 // one route, from first glow to the end of its fade
const CYCLE_SECONDS = 11 // how often the same route starts again
const SLOT_SECONDS = 1.6 // routes start one after the other

// Colours of the map in day and night mode
const LIGHT_COLORS = { green: [28, 84, 36], maroon: [124, 8, 25], gold: [226, 180, 96], route: [160, 40, 52] }
const DARK_COLORS = { green: [150, 172, 128], maroon: [200, 58, 89], gold: [231, 201, 162], route: [231, 201, 162] }

let COLORS = LIGHT_COLORS

function hash(n) {
  const s = Math.sin(n * 91.3 + 17.7) * 43758.5453
  return s - Math.floor(s)
}

const clamp = (v, a, b) => Math.min(b, Math.max(a, v))
const easeInOut = (p) => 0.5 - 0.5 * Math.cos(Math.PI * clamp(p, 0, 1))
const rgba = (c, a) => `rgba(${c[0]},${c[1]},${c[2]},${a})`

export default function TradeMap({ paused = false }) {
  const pausedRef = useRef(paused)
  pausedRef.current = paused
  const wrapRef = useRef(null)
  const canvasRef = useRef(null)

  useEffect(() => {
    const wrap = wrapRef.current
    const canvas = canvasRef.current
    const ctx = canvas.getContext('2d')
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)')

    const dotsLayer = document.createElement('canvas')

    let width = 0
    let height = 0
    let dpr = 1
    let scale = 1
    let originX = 0
    let originY = 0
    let frame = 0
    let running = false
    let visible = true
    let clock = 0
    let last = 0

    const pointer = { x: 0, y: 0, tx: 0, ty: 0 }

    // ---------- Size and the static dots ----------
    const layout = () => {
      // layout size (not affected by the 3D tilt)
      width = Math.max(1, canvas.parentElement.offsetWidth)
      height = Math.max(1, canvas.parentElement.offsetHeight)
      dpr = Math.min(window.devicePixelRatio || 1, 1.25)

      canvas.width = Math.round(width * dpr)
      canvas.height = Math.round(height * dpr)
      dotsLayer.width = canvas.width
      dotsLayer.height = canvas.height

      // The map is a little wider than the screen so the edges can drift
      scale = (width * 1.04) / MAP_W
      originX = (width - MAP_W * scale) / 2
      originY = (height - MAP_H * scale) / 2

      const d = dotsLayer.getContext('2d')
      d.setTransform(dpr, 0, 0, dpr, 0, 0)
      d.clearRect(0, 0, width, height)

      DOTS.forEach(([x, y], i) => {
        const r = hash(i)
        const near = y / MAP_H // southern dots are "closer" in the tilted view
        const alpha = 0.34 + r * 0.4 + near * 0.14
        const radius = (1.1 + r * 1.1) * Math.max(0.85, scale * 1.2)
        const green = r > 0.1

        d.fillStyle = rgba(green ? COLORS.green : COLORS.maroon, alpha)
        d.beginPath()
        d.arc(originX + x * scale, originY + y * scale, radius, 0, Math.PI * 2)
        d.fill()
      })
    }

    const toScreen = (p) => [originX + p[0] * scale, originY + p[1] * scale]

    // Curved route: a bow that rises with the distance
    const curve = (route) => {
      const [x1, y1] = toScreen(route.from)
      const [x2, y2] = toScreen(route.to)
      const dist = Math.hypot(x2 - x1, y2 - y1)
      const cx = (x1 + x2) / 2
      const cy = (y1 + y2) / 2 - dist * 0.32

      return { x1, y1, x2, y2, cx, cy }
    }

    const pointOn = (c, u) => {
      const k = 1 - u
      return [
        k * k * c.x1 + 2 * k * u * c.cx + u * u * c.x2,
        k * k * c.y1 + 2 * k * u * c.cy + u * u * c.y2,
      ]
    }

    const angleOn = (c, u) => {
      const k = 1 - u
      const dx = 2 * k * (c.cx - c.x1) + 2 * u * (c.x2 - c.cx)
      const dy = 2 * k * (c.cy - c.y1) + 2 * u * (c.y2 - c.cy)
      return Math.atan2(dy, dx)
    }

    // ---------- Pieces ----------
    const ring = (x, y, progress, color, size) => {
      if (progress <= 0 || progress >= 1) return
      const r = size * (0.4 + progress * 2.4)
      ctx.beginPath()
      ctx.arc(x, y, r, 0, Math.PI * 2)
      ctx.strokeStyle = rgba(color, (1 - progress) * 0.7)
      ctx.lineWidth = 1.6
      ctx.stroke()

      const glow = ctx.createRadialGradient(x, y, 0, x, y, r)
      glow.addColorStop(0, rgba(color, (1 - progress) * 0.35))
      glow.addColorStop(1, rgba(color, 0))
      ctx.fillStyle = glow
      ctx.beginPath()
      ctx.arc(x, y, r, 0, Math.PI * 2)
      ctx.fill()
    }

    const city = (x, y, strength) => {
      ctx.fillStyle = rgba(COLORS.gold, 0.25 + strength * 0.6)
      ctx.beginPath()
      ctx.arc(x, y, 3.6 + strength * 1.6, 0, Math.PI * 2)
      ctx.fill()
      ctx.fillStyle = rgba([255, 247, 226], 0.9 * strength + 0.1)
      ctx.beginPath()
      ctx.arc(x, y, 1.7, 0, Math.PI * 2)
      ctx.fill()
    }

    const trail = (c, from, to, alpha) => {
      if (to - from < 0.005 || alpha <= 0) return

      const steps = Math.max(8, Math.round((to - from) * 54))
      let prev = pointOn(c, from)

      for (let i = 1; i <= steps; i += 1) {
        const u = from + ((to - from) * i) / steps
        const next = pointOn(c, u)
        const t = i / steps // 0 = old end of the trail, 1 = the head
        const a = alpha * Math.pow(t, 1.6)

        // soft glow under a thin bright line
        ctx.strokeStyle = rgba(COLORS.gold, a * 0.28)
        ctx.lineWidth = 6 * (0.3 + t * 0.7)
        ctx.lineCap = 'round'
        ctx.beginPath()
        ctx.moveTo(prev[0], prev[1])
        ctx.lineTo(next[0], next[1])
        ctx.stroke()

        ctx.strokeStyle = rgba(t > 0.55 ? COLORS.maroon : COLORS.route, a * 0.95)
        ctx.lineWidth = 1.2 + t * 1.3
        ctx.beginPath()
        ctx.moveTo(prev[0], prev[1])
        ctx.lineTo(next[0], next[1])
        ctx.stroke()

        prev = next
      }
    }

    // A small airplane seen from above, pointing along +x
    const plane = (x, y, angle, size, alpha, lift) => {
      ctx.save()

      // shadow on the "ground" grows with altitude
      ctx.fillStyle = `rgba(60,20,30,${0.16 * alpha})`
      ctx.beginPath()
      ctx.ellipse(x + 2 + lift * 10, y + 4 + lift * 12, size * 0.9, size * 0.35, angle, 0, Math.PI * 2)
      ctx.fill()

      ctx.translate(x, y)
      ctx.rotate(angle)
      ctx.scale(size / 10, size / 10)
      ctx.globalAlpha = alpha

      ctx.fillStyle = `rgb(${COLORS.maroon.join(',')})`
      ctx.strokeStyle = 'rgba(255,248,235,0.9)'
      ctx.lineWidth = 0.9
      ctx.beginPath()
      ctx.moveTo(11, 0)
      ctx.lineTo(3, -1.7)
      ctx.lineTo(-0.5, -10)
      ctx.lineTo(-3.4, -10)
      ctx.lineTo(-2.4, -1.8)
      ctx.lineTo(-8, -1.2)
      ctx.lineTo(-9.8, -4.6)
      ctx.lineTo(-11.4, -4.6)
      ctx.lineTo(-10.4, 0)
      ctx.lineTo(-11.4, 4.6)
      ctx.lineTo(-9.8, 4.6)
      ctx.lineTo(-8, 1.2)
      ctx.lineTo(-2.4, 1.8)
      ctx.lineTo(-3.4, 10)
      ctx.lineTo(-0.5, 10)
      ctx.lineTo(3, 1.7)
      ctx.closePath()
      ctx.fill()
      ctx.stroke()

      ctx.restore()
    }

    // ---------- One route at a given moment ----------
    const drawRoute = (route, index, time) => {
      const local = (time - index * SLOT_SECONDS) % CYCLE_SECONDS
      if (local < 0 || local > FLIGHT_SECONDS) {
        return
      }

      const a = local / FLIGHT_SECONDS
      const c = curve(route)

      const glowIn = clamp(a / 0.12, 0, 1)
      const p = easeInOut((a - 0.1) / 0.6)
      const arrive = clamp((a - 0.7) / 0.3, 0, 1)

      // 1. the departure city lights up
      city(c.x1, c.y1, a < 0.75 ? glowIn : 1 - arrive)
      ring(c.x1, c.y1, clamp(a / 0.22, 0, 1), COLORS.gold, 7)

      // 2. the route draws itself, with the plane at its head
      const tailStart = a < 0.7 ? Math.max(0, p - 0.45) : 0.55 + arrive * 0.45
      const lineAlpha = 1 - clamp((a - 0.82) / 0.18, 0, 1)
      if (a > 0.1) {
        trail(c, tailStart, Math.min(p, 1), lineAlpha)
      }

      if (a > 0.1 && p < 0.995) {
        const head = pointOn(c, p)
        const fadeIn = clamp(p / 0.06, 0, 1)
        const fadeOut = 1 - clamp((p - 0.93) / 0.07, 0, 1)
        const lift = Math.sin(Math.PI * p)
        const size = 11 + lift * 4.5

        plane(head[0], head[1], angleOn(c, p), size, fadeIn * fadeOut, lift)
      }

      // 3. the destination answers with a pulse
      if (a > 0.66) {
        const pulse = clamp((a - 0.66) / 0.28, 0, 1)
        city(c.x2, c.y2, pulse < 0.9 ? clamp(pulse * 3, 0, 1) : 1 - (pulse - 0.9) * 10)
        ring(c.x2, c.y2, pulse, COLORS.maroon, 8)
        ring(c.x2, c.y2, clamp(pulse - 0.18, 0, 1) / 0.82, COLORS.gold, 8)
      }
    }

    // ---------- Frame ----------
    const render = () => {
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
      ctx.clearRect(0, 0, width, height)

      // The two layers drift by different amounts: that is the depth
      pointer.x += (pointer.tx - pointer.x) * 0.06
      pointer.y += (pointer.ty - pointer.y) * 0.06

      ctx.drawImage(dotsLayer, pointer.x * 6, pointer.y * 4, width, height)

      ctx.save()
      ctx.translate(pointer.x * 14, pointer.y * 9)
      ROUTES.forEach((route, index) => drawRoute(route, index, clock))
      ctx.restore()

      wrap.style.setProperty('--tilt-x', `${pointer.y * -1.6}deg`)
      wrap.style.setProperty('--tilt-y', `${pointer.x * 2.6}deg`)
    }

    const tick = (now) => {
      const dt = Math.min((now - last) / 1000, 0.05)
      last = now

      // While the plane flies across the screen the map is covered: save the work
      if (pausedRef.current) {
        frame = window.requestAnimationFrame(tick)
        return
      }

      clock += dt
      render()
      frame = window.requestAnimationFrame(tick)
    }

    const start = () => {
      if (running || reduce.matches || !visible || document.hidden) return
      running = true
      last = performance.now()
      frame = window.requestAnimationFrame(tick)
    }

    const stop = () => {
      running = false
      window.cancelAnimationFrame(frame)
    }

    // ---------- Wiring ----------
    const readTheme = () => {
      COLORS = document.documentElement.getAttribute('data-theme') === 'dark' ? DARK_COLORS : LIGHT_COLORS
    }

    readTheme()
    layout()

    if (reduce.matches) {
      // A still picture: the dots and a few routes caught mid flight
      clock = 3.2
      render()
      clock = 9.5
    } else {
      render()
    }

    const onPointer = (event) => {
      pointer.tx = (event.clientX / window.innerWidth - 0.5) * 2
      pointer.ty = (event.clientY / window.innerHeight - 0.5) * 2
    }
    const onResize = () => {
      layout()
      if (!running) render()
    }
    const onVisibility = () => (document.hidden ? stop() : start())

    window.addEventListener('pointermove', onPointer, { passive: true })
    window.addEventListener('resize', onResize)
    document.addEventListener('visibilitychange', onVisibility)

    const observer = new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting
      if (visible) start()
      else stop()
    })
    observer.observe(wrap)

    // night / day switch: redraw the dots in the other colours
    const themeObserver = new MutationObserver(() => {
      readTheme()
      layout()
      if (!running) render()
    })
    themeObserver.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] })

    const onMotion = () => (reduce.matches ? stop() : start())
    reduce.addEventListener('change', onMotion)

    start()

    return () => {
      stop()
      observer.disconnect()
      themeObserver.disconnect()
      reduce.removeEventListener('change', onMotion)
      window.removeEventListener('pointermove', onPointer)
      window.removeEventListener('resize', onResize)
      document.removeEventListener('visibilitychange', onVisibility)
    }
  }, [])

  return (
    <div className="au-map" ref={wrapRef} aria-hidden="true">
      <div className="au-map__table">
        <canvas className="au-map__canvas" ref={canvasRef} />
      </div>
    </div>
  )
}
