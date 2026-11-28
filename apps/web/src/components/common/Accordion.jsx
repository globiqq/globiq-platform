import { useState } from 'react'

import Icon from './Icon.jsx'

// ------------------------------------------------------------
// FAQ list. One item open at a time.
//   items: [{ question, answer }]
// ------------------------------------------------------------
export default function Accordion({ items, idPrefix = 'faq' }) {
  const [openIndex, setOpenIndex] = useState(-1)

  return (
    <ul className="accordion">
      {items.map((item, index) => {
        const isOpen = openIndex === index
        const panelId = `${idPrefix}-panel-${index}`
        const buttonId = `${idPrefix}-button-${index}`

        return (
          <li key={item.question} className={`accordion__item ${isOpen ? 'is-open' : ''}`}>
            <h3 className="accordion__heading">
              <button
                id={buttonId}
                type="button"
                className="accordion__button"
                aria-expanded={isOpen}
                aria-controls={panelId}
                onClick={() => setOpenIndex(isOpen ? -1 : index)}
              >
                <span>{item.question}</span>
                <Icon name="x" size={18} className="accordion__icon" />
              </button>
            </h3>

            <div
              id={panelId}
              role="region"
              aria-labelledby={buttonId}
              className="accordion__panel"
            >
              <div className="accordion__panel-inner">
                <p>{item.answer}</p>
              </div>
            </div>
          </li>
        )
      })}
    </ul>
  )
}
