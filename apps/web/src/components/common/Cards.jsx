import Icon from './Icon.jsx'
import Reveal from './Reveal.jsx'

import './Cards.css'

// ------------------------------------------------------------
// Check list used inside cards: ["Item one", "Item two"]
// ------------------------------------------------------------
export function CheckList({ items }) {
  return (
    <ul className="check-list">
      {items.map((item) => (
        <li key={item} className="check-list__item">
          <Icon name="checkCircle" size={18} />
          <span>{item}</span>
        </li>
      ))}
    </ul>
  )
}

// ------------------------------------------------------------
// Card with an icon.
//
//   layout: 'top'  -> icon above the text
//           'side' -> icon on the left, text on the right
//           'head' -> icon beside the title, text and list underneath
//   items:  optional check list under the text
// ------------------------------------------------------------
export function IconCard({
  icon,
  title,
  text,
  items,
  layout = 'top',
  delay = 0,
  id,
  titleTone = 'maroon',
}) {
  if (layout === 'head') {
    return (
      <Reveal delay={delay} id={id} className="icon-card-wrap">
        <article className="card card--hover icon-card icon-card--head">
          <div className="icon-card__head">
            <span className="icon-card__icon">
              <Icon name={icon} size={38} strokeWidth={1.5} />
            </span>
            <h3 className={`card__title card__title--${titleTone}`}>{title}</h3>
          </div>

          {text && <p className="card__text">{text}</p>}
          {items && <CheckList items={items} />}
        </article>
      </Reveal>
    )
  }

  return (
    <Reveal delay={delay} id={id} className="icon-card-wrap">
      <article className={`card card--hover icon-card icon-card--${layout}`}>
        <span className="icon-card__icon">
          <Icon name={icon} size={layout === 'side' ? 44 : 38} strokeWidth={1.5} />
        </span>

        <div className="icon-card__body">
          <h3 className={`card__title card__title--${titleTone}`}>{title}</h3>
          {text && <p className="card__text">{text}</p>}
          {items && <CheckList items={items} />}
        </div>
      </article>
    </Reveal>
  )
}

// ------------------------------------------------------------
// Numbered step card (1, 2, 3 ...)
// ------------------------------------------------------------
export function StepCard({ number, icon, title, text, items, delay = 0, compact = false }) {
  return (
    <Reveal delay={delay} className="icon-card-wrap">
      <article className={`card card--hover step-card${compact ? ' step-card--compact' : ''}`}>
        <span className="step-card__number">{number}</span>

        <span className="icon-card__icon">
          <Icon name={icon} size={36} strokeWidth={1.5} />
        </span>

        <h3 className="card__title">{title}</h3>
        {text && <p className="card__text">{text}</p>}
        {items && <CheckList items={items} />}
      </article>
    </Reveal>
  )
}

// ------------------------------------------------------------
// Row of cards with arrows between them (desktop only).
//   columns: number of cards in the row
// ------------------------------------------------------------
export function FlowRow({ columns = 3, children }) {
  const cards = Array.isArray(children) ? children : [children]

  return (
    <div className="flow-row container" style={{ '--flow-columns': columns }}>
      {cards.map((card, index) => (
        <div className="flow-row__cell" key={index}>
          {card}

          {index < cards.length - 1 && (
            <span className="flow-row__arrow" aria-hidden="true">
              <Icon name="arrowRight" size={22} />
            </span>
          )}
        </div>
      ))}
    </div>
  )
}

// Plain responsive grid for cards.
export function CardGrid({ columns = 3, children, className = '' }) {
  return (
    <div
      className={`card-grid container ${className}`}
      style={{ '--grid-columns': columns }}
    >
      {children}
    </div>
  )
}
