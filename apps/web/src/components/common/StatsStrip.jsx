import CountUp from './CountUp.jsx'
import Icon from './Icon.jsx'
import Reveal from './Reveal.jsx'

// Round avatar with initials (no photo needed).
function Avatar({ name, photo }) {
  if (photo) {
    return <img className="avatar avatar--photo" src={photo} alt="" width="44" height="44" />
  }

  const initials = name
    .split(' ')
    .map((part) => part[0])
    .slice(0, 2)
    .join('')

  return (
    <span className="avatar" aria-hidden="true">
      {initials}
    </span>
  )
}

// ------------------------------------------------------------
// Numbers + one testimonial, in a single rounded card.
//   stats: [{ icon, end, suffix, label }]
//   quote: { text, name, role }
// ------------------------------------------------------------
export default function StatsStrip({ stats, quote }) {
  return (
    <Reveal className="stats-strip container">
      <div className="stats-strip__card">
        {stats.map((stat) => (
          <div key={stat.label} className="stats-strip__stat">
            <Icon name={stat.icon} size={34} strokeWidth={1.5} className="stats-strip__icon" />
            <strong className="stats-strip__value">
              <CountUp end={stat.end} suffix={stat.suffix} />
            </strong>
            <span className="stats-strip__label">{stat.label}</span>
          </div>
        ))}

        <figure className="stats-strip__quote">
          <Icon name="quote" size={30} className="stats-strip__quote-icon" />

          <div>
            <blockquote>{quote.text}</blockquote>

            <figcaption className="stats-strip__author">
              <Avatar name={quote.name} photo={quote.photo} />
              <span>
                <strong>{quote.name}</strong>
                <small>{quote.role}</small>
              </span>
            </figcaption>
          </div>
        </figure>
      </div>
    </Reveal>
  )
}
