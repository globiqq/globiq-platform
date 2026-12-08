import StyledSelect from '../components/common/StyledSelect.jsx'
import { useState } from 'react'

import Button from '../components/common/Button.jsx'
import CtaBanner from '../components/common/CtaBanner.jsx'
import Icon from '../components/common/Icon.jsx'
import Reveal from '../components/common/Reveal.jsx'
import Hero, { HeroTag, HeroText } from '../components/illustrations/Hero.jsx'
import PageShell from '../components/layout/PageShell.jsx'
import { CONTACT_EMAIL, CONTACT_PHONE } from '../config/brand.js'
import { CONTACT_API_URL } from '../config/features.js'

import './Contact.css'

const MAX_MESSAGE = 1000

const INQUIRY_TYPES = [
  'General question',
  'Request a demo',
  'Partnership',
  'Support',
  'Careers',
]

const EMPTY_FORM = {
  name: '',
  company: '',
  email: '',
  phone: '',
  type: '',
  message: '',
}

// Returns an object like { email: 'Enter a valid email' }
function validate(values) {
  const errors = {}

  if (!values.name.trim()) {
    errors.name = 'Please enter your full name.'
  }

  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(values.email)) {
    errors.email = 'Please enter a valid email address.'
  }

  if (!values.type) {
    errors.type = 'Please choose an inquiry type.'
  }

  if (!values.message.trim()) {
    errors.message = 'Please tell us how we can help.'
  }

  return errors
}

function Field({ label, required, error, htmlFor, optionalHidden, children }) {
  return (
    <div className={`field ${error ? 'has-error' : ''}`}>
      <label htmlFor={htmlFor}>
        {label}
        {required ? <span aria-hidden="true"> *</span> : optionalHidden ? null : <span className="field__optional"> (Optional)</span>}
      </label>

      {children}

      {error && (
        <p className="field__error" role="alert">
          {error}
        </p>
      )}
    </div>
  )
}

function ContactForm() {
  const [values, setValues] = useState(EMPTY_FORM)
  const [errors, setErrors] = useState({})
  const [status, setStatus] = useState('idle')

  const update = (key) => (event) => {
    setValues((current) => ({ ...current, [key]: event.target.value }))
    setErrors((current) => ({ ...current, [key]: undefined }))
  }

  const handleSubmit = async (event) => {
    event.preventDefault()

    const found = validate(values)
    setErrors(found)

    if (Object.keys(found).length > 0) {
      return
    }

    // No backend contract exists yet for this form.
    if (!CONTACT_API_URL) {
      setStatus('demo')
      return
    }

    try {
      setStatus('sending')

      const response = await fetch(CONTACT_API_URL, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(values),
      })

      if (!response.ok) {
        throw new Error('Request failed')
      }

      setStatus('sent')
      setValues(EMPTY_FORM)
    } catch (error) {
      setStatus('failed')
    }
  }

  if (status === 'sent' || status === 'demo') {
    return (
      <div className="form-done" role="status">
        <Icon name="checkCircle" size={56} strokeWidth={1.5} />
        <h3>{status === 'sent' ? 'Message sent' : 'Thanks for your message'}</h3>

        <p>
          {status === 'sent'
            ? 'We will get back to you as soon as possible.'
            : 'The contact form is not connected to a server yet, so nothing was sent. Please email us directly.'}
        </p>

        <Button variant="outlineMaroon" onClick={() => setStatus('idle')}>
          Send another message
        </Button>
      </div>
    )
  }

  return (
    <form className="contact-form" onSubmit={handleSubmit} noValidate>
      <div className="contact-form__row">
        <Field label="Full Name" required htmlFor="cf-name" error={errors.name}>
          <span className="input">
            <Icon name="user" size={18} />
            <input id="cf-name" value={values.name} onChange={update('name')} placeholder="Enter your name" autoComplete="name" />
          </span>
        </Field>

        <Field label="Company / Organization" htmlFor="cf-company" optionalHidden>
          <span className="input">
            <Icon name="building" size={18} />
            <input id="cf-company" value={values.company} onChange={update('company')} placeholder="Enter company name" autoComplete="organization" />
          </span>
        </Field>
      </div>

      <div className="contact-form__row">
        <Field label="Email Address" required htmlFor="cf-email" error={errors.email}>
          <span className="input">
            <Icon name="mail" size={18} />
            <input id="cf-email" type="email" value={values.email} onChange={update('email')} placeholder="Enter your email" autoComplete="email" />
          </span>
        </Field>

        <Field label="Phone Number" htmlFor="cf-phone" optionalHidden>
          <span className="input">
            <Icon name="phone" size={18} />
            <input id="cf-phone" type="tel" value={values.phone} onChange={update('phone')} placeholder="Enter your phone number" autoComplete="tel" />
          </span>
        </Field>
      </div>

      <Field label="Inquiry Type" required htmlFor="cf-type" error={errors.type}>
        <span className="input">
          <Icon name="tag" size={18} />

          <StyledSelect id="cf-type" value={values.type} onChange={update('type')}>
            <option value="">Select an option</option>
            {INQUIRY_TYPES.map((type) => (
              <option key={type} value={type}>
                {type}
              </option>
            ))}
          </StyledSelect>

          <Icon name="chevronDown" size={16} />
        </span>
      </Field>

      <Field label="Your Message" required htmlFor="cf-message" error={errors.message}>
        <span className="input input--area">
          <Icon name="chat" size={18} />

          <textarea
            id="cf-message"
            rows={4}
            maxLength={MAX_MESSAGE}
            value={values.message}
            onChange={update('message')}
            placeholder="Tell us how we can help..."
          />

          <span className="input__counter">
            {values.message.length} / {MAX_MESSAGE.toLocaleString('en-US')}
          </span>
        </span>
      </Field>

      {status === 'failed' && (
        <p className="field__error" role="alert">
          Something went wrong. Please try again.
        </p>
      )}

      <Button type="submit" variant="primary" size="lg" icon="send" className="contact-form__submit">
        {status === 'sending' ? 'Sending...' : 'Send Message'}
      </Button>
    </form>
  )
}

