// ------------------------------------------------------------
// Motion engine of the intro (everything that is not the globe).
//
// ONE animation loop moves the truck, the ship and the plane and draws
// the effects that belong to them on two canvases:
//
//   back canvas  : ground shadow, ship ripples, truck dust and speed
//                  lines, the plane's contrail (smoke)
//   front canvas : the smoke that flows along the green / gold line and
//                  turns into it
//
// Because the same loop knows where the plane is, its smoke starts exactly
// at its tail. The camera also swings gently from the side into the front
// while the pieces arrive, and the pieces shift by different amounts as it
// does, so the movement reads as depth instead of flat pictures sliding.
//
// All positions are "logo units": the 832 x 584 box that every layer of
// the logo uses.
// ------------------------------------------------------------

import { TIMELINE } from './splashTimeline.js'

const W = 832
const H = 584

const clamp = (v, a, b) => Math.min(b, Math.max(a, v))
const lerp = (a, b, t) => a + (b - a) * t
const easeOut = (p, power = 3) => 1 - Math.pow(1 - clamp(p, 0, 1), power)
const easeInOut = (p) => {
  const t = clamp(p, 0, 1)
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2
}

function hash(n) {
  const s = Math.sin(n * 127.1 + 311.7) * 43758.5453
  return s - Math.floor(s)
}

// A soft round picture: opaque in the middle, fading to nothing at the edge.
function sprite(size, stops) {
  const canvas = document.createElement('canvas')
  canvas.width = size
  canvas.height = size

  const ctx = canvas.getContext('2d')
  const gradient = ctx.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2)
  stops.forEach(([offset, color]) => gradient.addColorStop(offset, color))
  ctx.fillStyle = gradient
  ctx.fillRect(0, 0, size, size)

  return canvas
}

function makeSprites() {
  const dark = typeof document !== 'undefined' && document.documentElement.getAttribute('data-theme') === 'dark'

  const puff = (rgb, core = 0.95) =>
    sprite(128, [
      [0, `rgba(${rgb},${core})`],
      [0.5, `rgba(${rgb},${core * 0.55})`],
      [1, `rgba(${rgb},0)`],
    ])

  return {
    // grey-white smoke: it has to show on the cream background, so it is not pure white
    smoke: sprite(128, [
      [0, dark ? 'rgba(240,230,215,0.85)' : 'rgba(252,249,244,0.95)'],
      [0.45, dark ? 'rgba(170,155,140,0.5)' : 'rgba(214,203,191,0.62)'],
      [1, dark ? 'rgba(140,125,115,0)' : 'rgba(200,188,176,0)'],
    ]),
    dust: sprite(128, [
      [0, dark ? 'rgba(150,135,120,0.5)' : 'rgba(206,190,168,0.7)'],
      [0.6, dark ? 'rgba(120,108,98,0.25)' : 'rgba(190,172,150,0.3)'],
      [1, 'rgba(120,120,150,0)'],
    ]),
    green: puff('142,172,98', 0.8),
    gold: puff('232,198,136', 0.85),
    shade: dark ? puff('2,6,20', 0.5) : puff('150,132,112', 0.4),
  }
}

// ---------- The green / gold line (a smooth curve through these points) ----------
const LINE = [
  [48, 270],
  [78, 345],
  [130, 408],
  [215, 452],
  [320, 478],
  [430, 490],
  [535, 488],
  [630, 470],
  [705, 444],
  [766, 408],
]

// Catmull-Rom through the points, sampled once
const CURVE = (() => {
  const out = []
  const at = (i) => LINE[clamp(i, 0, LINE.length - 1)]

  for (let i = 0; i < LINE.length - 1; i += 1) {
    const p0 = at(i - 1)
    const p1 = at(i)
    const p2 = at(i + 1)
    const p3 = at(i + 2)

    for (let s = 0; s < 14; s += 1) {
      const t = s / 14
      const t2 = t * t
      const t3 = t2 * t

      out.push([
        0.5 * (2 * p1[0] + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3),
        0.5 * (2 * p1[1] + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3),
      ])
    }
  }

  out.push(LINE[LINE.length - 1])
  return out
})()

function curveAt(u) {
  const f = clamp(u, 0, 1) * (CURVE.length - 1)
  const i = Math.min(Math.floor(f), CURVE.length - 2)
  const k = f - i
  const a = CURVE[i]
  const b = CURVE[i + 1]
  return { x: lerp(a[0], b[0], k), y: lerp(a[1], b[1], k), nx: -(b[1] - a[1]), ny: b[0] - a[0] }
}

// ---------- Where each piece is at time t (seconds) ----------
// Offsets are in percent of the layer (the layer is the whole 832 x 584 box).

