import { useCallback, useEffect, useRef, useState } from 'react'
import { useLocation } from 'react-router-dom'

import {
  AUTH_API_URL,
  DEMO_VERIFY_CODE,
  RESEND_SECONDS,
  VERIFY_CODE_LENGTH,
} from '../../../config/auth.js'
import { resendVerification, verifyEmail } from '../../../services/authApi.js'

import { MailIcon } from '../AuthIcons.jsx'
import { useAuth } from '../authContext.jsx'

import { OnbArt } from './OnbArt.jsx'
import { BackLink, PageHeading, PrimaryButton } from './onbForm.jsx'

// ------------------------------------------------------------
// Step 2: the 6-digit code that was sent to the visitor's e-mail.
//
// When the 6th digit is typed the boxes start "checking" one after the other
// (a small ring runs around each box). If the code is right the boxes slide
// together into one badge with a check mark; if it is wrong they shake,
// show the error and empty themselves so it can be typed again.
// ------------------------------------------------------------

const LENGTH = VERIFY_CODE_LENGTH
const MIN_CHECK_MS = 1200 // the "checking" animation is always seen, even if the answer is instant

const wait = (ms) => new Promise((resolve) => window.setTimeout(resolve, ms))

function readEmail(state) {
  if (state && state.email) return state.email

  try {
    const saved = JSON.parse(window.sessionStorage.getItem('globiq-onboarding') || '{}')
    return saved.email || ''
  } catch (error) {
    return ''
  }
}

function formatTime(seconds) {
  const m = String(Math.floor(seconds / 60)).padStart(2, '0')
  const s = String(seconds % 60).padStart(2, '0')
  return `${m}:${s}`
}

