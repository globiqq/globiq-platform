import { BRAND_NAME } from '../../config/brand.js'

// ------------------------------------------------------------
// The Globiq logo (globe held by two leaves, with the name),
// supplied by the client: public/img/logo-full-sm.png (+ a lighter dark-mode copy)
//
//   size: height of the picture in pixels
// ------------------------------------------------------------
// width / height of the logo picture
export const LOGO_ASPECT = 937 / 815

export function LogoMark({ size = 64 }) {
  const width = Math.round(size * LOGO_ASPECT)

  return (
    <span className="logo-mark-wrap" style={{ width, height: size }}>
      <img
        className="logo-mark logo-mark--day"
        src="/img/logo-full-sm.png"
        alt={BRAND_NAME}
        height={size}
        width={width}
        draggable="false"
      />

      {/* Lighter version of the same logo, used in dark mode */}
      <img
        className="logo-mark logo-mark--night"
        src="/img/logo-full-dark-sm.png"
        alt=""
        aria-hidden="true"
        height={size}
        width={width}
        draggable="false"
      />
    </span>
  )
}

export function Wordmark() {
  return null
}

export default function BrandLogo({ size = 64, className = '' }) {
  return (
    <span className={`brand-logo ${className}`}>
      <LogoMark size={size} />
    </span>
  )
}