function truckAt(t) {
  const p = clamp((t - TIMELINE.truckStart) / TIMELINE.truckDuration, 0, 1)
  const e = easeOut(p, 3.4)

  return {
    p,
    x: lerp(-125, 0, e),
    y: -0.7 * Math.sin(p * Math.PI * 4) * Math.pow(1 - p, 1.5), // suspension
    rotate: 0.9 * Math.sin(p * Math.PI * 3) * Math.pow(1 - p, 1.2),
    opacity: clamp(p / 0.12, 0, 1),
    speed: Math.pow(1 - p, 2.4),
  }
}

function shipAt(t) {
  const p = clamp((t - TIMELINE.shipStart) / TIMELINE.shipDuration, 0, 1)
  const e = easeOut(p, 2.7)

  return {
    p,
    x: lerp(120, 0, e),
    y: 0.5 * Math.sin(p * Math.PI * 3.2) * Math.pow(1 - p, 1.4),
    rotate: 1.7 * Math.cos(p * Math.PI * 2.6) * Math.pow(1 - p, 1.5),
    opacity: clamp(p / 0.14, 0, 1),
  }
}

function planeAt(t) {
  const p = clamp((t - TIMELINE.planeStart) / TIMELINE.planeDuration, 0, 1)
  const ex = easeOut(p, 2.6)
  const ey = easeInOut(p)
  const lift = Math.pow(Math.sin(Math.PI * p), 2) * (1 - p)

  return {
    p,
    x: lerp(-70, 0, ex),
    y: lerp(60, 0, ey) - 7 * lift,
    scale: lerp(0.5, 1, easeOut(p, 2.4)),
    rotate: lerp(-14, 0, ey) + 4 * Math.sin(Math.PI * p) * (1 - p),
    opacity: clamp(p / 0.12, 0, 1),
  }
}

// ---------- The engine ----------

