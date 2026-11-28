// ------------------------------------------------------------
// Plane + smoke transition between two auth pages.
//
// A plane flies across the screen from right to left (left to right
// when the page is Arabic) and pulls a curtain of smoke behind it.
// The curtain covers the old page, the page is swapped while it is
// completely hidden, and then the smoke drifts away the same way and
// uncovers the new page.
//
//   - the smoke is drawn on a <canvas> (at half size: it is soft anyway),
//     using small pre-drawn "puff" pictures so every frame stays cheap
//   - the plane is a normal <img> moved with CSS transforms (always sharp)
//
// The animation is a function of time, so it can also be drawn at any
// single moment (used to check the look without waiting for it).
// ------------------------------------------------------------

const PLANE_SRC = '/auth/plane.webp'
const PLANE_RATIO = 464 / 176

// The picture shows the plane flying to the right and slightly up.
const PLANE_NATIVE_PITCH = (17 * Math.PI) / 180

const LEAD_MS = 1380 // the plane crosses the screen
const TRAIL_DELAY_MS = 1130 // the curtain starts to open
const TRAIL_MS = 1300 // the curtain opens
export const SWAP_MS = 1300 // the page is swapped, everything is covered
export const TRANSITION_MS = TRAIL_DELAY_MS + TRAIL_MS + 60

const STEP_MS = 16
const SCALE = 0.5 // canvas pixels per screen pixel

let planeImage = null

export function preloadPlane() {
  if (!planeImage && typeof Image !== 'undefined') {
    planeImage = new Image()
    planeImage.decoding = 'async'
    planeImage.src = PLANE_SRC
  }

  return planeImage
}

function easeInOut(p) {
  if (p <= 0) return 0
  if (p >= 1) return 1
  return p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2
}

function clamp(value, min, max) {
  return Math.min(max, Math.max(min, value))
}

// Cheap repeatable "random" number from a seed.
function hash(n) {
  const s = Math.sin(n * 127.1 + 311.7) * 43758.5453
  return s - Math.floor(s)
}

// A soft round picture: opaque in the middle, fading to nothing at the edge.
function makeSprite(size, stops) {
  const sprite = document.createElement('canvas')
  sprite.width = size
  sprite.height = size

  const ctx = sprite.getContext('2d')
  const gradient = ctx.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2)
  stops.forEach(([offset, color]) => gradient.addColorStop(offset, color))
  ctx.fillStyle = gradient
  ctx.fillRect(0, 0, size, size)

  return sprite
}

// The pictures used by every flight. Made once, then reused.
const PALETTES = {
  light: {
    mist: [243, 240, 236],
    cloudA: '214,208,202', cloudAAlpha: 0.5, cloudB: '255,255,255', cloudBAlpha: 0.7,
    light: ['255,255,255', '250,248,246'], shade: '190,183,178', edge: '253,252,250',
  },
  dark: {
    mist: [26, 25, 28],
    cloudA: '52,46,50', cloudAAlpha: 0.55, cloudB: '90,78,74', cloudBAlpha: 0.4,
    light: ['74,68,70', '40,37,40'], shade: '8,8,10', edge: '34,32,36',
  },
}

const assetsByTheme = {}

function getAssets() {
  const key =
    typeof document !== 'undefined' && document.documentElement.getAttribute('data-theme') === 'dark'
      ? 'dark'
      : 'light'
  if (assetsByTheme[key]) return assetsByTheme[key]

  const P = PALETTES[key]
  const mist = `${P.mist[0]},${P.mist[1]},${P.mist[2]}`

  // Big soft clouds that give the curtain some depth (drawn once, at low size)
  const clouds = document.createElement('canvas')
  clouds.width = 560
  clouds.height = 200
  {
    const c = clouds.getContext('2d')
    c.scale(0.2, 0.2)

    for (let i = 0; i < 16; i += 1) {
      const r = 150 + hash(i + 7) * 190
      const x = hash(i + 1) * 2800
      const y = hash(i + 19) * 1000
      const gradient = c.createRadialGradient(x, y, 0, x, y, r)

      if (i % 3 !== 0) {
        gradient.addColorStop(0, `rgba(${P.cloudA},${P.cloudAAlpha})`)
        gradient.addColorStop(1, `rgba(${P.cloudA},0)`)
      } else {
        gradient.addColorStop(0, `rgba(${P.cloudB},${P.cloudBAlpha})`)
        gradient.addColorStop(1, `rgba(${P.cloudB},0)`)
      }

      c.fillStyle = gradient
      c.beginPath()
      c.arc(x, y, r, 0, Math.PI * 2)
      c.fill()
    }
  }

  const made = {
    mist,
    clouds,
    smokeLight: makeSprite(128, [
      [0, `rgba(${P.light[0]},1)`],
      [0.45, `rgba(${P.light[1]},0.7)`],
      [1, `rgba(${P.light[1]},0)`],
    ]),
    smokeShade: makeSprite(128, [
      [0, `rgba(${P.shade},0.5)`],
      [1, `rgba(${P.shade},0)`],
    ]),
    edgePuff: makeSprite(128, [
      [0, `rgba(${P.edge},0.97)`],
      [0.55, `rgba(${mist},0.93)`],
      [1, `rgba(${mist},0)`],
    ]),
  }

  assetsByTheme[key] = made
  return made
}

