import { useEffect, useState } from 'react'
import { createPortal } from 'react-dom'

import { getSmoothScroll } from '../scroll/smoothScroll.js'

import Button from './Button.jsx'
import Icon from './Icon.jsx'

// ------------------------------------------------------------
// "Watch Demo" button. Opens a modal in the middle of the screen.
// The video itself is a placeholder until a real file exists.
//
// The modal is drawn straight into <body> (a portal). Inside the hero,
// an animated parent would otherwise become the reference for
// "position: fixed" and the window would not be centred.
// ------------------------------------------------------------
export default function WatchButton({ children = 'Watch Demo', variant = 'outline' }) {
  const [open, setOpen] = useState(false)

  useEffect(() => {
    if (!open) {
      return undefined
    }

    // Close with the Escape key.
    const onKeyDown = (event) => {
      if (event.key === 'Escape') {
        setOpen(false)
      }
    }

    window.addEventListener('keydown', onKeyDown)

    // The page behind the window must not scroll.
    getSmoothScroll()?.stop()
    document.documentElement.classList.add('modal-open')

    return () => {
      window.removeEventListener('keydown', onKeyDown)
      getSmoothScroll()?.start()
      document.documentElement.classList.remove('modal-open')
    }
  }, [open])

  return (
    <>
      <Button variant={variant} icon="play" onClick={() => setOpen(true)}>
        {children}
      </Button>

      {open &&
        createPortal(
          <div
            className="modal"
            role="dialog"
            aria-modal="true"
            aria-label="Demo video"
            onClick={() => setOpen(false)}
          >
            <div className="modal__card" onClick={(event) => event.stopPropagation()}>
              <button
                type="button"
                className="modal__close"
                aria-label="Close"
                onClick={() => setOpen(false)}
              >
                <Icon name="x" size={18} />
              </button>

              <div className="modal__video">
                <span className="modal__play">
                  <Icon name="play" size={34} strokeWidth={1.8} />
                </span>
              </div>

              <h3>Demo video coming soon</h3>
              <p>We are preparing a short walkthrough of the platform.</p>
            </div>
          </div>,
          document.body,
        )}
    </>
  )
}
