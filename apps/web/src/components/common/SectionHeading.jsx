import Reveal from './Reveal.jsx'

// ------------------------------------------------------------
// Centered section title with optional side lines + subtitle.
//   tone: green | maroon
// ------------------------------------------------------------
export default function SectionHeading({
  title,
  subtitle,
  tone = 'green',
  lines = true,
  id,
  className = '',
}) {
  return (
    <Reveal className={`section-heading section-heading--${tone} ${className}`} id={id}>
      <div className="section-heading__row">
        {lines && <span className="section-heading__line" aria-hidden="true" />}
        <h2 className="section-heading__title">{title}</h2>
        {lines && <span className="section-heading__line" aria-hidden="true" />}
      </div>

      {subtitle && <p className="section-heading__subtitle">{subtitle}</p>}
    </Reveal>
  )
}
