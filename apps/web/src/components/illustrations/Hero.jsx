import useHeroMotion, { BOATS } from '../voyage/useHeroMotion.js'
import { useRef } from 'react'
import useHeroSpacing from './useHeroSpacing.js'
import { useLocation } from 'react-router-dom'

import { useTheme } from '../../context/ThemeContext.jsx'


import './Hero.css'
import './NightHero.css'

// Several public pages share a daytime image. Each has its own nighttime scene.
const HERO_GEOMETRY = {
  "404": {
    "h": 390,
    "hn": 387,
    "k": 0.99,
    "badge": null,
    "title": 248,
    "lh": 46,
    "lede": 289,
    "actions": 349,
    "search": null,
    "meta": null,
    "left": false
  },
  "home": {
    "h": 612,
    "hn": 523,
    "k": 0.89,
    "badge": 106,
    "title": 160,
    "lh": 46,
    "lede": 257,
    "actions": 379,
    "search": 321,
    "meta": null,
    "left": false
  },
  "about": {
    "h": 395,
    "hn": 372,
    "k": 0.97,
    "badge": 98,
    "title": 143,
    "lh": 48,
    "lede": 180,
    "actions": 252,
    "search": null,
    "meta": null,
    "left": false
  },
  "solutions": {
    "h": 376,
    "hn": 374,
    "k": 0.93,
    "badge": 102,
    "title": 145,
    "lh": 37,
    "lede": 218,
    "actions": 291,
    "search": null,
    "meta": null,
    "left": false
  },
  "importers": {
    "h": 558,
    "hn": 546,
    "k": 0.94,
    "badge": 109,
    "title": 165,
    "lh": 44,
    "lede": 269,
    "actions": 357,
    "search": null,
    "meta": null,
    "left": false
  },
  "exporters": {
    "h": 438,
    "hn": 434,
    "k": 0.96,
    "badge": 94,
    "title": 146,
    "lh": 52,
    "lede": 187,
    "actions": 268,
    "search": null,
    "meta": null,
    "left": false
  },
  "trade-teams": {
    "h": 453,
    "hn": 392,
    "k": 0.885,
    "badge": 106,
    "title": 153,
    "lh": 40,
    "lede": 230,
    "actions": 300,
    "search": null,
    "meta": null,
    "left": false
  },
  "insights": {
    "h": 383,
    "hn": 368,
    "k": 0.92,
    "badge": 107,
    "title": 156,
    "lh": 42,
    "lede": 238,
    "actions": 321,
    "search": null,
    "meta": null,
    "left": true
  },
  "knowledge": {
    "h": 397,
    "hn": 380,
    "k": 0.92,
    "badge": 110,
    "title": 157,
    "lh": 41,
    "lede": 241,
    "actions": 329,
    "search": null,
    "meta": null,
    "left": true
  },
  "contact": {
    "h": 308,
    "hn": 286,
    "k": 0.9,
    "badge": 100,
    "title": 143,
    "lh": 42,
    "lede": 178,
    "actions": null,
    "search": null,
    "meta": 252,
    "left": true
  },
  "explore": {
    "h": 356,
    "hn": 352,
    "k": 0.92,
    "badge": 125,
    "title": 178,
    "lh": 43,
    "lede": 260,
    "actions": null,
    "search": null,
    "meta": null,
    "left": true
  },
  "privacy": {
    "h": 284,
    "hn": 286,
    "k": 0.92,
    "badge": 100,
    "title": 150,
    "lh": 46,
    "lede": 189,
    "actions": null,
    "search": null,
    "meta": 232,
    "left": true
  },
  "terms": {
    "h": 326,
    "hn": 306,
    "k": 0.9,
    "badge": 103,
    "title": 155,
    "lh": 46,
    "lede": 195,
    "actions": null,
    "search": null,
    "meta": 243,
    "left": true
  },
  "cookies": {
    "h": 339,
    "hn": 339,
    "k": 1,
    "badge": 99,
    "title": 147,
    "lh": 37,
    "lede": 221,
    "actions": 298,
    "search": null,
    "meta": null,
    "left": true
  },
  "features": {
    "h": 525,
    "hn": 479,
    "k": 0.915,
    "badge": 113,
    "title": 154,
    "lh": 38,
    "lede": 226,
    "actions": 282,
    "search": null,
    "meta": null,
    "left": false
  },
  "security": {
    "h": 528,
    "hn": 526,
    "k": 0.94,
    "badge": 106,
    "title": 150,
    "lh": 41,
    "lede": 226,
    "actions": 284,
    "search": null,
    "meta": null,
    "left": false
  },
  "how-it-works": {
    "h": 452,
    "hn": 379,
    "k": 0.9,
    "badge": 108,
    "title": 163,
    "lh": 50,
    "lede": 206,
    "actions": 282,
    "search": null,
    "meta": null,
    "left": false
  },
  "resources": {
    "h": 425,
    "hn": 403,
    "k": 0.935,
    "badge": 96,
    "title": 138,
    "lh": 38,
    "lede": 212,
    "actions": null,
    "search": 270,
    "meta": null,
    "left": false
  },
  "help": {
    "h": 315,
    "hn": 315,
    "k": 0.97,
    "badge": 110,
    "title": 154,
    "lh": 40,
    "lede": 196,
    "actions": null,
    "search": 257,
    "meta": null,
    "left": false
  },
  "guides": {
    "h": 342,
    "hn": 339,
    "k": 0.98,
    "badge": 98,
    "title": 145,
    "lh": 40,
    "lede": 221,
    "actions": 282,
    "search": null,
    "meta": null,
    "left": true
  }
}

