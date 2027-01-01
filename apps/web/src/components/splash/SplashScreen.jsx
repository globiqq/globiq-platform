import { useCallback, useEffect, useMemo, useState } from 'react'

import {
  SPLASH_BRAND_NAME,
  SPLASH_WELCOME_PREFIX,
} from '../../config/brand.js'
import { useReducedMotion } from '../../hooks/useReducedMotion.js'

import LogoEmblem, { getSplashImages, isNightSplash, splashImage } from './LogoEmblem.jsx'
import { buildCssVars, getExitStart, getPrepareAt } from './splashTimeline.js'

import './LogoEmblem.css'
import './SplashScreen.css'
import './SplashCinema.css'

// If the pictures are slow, the intro starts anyway after this time (ms).
const PRELOAD_TIMEOUT_MS = 3500

// Load and decode every picture and the font BEFORE the first frame
// of the animation, so nothing has to be decoded while things move.
// This is what keeps the intro smooth on slower computers.
function preloadSplashAssets() {
  const images = getSplashImages().map((src) => {
    const image = new Image()
    image.src = src

    return image.decode ? image.decode().catch(() => undefined) : Promise.resolve()
  })

  const font = document.fonts?.load
    ? document.fonts.load('700 112px "Fraunces"', 'Welcome To Globiq').catch(() => undefined)
    : Promise.resolve()

  const timeout = new Promise((resolve) => {
    window.setTimeout(resolve, PRELOAD_TIMEOUT_MS)
  })

  return Promise.race([Promise.all([...images, font]), timeout])
}

// "Welcome To" arrives first, small and wide-spaced, between two gold lines;
// then the brand name rises letter by letter out of a mask and a gold light
// passes over it once. All timing is CSS, driven by the timeline.
function RevealedWelcome({ prefix, brand }) {
  const kicker = prefix.trim().split('')
  const letters = brand.split('')
  const last = letters.length - 1

  return (
    <p className="splash__welcome" aria-label={`${prefix}${brand}`}>
      <span className="splash__kicker" aria-hidden="true">
        {kicker.map((char, index) => (
          <span key={index} className="splash__kchar" style={{ '--k': index }}>
            {char === ' ' ? '\u00A0' : char}
          </span>
        ))}
      </span>

      <span className="splash__brandword" aria-hidden="true">
        {letters.map((char, index) => (
          <span key={index} className="splash__mask">
            <span className="splash__char" style={{ '--i': index, '--last': last }}>
              {char}
            </span>
          </span>
        ))}
      </span>
    </p>
  )
}

// Everything that moves. It only mounts once all pictures are ready,
// so every timer and animation starts together, on the same frame.
function SplashStage({ brand, prefix, reducedMotion, onPrepare, onExit }) {
  // The app mounts while the finished screen is holding still, so building
  // it never interrupts a moving animation.
  useEffect(() => {
    const prepareAfter = reducedMotion ? 0.4 : getPrepareAt(brand)

    const timer = window.setTimeout(() => onPrepare?.(), prepareAfter * 1000)

    return () => window.clearTimeout(timer)
  }, [brand, reducedMotion, onPrepare])

  // Start leaving after the text has arrived and held for a moment.
  useEffect(() => {
    const exitAfter = reducedMotion ? 1.2 : getExitStart(brand)

    const timer = window.setTimeout(() => onExit?.(), exitAfter * 1000)

    return () => window.clearTimeout(timer)
  }, [brand, reducedMotion, onExit])

  return (
    <div className="splash__logo">
      <div className="splash__camera">
        <LogoEmblem reducedMotion={reducedMotion} />
      </div>

      <div className="splash__text">
        <RevealedWelcome prefix={prefix} brand={brand} />
      </div>

      <img
        className="splash__tagline"
        src={splashImage('tagline', isNightSplash())}
        alt="Global Trade. Simplified."
        draggable="false"
      />
    </div>
  )
}

export default function SplashScreen({ onPrepare, onLeaving, onFinish }) {
  const reducedMotion = useReducedMotion()
  const [ready, setReady] = useState(false)
  const [leaving, setLeaving] = useState(false)

  const fullText = SPLASH_WELCOME_PREFIX + SPLASH_BRAND_NAME
  const cssVars = useMemo(() => buildCssVars(), [])
  const exitMs = Number.parseFloat(cssVars['--t-exit-duration']) * 1000
  const handleExit = useCallback(() => setLeaving(true), [])

  // Wait for the pictures and the font.
  useEffect(() => {
    let cancelled = false

    preloadSplashAssets().then(() => {
      if (!cancelled) {
        setReady(true)
      }
    })

    return () => {
      cancelled = true
    }
  }, [])

  // Lock page scroll while the intro is visible.
  useEffect(() => {
    const previous = document.body.style.overflow
    document.body.style.overflow = 'hidden'

    return () => {
      document.body.style.overflow = previous
    }
  }, [])

  // When leaving starts, remove the splash after the fade.
  useEffect(() => {
    if (!leaving) {
      return undefined
    }

    onLeaving?.()

    const timer = window.setTimeout(
      () => onFinish?.(),
      exitMs,
    )

    return () => window.clearTimeout(timer)
  }, [leaving, onLeaving, onFinish, exitMs])

  return (
    <div
      className={`splash ${leaving ? 'is-leaving' : ''}`}
      style={cssVars}
      role="status"
      aria-live="polite"
      aria-label={`Loading ${SPLASH_BRAND_NAME}`}
    >
      <span className="splash__light" aria-hidden="true" />
      <span className="splash__vignette" aria-hidden="true" />

      {ready && (
        <SplashStage
          brand={SPLASH_BRAND_NAME}
          prefix={SPLASH_WELCOME_PREFIX}
          reducedMotion={reducedMotion}
          onPrepare={onPrepare}
          onExit={handleExit}
        />
      )}

      <button
        type="button"
        className="splash__skip"
        onClick={handleExit}
      >
        Skip
      </button>
    </div>
  )
}
