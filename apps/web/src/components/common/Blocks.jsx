import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'

import Icon from './Icon.jsx'
import Picture from './Picture.jsx'
import Reveal from './Reveal.jsx'

import './Blocks.css'

// ------------------------------------------------------------
// Small building blocks shared by the new public pages.
// ------------------------------------------------------------

// Card: icon, serif title, text and an optional "link"
//   layout: 'top' | 'center' | 'side'
export function Tile({ icon, title, text, to, linkLabel, layout = 'top', delay = 0, tone = 'maroon', children }) {
  const body = (
    <>
      {icon && (
        <span className="tile__icon">
          <Icon name={icon} size={layout === 'side' ? 40 : 38} strokeWidth={1.5} />
        </span>
      )}

      <div className="tile__body">
        <h3 className={`tile__title tile__title--${tone}`}>{title}</h3>
        {text && <p className="tile__text">{text}</p>}
        {children}
        {linkLabel && (
          <span className="tile__link">
            {linkLabel}
            <Icon name="arrowRight" size={16} />
          </span>
        )}
      </div>
    </>
  )

  return (
    <Reveal delay={delay} className="tile-wrap">
      {to ? (
        <Link to={to} className={`card card--hover tile tile--${layout}`}>
          {body}
        </Link>
      ) : (
        <article className={`card card--hover tile tile--${layout}`}>{body}</article>
      )}
    </Reveal>
  )
}

// Wide card with an arrow button on the right ("You may want to" cards)
export function ArrowCard({ icon, title, text, to, delay = 0 }) {
  return (
    <Reveal delay={delay} className="tile-wrap">
      <Link to={to} className="card card--hover arrow-card">
        <span className="tile__icon">
          <Icon name={icon} size={42} strokeWidth={1.5} />
        </span>

        <span className="arrow-card__body">
          <strong className="tile__title tile__title--maroon">{title}</strong>
          <span className="tile__text">{text}</span>
        </span>

        <span className="arrow-card__go" aria-hidden="true">
          <Icon name="arrowRight" size={16} />
        </span>
      </Link>
    </Reveal>
  )
}

// Row used for lists of use cases: icon | title | text | arrow
export function UseCaseList({ items }) {
  return (
    <ul className="usecase-list container">
      {items.map((item, index) => (
        <Reveal as="li" key={item.title} delay={index * 0.06} className="usecase">
          <span className="usecase__icon">
            <Icon name={item.icon} size={30} strokeWidth={1.5} />
          </span>
          <h3 className="usecase__title">{item.title}</h3>
          <p className="usecase__text">{item.text}</p>
          <Icon name="arrowRight" size={20} className="usecase__arrow" />
        </Reveal>
      ))}
    </ul>
  )
}

// Picture card: image with a small tag, title, text and a footer line
export function ThumbCard({ image, tag, title, text, meta, metaIcon = 'document', to = '/resources', delay = 0 }) {
  return (
    <Reveal delay={delay} className="tile-wrap">
      <Link to={to} className="card card--hover thumb-card">
        <span className="thumb-card__image">
          <Picture src={image} alt="" sizes="(max-width: 700px) 92vw, 380px" />
          {tag && <span className="thumb-card__tag">{tag}</span>}
        </span>

        <span className="thumb-card__body">
          <strong className="tile__title tile__title--maroon">{title}</strong>
          {text && <span className="tile__text">{text}</span>}
          {meta && (
            <span className="thumb-card__meta">
              <Icon name={metaIcon} size={16} />
              {meta}
              <Icon name="arrowRight" size={18} className="thumb-card__go" />
            </span>
          )}
        </span>
      </Link>
    </Reveal>
  )
}

// On/off switch (cookie preferences)
export function Toggle({ checked, onChange, disabled = false, label }) {
  return (
    <button
      type="button"
      role="switch"
      aria-checked={checked}
      aria-label={label}
      disabled={disabled}
      className={`switch${checked ? ' is-on' : ''}`}
      onClick={() => onChange?.(!checked)}
    >
      <span className="switch__knob" />
    </button>
  )
}

// ------------------------------------------------------------
// Legal pages: "On this page" list on the left, numbered sections
// on the right. The list follows the scroll.
//   sections: [{ id, title, icon, node }]
// ------------------------------------------------------------
export function PolicyLayout({ sections: allSections, spans = {} }) {
  // Panels flagged `panel: true` sit in the page flow but stay out of the contents list and numbering.
  const sections = allSections.filter((section) => !section.panel)
  const [active, setActive] = useState(sections[0].id)

  useEffect(() => {
    if (!('IntersectionObserver' in window)) {
      return undefined
    }

    const seen = new Map()

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => seen.set(entry.target.id, entry.isIntersecting ? entry.boundingClientRect.top : null))

        const visible = [...seen.entries()].filter(([, top]) => top !== null).sort((a, b) => a[1] - b[1])
        if (visible.length) {
          setActive(visible[0][0])
        }
      },
      { rootMargin: '-110px 0px -55% 0px', threshold: 0 },
    )

    sections.forEach((section) => {
      const element = document.getElementById(section.id)
      if (element) observer.observe(element)
    })

    return () => observer.disconnect()
  }, [sections])

  return (
    <div className="policy container">
      <aside className="policy__toc card" aria-label="On this page">
        <h2 className="policy__toc-title">On This Page</h2>

        <ol>
          {sections.map((section, index) => (
            <li key={section.id}>
              <a
                href={`#${section.id}`}
                className={active === section.id ? 'is-active' : ''}
                onClick={(event) => {
                  event.preventDefault()
                  document.getElementById(section.id)?.scrollIntoView({ behavior: 'smooth', block: 'start' })
                  setActive(section.id)
                }}
              >
                <Icon name={section.icon} size={22} strokeWidth={1.6} />
                <span>
                  {index + 1}. {section.title}
                </span>
              </a>
            </li>
          ))}
        </ol>
      </aside>

      <div className="policy__sections">
        {allSections.map((section) => {
          if (section.panel) {
            return (
              <Reveal as="section" key={section.id} id={section.id} className="card policy__section policy__section--panel" delay={0.03}>
                <h2 className="policy__heading policy__heading--panel">
                  <Icon name={section.icon} size={28} strokeWidth={1.5} />
                  <span>{section.title}</span>
                </h2>

                {section.node}
              </Reveal>
            )
          }

          const index = sections.indexOf(section)

          return (
            <Reveal
              as="section"
              key={section.id}
              id={section.id}
              className="card policy__section"
              delay={0.03}
              style={{ '--span': spans[section.id] || 6 }}
            >
              <h2 className="policy__heading">
                <Icon name={section.icon} size={30} strokeWidth={1.5} />
                <span>
                  {index + 1}. {section.title}
                </span>
              </h2>

              {section.node}
            </Reveal>
          )
        })}
      </div>
    </div>
  )
}