const NIGHT_SCENES = new Map([
  ['/', 'home'],
  ['/about', 'about'],
  ['/features', 'features'],
  ['/security', 'security'],
  ['/how-it-works', 'how-it-works'],
  ['/solutions', 'solutions'],
  ['/solutions/importers', 'importers'],
  ['/solutions/exporters', 'exporters'],
  ['/solutions/trade-teams', 'trade-teams'],
  ['/resources', 'resources'],
  ['/resources/help', 'help'],
  ['/resources/documents', 'knowledge'],
  ['/resources/insights', 'insights'],
  ['/resources/guides', 'guides'],
  ['/explore', 'explore'],
  ['/contact', 'contact'],
  ['/legal/privacy', 'privacy'],
  ['/legal/terms', 'terms'],
  ['/legal/cookies', 'cookies'],
])

function HeroArtwork({ src, moon, dark }) {
  const scene = src.split('/').pop().replace(/-(day|night)\.webp$/, '')
  const boat = scene === 'home' ? src.replace('/home-', '/ship-')
    : BOATS[scene] ? src.replace(/-(day|night)\.webp$/, '-boat-$1.webp') : null
  return (
    <div className="hero__night-art" aria-hidden="true">
      <img className="hero__night-image" data-theme-img={dark ? 'dark' : 'light'} src={src} alt="" decoding="async" fetchpriority="high" />
      {boat && (
        <img key={boat} className="hero__night-image hero__ship" data-theme-img={dark ? 'dark' : 'light'} src={boat} alt="" />
      )}
      {moon && (
        <div className="hero__rising-moon">
          <div className="hero__moon-x">
            <div className="hero__moon-y">
              <span className="hero__moon-glow" />
              <img src="/img/public-night/moon.webp" alt="" width="640" height="640" decoding="async" />
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

// ------------------------------------------------------------
// Hero section used at the top of every public page.
//
//   scene:  an illustration component from scenes.jsx
//   align:  center (default) or left
//   tall:   extra height for heroes with an input bar
// ------------------------------------------------------------
export default function Hero({
  scene: Scene,
  image,
  photo,
  align = 'center',
  tall = false,
  short = false,
  bottomCurve = true,
  children,
}) {
  const { pathname } = useLocation()
  const contentRef = useRef(null)
  const { isDark } = useTheme()
  useHeroSpacing(contentRef, pathname, isDark)
  const scene = NIGHT_SCENES.get(pathname.replace(/\/+$/, '').toLowerCase() || '/') || '404'
  const geometry = HERO_GEOMETRY[scene]
  const nightSrc = `/img/public-night/${scene}-night.webp`
  const classes = [
    'hero',
    `hero--${geometry?.left ? 'left' : align}`,
    tall ? 'hero--tall' : '',
    short ? 'hero--short' : '',
    image ? 'hero--photo' : '',
    photo ? 'hero--cutout' : '',
  ]
    .filter(Boolean)
    .join(' ')

  useHeroMotion(contentRef, scene)

  return (
    <section className={classes} data-night-src={nightSrc} data-night-scene={scene} style={geometry ? {'--hh': geometry.h, '--hn': geometry.hn, '--yk': geometry.k, '--y0': geometry.badge ? geometry.badge - 16 : geometry.title - geometry.lh / 2, '--title-y': geometry.title, '--title-lh': geometry.lh, '--badge-y': geometry.badge, '--lede-y': geometry.lede, '--actions-y': geometry.actions, '--search-y': geometry.search, '--meta-y': geometry.meta} : undefined}>
      <HeroArtwork src={isDark ? nightSrc : nightSrc.replace('-night.webp', '-day.webp')} dark={isDark} moon={isDark && scene === 'home'} />

      <div ref={contentRef} className="hero__content container">{children}</div>

    </section>
  )
}

// ---------- Text blocks used inside the hero ----------

export function HeroTag({ icon, children }) {
  return (
    <span className="hero__tag">
      {icon}
      {children}
    </span>
  )
}

export function HeroTitle({ children, tone = 'maroon' }) {
  return <h1 className={`hero__title hero__title--${tone}`}>{children}</h1>
}

export function HeroText({ children }) {
  return <p className="hero__text">{children}</p>
}

export function HeroActions({ children }) {
  return <div className="hero__actions">{children}</div>
}
