import { useId, useLayoutEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import { useTheme } from '../../context/ThemeContext.jsx'
import { getSmoothScroll } from '../scroll/smoothScroll.js'
import Button from './Button.jsx'
import Icon from './Icon.jsx'
import './WatchButton.css'

export default function WatchButton({ children = 'Watch Demo', variant = 'outline' }) {
  const [open, setOpen] = useState(false)
  const { isDark } = useTheme()
  const dialog = useRef(null)
  const opener = useRef(null)
  const titleId = useId()

  useLayoutEffect(() => {
    if (!open) return
    if (!dialog.current.open) dialog.current.showModal()
    const scroll = getSmoothScroll()
    scroll?.stop()
    document.documentElement.classList.add('modal-open')
    return () => {
      scroll?.start()
      document.documentElement.classList.remove('modal-open')
    }
  }, [open])

  function onClose() {
    setOpen(false)
    opener.current?.focus({ preventScroll: true })
  }

  return (
    <>
      <Button variant={variant} icon="play" aria-haspopup="dialog" onClick={event => {
        opener.current = event.currentTarget
        setOpen(true)
      }}>{children}</Button>
      {open && createPortal(
        <dialog ref={dialog} className="modal public-demo" aria-labelledby={titleId}
          onClose={onClose} onClick={event => {
            if (event.target === event.currentTarget) dialog.current.close()
          }}>
          <div className="modal__card">
            <button type="button" className="modal__close" aria-label="Close dialog"
              onClick={() => dialog.current.close()}><Icon name="x" size={18} /></button>
            {isDark && <h2 id={titleId}>{children}</h2>}
            <div className="modal__video">
              <span className="modal__play" aria-hidden="true"><Icon name="play" size={34} strokeWidth={1.8} /></span>
              {isDark && <span className="public-demo__soon">Video coming soon</span>}
            </div>
            {!isDark && <h3 id={titleId}>Demo video coming soon</h3>}
            <p>We are preparing a short walkthrough of the platform.</p>
          </div>
        </dialog>, document.body)}
    </>
  )
}
