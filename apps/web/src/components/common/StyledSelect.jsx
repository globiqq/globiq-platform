import { forwardRef, useEffect, useId, useLayoutEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'

// Keep the real select for labels, form submission, required validation and React
// change events; only its operating-system popup is replaced.
const StyledSelect = forwardRef(function StyledSelect({ children, onKeyDown, onPointerDown, onClick, ...props }, forwardedRef) {
  const selectRef = useRef(null)
  const menuRef = useRef(null)
  const [open, setOpen] = useState(false)
  const [active, setActive] = useState(-1)
  const [position, setPosition] = useState({})
  const [items, setItems] = useState([])
  const id = useId()
  const search = useRef({ text: '', time: 0 })
  const enabled = items.map((item, index) => !item.disabled ? index : -1).filter(index => index >= 0)

  function show() {
    const select = selectRef.current
    if (!select || select.disabled || select.multiple || select.size > 1) return
    const options = Array.from(select.options, option => ({
      value: option.value, label: option.label, disabled: option.disabled || option.parentElement?.disabled,
      group: option.parentElement?.tagName === 'OPTGROUP' ? option.parentElement.label : '',
    }))
    setItems(options)
    setActive(options[select.selectedIndex]?.disabled ? options.findIndex(option => !option.disabled) : select.selectedIndex)
    select.focus({ preventScroll: true })
    setOpen(true)
  }

  function choose(index) {
    if (!items[index] || items[index].disabled) return
    const select = selectRef.current
    select.value = items[index].value
    select.dispatchEvent(new Event('change', { bubbles: true }))
    setOpen(false)
    select.focus({ preventScroll: true })
  }

  useLayoutEffect(() => {
    if (!open) return
    function place() {
      const rect = selectRef.current.getBoundingClientRect()
      const viewport = window.visualViewport
      const height = viewport?.height || window.innerHeight
      const width = viewport?.width || window.innerWidth
      const topOffset = viewport?.offsetTop || 0
      const leftOffset = viewport?.offsetLeft || 0
      const below = height + topOffset - rect.bottom - 16
      const above = rect.top - topOffset - 16
      const upwards = below < 190 && above > below
      const maxHeight = Math.max(70, Math.min(320, upwards ? above : below))
      const menuWidth = Math.min(Math.max(rect.width, 220), width - 24)
      setPosition({ width: menuWidth, left: Math.max(leftOffset + 12, Math.min(rect.left, width + leftOffset - menuWidth - 12)),
        top: upwards ? undefined : rect.bottom + 6, bottom: upwards ? window.innerHeight - rect.top + 6 : undefined, maxHeight })
    }
    place()
    const dismiss = event => {
      if (!menuRef.current?.contains(event.target) && event.target !== selectRef.current) setOpen(false)
    }
    const scroll = event => { if (!menuRef.current?.contains(event.target)) place() }
    document.addEventListener('pointerdown', dismiss, true)
    window.addEventListener('resize', place)
    window.addEventListener('scroll', scroll, true)
    window.visualViewport?.addEventListener('resize', place)
    return () => {
      document.removeEventListener('pointerdown', dismiss, true)
      window.removeEventListener('resize', place)
      window.removeEventListener('scroll', scroll, true)
      window.visualViewport?.removeEventListener('resize', place)
    }
  }, [open])

  useEffect(() => {
    if (open) menuRef.current?.querySelector(`[data-index="${active}"]`)?.scrollIntoView({ block: 'nearest' })
  }, [active, open])

  function keyboard(event) {
    onKeyDown?.(event)
    if (event.defaultPrevented || props.multiple || props.size > 1) return
    if (!open) {
      if (['ArrowDown', 'ArrowUp', 'Enter', ' '].includes(event.key)) { event.preventDefault(); show() }
      return
    }
    if (event.key === 'Tab') { setOpen(false); return }
    if (event.key === 'Escape') { event.preventDefault(); event.stopPropagation(); setOpen(false); return }
    if (['Enter', ' '].includes(event.key)) { event.preventDefault(); choose(active); return }
    if (['ArrowDown', 'ArrowUp', 'Home', 'End'].includes(event.key)) {
      event.preventDefault()
      const current = enabled.indexOf(active)
      setActive(event.key === 'Home' ? enabled[0] : event.key === 'End' ? enabled.at(-1) : enabled[(current + (event.key === 'ArrowDown' ? 1 : -1) + enabled.length) % enabled.length] ?? -1)
    } else if (event.key.length === 1 && !event.ctrlKey && !event.metaKey && !event.altKey) {
      event.preventDefault()
      const now = Date.now()
      const text = (now - search.current.time < 700 ? search.current.text : '') + event.key.toLocaleLowerCase()
      search.current = { text, time: now }
      const found = enabled.find(index => items[index].label.toLocaleLowerCase().startsWith(text))
      if (found !== undefined) setActive(found)
    }
  }

  return <>
    <select {...props} ref={node => { selectRef.current = node; if (typeof forwardedRef === 'function') forwardedRef(node); else if (forwardedRef) forwardedRef.current = node }}
      aria-expanded={props.multiple || props.size > 1 ? undefined : open} aria-controls={open ? id : undefined}
      aria-activedescendant={open && active >= 0 ? `${id}-${active}` : undefined}
      onBlur={() => setOpen(false)} onKeyDown={keyboard}
      onPointerDown={event => { onPointerDown?.(event); if (!event.defaultPrevented && !props.multiple && !(props.size > 1) && !props.disabled) { event.preventDefault(); if (open) setOpen(false); else show() } }}
      onClick={event => { onClick?.(event); if (!props.multiple && !(props.size > 1)) { event.preventDefault(); if (event.detail === 0 && !open) show() } }}>
      {children}
    </select>
    {open && createPortal(<div ref={menuRef} id={id} className="gq-select-menu" role="listbox" aria-label={props['aria-label'] || selectRef.current?.labels?.[0]?.textContent?.trim() || 'Options'}
      style={position} dir={selectRef.current?.dir || document.documentElement.dir || 'ltr'} onPointerDown={event => event.preventDefault()}>
      {items.map((item, index) => <div key={index}>
        {item.group && item.group !== items[index - 1]?.group && <div className="gq-select-group">{item.group}</div>}
        <div id={`${id}-${index}`} role="option" aria-selected={selectRef.current?.value === item.value} aria-disabled={!!item.disabled}
          data-index={index} className={`gq-select-option${active === index ? ' is-active' : ''}`}
          onPointerMove={() => !item.disabled && setActive(index)} onClick={event => { event.preventDefault(); event.stopPropagation(); choose(index) }}>
          <span>{item.label}</span><span aria-hidden="true" className="gq-select-check">{selectRef.current?.value === item.value ? '✓' : ''}</span>
        </div>
      </div>)}
    </div>, selectRef.current?.closest('dialog') || document.body)}
  </>
})

export default StyledSelect
