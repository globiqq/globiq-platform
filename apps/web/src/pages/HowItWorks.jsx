import AskBar from '../components/common/AskBar.jsx'
import Button from '../components/common/Button.jsx'
import { CardGrid, FlowRow, IconCard, StepCard } from '../components/common/Cards.jsx'
import CtaBanner from '../components/common/CtaBanner.jsx'
import Icon from '../components/common/Icon.jsx'
import SectionHeading from '../components/common/SectionHeading.jsx'
import WatchButton from '../components/common/WatchButton.jsx'
import Hero, {
  HeroActions,
  HeroTag,
  HeroText,
  HeroTitle,
} from '../components/illustrations/Hero.jsx'
import PageShell from '../components/layout/PageShell.jsx'
import { FEATURES } from '../config/features.js'

const PROCESS = [
  {
    number: 1,
    icon: 'userPlus',
    title: 'Create Account',
    text: 'Sign up for free and set up your trade profile in minutes.',
  },
  {
    number: 2,
    icon: 'layers',
    title: 'Discover Partners or Start a Trade Case',
    text: 'Find trusted partners across global markets or create a new trade case for your need.',
  },
  {
    number: 3,
    icon: 'document',
    title: 'Upload and Review Documents with AI',
    text: 'Upload trade documents, get instant AI analysis, validation, and clear action recommendations.',
  },
  {
    number: 4,
    icon: 'users',
    title: 'Take Action and Collaborate',
    text: 'Move forward, assign tasks, share updates, and work with your team until completion.',
  },
]

const DETAILS = [
  {
    icon: 'userPlus',
    title: 'Create Account',
    items: [
      'Sign up with your email',
      'Complete your trade profile',
      'Set your company and role',
    ],
  },
  {
    icon: 'layers',
    title: 'Discover Partners or Start a Trade Case',
    items: [
      'Search and filter suppliers, buyers, and trade opportunities',
      'View verified company profiles',
      'Or create a new trade case with your requirements',
    ],
  },
  {
    icon: 'document',
    title: 'Upload and Review Documents with AI',
    items: [
      'Upload key trade documents (e.g., PI, CI, PL, LC)',
      'Get AI validation and insights',
      'See risks, gaps, and next steps',
    ],
  },
  {
    icon: 'users',
    title: 'Take Action and Collaborate',
    items: [
      'Assign tasks to your team',
      'Share documents and updates',
      'Track progress and keep everyone aligned',
    ],
  },
]

const BENEFITS = [
  {
    icon: 'lightning',
    title: 'Faster Operations',
    text: 'Automate manual tasks and save valuable time.',
  },
  {
    icon: 'shield',
    title: 'Greater Accuracy',
    text: 'Validate data and documents with AI.',
  },
  {
    icon: 'globe',
    title: 'Better Visibility',
    text: 'Track your trade activity in one unified view.',
  },
  {
    icon: 'layers',
    title: 'Global Growth',
    text: 'Find new opportunities and expand with confidence.',
  },
]

export default function HowItWorks() {
  return (
    <PageShell>
      <Hero image="/img/hero-how.jpg" tall={FEATURES.askBar}>
        <HeroTag icon={<Icon name="sparkle" size={16} />}>
          AI-Powered Global Trade Platform
        </HeroTag>

        <HeroTitle>How Globiq Works</HeroTitle>

        <HeroText>
          A simple, AI-powered process to discover opportunities, manage trade
          documents, and collaborate with confidence from start to deal.
        </HeroText>

        {FEATURES.askBar && (
          <AskBar placeholder="Ask Globiq... (e.g., How to start a trade, analyze a document, or find suppliers?)" />
        )}

        <HeroActions>
          <Button to="/sign-up" variant="primary" size="lg" iconRight="arrowRight">
            Get Started Free
          </Button>

          <WatchButton />
        </HeroActions>
      </Hero>

      {/* ---------------- The 4-step process ---------------- */}
      <section className="section">
        <SectionHeading
          title="The 4-Step Process"
          subtitle="Go from sign up to real trade action in four simple steps."
        />

        <FlowRow columns={4}>
          {PROCESS.map((step, index) => (
            <StepCard key={step.title} {...step} delay={index * 0.08} />
          ))}
        </FlowRow>
      </section>

      {/* ---------------- What happens at each step ---------------- */}
      <section className="section">
        <SectionHeading
          title="What Happens at Each Step"
          subtitle="A closer look at what you can do and what Globiq delivers at every stage."
        />

        <CardGrid columns={4}>
          {DETAILS.map((detail, index) => (
            <IconCard
              key={detail.title}
              {...detail}
              layout="side"
              titleTone="maroon"
              delay={index * 0.08}
            />
          ))}
        </CardGrid>
      </section>

      {/* ---------------- Why it's simple ---------------- */}
      <section className="section section--tight">
        <SectionHeading
          title="Why It's Simple and Effective"
          subtitle="Globiq brings the key parts of global trade together in one AI-powered platform."
        />

        <CardGrid columns={4}>
          {BENEFITS.map((benefit, index) => (
            <IconCard
              key={benefit.title}
              {...benefit}
              layout="side"
              delay={index * 0.08}
            />
          ))}
        </CardGrid>
      </section>

      <CtaBanner
        title="Ready to Put It into Action?"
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