export function createSplashFx({ back, front, scene, layers, scale, unit }) {
  const sprites = makeSprites()
  const backCtx = back.getContext('2d')
  const frontCtx = front.getContext('2d')

  const particles = []
  let seed = 1
  let raf = 0
  let startedAt = 0
  let lastT = 0
  let lastPlaneTail = null
  let lastWheelX = null
  let lineHead = 0

  const sizeCanvas = (canvas) => {
    canvas.width = Math.round(W * scale)
    canvas.height = Math.round(H * scale)
  }

  sizeCanvas(back)
  sizeCanvas(front)

  const spawn = (kind, x, y, extra = {}) => {
    seed += 1
    particles.push({
      kind,
      x,
      y,
      age: 0,
      seedValue: seed,
      ...extra,
    })
  }

  // ---------- Particle behaviour ----------
  const update = (dt) => {
    for (let i = particles.length - 1; i >= 0; i -= 1) {
      const p = particles[i]
      p.age += dt

      if (p.age >= p.life) {
        particles.splice(i, 1)
        continue
      }

      if (p.kind === 'line') {
        // the smoke is pulled onto the line, so it condenses into it
        const k = easeInOut(p.age / p.life)
        p.x = lerp(p.sx, p.cx, k * 0.6) + Math.sin(p.age * 5 + p.phase) * 5
        p.y = lerp(p.sy, p.cy, k * 0.6) - p.age * 16
      } else {
        p.x += p.vx * dt
        p.y += p.vy * dt
      }
    }
  }

  const drawParticles = () => {
    backCtx.globalAlpha = 1
    frontCtx.globalAlpha = 1

    for (const p of particles) {
      const life = p.age / p.life
      const grow = p.r0 + (p.r1 - p.r0) * easeOut(life, 2)
      const ctx = p.kind === 'line' ? frontCtx : backCtx

      let alpha
      if (p.kind === 'line') {
        alpha = Math.sin(Math.PI * Math.pow(life, 0.8)) * 0.5
      } else {
        alpha = Math.pow(1 - life, 1.5) * p.a
      }

      if (alpha <= 0.01) continue

      if (p.kind === 'contrail') {
        ctx.globalAlpha = alpha * 0.45
        ctx.drawImage(sprites.shade, p.x - grow, p.y - grow + grow * 0.18, grow * 2, grow * 2)
      }

      ctx.globalAlpha = alpha
      ctx.drawImage(p.sprite, p.x - grow, p.y - grow, grow * 2, grow * 2)
    }
  }

  // ---------- Effects that depend on the pieces ----------
  const emitFromPieces = (t, dt) => {
    const truck = truckAt(t)
    const plane = planeAt(t)

    // Truck: dust behind the rear wheels while it brakes
    if (truck.p > 0 && truck.p < 0.95 && truck.speed > 0.03) {
      const wheelX = 612 + (truck.x / 100) * W

      if (lastWheelX !== null) {
        const steps = Math.max(1, Math.ceil(Math.abs(wheelX - lastWheelX) / 8))

        for (let i = 1; i <= steps; i += 1) {
          const r = hash(seed + i * 2)
          const x = lerp(lastWheelX, wheelX, i / steps)

          spawn('dust', x - 6 + r * 10, 468 - r * 8, {
            vx: -30 - truck.speed * 90 * (0.4 + r),
            vy: -(6 + r * 22),
            r0: 4 + r * 4,
            r1: 14 + r * 16,
            life: 0.55 + r * 0.6,
            a: 0.38 + truck.speed * 0.3,
            sprite: sprites.dust,
          })
        }
      }

      lastWheelX = wheelX
    }

    // Plane: smoke leaves from its tail along the whole flight
    if (plane.p > 0.02 && plane.p < 0.995) {
      const tail = {
        x: 320 + (plane.x / 100) * W - 176 * plane.scale,
        y: 172 + (plane.y / 100) * H + 38 * plane.scale,
      }

      if (lastPlaneTail) {
        const dist = Math.hypot(tail.x - lastPlaneTail.x, tail.y - lastPlaneTail.y)
        const steps = Math.max(1, Math.ceil(dist / 9))

        for (let i = 1; i <= steps; i += 1) {
          const k = i / steps
          const r = hash(seed + i * 3)

          spawn('contrail', lerp(lastPlaneTail.x, tail.x, k), lerp(lastPlaneTail.y, tail.y, k) + (r - 0.5) * 8, {
            vx: -10 - r * 16,
            vy: -(5 + r * 12),
            r0: 6 * plane.scale + 3,
            r1: 34 + r * 22,
            life: 1.3 + r * 0.8,
            a: 0.95,
            sprite: sprites.smoke,
          })
        }
      }

      lastPlaneTail = tail
    }
  }

  // The smoke along the line: it travels left to right, uncovering the line
  const emitLine = (t, dt) => {
    const s = (t - TIMELINE.smokeStart) / TIMELINE.swooshDuration
    if (s < 0 || s > 1.15) return 0

    const head = easeInOut(clamp(s, 0, 1))
    const count = Math.max(1, Math.round(dt * 60 * 3))

    for (let i = 0; i < count; i += 1) {
      const u = clamp(head - hash(seed + i) * 0.1, 0, 1)
      const c = curveAt(u)
      const norm = Math.hypot(c.nx, c.ny) || 1
      const off = (hash(seed * 1.7 + i) - 0.5) * 64
      const green = u < 0.5

      spawn('line', 0, 0, {
        sx: c.x + (c.nx / norm) * off,
        sy: c.y + (c.ny / norm) * off - 14,
        cx: c.x,
        cy: c.y,
        r0: 8 + hash(seed + i * 5) * 8,
        r1: 26 + hash(seed + i * 7) * 22,
        life: 0.8 + hash(seed + i * 9) * 0.6,
        phase: hash(seed + i) * 6.28,
        sprite: green ? sprites.green : sprites.gold,
      })
    }

    return head
  }

  // ---------- Static-ish decoration ----------
  const drawGround = (t) => {
    const arrive = clamp((t - TIMELINE.truckStart) / 1.6, 0, 1)
    const ship = shipAt(t)

    // soft shadow the logo stands on
    const a = easeOut(arrive, 2) * 0.55
    if (a > 0) {
      backCtx.save()
      backCtx.translate(446, 492)
      backCtx.scale(1, 0.1)
      backCtx.globalAlpha = a
      const g = backCtx.createRadialGradient(0, 0, 0, 0, 0, 340)
      g.addColorStop(0, 'rgba(70,45,30,0.55)')
      g.addColorStop(1, 'rgba(70,45,30,0)')
      backCtx.fillStyle = g
      backCtx.beginPath()
      backCtx.arc(0, 0, 340, 0, Math.PI * 2)
      backCtx.fill()
      backCtx.restore()
    }

    // ripples that spread from the ship's hull while it sails in
    if (ship.p > 0 && ship.p < 1) {
      const centre = 352 + (ship.x / 100) * W

      for (let i = 0; i < 3; i += 1) {
        const k = clamp(ship.p * 1.3 - i * 0.16, 0, 1)
        if (k <= 0 || k >= 1) continue

        backCtx.globalAlpha = (1 - k) * 0.5
        backCtx.strokeStyle = 'rgba(150,170,180,0.9)'
        backCtx.lineWidth = 1.6
        backCtx.beginPath()
        backCtx.ellipse(centre, 484, 70 + k * 210, 5 + k * 16, 0, 0, Math.PI * 2)
        backCtx.stroke()
      }
    }

    // light streaks behind the truck while it is fast
    const truck = truckAt(t)
    if (truck.p > 0 && truck.speed > 0.08) {
      const front = 744 + (truck.x / 100) * W

      for (let i = 0; i < 5; i += 1) {
        const y = 392 + i * 17 + hash(i + 2) * 6
        const len = 60 + truck.speed * 260 * (0.5 + hash(i + 9))

        backCtx.globalAlpha = truck.speed * 0.45
        const g = backCtx.createLinearGradient(front - 190, 0, front - 190 - len, 0)
        g.addColorStop(0, 'rgba(120,100,80,0.55)')
        g.addColorStop(1, 'rgba(120,100,80,0)')
        backCtx.strokeStyle = g
        backCtx.lineWidth = 2
        backCtx.beginPath()
        backCtx.moveTo(front - 190, y)
        backCtx.lineTo(front - 190 - len, y)
        backCtx.stroke()
      }
    }
  }

  // ---------- Frame ----------
  const apply = (el, t) => {
    el.style.transform = t
  }

  const frame = (t, dt) => {
    // 1. the pieces
    const truck = truckAt(t)
    const ship = shipAt(t)
    const plane = planeAt(t)

    // The camera swings from the side into the front. Pieces that are closer to
    // the camera shift more while it swings, which gives the parallax.
    const swing = 1 - easeOut(clamp(t / 4.6, 0, 1), 2.6)

    apply(layers.truck, `translate(${truck.x + swing * 2.2}%, ${truck.y}%) rotate(${truck.rotate}deg)`)
    layers.truck.style.opacity = truck.opacity

    apply(layers.ship, `translate(${ship.x + swing * 0.4}%, ${ship.y}%) rotate(${ship.rotate}deg)`)
    layers.ship.style.opacity = ship.opacity

    apply(
      layers.plane,
      `translate(${plane.x + swing * 5}%, ${plane.y}%) rotate(${plane.rotate}deg) scale(${plane.scale})`,
    )
    layers.plane.style.opacity = plane.opacity

    // the line is uncovered behind the smoke head
    const head = emitLine(t, dt)
    const reveal = clamp((t - TIMELINE.swooshStart) / TIMELINE.swooshDuration, 0, 1)
    const cover = reveal >= 1 ? 100 : clamp(((curveAt(Math.max(head - 0.1, 0)).x + 14) / W) * 100 * (reveal > 0 ? 1 : 0), 0, 100)
    layers.swoosh.style.opacity = reveal > 0 ? 1 : 0
    layers.swoosh.style.clipPath = `inset(0 ${(100 - cover).toFixed(2)}% 0 0)`

    // 2. the camera itself leans a little
    scene.style.transform = `perspective(${(1500 * unit).toFixed(0)}px) rotateY(${(-9 * swing).toFixed(3)}deg) rotateX(${(3.5 * swing).toFixed(3)}deg)`

    // 3. smoke and light
    emitFromPieces(t, dt)
    update(dt)

    backCtx.setTransform(scale, 0, 0, scale, 0, 0)
    backCtx.clearRect(0, 0, W, H)
    frontCtx.setTransform(scale, 0, 0, scale, 0, 0)
    frontCtx.clearRect(0, 0, W, H)

    drawGround(t)
    drawParticles()
    backCtx.globalAlpha = 1
    frontCtx.globalAlpha = 1

    return head
  }

  const finalState = () => {
    layers.truck.style.cssText += ';transform:none;opacity:1'
    layers.ship.style.cssText += ';transform:none;opacity:1'
    layers.plane.style.cssText += ';transform:none;opacity:1'
    layers.swoosh.style.cssText += ';clip-path:none;opacity:1'
    scene.style.transform = 'none'
  }

  const tick = (now) => {
    const t = (now - startedAt) / 1000
    const dt = Math.min(t - lastT, 0.05)
    lastT = t

    frame(t, dt)

    // keep going until the line has been drawn and the smoke has gone
    if (t < TIMELINE.smokeStart + TIMELINE.swooshDuration + 2.4) {
      raf = window.requestAnimationFrame(tick)
    } else {
      backCtx.clearRect(0, 0, W * 2, H * 2)
      frontCtx.clearRect(0, 0, W * 2, H * 2)
      finalState()
    }
  }

  return {
    start() {
      startedAt = performance.now()
      lastT = 0
      frame(0, 0.016)
      raf = window.requestAnimationFrame(tick)
    },
    stop() {
      window.cancelAnimationFrame(raf)
    },
    finish: finalState,
  }
}
