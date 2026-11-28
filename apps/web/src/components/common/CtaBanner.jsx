import Reveal from './Reveal.jsx'
import Icon from './Icon.jsx'

// ------------------------------------------------------------
// Big maroon call-to-action banner.
//
//   art: 'globe' -> dotted globe on the right (default)
//        'ship'  -> small ship icon on the left + divider
// ------------------------------------------------------------
export default function CtaBanner({ title, text, art = 'globe', icon = 'ship', children }) {
  return (
    <Reveal direction="zoom" className="cta-wrap container">
      <section className={`cta cta--${art}`}>
        {art === 'globe' && <span className="cta__globe" aria-hidden="true" />}

        {art === 'ship' && (
          <div className="cta__ship" aria-hidden="true">
            <Icon name={icon} size={54} strokeWidth={1.5} />
          </div>
        )}

        <div className="cta__text">
          <h2 className="cta__title">{title}</h2>
          {text && <p className="cta__copy">{text}</p>}
        </div>

        <div className="cta__actions">{children}</div>
      </section>
    </Reveal>
  )
}
