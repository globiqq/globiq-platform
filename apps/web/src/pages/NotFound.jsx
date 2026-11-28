import { useEffect } from 'react'

import { ArrowCard } from '../components/common/Blocks.jsx'
import { CardGrid } from '../components/common/Cards.jsx'
import PageHero from '../components/common/PageHero.jsx'
import SectionHeading from '../components/common/SectionHeading.jsx'
import PageShell from '../components/layout/PageShell.jsx'

import './NotFound.css'

const HERO = {
  image: '/img/hero-home.jpg',
  ratio: 3072 / 1160,
  anchor: 'image',
  top: 21.6,
  titleSize: 4.5,
  mobileTop: 230,
  graphic: <Numeral404 />,
  title: [
    [
      ['Page ', 'm'],
      ['Not Found', 'g'],
    ],
  ],
  text: "Oops! The page you're looking for doesn't exist, has been moved, or might be temporarily unavailable.",
  primary: { label: 'Go to Home', to: '/', icon: 'home' },
  secondary: { label: 'Search Globiq', to: '/explore', icon: 'search', iconRight: 'arrowRight' },
}

// The big "404": the zero is a red dotted globe.
function Numeral404() {
  return (
    <div className="nf-404" role="img" aria-label="404">
      <span aria-hidden="true">4</span>

      <svg className="nf-404__globe" viewBox="0 0 120 120" aria-hidden="true">
        <defs>
          <radialGradient id="nf-globe-fill" cx="38%" cy="32%" r="75%">
            <stop offset="0" stopColor="#e0405e" />
            <stop offset="0.55" stopColor="#a8142f" />
            <stop offset="1" stopColor="#5e0a1c" />
          </radialGradient>
          <clipPath id="nf-globe-clip">
            <circle cx="60" cy="60" r="56" />
          </clipPath>
        </defs>

        <circle cx="60" cy="60" r="56" fill="url(#nf-globe-fill)" />

        <g clipPath="url(#nf-globe-clip)" fill="none" stroke="rgba(255,235,225,0.35)" strokeWidth="0.8">
          <ellipse cx="60" cy="60" rx="56" ry="22" />
          <ellipse cx="60" cy="60" rx="22" ry="56" />
          <ellipse cx="60" cy="60" rx="40" ry="56" />
          <path d="M4 60h112M60 4v112" />
        </g>

        <g clipPath="url(#nf-globe-clip)" fill="rgba(255,240,230,0.82)">
          <path d="M26 44c6-8 16-10 24-6 4 3 2 8-3 10-3 4-2 8-6 12-5 4-9 0-11-5-3-3-8-5-4-11z" />
          <path d="M66 36c8-3 18 0 24 6 3 4 0 8-4 8-4 6-2 12-8 16-6 3-8-4-8-9-2-6-8-6-6-13 1-4 0-6 2-8z" />
        </g>

        <circle cx="60" cy="60" r="56" fill="none" stroke="rgba(255,225,200,0.55)" strokeWidth="1.4" />
      </svg>

      <span aria-hidden="true">4</span>
    </div>
  )
}

const LINKS = [
  { icon: 'layers', title: 'Explore Solutions', text: "Discover Globiq's trade solutions for your business.", to: '/solutions' },
  { icon: 'book', title: 'Guides & Tutorials', text: 'Learn how to get the most out of Globiq.', to: '/resources/guides' },
  { icon: 'headset', title: 'Help Center', text: 'Find answers to common questions.', to: '/resources/help' },
  { icon: 'mail', title: 'Contact Support', text: 'Still need help? Get in touch with our team.', to: '/contact' },
]

export default function NotFound() {
  useEffect(() => {
    const previous = document.title
    document.title = 'Page Not Found | Globiq'
    return () => {
      document.title = previous
    }
  }, [])

  return (
    <PageShell>
      <PageHero config={HERO} />

      <section className="section">
        <SectionHeading title="You May Want To" tone="maroon" />

        <CardGrid columns={4}>
          {LINKS.map((link, index) => (
            <ArrowCard key={link.title} {...link} delay={index * 0.07} />
          ))}
        </CardGrid>
      </section>
    </PageShell>
  )
}
