import { useEffect, useRef } from 'react'

import { jumpTo } from './smoothScroll.js'

import './ScrollIndicator.css'

// ------------------------------------------------------------
// The site's own scroll bar.
//
// The browser's grey bar is hidden (it takes space from the page).
// This one floats on top of the page, shows where you are, fades
// away when you stop scrolling and can be dragged like a normal bar.
// ------------------------------------------------------------

const MARGIN = 6
const MIN_THUMB = 48
const HIDE_AFTER_MS = 1400

export default function ScrollIndicator() {
  const railRef = useRef(null)
  const thumbRef = useRef(null)

  useEffect(() => {
    const rail = railRef.current
    const thumb = thumbRef.current

    let hideTimer = 0
    let frame = 0
    let dragging = false
    let dragOffset = 0

    const metrics = () => {
      const doc = document.documentElement
      const view = window.innerHeight
      const total = doc.scrollHeight
      const track = view - MARGIN * 2
      const size = Math.max(MIN_THUMB, (view / total) * track)

      return { view, total, track, size, max: Math.max(total - view, 1) }
    }

    const update = () => {
      frame = 0

      const { total, view, track, size, max } = metrics()

      // Nothing to scroll: hide the bar completely.
      rail.hidden = total <= view + 1

      const progress = Math.min(Math.max(window.scrollY / max, 0), 1)
      const y = MARGIN + progress * (track - size)

      thumb.style.height = `${size}px`
      thumb.style.transform = `translate3d(0, ${y}px, 0)`
    }

    const requestUpdate = () => {
      if (!frame) {
        frame = window.requestAnimationFrame(update)
      }
    }

    const reveal = () => {
      rail.classList.add('is-active')
      window.clearTimeout(hideTimer)

      hideTimer = window.setTimeout(() => {
        if (!dragging) {
          rail.classList.remove('is-active')
        }
      }, HIDE_AFTER_MS)
    }

    const onScroll = () => {
      requestUpdate()
      reveal()
    }

    // ---- dragging the thumb ----
    const onPointerDown = (event) => {
      dragging = true
      dragOffset = event.clientY - thumb.getBoundingClientRect().top
      thumb.setPointerCapture(event.pointerId)
      rail.classList.add('is-dragging')
      event.preventDefault()
    }

    const onPointerMove = (event) => {
      if (!dragging) {
        return
      }

      const { track, size, max } = metrics()
      const y = event.clientY - dragOffset - MARGIN
      const progress = Math.min(Math.max(y / (track - size), 0), 1)

      jumpTo(progress * max)
    }

    const onPointerUp = (event) => {
      dragging = false
      rail.classList.remove('is-dragging')

      if (thumb.hasPointerCapture(event.pointerId)) {
        thumb.releasePointerCapture(event.pointerId)
      }

      reveal()
    }

    // ---- clicking on the empty track jumps there ----
    const onTrackDown = (event) => {
      if (event.target !== rail) {
        return
      }

      const { track, size, max } = metrics()
      const y = event.clientY - size / 2 - MARGIN
      const progress = Math.min(Math.max(y / (track - size), 0), 1)

      jumpTo(progress * max)
    }

    update()

    window.addEventListener('scroll', onScroll, { passive: true })
    window.addEventListener('resize', requestUpdate)

    // The page can grow or shrink (images, new page): follow it.
    const observer = new ResizeObserver(requestUpdate)
    observer.observe(document.body)

    thumb.addEventListener('pointerdown', onPointerDown)
    thumb.addEventListener('pointermove', onPointerMove)
    thumb.addEventListener('pointerup', onPointerUp)
    thumb.addEventListener('pointercancel', onPointerUp)
    rail.addEventListener('pointerdown', onTrackDown)
    rail.addEventListener('pointerenter', reveal)

    return () => {
      window.clearTimeout(hideTimer)
      window.cancelAnimationFrame(frame)
      window.removeEventListener('scroll', onScroll)
      window.removeEventListener('resize', requestUpdate)
      observer.disconnect()
      thumb.removeEventListener('pointerdown', onPointerDown)
      thumb.removeEventListener('pointermove', onPointerMove)
      thumb.removeEventListener('pointerup', onPointerUp)
      thumb.removeEventListener('pointercancel', onPointerUp)
      rail.removeEventListener('pointerdown', onTrackDown)
      rail.removeEventListener('pointerenter', reveal)
    }
  }, [])

  return (
    <div ref={railRef} className="scroll-rail" aria-hidden="true" hidden>
      <div ref={thumbRef} className="scroll-rail__thumb" />
    </div>
  )
}
