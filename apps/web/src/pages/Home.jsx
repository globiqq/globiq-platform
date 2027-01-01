import AskBar from '../components/common/AskBar.jsx'
import Button from '../components/common/Button.jsx'
import { CardGrid, FlowRow, IconCard, StepCard } from '../components/common/Cards.jsx'
import CtaBanner from '../components/common/CtaBanner.jsx'
import Icon from '../components/common/Icon.jsx'
import SectionHeading from '../components/common/SectionHeading.jsx'
import StatsStrip from '../components/common/StatsStrip.jsx'
import WatchButton from '../components/common/WatchButton.jsx'
import Hero, {
  HeroActions,
  HeroTag,
  HeroText,
  HeroTitle,
} from '../components/illustrations/Hero.jsx'
import HeroVoyage from '../components/voyage/HeroVoyage.jsx'
import PageShell from '../components/layout/PageShell.jsx'
import { FEATURES } from '../config/features.js'
import { SITE_STATS } from '../data/siteStats.js'

const WHY_CARDS = [
  {
    icon: 'search',
    title: 'Intelligent Search',
    text: 'Find trusted suppliers, buyers, and products faster with AI-powered discovery.',
  },
  {
    icon: 'document',
    title: 'Document Agent',
    text: 'Analyze, validate, and extract key information from trade documents in seconds.',
  },
  {
    icon: 'chat',
    title: 'AI Chat Assistant',
    text: 'Get instant, reliable answers on trade rules, documents, and global market insights.',
  },
  {
    icon: 'shield',
    title: 'Secure Trade Workflows',
    text: 'Manage your trade processes end-to-end with security, compliance, and full visibility.',
  },
]

const STEPS = [
  {
    number: 1,
    icon: 'userPlus',
    title: 'Create Your Account',
    text: 'Sign up for free and set up your trade profile in minutes.',
  },
  {
    number: 2,
    icon: 'layers',
    title: 'Use AI Trade Tools',
    text: 'Find partners, check documents, and get answers from AI agents.',
  },
  {
    number: 3,
    icon: 'chartUp',
    title: 'Run & Grow Your Trade',
    text: 'Manage operations, reduce risk, and expand to global markets.',
  },
]

const QUOTE = {
  text: 'Globiq has transformed our trade operations. The AI document agent saves us hours every week, and finding reliable partners is now effortless.',
  photo: '/img/avatar-daniel.png',
  name: 'Daniel Carter',
  role: 'Trade Operations Manager, Global Supply Co.',
}

export default function Home() {
  return (
    <PageShell>
      {/* ---------------- Hero ---------------- */}
      <HeroVoyage>
      <Hero image="/img/hero-home.jpg" tall={FEATURES.askBar}>
        <HeroTag icon={<Icon name="sparkle" size={16} />}>
          AI-Powered Global Trade Platform
        </HeroTag>

        <HeroTitle>
          Global Trade,
          <br />
          Simpler and Smarter with AI
        </HeroTitle>

        <svg className="hero__underline" viewBox="0 0 220 14" aria-hidden="true">
          <path
            d="M2 10C50 2 170 2 218 10"
            fill="none"
            stroke="var(--green-mid)"
            strokeWidth="3"
            strokeLinecap="round"
          />
        </svg>

        <HeroText>
          Find the right trading partners, analyze and validate trade documents,
          and run your trade operations with trusted AI agents.
        </HeroText>

        {FEATURES.askBar && (
          <AskBar placeholder="Ask Globiq... (e.g., How to use the platform, find suppliers, or check documents?)" />
        )}

        <HeroActions>
          <Button to="/sign-up" variant="primary" size="lg" iconRight="arrowRight">
            Get Started Free
          </Button>

          <WatchButton />
        </HeroActions>
      </Hero>
      </HeroVoyage>

      {/* ---------------- Why Globiq ---------------- */}
      <section className="section">
        <SectionHeading
          title="Why Globiq"
          subtitle="An AI-native trade platform that helps you discover opportunities, automate trade operations, and grow globally with confidence."
        />

        <CardGrid columns={4}>
          {WHY_CARDS.map((card, index) => (
            <IconCard key={card.title} {...card} delay={index * 0.08} />
          ))}
        </CardGrid>
      </section>

      {/* ---------------- How it works ---------------- */}
      <section className="section">
        <SectionHeading
          title="How it Works"
          subtitle="Get started in three simple steps and let AI power your global trade."
        />

        <FlowRow columns={3}>
          {STEPS.map((step, index) => (
            <StepCard key={step.title} {...step} delay={index * 0.1} />
          ))}
        </FlowRow>
      </section>

      {/* ---------------- Trusted by ---------------- */}
      <section className="section section--tight">
        <SectionHeading
          title="Trusted by Global Trade Professionals"
          subtitle="Real impact for businesses of all sizes, across global markets."
        />

        <StatsStrip stats={SITE_STATS} quote={QUOTE} />
      </section>

      {/* ---------------- Call to action ---------------- */}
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
