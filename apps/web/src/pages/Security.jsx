import Button from '../components/common/Button.jsx'
import { Tile } from '../components/common/Blocks.jsx'
import { CardGrid, FlowRow, IconCard, StepCard } from '../components/common/Cards.jsx'
import CtaBanner from '../components/common/CtaBanner.jsx'
import Icon from '../components/common/Icon.jsx'
import { MiniDash, MiniLine } from '../components/common/MiniDash.jsx'
import PageHero from '../components/common/PageHero.jsx'
import SectionHeading from '../components/common/SectionHeading.jsx'
import PageShell from '../components/layout/PageShell.jsx'

import './solutions/SolutionDetail.css'

const HERO = {
  image: '/img/hero-features.jpg',
  ratio: 1896 / 1010,
  artTop: 0.56,
  top: 8.6,
  titleSize: 4.3,
  tag: 'Enterprise-Grade Protection',
  tagIcon: 'shield',
  title: ['Security & Compliance', 'for Global Trade'],
  text: 'Globiq helps teams protect sensitive trade data, validate documents, control access, and operate with confidence.',
  primary: { label: 'Get Started Free', to: '/sign-up' },
  secondary: { label: 'See Security Controls', to: '/security#controls' },
}

const PROTECT = [
  {
    icon: 'lock',
    title: 'Data Protection',
    items: ['Keep trade data private and safe', 'Encryption at rest and in transit', 'Enterprise-grade security standards'],
  },
  {
    icon: 'users',
    title: 'Role-Based Access',
    items: ['Give the right access to the right people', 'Set roles and permissions by team', 'Maintain control across operations'],
  },
  {
    icon: 'documentCheck',
    title: 'Document Integrity',
    items: ['Validate document authenticity', 'Detect changes and ensure accuracy', 'Work with trusted, tamper-evident files'],
  },
  {
    icon: 'layers',
    title: 'Audit Trails',
    items: ['Track key actions and updates', 'See who did what, and when', 'Maintain a clear, exportable record'],
  },
]

const COMPLIANCE = [
  { icon: 'clipboardCheck', title: 'Approval Workflows', text: 'Route documents and trade activities for review and approval with clear, defined steps.' },
  { icon: 'workflow', title: 'Secure Sharing', text: 'Share documents and trade information safely with internal teams and partners.' },
  { icon: 'shield', title: 'Validation Checks', text: 'Automatically check documents for completeness, accuracy, and key requirements.' },
  { icon: 'chartUp', title: 'Activity Monitoring', text: 'Keep visibility on document, user, and trade activity across your operations.' },
  { icon: 'settings', title: 'Policy Controls', text: 'Apply company and compliance policies to keep trade processes consistent and secure.' },
]

const PROTECTS_YOU = [
  { icon: 'cloudUpload', title: 'Upload Securely', text: 'Add trade documents and data with enterprise-grade security.' },
  { icon: 'search', title: 'Validate and Review', text: 'Automatically check documents and review key details for compliance.' },
  { icon: 'users', title: 'Control Access', text: 'Assign the right access with role-based permissions and clear controls.' },
  { icon: 'chartUp', title: 'Track Every Action', text: 'Monitor activity, see updates, and keep a complete, auditable record.' },
]

const TRUST = [
  { icon: 'lock', title: 'Secure Collaboration', text: 'Work confidently with teams and partners in a protected, controlled environment.' },
  { icon: 'fileText', title: 'Protected Documents', text: 'Keep trade documents accurate, trusted, and tamper-resistant throughout their lifecycle.' },
  { icon: 'layers', title: 'Controlled Workflows', text: 'Run approvals, access, and compliance checks with clear, consistent controls.' },
  { icon: 'shield', title: 'Confidence Across Teams', text: 'Give your organization the security, visibility, and compliance it needs to trade globally with confidence.' },
]

const NAV = [
  { icon: 'grid', label: 'Overview' },
  { icon: 'document', label: 'Documents' },
  { icon: 'shield', label: 'Security' },
  { icon: 'clipboardCheck', label: 'Compliance' },
  { icon: 'layers', label: 'Audit Trails' },
  { icon: 'key', label: 'Access Control' },
]

const SIDE = [
  { icon: 'lightning', title: 'Faster Reviews', text: 'Validate documents quickly with automated checks and clear results.' },
  { icon: 'eye', title: 'Clearer Audit Trails', text: 'Get a complete, easy-to-follow record of document and user activity.' },
  { icon: 'users', title: 'More Confident Collaboration', text: 'Work with internal teams and trade partners knowing your data is secure and compliant.' },
]

export default function Security() {
  return (
    <PageShell>
      <PageHero config={HERO} />

      <section className="section section--tight" id="controls">
        <SectionHeading
          title="Built for Secure Operations"
          subtitle="Powerful security capabilities that keep your trade data safe, your documents trusted, and your operations under control."
        />

        <CardGrid columns={4}>
          {PROTECT.map((item, index) => (
            <IconCard key={item.title} {...item} layout="head" delay={index * 0.07} />
          ))}
        </CardGrid>
      </section>

      <section className="section section--tight">
        <SectionHeading
          title="Compliance Confidence"
          subtitle="Stay aligned with trade requirements and internal policies with a platform built for safe and compliant workflows."
        />

        <CardGrid columns={5}>
          {COMPLIANCE.map((item, index) => (
            <IconCard key={item.title} {...item} layout="head" delay={index * 0.06} />
          ))}
        </CardGrid>
      </section>

      <section className="section section--tight">
        <SectionHeading
          title="How Globiq Protects Your Workflow"
          subtitle="A simple, secure process that keeps your trade operations compliant from start to finish."
        />

        <FlowRow columns={4}>
          {PROTECTS_YOU.map((item, index) => (
            <StepCard key={item.title} number={index + 1} {...item} compact delay={index * 0.08} />
          ))}
        </FlowRow>
      </section>

      <section className="section section--tight">
        <SectionHeading
          title="Security Visibility in Action"
          subtitle="Real-time insight into the security and compliance of your trade operations."
        />

        <div className="impact container">
          <MiniDash items={NAV} active="Overview" title="Secure Operations" badge="Last 30 Days">
            <div className="minidash__metrics">
              <span className="minidash__metric">
                Documents Validated
                <strong>10,482</strong>
              </span>
              <span className="minidash__metric">
                Compliance Rate
                <strong>99.6%</strong>
              </span>
              <span className="minidash__metric">
                Access Events
                <strong>24,918</strong>
              </span>
            </div>

            <div className="minidash__box">
              <MiniLine />
            </div>
          </MiniDash>

          <div className="impact__benefits impact__benefits--stack">
            {SIDE.map((item, index) => (
              <Tile key={item.title} {...item} layout="side" delay={index * 0.07} />
            ))}
          </div>
        </div>
      </section>

      <section className="section section--tight">
        <SectionHeading
          title="Why teams trust Globiq"
          subtitle="A secure, compliant, and reliable trade platform trusted by businesses around the world."
        />

        <CardGrid columns={4}>
          {TRUST.map((item, index) => (
            <IconCard key={item.title} {...item} layout="side" delay={index * 0.07} />
          ))}
        </CardGrid>
      </section>

      <CtaBanner
        title="Secure Your Global Trade Workflows"
        text="Join Globiq and protect your trade data, streamline compliance, and operate with confidence."
      >
        <Button to="/sign-up" variant="light" size="lg" iconRight="arrowRight">
          Get Started Free
        </Button>

        <Button to="/contact" variant="ghostLight" size="lg" icon="play">
          Talk to Sales
        </Button>
      </CtaBanner>
    </PageShell>
  )
}