// Called while the visitor is just reading the page, so the first flight starts smoothly.
export function warmUpPlaneTransition() {
  preloadPlane()

  const { clouds, smokeLight, smokeShade, edgePuff } = getAssets()
  const probe = document.createElement('canvas')
  probe.width = 8
  probe.height = 8

  const ctx = probe.getContext('2d')
  ;[clouds, smokeLight, smokeShade, edgePuff].forEach((picture) => {
    ctx.drawImage(picture, 0, 0, 8, 8)
  })
}

export function createPlaneTransition(canvas, { planeEl = null, rtl = false } = {}) {
  const W = window.innerWidth
  const H = window.innerHeight

  canvas.width = Math.max(1, Math.round(W * SCALE))
  canvas.height = Math.max(1, Math.round(H * SCALE))

  const ctx = canvas.getContext('2d')
  const { mist, clouds, smokeLight, smokeShade, edgePuff } = getAssets()
  const cloudWidth = Math.round(W * 1.7)

  // ---------- Geometry ----------
  const planeW = clamp(W * 0.17, 150, 300)
  const planeH = planeW / PLANE_RATIO
  const tailOffset = planeW * 0.42

  const bulgeK = 0.32 // how much the curtain bows around the plane
  const planeY0 = H * 0.47
  const planeY1 = H * 0.35

  const worstDy = Math.max(H - planeY1, planeY0, H - planeY0, planeY1) / H
  const maxBulge = bulgeK * W * worstDy * worstDy

  const planeStartX = W + planeW * 0.7
  const planeEndX = -(maxBulge + tailOffset + 200)

  const trailStartX = W + 170
  const trailEndX = -(maxBulge + 200)

  const slope = Math.atan((planeY0 - planeY1) / (planeStartX - planeEndX))

  if (planeEl) {
    planeEl.style.width = `${planeW}px`
    planeEl.style.height = `${planeH}px`
    planeEl.style.marginLeft = `${-planeW / 2}px`
    planeEl.style.marginTop = `${-planeH / 2}px`
  }

  const bulge = (y, apexY) => {
    const dy = (y - apexY) / H
    return bulgeK * W * dy * dy
  }

  // The edge of a cloud is never a straight line.
  const wobble = (y, t, apexY) => {
    const far = Math.abs(y - apexY) / H
    const amount = 9 + 34 * far
    return (
      amount *
      (0.55 * Math.sin(y * 0.021 + t * 0.0042) +
        0.3 * Math.sin(y * 0.047 - t * 0.0061) +
        0.15 * Math.sin(y * 0.11 + t * 0.0093))
    )
  }

  const planeAt = (t) => {
    const p = clamp(t / LEAD_MS, 0, 1)
    const e = easeInOut(p)
    const x = planeStartX + (planeEndX - planeStartX) * e
    const y = planeY0 + (planeY1 - planeY0) * e + Math.sin(t * 0.006) * 3
    return { x, y, tailX: x + tailOffset }
  }

  const trailApexAt = (t) => {
    const q = clamp((t - TRAIL_DELAY_MS) / TRAIL_MS, 0, 1)
    return trailStartX + (trailEndX - trailStartX) * easeInOut(q)
  }

  // ---------- Smoke coming out of the plane ----------
  const particles = []
  let simTime = 0
  let seed = 1
  let lastTail = null

  const emit = (x, y) => {
    seed += 1
    particles.push({
      x: x + (hash(seed + 11) - 0.5) * 6,
      y: y + (hash(seed + 23) - 0.5) * planeH * 0.34,
      vx: 20 + hash(seed + 31) * 50,
      vy: -(6 + hash(seed + 41) * 24),
      r: planeH * (0.28 + hash(seed) * 0.24),
      vr: 38 + hash(seed + 53) * 46,
      life: 1200 + hash(seed + 67) * 900,
      age: 0,
    })
  }

  const advance = (t) => {
    while (simTime < t) {
      simTime += STEP_MS

      if (simTime <= LEAD_MS + 80) {
        const plane = planeAt(simTime)
        const tail = { x: plane.tailX - 8, y: plane.y + planeH * 0.04 }

        // The plane can move 60px in one step: fill the gap so the trail is continuous.
        if (lastTail) {
          const distance = Math.hypot(tail.x - lastTail.x, tail.y - lastTail.y)
          const count = Math.max(1, Math.ceil(distance / 13))
          for (let i = 1; i <= count; i += 1) {
            const k = i / count
            emit(lastTail.x + (tail.x - lastTail.x) * k, lastTail.y + (tail.y - lastTail.y) * k)
          }
        }

        lastTail = tail
      }

      for (let i = particles.length - 1; i >= 0; i -= 1) {
        const particle = particles[i]
        particle.age += STEP_MS
        particle.x += (particle.vx * STEP_MS) / 1000
        particle.y += (particle.vy * STEP_MS) / 1000
        particle.r += (particle.vr * STEP_MS) / 1000

        if (particle.age >= particle.life) {
          particles.splice(i, 1)
        }
      }
    }
  }

  // ---------- Drawing ----------
  const puff = (sprite, x, y, r, alpha) => {
    ctx.globalAlpha = alpha
    ctx.drawImage(sprite, x - r, y - r, r * 2, r * 2)
  }

  const edgePoints = (t, apexX, apexY, from, to) => {
    const points = []
    for (let y = from; y <= to; y += 20) {
      points.push([apexX + bulge(y, apexY) + wobble(y, t, apexY), y])
    }
    return points
  }

  const drawEdge = (points, side, t, salt) => {
    // side: +1 when the curtain is on the right of the edge, -1 on the left
    for (let i = 0; i < points.length; i += 1) {
      const [x, y] = points[i]
      const base = 56 + hash(i + salt) * 78
      const r = base * (1 + 0.1 * Math.sin(t * 0.004 + i * 1.7))
      puff(edgePuff, x + side * r * 0.32, y, r, 1)
    }
  }

  const drawCurtain = (t) => {
    const plane = planeAt(t)
    const from = -60
    const to = H + 60

    const lead = edgePoints(t, plane.tailX - 8, plane.y, from, to)
    const trail = edgePoints(t, trailApexAt(t), planeY1, from, to)

    const outline = () => {
      ctx.beginPath()
      lead.forEach(([x, y], index) => (index ? ctx.lineTo(x, y) : ctx.moveTo(x, y)))
      for (let i = trail.length - 1; i >= 0; i -= 1) {
        ctx.lineTo(trail[i][0], trail[i][1])
      }
      ctx.closePath()
    }

    // The solid middle of the curtain
    ctx.globalAlpha = 1
    ctx.fillStyle = `rgb(${mist})`
    outline()
    ctx.fill()

    // Drifting clouds inside it ("source-atop" paints only where the curtain already is)
    ctx.globalCompositeOperation = 'source-atop'
    ctx.globalAlpha = 1
    const drift = -((t * 0.035) % cloudWidth)
    ctx.drawImage(clouds, drift, 0, cloudWidth, H)
    ctx.drawImage(clouds, drift + cloudWidth, 0, cloudWidth, H)
    ctx.globalCompositeOperation = 'source-over'

    // Soft, billowing edges
    drawEdge(lead, 1, t, 3)
    drawEdge(trail, -1, t, 91)
  }

  const drawSmoke = () => {
    for (const particle of particles) {
      const life = particle.age / particle.life
      const alpha = Math.pow(1 - life, 1.5)
      puff(smokeShade, particle.x, particle.y + particle.r * 0.14, particle.r * 1.1, alpha)
      puff(smokeLight, particle.x, particle.y, particle.r, alpha * 0.92)
    }
  }

  const placePlane = (t) => {
    if (!planeEl) return

    const plane = planeAt(t)
    const pitch = slope + Math.sin(t * 0.006) * 0.012
    const turn = PLANE_NATIVE_PITCH - pitch

    // The picture points right. Flying left it is mirrored; flying right it is as it is.
    const x = rtl ? W - plane.x : plane.x
    const flip = rtl ? '' : 'scaleX(-1) '

    planeEl.style.transform = `translate(${x}px, ${plane.y}px) ${flip}rotate(${turn}rad)`
  }

  const draw = (t) => {
    advance(t)

    ctx.setTransform(SCALE, 0, 0, SCALE, 0, 0)
    ctx.clearRect(0, 0, W, H)

    if (rtl) {
      ctx.translate(W, 0)
      ctx.scale(-1, 1)
    }

    drawCurtain(t)
    drawSmoke()
    ctx.globalAlpha = 1

    placePlane(t)
  }

  const clear = () => {
    ctx.setTransform(1, 0, 0, 1, 0, 0)
    ctx.clearRect(0, 0, canvas.width, canvas.height)

    if (planeEl) {
      planeEl.style.transform = 'translate(-9999px, -9999px)'
    }
  }

  return { draw, clear }
}

// Plays the whole animation. Returns a function that stops it early.
export function playPlaneTransition(canvas, { planeEl, rtl, onCover, onDone }) {
  const engine = createPlaneTransition(canvas, { planeEl, rtl })
  const startedAt = performance.now()

  let frame = 0
  let covered = false
  let stopped = false

  const tick = (now) => {
    if (stopped) return

    const t = now - startedAt
    engine.draw(Math.min(t, TRANSITION_MS))

    if (!covered && t >= SWAP_MS) {
      covered = true
      onCover()
    }

    if (t >= TRANSITION_MS) {
      engine.clear()
      onDone()
      return
    }

    frame = window.requestAnimationFrame(tick)
  }

  frame = window.requestAnimationFrame(tick)

  return () => {
    stopped = true
    window.cancelAnimationFrame(frame)
    engine.clear()

    if (!covered) {
      covered = true
      onCover()
    }
  }
}
