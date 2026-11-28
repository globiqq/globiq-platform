import Button from '../components/common/Button.jsx'
import { CardGrid, FlowRow, IconCard } from '../components/common/Cards.jsx'
import CtaBanner from '../components/common/CtaBanner.jsx'
import Icon from '../components/common/Icon.jsx'
import Reveal from '../components/common/Reveal.jsx'
import SectionHeading from '../components/common/SectionHeading.jsx'
import StatsStrip from '../components/common/StatsStrip.jsx'
import WatchButton from '../components/common/WatchButton.jsx'
import Hero, {
  HeroActions,
  HeroTag,
  HeroText,
  HeroTitle,
} from '../components/illustrations/Hero.jsx'
import PageShell from '../components/layout/PageShell.jsx'
import { SITE_STATS } from '../data/siteStats.js'

import './About.css'

const BELIEFS = [
  {
    icon: 'handshake',
    title: 'Clarity',
    text: 'Turn complex trade into simple, actionable steps with AI.',
  },
  {
    icon: 'shield',
    title: 'Trust',
    text: 'Provide reliable information, verified partners, and compliant operations.',
  },
  {
    icon: 'chartUp',
    title: 'Trade Growth',
    text: 'Create more opportunities for businesses to connect, trade, and expand globally.',
  },
]

const BUILDING = [
  {
    icon: 'search',
    title: 'Supplier Discovery',
    text: 'Find and evaluate trusted suppliers worldwide.',
  },
  {
    icon: 'clipboardCheck',
    title: 'Document Intelligence',
    text: 'Analyze and manage trade documents in seconds.',
  },
  {
    icon: 'workflow',
    title: 'Guided Workflows',
    text: 'Follow clear, AI-powered steps to complete trade operations with confidence.',
  },
]

const JOURNEY = [
  { year: '2023', label: 'Globiq founded' },
  { year: '2024', label: 'AI trade platform launched' },
  { year: '2025', label: 'Global adoption and growth' },
  { year: 'Next', label: 'Expanding solutions and trade networks', current: true },
]

const JOIN = [
  {
    icon: 'mail',
    title: 'Contact Us',
    text: 'Have a question or request? We’re here to help.',
    to: '/contact',
  },
  {
    icon: 'users',
    title: 'Careers',
    text: 'Build the future of global trade with a talented, global team.',
    to: '/contact',
  },
  {
    icon: 'handshake',
    title: 'Partnerships',
    text: 'Explore collaboration opportunities with Globiq.',
    to: '/contact#partnerships',
  },
]

const QUOTE = {
  text: 'We’re building a more open, efficient, and accessible global trade world with AI.',
  photo: '/img/avatar-daniel-about.png',
  name: 'Daniel Carter',
  role: 'CEO & Co-founder, Globiq',
}

export default function About() {
  return (
    <PageShell>
      <Hero image="/img/hero-about.jpg">
        <HeroTag icon={<Icon name="sparkle" size={16} />}>
          The Company Behind Smarter Global Trade
        </HeroTag>

        <HeroTitle>About Globiq</HeroTitle>

        <HeroText>
          Our mission is to simplify global trade with AI — helping businesses
          find the right partners, handle trade documents, and run operations
          with greater clarity, speed, and confidence.
        </HeroText>

        <HeroActions>
          <Button to="/about#mission" variant="primary" size="lg" iconRight="arrowRight">
            Get to Know Us
          </Button>

          <WatchButton>Watch Company Video</WatchButton>
        </HeroActions>
      </Hero>

      {/* ---------------- Mission ---------------- */}
      <section className="section section--tight">
        <SectionHeading
          id="mission"
          title="Our Mission"
          subtitle="To simplify global trade with AI, making it easier, faster, and more reliable for businesses of all sizes to trade across borders."
        />
      </section>

      {/* ---------------- What we believe ---------------- */}
      <section className="section section--tight">
        <SectionHeading title="What we Believe" tone="maroon" lines={false} />

        <CardGrid columns={3}>
          {BELIEFS.map((belief, index) => (
            <IconCard
              key={belief.title}
              {...belief}
              layout="side"
              delay={index * 0.08}
            />
          ))}
        </CardGrid>
      </section>

      {/* ---------------- What we're building ---------------- */}
      <section className="section section--tight">
        <SectionHeading
          title="What We’re Building"
          subtitle="A practical AI trade platform that brings the key parts of global trade together."
        />

        <FlowRow columns={3}>
          {BUILDING.map((item, index) => (
            <IconCard
              key={item.title}
              {...item}
              layout="side"
              delay={index * 0.08}
            />
          ))}
        </FlowRow>
      </section>

      {/* ---------------- Company at a glance ---------------- */}
      <section className="section section--tight">
        <SectionHeading
          title="Our Company at a Glance"
          subtitle="A growing global trade company, built by experts in trade, technology, and AI."
        />

        <StatsStrip stats={SITE_STATS} quote={QUOTE} />
      </section>

      {/* ---------------- Journey timeline ---------------- */}
      <section className="section section--tight">
        <SectionHeading title="Our Journey" tone="maroon" lines={false} />

        <ol className="timeline container">
          {JOURNEY.map((step, index) => (
            <Reveal
              as="li"
              key={step.year}
              delay={index * 0.12}
              className={`timeline__step ${step.current ? 'is-current' : ''}`}
            >
              <span className="timeline__dot" aria-hidden="true" />
              <strong className="timeline__year">{step.year}</strong>
              <span className="timeline__label">{step.label}</span>
            </Reveal>
          ))}
        </ol>
      </section>

      {/* ---------------- Join the journey ---------------- */}
      <section className="section section--tight" id="join">
        <SectionHeading
          title="Join the journey"
          subtitle="Work with us, partner with us, or get in touch. We’re always open to new opportunities that make global trade simpler and more inclusive."
        />

        <CardGrid columns={3}>
          {JOIN.map((item, index) => (
            <Reveal key={item.title} delay={index * 0.08}>
              <Button to={item.to} variant="outline" className="join-link" aria-label={item.title}>
                <span className="join-link__icon">
                  <Icon name={item.icon} size={34} strokeWidth={1.5} />
                </span>

                <span className="join-link__body">
                  <strong>{item.title}</strong>
                  <small>{item.text}</small>
                </span>

                <Icon name="arrowRight" size={20} />
              </Button>
            </Reveal>
          ))}
        </CardGrid>
      </section>

      <CtaBanner
        title="Ready to Simplify Your Global Trade?"
        text="Join Globiq today and experience a smarter, faster, and more secure way to trade globally with AI."
      >
        <Button to="/sign-up" variant="light" size="lg" iconRight="arrowRight">
          Get Started Free
        </Button>

        <WatchButton variant="ghostLight" />
      </CtaBanner>
    </PageShell>
  )
}
