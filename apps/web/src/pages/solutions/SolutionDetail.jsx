import { useParams } from 'react-router-dom'

import Button from '../../components/common/Button.jsx'
import { CardGrid, FlowRow, IconCard, StepCard } from '../../components/common/Cards.jsx'
import { UseCaseList, Tile } from '../../components/common/Blocks.jsx'
import CtaBanner from '../../components/common/CtaBanner.jsx'
import Icon from '../../components/common/Icon.jsx'
import { MiniDash } from '../../components/common/MiniDash.jsx'
import PageHero from '../../components/common/PageHero.jsx'
import SectionHeading from '../../components/common/SectionHeading.jsx'
import StatsStrip from '../../components/common/StatsStrip.jsx'
import PageShell from '../../components/layout/PageShell.jsx'
import { SITE_STATS } from '../../data/siteStats.js'
import NotFound from '../NotFound.jsx'

import { SOLUTION_PAGES } from './solutionData.js'
import './SolutionDetail.css'

function Section({ section }) {
  const { type, id, title, subtitle, items, columns = 4 } = section

  return (
    <section className="section section--tight" id={id}>
      <SectionHeading title={title} subtitle={subtitle} />

      {type === 'cards' && (
        <CardGrid columns={columns}>
          {items.map((item, index) => (
            <IconCard key={item.title} {...item} delay={index * 0.07} />
          ))}
        </CardGrid>
      )}

      {type === 'side' && (
        <CardGrid columns={columns}>
          {items.map((item, index) => (
            <IconCard key={item.title} {...item} layout="side" delay={index * 0.07} />
          ))}
        </CardGrid>
      )}

      {type === 'flow' && (
        <FlowRow columns={items.length}>
          {items.map((item, index) => (
            <StepCard key={item.title} number={index + 1} {...item} delay={index * 0.08} />
          ))}
        </FlowRow>
      )}

      {type === 'usecases' && <UseCaseList items={items} />}
    </section>
  )
}

// "Real team impact": the app drawn small, next to four short benefits
function TeamImpact() {
  const nav = [
    { icon: 'grid', label: 'Overview' },
    { icon: 'document', label: 'Documents' },
    { icon: 'clipboardCheck', label: 'Tasks' },
    { icon: 'documentCheck', label: 'Approvals' },
    { icon: 'users', label: 'Team' },
    { icon: 'clock', label: 'Activity' },
  ]

  const tasks = [
    ['Review commercial invoice', 'JD', true],
    ['Validate certificate of origin', 'ML', false],
    ['Get final approval', 'AR', false],
  ]

  const steps = [
    ['Sourcing', true],
    ['Document Review', true],
    ['Approvals', true],
    ['Complete', false],
  ]

  const benefits = [
    { icon: 'lightning', title: 'Faster Coordination', text: 'Bring the right people, data, and decisions together in less time.' },
    { icon: 'workflow', title: 'Clear Ownership', text: 'Assign tasks, track status, and know who is doing what at every stage.' },
    { icon: 'clock', title: 'Fewer Delays', text: 'Spot issues early, resolve them together, and keep trade cases on track.' },
    { icon: 'sliders', title: 'Better Control', text: 'Maintain process consistency, reduce risk, and stay compliant with an audit trail.' },
  ]

  return (
    <div className="impact container">
      <MiniDash items={nav} active="Overview" title="Trade Case: TC-8426" badge="75%">
        <div className="minidash__box">
          <h4>Trade Case Progress</h4>
          <ol className="minidash__steps">
            {steps.map(([label, done]) => (
              <li key={label} className={done ? 'is-done' : ''}>
                <i>{done && <Icon name="check" size={11} strokeWidth={3} />}</i>
                {label}
              </li>
            ))}
          </ol>
        </div>

        <div className="minidash__box">
          <h4>Active Tasks (3)</h4>
          <ul className="minidash__rows">
            {tasks.map(([label, who, on]) => (
              <li key={label}>
                <span className={`minidash__check${on ? ' is-on' : ''}`}>{on && <Icon name="check" size={10} strokeWidth={3} />}</span>
                {label}
                <span>{who}</span>
              </li>
            ))}
          </ul>
        </div>
      </MiniDash>

      <div className="impact__benefits">
        {benefits.map((item, index) => (
          <Tile key={item.title} {...item} layout="side" delay={index * 0.07} />
        ))}
      </div>
    </div>
  )
}

export default function SolutionDetail() {
  const { slug } = useParams()
  const page = SOLUTION_PAGES[slug]

  if (!page) {
    return <NotFound />
  }

  const { hero, sections, cta, quote } = page

  return (
    <PageShell>
      <PageHero
        config={{
          ...hero,
          primary: { ...hero.primary },
          secondary: { ...hero.secondary },
        }}
      />

      {sections.map((section) => (
        <Section key={section.title} section={section} />
      ))}

      <section className="section section--tight">
        <SectionHeading title={page.resultsTitle} subtitle={page.resultsSubtitle} />
      </section>

      {page.impact && <TeamImpact />}

      <StatsStrip stats={SITE_STATS} quote={quote} />

      <CtaBanner title={cta.title} text={cta.text}>
        <Button to={cta.primary.to} variant="light" size="lg" iconRight="arrowRight">
          {cta.primary.label}
        </Button>

        <Button to={cta.secondary.to} variant="ghostLight" size="lg" icon="play">
          {cta.secondary.label}
        </Button>
      </CtaBanner>
    </PageShell>
  )
}
