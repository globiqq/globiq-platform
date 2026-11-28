import { useEffect, useState } from 'react'
import { useLocation } from 'react-router-dom'

import { isFlowPath } from '../../config/auth.js'
import { LOGO_ASPECT } from '../brand/LogoMark.jsx'

import './RouteLoader.css'

// How long the loader stays on screen (ms). The word fills with colour
// like a progress bar, then the whole loader fades away.
// Keep this equal to --rl-ms in RouteLoader.css.
const LOADER_MS = 2400

function prefersReducedMotion() {
  return window.matchMedia('(prefers-reduced-motion: reduce)').matches
}

// The logo is built from two layers of the supplied artwork that share
// one canvas: the symbol (always in colour) and the word "Globiq".
// The word is shown grey first, then the coloured word is revealed
// from left to right on top of it, like a loading percentage.
function LoaderLogo() {
  return (
    <div className="route-loader__logo" style={{ aspectRatio: LOGO_ASPECT }}>
      <img className="route-loader__layer rl-day" src="/img/logo-mark-layer.png" alt="" draggable="false" />
      <img className="route-loader__layer rl-night" src="/img/logo-mark-layer-dark.png" alt="" draggable="false" />

      <img className="route-loader__layer route-loader__grey rl-day" src="/img/logo-word-layer.png" alt="" draggable="false" />
      <img className="route-loader__layer route-loader__grey rl-night" src="/img/logo-word-layer-dark.png" alt="" draggable="false" />

      <img className="route-loader__layer route-loader__fill rl-day" src="/img/logo-word-layer.png" alt="" draggable="false" />
      <img className="route-loader__layer route-loader__fill rl-night" src="/img/logo-word-layer-dark.png" alt="" draggable="false" />
    </div>
  )
}

export default function RouteLoader() {
  const { pathname } = useLocation()

  const [lastPath, setLastPath] = useState(pathname)
  const [run, setRun] = useState(0)
  const [active, setActive] = useState(false)

  // Page changed: show the loader in the SAME render that shows the new
  // page, so the new page never flashes before the loader covers it.
  if (pathname !== lastPath) {
    setLastPath(pathname)

    // Between two auth pages the plane animation is the transition.
    const insideAuth = isFlowPath(lastPath) && isFlowPath(pathname)
    // Inside the dashboard the tabs and menu change instantly, without the big logo.
    const insideDashboard = lastPath.startsWith('/dashboard') && pathname.startsWith('/dashboard')

    if (!prefersReducedMotion() && !insideAuth && !insideDashboard) {
      setRun((value) => value + 1)
      setActive(true)
    }
  }

  useEffect(() => {
    if (!active) {
      return undefined
    }

    const timer = window.setTimeout(() => setActive(false), LOADER_MS)

    return () => window.clearTimeout(timer)
  }, [active, run])

  if (!active) {
    return null
  }

  return (
    <div className="route-loader" key={run} aria-hidden="true">
      <LoaderLogo />
    </div>
  )
}
