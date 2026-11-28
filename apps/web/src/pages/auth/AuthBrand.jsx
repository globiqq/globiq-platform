import { Link } from 'react-router-dom'

import logo from '../../assets/logo.png'

import {
  BarsSolidIcon,
  CheckCircleIcon,
  CubeIcon,
  EnvelopeIcon,
  GlobeSolidIcon,
  LayersIcon,
  PadlockIcon,
  RefreshIcon,
  ShieldCheckIcon,
  ShieldIcon,
  UsersSolidIcon,
} from './AuthIcons.jsx'

// ------------------------------------------------------------
// Left side of the auth screen: sky, port picture, dotted world
// map with glowing trade routes, logo, headline and highlights.
// Everything is positioned in "dp" (design pixels) in auth.css.
// ------------------------------------------------------------

const FEATURE_ICONS = {
  signin: [UsersSolidIcon, CubeIcon, GlobeSolidIcon],
  forgot: [ShieldCheckIcon, EnvelopeIcon, RefreshIcon],
  reset: [ShieldIcon, PadlockIcon, CheckCircleIcon],
  signup: [UsersSolidIcon, LayersIcon, BarsSolidIcon],
}

// Glowing cities of the picture (design pixels of the left panel).
// The map, routes and logo are part of the picture itself (public/auth/bg-*.webp);
// only the soft pulse around each city is animated here.
const CITIES = {
  signin: [[202, 165], [459, 118], [776, 161], [828, 258]],
  forgot: [[190, 136], [461, 76], [724, 131], [775, 232]],
}
CITIES.reset = CITIES.signin
CITIES.signup = CITIES.signin

const PICTURE_WIDTH = { signin: 948, forgot: 867, reset: 946, signup: 946 }

function CityPulses({ variant }) {
  return (
    <svg
      className="au-brand__pulses"
      viewBox={`0 0 ${PICTURE_WIDTH[variant]} 360`}
      aria-hidden="true"
    >
      {CITIES[variant].map(([x, y], index) => (
        <g key={index} transform={`translate(${x} ${y})`}>
          <circle
            className="au-brand__pulse"
            r="13"
            style={{ animationDelay: `${index * 0.7}s` }}
          />
          <circle
            className="au-brand__pulse au-brand__pulse--late"
            r="13"
            style={{ animationDelay: `${index * 0.7 + 1.4}s` }}
          />
        </g>
      ))}
    </svg>
  )
}

// "Secure\n& Safe" -> two lines
function lines(text) {
  return String(text)
    .split('\n')
    .map((line, index, all) => (
      <span key={index}>
        {line}
        {index < all.length - 1 && <br />}
      </span>
    ))
}

export default function AuthBrand({ variant, t }) {
  const copy = t[variant].brand
  const Icons = FEATURE_ICONS[variant]

  return (
    <aside className={`au-brand au-brand--${variant}`} aria-label="Globiq">
      <div className="au-brand__stage" key={variant}>
        <div
          className="au-brand__bg"
          style={{ backgroundImage: `url(/auth/bg-${variant}.webp)` }}
        />

        <CityPulses variant={variant} />

        {/* The logo is part of the picture; this link sits right on top of it */}
        <Link to="/" className="au-brand__logo" aria-label={t.homeLabel}>
          <img src={logo} alt="Globiq - Global Trade. Simplified." draggable="false" />
        </Link>

        <h2 className="au-brand__title">
          <span className="au-brand__title-a">{copy.titleA}</span>
          <span className="au-brand__title-b">{copy.titleB}</span>
        </h2>

        <p className="au-brand__lead">{copy.lead}</p>

        <ul className="au-brand__features">
          {copy.features.map((feature, index) => {
            const Icon = Icons[index]
            return (
              <li key={feature.title} className="au-brand__feature">
                <span className="au-brand__feature-icon">
                  <Icon />
                </span>
                <strong>{lines(feature.title)}</strong>
                {feature.text && <small>{lines(feature.text)}</small>}
              </li>
            )
          })}
        </ul>
      </div>
    </aside>
  )
}
