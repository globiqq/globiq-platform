import Picture from '../common/Picture.jsx'

import './Hero.css'

// Fixed star positions so the night sky never jumps around.
const STARS = [
  [6, 14, 2], [12, 36, 3], [18, 10, 2], [24, 28, 2], [31, 16, 3],
  [38, 38, 2], [44, 8, 2], [52, 24, 3], [58, 12, 2], [65, 34, 2],
  [72, 10, 3], [79, 26, 2], [85, 14, 2], [91, 36, 3], [96, 20, 2],
  [9, 52, 2], [27, 48, 2], [47, 44, 2], [69, 50, 2], [88, 54, 2],
]

// ---------- Sky: sun by day, moon by night ----------

function Celestial() {
  return (
    <div className="hero__celestial" aria-hidden="true">
      <span className="hero__sun" />
      <span className="hero__halo" />

      <svg className="hero__moon" viewBox="0 0 120 120">
        <defs>
          <linearGradient id="hero-moon-fill" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor="#fdf7e3" />
            <stop offset="100%" stopColor="#dcd2b4" />
          </linearGradient>

          <mask id="hero-moon-mask">
            <rect width="120" height="120" fill="#fff" />
            <circle cx="80" cy="42" r="37" fill="#000" />
          </mask>
        </defs>

        <circle cx="56" cy="62" r="40" fill="url(#hero-moon-fill)" mask="url(#hero-moon-mask)" />
      </svg>
    </div>
  )
}

function Stars() {
  return (
    <div className="hero__stars" aria-hidden="true">
      {STARS.map(([left, top, size], index) => (
        <span
          key={index}
          className="hero__star"
          style={{
            left: `${left}%`,
            top: `${top}%`,
            width: `${size}px`,
            height: `${size}px`,
            animationDelay: `${(index % 7) * 0.45}s`,
          }}
        />
      ))}
    </div>
  )
}

function Clouds() {
  return (
    <div className="hero__clouds" aria-hidden="true">
      <span className="hero__cloud hero__cloud--1" />
      <span className="hero__cloud hero__cloud--2" />
      <span className="hero__cloud hero__cloud--3" />
    </div>
  )
}

// ---------- Curved bottom edge (maroon + green swooshes) ----------

function BottomCurve() {
  return (
    <svg
      className="hero__curve"
      viewBox="0 0 1440 120"
      preserveAspectRatio="none"
      aria-hidden="true"
      focusable="false"
    >
      <path
        d="M0 44C260 96 640 118 1000 92C1200 78 1340 52 1440 30V120H0Z"
        fill="var(--maroon)"
      />
      <path
        d="M0 74C300 110 700 120 1020 106C1200 98 1340 78 1440 56V120H0Z"
        fill="var(--green-mid)"
        opacity="0.95"
      />
      <path
        d="M0 92C340 120 760 124 1060 116C1220 112 1350 98 1440 84V120H0Z"
        fill="var(--hill)"
      />
    </svg>
  )
}

// "/img/hero-home.jpg" -> "/img/hero-home-night.jpg"
function nightSrc(src) {
  return src.replace(/(\.\w+)$/, '-night$1')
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
  const classes = [
    'hero',
    `hero--${align}`,
    tall ? 'hero--tall' : '',
    short ? 'hero--short' : '',
    image ? 'hero--photo' : '',
    photo ? 'hero--cutout' : '',
  ]
    .filter(Boolean)
    .join(' ')

  return (
    <section className={classes}>
      {/* Full-width photo hero (Home, Solutions, Features ...) */}
      {image && (
        <>
          <Picture
            src={image}
            alt=""
            aria-hidden="true"
            priority
            sizes="100vw"
            pictureClassName="hero__photo hero__photo--day"
            className="hero__photo-img"
          />
          <Picture
            src={nightSrc(image)}
            alt=""
            aria-hidden="true"
            priority
            sizes="100vw"
            pictureClassName="hero__photo hero__photo--night"
            className="hero__photo-img"
          />
        </>
      )}

      {!image && <div className="hero__sky" aria-hidden="true" />}

      <Stars />
      <Celestial />
      {!image && !photo && <Clouds />}

      {Scene && !image && <Scene />}

      {/* Photo on the right with curved edge (Contact, Explore) */}
      {photo && (
        <>
          <Picture
            src={photo}
            alt=""
            aria-hidden="true"
            priority
            sizes="(max-width: 860px) 100vw, 66vw"
            pictureClassName="hero__cutout hero__cutout--day"
            className="hero__cutout-img"
          />
          <Picture
            src={nightSrc(photo)}
            alt=""
            aria-hidden="true"
            sizes="(max-width: 860px) 100vw, 66vw"
            pictureClassName="hero__cutout hero__cutout--night"
            className="hero__cutout-img"
          />
          <SideSwooshes />
        </>
      )}

      <div className="hero__content container">{children}</div>

      {bottomCurve && !image && !photo && <BottomCurve />}
    </section>
  )
}

// Green and maroon ribbons on the left edge, used with the cutout photo.
function SideSwooshes() {
  return (
    <svg
      className="hero__ribbons"
      viewBox="0 0 400 200"
      preserveAspectRatio="xMinYMax meet"
      aria-hidden="true"
      focusable="false"
    >
      <path d="M0 40C60 70 150 120 250 190C160 170 70 130 0 110Z" fill="var(--green-mid)" />
      <path d="M0 120C80 150 190 185 330 200H0Z" fill="var(--maroon)" />
    </svg>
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
