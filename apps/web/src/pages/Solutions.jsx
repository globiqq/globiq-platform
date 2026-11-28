import Button from '../components/common/Button.jsx'
import { CardGrid, IconCard } from '../components/common/Cards.jsx'
import CtaBanner from '../components/common/CtaBanner.jsx'
import Icon from '../components/common/Icon.jsx'
import Reveal from '../components/common/Reveal.jsx'
import SectionHeading from '../components/common/SectionHeading.jsx'
import StatsStrip from '../components/common/StatsStrip.jsx'
import Hero, {
  HeroActions,
  HeroTag,
  HeroText,
  HeroTitle,
} from '../components/illustrations/Hero.jsx'
import PageShell from '../components/layout/PageShell.jsx'
import { SITE_STATS } from '../data/siteStats.js'

import './Solutions.css'

const SOLUTIONS = [
  {
    id: 'importers',
    icon: 'boxes',
    title: 'For Importers',
    text: 'Source reliably, validate suppliers, and reduce risk before you buy.',
    items: ['Discover and vet suppliers', 'Review trade documents', 'Check compliance and risk'],
  },
  {
    id: 'exporters',
    icon: 'ship',
    title: 'For Exporters',
    text: 'Find new buyers, prepare documents faster, and keep shipments on track.',
    items: ['Identify qualified buyers', 'Generate and review documents', 'Stay compliant across markets'],
  },
  {
    id: 'operations',
    icon: 'layers',
    title: 'For Trade Operations',
    text: 'Run trade operations smoothly with centralized data, documents, and AI assistants.',
    items: ['Manage end-to-end workflows', 'Get actionable trade insights', 'Collaborate across teams'],
  },
  {
    id: 'documents',
    icon: 'clipboardCheck',
    title: 'For Document Review Teams',
    text: 'Analyze, validate, and extract key information from trade documents in seconds.',
    items: ['AI document validation', 'Extract structured trade data', 'Flag issues and compliance gaps'],
  },
]

const USE_CASES = [
  {
    icon: 'search',
    title: 'Supplier Discovery',
    text: 'Find and evaluate trusted suppliers across markets with AI-powered search and trade data.',
  },
  {
    icon: 'document',
    title: 'Document Validation',
    text: 'Validate trade documents, extract key details, and spot issues before they cause delays.',
  },
  {
    icon: 'chartUp',
    title: 'Trade Intelligence',
    text: 'Get market and trade insights to make informed sourcing, buying, and selling decisions.',
  },
  {
    icon: 'workflow',
    title: 'Workflow Visibility',
    text: 'Track documents, shipments, and approvals in one place for full operational visibility.',
  },
]

const BENEFITS = [
  {
    icon: 'lightning',
    title: 'Move Faster',
    text: 'Cut manual work and turn trade tasks into minutes, not hours.',
  },
  {
    icon: 'shield',
    title: 'Work More Accurately',
    text: 'AI-powered validation and data extraction that reduce errors and rework.',
  },
  {
    icon: 'sliders',
    title: 'Stay in Control',
    text: 'Centralized data, clear workflows, and built-in compliance you can trust.',
  },
]

const QUOTE = {
  text: 'Globiq has given our trade team the speed, accuracy, and visibility we needed to scale across new markets.',
  photo: '/img/avatar-laura.png',
  name: 'Laura Chen',
  role: 'Head of Global Sourcing, Apex Trading Group',
}

export default function Solutions() {
  return (
    <PageShell>
      <Hero image="/img/hero-solutions.jpg">
        <HeroTag icon={<Icon name="layers" size={16} />}>
          Trade Solutions for Global Teams
        </HeroTag>

        <HeroTitle>
          Solutions for Modern
          <br />
          Global Trade Teams
        </HeroTitle>

        <HeroText>
          Globiq supports importers, exporters, sourcing teams, and document-heavy
          operations by bringing trade data, documents, and workflows together in
          one AI-powered platform.
        </HeroText>

        <HeroActions>
          <Button to="/contact" variant="primary" size="lg" iconRight="arrowRight">
            Talk to Sales
          </Button>

          <Button to="/solutions#use-cases" variant="outline" size="lg" icon="play">
            See Use Cases
          </Button>
        </HeroActions>
      </Hero>

      {/* ---------------- Our solutions ---------------- */}
      <section className="section">
        <SectionHeading
          title="Our Solutions"
          subtitle="Purpose-built for every team involved in global trade, from sourcing and shipping to document management and compliance."
        />

        <CardGrid columns={4}>
          {SOLUTIONS.map((solution, index) => (
            <IconCard key={solution.id} {...solution} delay={index * 0.08} />
          ))}
        </CardGrid>
      </section>

      {/* ---------------- Use cases ---------------- */}
      <section className="section" id="use-cases">
        <SectionHeading
          title="Common Use Cases"
          subtitle="See how trade teams use Globiq to solve real-world challenges and get work done faster."
        />

        <ul className="use-cases container">
          {USE_CASES.map((useCase, index) => (
            <Reveal as="li" key={useCase.title} delay={index * 0.07} className="use-case">
              <span className="use-case__icon">
                <Icon name={useCase.icon} size={30} strokeWidth={1.5} />
              </span>

              <h3 className="use-case__title">{useCase.title}</h3>
              <p className="use-case__text">{useCase.text}</p>

              <Icon name="arrowRight" size={20} className="use-case__arrow" />
            </Reveal>
          ))}
        </ul>
      </section>

      {/* ---------------- Why teams choose ---------------- */}
      <section className="section section--tight">
        <SectionHeading
          title="Why teams choose Globiq"
          subtitle="A faster, more accurate, and more controlled way to run global trade."
        />

        <CardGrid columns={3}>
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

      <StatsStrip stats={SITE_STATS} quote={QUOTE} />

      <CtaBanner
        title="Ready to See Globiq in Action?"
        text="Discover how Globiq can help your team source, trade, and manage documents more efficiently with AI."
      >
        <Button to="/contact" variant="light" size="lg" iconRight="arrowRight">
          Talk to Sales
        </Button>

        <Button to="/solutions#use-cases" variant="ghostLight" size="lg" icon="play">
          See Use Cases
        </Button>
      </CtaBanner>
    </PageShell>
  )
}
