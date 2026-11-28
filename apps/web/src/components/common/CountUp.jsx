import { useEffect, useRef, useState } from 'react'

// ------------------------------------------------------------
// Counts from 0 up to `end` when it scrolls into view.
//   <CountUp end={50000} suffix="+" />  ->  50,000+
//   <CountUp end={10} suffix="M+" />    ->  10M+
// ------------------------------------------------------------
export default function CountUp({ end, suffix = '', prefix = '', duration = 1600 }) {
  const ref = useRef(null)
  const [value, setValue] = useState(0)
  const startedRef = useRef(false)

  useEffect(() => {
    const element = ref.current

    if (!element) {
      return undefined
    }

    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches

    if (reduced || !('IntersectionObserver' in window)) {
      setValue(end)
      return undefined
    }

    let frameId = 0

    const run = () => {
      const startTime = performance.now()

      const tick = (now) => {
        const progress = Math.min((now - startTime) / duration, 1)

        // Ease-out, so the number slows down near the end.
        const eased = 1 - Math.pow(1 - progress, 3)

        setValue(Math.round(end * eased))

        if (progress < 1) {
          frameId = requestAnimationFrame(tick)
        }
      }

      frameId = requestAnimationFrame(tick)
    }

    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting && !startedRef.current) {
          startedRef.current = true
          run()
          observer.disconnect()
        }
      })
    })

    observer.observe(element)

    return () => {
      observer.disconnect()
      cancelAnimationFrame(frameId)
    }
  }, [end, duration])

  return (
    <span ref={ref}>
      {prefix}
      {value.toLocaleString('en-US')}
      {suffix}
    </span>
  )
}
