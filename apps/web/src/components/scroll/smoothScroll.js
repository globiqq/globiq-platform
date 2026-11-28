import Lenis from 'lenis'

// ------------------------------------------------------------
// Smooth, "cinematic" scrolling for the whole site.
//
// The wheel moves a target position and the page glides to it
// with a long, soft ease-out. Touch screens keep their own native
// momentum scrolling (that is already smooth on phones).
// ------------------------------------------------------------

let instance = null
let frameId = 0

// Long exponential ease-out: quick to react, very soft to stop.
const easeOutExpo = (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t))

function prefersReducedMotion() {
  return window.matchMedia('(prefers-reduced-motion: reduce)').matches
}

export function startSmoothScroll() {
  if (instance || prefersReducedMotion()) {
    return instance
  }

  instance = new Lenis({
    duration: 1.5,
    easing: easeOutExpo,
    wheelMultiplier: 0.9,
    smoothWheel: true,
  })

  const loop = (time) => {
    instance?.raf(time)
    frameId = window.requestAnimationFrame(loop)
  }

  frameId = window.requestAnimationFrame(loop)

  return instance
}

export function stopSmoothScroll() {
  window.cancelAnimationFrame(frameId)
  instance?.destroy()
  instance = null
}

export function getSmoothScroll() {
  return instance
}

// Jump (no animation) to a vertical position.
export function jumpTo(top) {
  if (instance) {
    instance.scrollTo(top, { immediate: true, force: true })
    return
  }

  window.scrollTo({ top, left: 0, behavior: 'instant' })
}

// Glide to an element, leaving room for the floating header.
export function glideTo(element, offset = -90) {
  if (instance) {
    instance.scrollTo(element, { offset, duration: 1.6, easing: easeOutExpo })
    return
  }

  element.scrollIntoView({ behavior: 'smooth', block: 'start' })
}
