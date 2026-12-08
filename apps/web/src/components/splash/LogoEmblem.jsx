import { memo, useEffect, useRef } from 'react'

import GlobeCanvas from './GlobeCanvas.jsx'
import { createSplashFx } from './splashFx.js'

// ------------------------------------------------------------
// The Globiq emblem, built from the real logo artwork.
//
// The logo image was cut into separate transparent layers
// (public/splash/*.webp) so each part can move on its own.
// All layers have the same size and sit on top of each other,
// so when every animation ends they form the original logo.
//
// Order of the story: globe, truck, ship, plane, then smoke that turns
// into the green / gold line. The globe is animated by GlobeCanvas and the
// CSS; the truck, ship, plane, their smoke and the line by splashFx.js.
// ------------------------------------------------------------

const LAYERS = [
  { name: 'swoosh', className: 'emblem__swoosh' },
  { name: 'ship', className: 'emblem__ship' },
  { name: 'truck', className: 'emblem__truck' },
  { name: 'plane', className: 'emblem__plane' },
]

// The night version of the artwork has a clean edge (no cream outline) and a light tagline.
export function isNightSplash() {
  return typeof document !== 'undefined' && document.documentElement.getAttribute('data-theme') === 'dark'
}

export function splashImage(name, night = isNightSplash()) {
  return `/splash/${name}${night ? '-dark' : ''}.webp`
}

export function getSplashImages(night = isNightSplash()) {
  return [...LAYERS.map((layer) => splashImage(layer.name, night)), splashImage('tagline', night)]
}

function LogoEmblem({ reducedMotion = false }) {
  const night = isNightSplash()
  const sceneRef = useRef(null)
  const backRef = useRef(null)
  const frontRef = useRef(null)
  const layerRefs = useRef({})

  useEffect(() => {
    const scene = sceneRef.current
    const layers = layerRefs.current

    // CSS pixels per logo unit, and canvas pixels per logo unit (soft smoke does not need more)
    const unit = scene.offsetWidth / 832
    const scale = unit * Math.min(window.devicePixelRatio || 1, 1)

    const fx = createSplashFx({
      back: backRef.current,
      front: frontRef.current,
      scene,
      layers,
      scale,
      unit,
    })

    if (reducedMotion) {
      fx.finish()
      return undefined
    }

    fx.start()

    return () => fx.stop()
  }, [reducedMotion])

  return (
    <div className="emblem" aria-hidden="true" ref={sceneRef}>
      <span className="emblem__glow" />
      <span className="emblem__ring emblem__ring--1" />
      <span className="emblem__ring emblem__ring--2" />

      <GlobeCanvas reducedMotion={reducedMotion} />

      {/* ground shadow, ripples, dust, speed lines and the plane's smoke */}
      <canvas className="emblem__fx emblem__fx--back" ref={backRef} />

      {LAYERS.map((layer) => (
        <img
          key={layer.name}
          ref={(el) => {
            layerRefs.current[layer.name] = el
          }}
          className={`emblem__layer ${layer.className}`}
          src={splashImage(layer.name, night)}
          alt=""
          draggable="false"
          decoding="async"
        />
      ))}

      {/* the smoke that turns into the green / gold line */}
      <canvas className="emblem__fx emblem__fx--front" ref={frontRef} />
    </div>
  )
}

export default memo(LogoEmblem)