export default function VerifyEmail() {
  const { t, go } = useAuth()
  const text = t.onb.verify
  const { state } = useLocation()

  const email = readEmail(state)

  const [digits, setDigits] = useState(() => Array(LENGTH).fill(''))
  const [phase, setPhase] = useState('idle') // idle | checking | ok | wrong
  const [message, setMessage] = useState('')
  const [secondsLeft, setSecondsLeft] = useState(RESEND_SECONDS)
  const [resending, setResending] = useState(false)

  const boxes = useRef([])
  const mounted = useRef(true)

  useEffect(() => {
    mounted.current = true
    return () => {
      mounted.current = false
    }
  }, [])

  // Countdown for "Resend code"
  useEffect(() => {
    if (secondsLeft <= 0) return undefined

    const id = window.setTimeout(() => setSecondsLeft((value) => value - 1), 1000)
    return () => window.clearTimeout(id)
  }, [secondsLeft])

  const focusBox = (index) => {
    const box = boxes.current[index]
    if (box) {
      box.focus()
      box.select()
    }
  }

  // ---------- Checking the code ----------
  const check = useCallback(
    async (code) => {
      setPhase('checking')
      setMessage('')

      try {
        await Promise.all([verifyEmail({ email, code }), wait(MIN_CHECK_MS)])

        if (!mounted.current) return

        setPhase('ok')
        await wait(2100)

        if (mounted.current) {
          go('/company-setup')
        }
      } catch (error) {
        await wait(MIN_CHECK_MS)

        if (!mounted.current) return

        setPhase('wrong')
        setMessage(error.status === 400 || !error.hasServerMessage ? text.wrong : error.message)

        await wait(1100)

        if (!mounted.current) return

        setDigits(Array(LENGTH).fill(''))
        setPhase('idle')
        window.requestAnimationFrame(() => focusBox(0))
      }
    },
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [email, go, text.wrong],
  )

  // ---------- Typing ----------
  const setFrom = (start, value) => {
    const clean = value.replace(/\D/g, '').slice(0, LENGTH - start)
    if (!clean) return null

    const next = [...digits]
    clean.split('').forEach((digit, offset) => {
      next[start + offset] = digit
    })
    setDigits(next)
    setMessage('')

    const last = Math.min(start + clean.length, LENGTH - 1)
    focusBox(last)

    if (next.every(Boolean)) {
      window.requestAnimationFrame(() => boxes.current[LENGTH - 1] && boxes.current[LENGTH - 1].blur())
      check(next.join(''))
    }

    return next
  }

  const onChange = (index, event) => {
    const value = event.target.value

    if (!value) {
      const next = [...digits]
      next[index] = ''
      setDigits(next)
      return
    }

    setFrom(index, value)
  }

  const onKeyDown = (index, event) => {
    if (event.key === 'Backspace' && !digits[index] && index > 0) {
      event.preventDefault()
      const next = [...digits]
      next[index - 1] = ''
      setDigits(next)
      focusBox(index - 1)
    } else if (event.key === 'ArrowLeft' && index > 0) {
      event.preventDefault()
      focusBox(index - 1)
    } else if (event.key === 'ArrowRight' && index < LENGTH - 1) {
      event.preventDefault()
      focusBox(index + 1)
    }
  }

  const onPaste = (event) => {
    const pasted = event.clipboardData.getData('text')
    if (/\d/.test(pasted)) {
      event.preventDefault()
      setFrom(0, pasted)
    }
  }

  const onSubmit = (event) => {
    event.preventDefault()

    if (phase !== 'idle') return

    if (digits.every(Boolean)) {
      check(digits.join(''))
      return
    }

    // not all digits yet: shake and go to the first empty box
    setPhase('wrong')
    setMessage(text.wrong)
    window.setTimeout(() => {
      if (!mounted.current) return
      setPhase('idle')
      focusBox(digits.findIndex((digit) => !digit))
    }, 700)
  }

  const resend = async () => {
    if (secondsLeft > 0 || resending) return

    setResending(true)

    try {
      await resendVerification({ email })
      setSecondsLeft(RESEND_SECONDS)
      setMessage('')
      setDigits(Array(LENGTH).fill(''))
      focusBox(0)
    } catch (error) {
      setMessage(t.onb.failed)
    } finally {
      setResending(false)
    }
  }

  const locked = phase === 'checking' || phase === 'ok'

  return (
    <form className="onb-form onb-form--verify" onSubmit={onSubmit} noValidate>
      <PageHeading
        art={<OnbArt kind="mail" />}
        titleA={text.titleA}
        titleB={text.titleB}
        subtitle={text.subtitle}
      />

      {email && (
        <p className="onb-email-chip">
          <MailIcon />
          <span dir="ltr">{email}</span>
        </p>
      )}

      <div
        className={`onb-otp is-${phase}`}
        role="group"
        aria-label={text.codeLabel}
        onPaste={onPaste}
      >
        {digits.map((digit, index) => (
          <span className="onb-otp__cell" key={index} style={{ '--i': index }}>
            <input
              ref={(el) => {
                boxes.current[index] = el
              }}
              className={`onb-otp__box${digit ? ' is-filled' : ''}`}
              type="text"
              inputMode="numeric"
              autoComplete={index === 0 ? 'one-time-code' : 'off'}
              pattern="[0-9]*"
              maxLength={LENGTH}
              value={digit}
              disabled={locked}
              aria-label={text.digit.replace('{n}', index + 1)}
              onChange={(event) => onChange(index, event)}
              onKeyDown={(event) => onKeyDown(index, event)}
              onFocus={(event) => event.target.select()}
              autoFocus={index === 0}
            />
            {/* while checking, a light runs around the edge of the box (the box itself stands still) */}
            <svg className="onb-otp__ring" aria-hidden="true" focusable="false">
              <rect className="onb-otp__track" />
              <rect className="onb-otp__runner" pathLength="100" />
            </svg>
          </span>
        ))}

        {/* what the boxes turn into when the code is right */}
        <span className="onb-otp__ok" aria-hidden="true">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
            <path d="m5.500 12.800 4.200 4.200L18.800 7.800" />
          </svg>
        </span>
      </div>

      <p
        className={`onb-otp-status${phase === 'wrong' ? ' is-error' : ''}${phase === 'ok' ? ' is-ok' : ''}`}
        role="status"
        aria-live="polite"
      >
        {phase === 'checking' && text.checking}
        {phase === 'ok' && text.verified}
        {(phase === 'wrong' || phase === 'idle') && message}
      </p>

      <p className="onb-resend">
        {text.noCode}{' '}
        {secondsLeft > 0 ? (
          <span className="onb-resend__timer">
            {text.resendIn.replace('{time}', formatTime(secondsLeft))}
          </span>
        ) : (
          <button type="button" className="onb-resend__button" onClick={resend} disabled={resending}>
            {text.resendNow}
          </button>
        )}
      </p>

      {!AUTH_API_URL && (
        <p className="onb-demo">{text.demoHint.replace('{code}', DEMO_VERIFY_CODE)}</p>
      )}

      <PrimaryButton loading={phase === 'checking'} disabled={phase === 'ok'}>
        {text.submit}
      </PrimaryButton>

      <BackLink to="/sign-up">{text.back}</BackLink>
    </form>
  )
}
