import Button from '../components/common/Button.jsx'
import { CardGrid, FlowRow, IconCard } from '../components/common/Cards.jsx'
import CtaBanner from '../components/common/CtaBanner.jsx'
import Icon from '../components/common/Icon.jsx'
import Reveal from '../components/common/Reveal.jsx'
import SectionHeading from '../components/common/SectionHeading.jsx'
import WatchButton from '../components/common/WatchButton.jsx'
import Hero, {
  HeroActions,
  HeroTag,
  HeroText,
  HeroTitle,
} from '../components/illustrations/Hero.jsx'
import PageShell from '../components/layout/PageShell.jsx'

import './Features.css'

const PLATFORM_FEATURES = [
  {
    icon: 'search',
    title: 'Intelligent Search',
    items: [
      'Find trusted suppliers and buyers',
      'Use AI for more relevant results',
      'Discover new trade opportunities',
    ],
  },
  {
    icon: 'document',
    title: 'Document Agent',
    items: [
      'Analyze and validate trade documents',
      'Extract key information in seconds',
      'Reduce manual processing and errors',
    ],
  },
  {
    icon: 'chat',
    title: 'AI Chat Assistant',
    items: [
      'Get instant, reliable answers',
      'Ask about documents, markets, and trade rules',
      'Receive clear, actionable guidance',
    ],
  },
  {
    icon: 'chartUp',
    title: 'Trade Intelligence',
    items: [
      'Track market trends and demand',
      'Get insights on prices, risks, and opportunities',
      'Make better, data-driven trade decisions',
    ],
  },
  {
    icon: 'bell',
    title: 'Notifications & Messaging',
    items: [
      'Stay updated on key activities',
      'Communicate with partners in one place',
      'Never miss document or trade updates',
    ],
  },
  {
    icon: 'shield',
    title: 'SentinelX Security',
    items: [
      'Enterprise-grade data protection',
      'Ensure document integrity and privacy',
      'Trade with confidence and compliance',
    ],
  },
]

const WORKFLOWS = [
  {
    icon: 'userPlus',
    title: 'Quick Onboarding',
    text: 'Get started in minutes with a simple, guided setup.',
  },
  {
    icon: 'users',
    title: 'Seamless Collaboration',
    text: 'Work with your team and trade partners efficiently.',
  },
  {
    icon: 'target',
    title: 'Smarter Decision Support',
    text: 'Turn information into clear actions with AI-driven insights.',
  },
]

const IMPACT = [
  {
    icon: 'lightning',
    title: 'Faster Operations',
    text: 'Automate and complete key trade tasks in a fraction of the time.',
  },
  {
    icon: 'eye',
    title: 'Greater Visibility',
    text: 'See documents, partners, and trade activity in one unified view.',
  },
  {
    icon: 'shield',
    title: 'Compliance Confidence',
    text: 'Stay aligned with global trade requirements with built-in checks and controls.',
  },
]

// A small fake dashboard that sits next to the "impact" cards.
function DashboardMock() {
  return (
    <div className="dash" aria-hidden="true">
      <aside className="dash__sidebar">
        <span className="dash__brand">Globiq</span>

        {[
          ['layers', 'Overview', true],
          ['search', 'Search'],
          ['document', 'Documents'],
          ['chat', 'AI Assistant'],
          ['chartUp', 'Trade Intelligence'],
        ].map(([icon, label, active]) => (
          <span key={label} className={`dash__nav ${active ? 'is-active' : ''}`}>
            <Icon name={icon} size={14} />
            {label}
          </span>
        ))}
      </aside>

      <div className="dash__main">
        <div className="dash__top">
          <strong>Trade Overview</strong>
          <span className="dash__select">Last 30 Days</span>
        </div>

        <div className="dash__kpis">
          <div className="dash__kpi">
            <small>Trade Opportunities</small>
            <strong>+24%</strong>
          </div>

          <div className="dash__kpi">
            <small>Documents Processed</small>
            <strong>10,482</strong>
          </div>

          <div className="dash__kpi">
            <small>Compliance Rate</small>
            <strong>99.6%</strong>
          </div>
        </div>

        <svg className="dash__chart" viewBox="0 0 320 90" preserveAspectRatio="none">
          <path
            d="M0 70C30 62 50 74 80 60C110 46 130 58 160 44C190 30 220 40 250 24C280 10 300 22 320 8V90H0Z"
            fill="var(--green-bright)"
            opacity="0.16"
          />
          <path
            className="dash__line"
            d="M0 70C30 62 50 74 80 60C110 46 130 58 160 44C190 30 220 40 250 24C280 10 300 22 320 8"
            fill="none"
            stroke="var(--green-bright)"
            strokeWidth="3"
            strokeLinecap="round"
          />
        </svg>
      </div>
    </div>
  )
}

export default function Features() {
  return (
    <PageShell>
      <Hero image="/img/hero-features.jpg">
        <HeroTag icon={<Icon name="sparkle" size={16} />}>
          Powerful Features for Smarter Trade
        </HeroTag>

        <HeroTitle>
          Powerful Features
          <br />
          for Smarter Trade
        </HeroTitle>

        <HeroText>
          A complete, AI-powered trade platform that helps you find partners,
          process documents, get answers, and operate with confidence.
        </HeroText>

        <HeroActions>
          <Button to="/sign-up" variant="primary" size="lg" iconRight="arrowRight">
            Get Started Free
          </Button>

          <WatchButton />
        </HeroActions>
      </Hero>

      {/* ---------------- Platform features ---------------- */}
      <section className="section section--tight">
        <SectionHeading
          title="Platform Features"
          subtitle="Everything you need to discover opportunities, work smarter, and trade globally with confidence."
        />

        <CardGrid columns={3}>
          {PLATFORM_FEATURES.map((feature, index) => (
            <IconCard
              key={feature.title}
              {...feature}
              layout="head"
              delay={(index % 3) * 0.08}
            />
          ))}
        </CardGrid>
      </section>

      {/* ---------------- Everyday workflows ---------------- */}
      <section className="section section--tight">
        <SectionHeading
          title="Built for everyday workflows"
          tone="maroon"
          subtitle="Streamline your trade operations from start to finish."
        />

        <FlowRow columns={3}>
          {WORKFLOWS.map((item, index) => (
            <IconCard key={item.title} {...item} layout="side" delay={index * 0.08} />
          ))}
        </FlowRow>
      </section>

      {/* ---------------- Real impact ---------------- */}
      <section className="section section--tight">
        <SectionHeading
          title="Real Impact Across Your Trade Operations"
          tone="maroon"
          subtitle="A closer look at how Globiq helps you trade faster, with greater visibility and compliance confidence."
        />

        <div className="impact container">
          <Reveal direction="left">
            <DashboardMock />
          </Reveal>

          <ul className="impact__list">
            {IMPACT.map((item, index) => (
              <Reveal as="li" key={item.title} direction="right" delay={index * 0.1} className="impact__item">
                <Icon name={item.icon} size={30} strokeWidth={1.5} className="impact__icon" />

                <div>
                  <h3>{item.title}</h3>
                  <p>{item.text}</p>
                </div>
              </Reveal>
            ))}
          </ul>
        </div>
      </section>

      <CtaBanner
        title="Ready to Experience Globiq’s Features?"
        text="Join global trade professionals who are already trading smarter, faster, and more securely with AI."
      >
        <Button to="/sign-up" variant="light" size="lg" iconRight="arrowRight">
          Get Started Free
        </Button>

        <WatchButton variant="ghostLight" />
      </CtaBanner>
    </PageShell>
  )
}