const SIDE_CHANNELS = [
  { icon: 'mail', label: 'Email Us', value: CONTACT_EMAIL, href: `mailto:${CONTACT_EMAIL}` },
  { icon: 'phone', label: 'Call Us', value: CONTACT_PHONE, href: `tel:${CONTACT_PHONE.replace(/\s/g, '')}` },
  {
    icon: 'chat',
    label: 'Live Chat',
    value: 'Chat with our support team',
    note: '(Available 9:00 AM – 6:00 PM EET)',
    href: `mailto:${CONTACT_EMAIL}?subject=Live%20chat`,
  },
]

const HOURS = [
  { days: 'Sunday – Thursday', time: '9:00 AM – 6:00 PM (EET)' },
  { days: 'Friday – Saturday', time: 'Closed' },
]

const PERKS = [
  { icon: 'lightning', text: 'Fast Response' },
  { icon: 'shield', text: 'Expert Support' },
  { icon: 'globe', text: 'Trade-Focused' },
]

export default function Contact() {
  return (
    <PageShell>
      <Hero photo="/img/hero-contact.webp" align="left">
        <HeroTag icon={<Icon name="headset" size={16} />}>Contact Us</HeroTag>

        <h1 className="hero__title">
          <span className="t-maroon">Get in Touch with </span>
          <span className="t-green">Globiq</span>
        </h1>

        <HeroText>
          Have a question, need support, or want to explore how Globiq can help
          your trade operations? We’re here to help.
        </HeroText>

        <div className="hero__meta">
          {PERKS.map((item, index) => (
            <span key={item.text}>
              {index > 0 && <i aria-hidden="true" />}
              <Icon name={item.icon} size={16} />
              {item.text}
            </span>
          ))}
        </div>
      </Hero>

      {/* ---------------- Contact information + form ---------------- */}
      <section className="section section--tight">
        <div className="contact-grid container">
          <Reveal direction="left" className="contact-side">
            <div className="panel panel--flush">
              <h2 className="panel__title">Contact Information</h2>

              <ul className="channels">
                {SIDE_CHANNELS.map((channel) => (
                  <li key={channel.label} className="channel">
                    <span className="channel__icon">
                      <Icon name={channel.icon} size={26} />
                    </span>

                    <span className="channel__text">
                      <strong>{channel.label}</strong>
                      <a href={channel.href}>{channel.value}</a>
                      {channel.note && <small>{channel.note}</small>}
                    </span>

                    <a className="channel__go" href={channel.href} aria-label={channel.label}>
                      <Icon name="external" size={16} />
                    </a>
                  </li>
                ))}
              </ul>
            </div>

            <div className="panel panel--flush panel--map">
              <div className="location">
                <span className="location__pin">
                  <Icon name="pin" size={28} />
                </span>

                <div>
                  <h3 className="location__title">Our Location</h3>
                  <p>Mansoura, Egypt</p>

                  <Button
                    href="https://www.google.com/maps/search/?api=1&query=Mansoura,Egypt"
                    variant="outline"
                    size="sm"
                    icon="pin"
                  >
                    View on Map
                  </Button>
                </div>
              </div>

              <div className="hours">
                <h3 className="hours__title">
                  <Icon name="clock" size={26} />
                  Working Hours
                </h3>

                {HOURS.map((row) => (
                  <p key={row.days} className="hours__row">
                    <span>{row.days}</span>
                    <span>{row.time}</span>
                  </p>
                ))}
              </div>
            </div>
          </Reveal>

          <Reveal direction="right" id="form">
            <div className="panel">
              <h2 className="panel__title panel__title--send">
                <Icon name="send" size={30} />
                Send Us a Message
              </h2>

              <p className="panel__subtitle">
                Fill out the form below and our team will get back to you as soon as possible.
              </p>

              <ContactForm />
            </div>
          </Reveal>
        </div>
      </section>

      <CtaBanner
        art="ship"
        icon="handshake"
        title="Let’s Build Smarter Global Trade Together"
        text="Whether you’re an importer, exporter, or trade team, we’re ready to support your journey."
      >
        <Button to="/contact#form" variant="light" size="lg" iconRight="arrowRight">
          Request a Demo
        </Button>
      </CtaBanner>
    </PageShell>
  )
}
