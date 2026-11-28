import { Link } from 'react-router-dom'

import AskBar from '../components/common/AskBar.jsx'
import { Tile } from '../components/common/Blocks.jsx'
import Button from '../components/common/Button.jsx'
import { CardGrid } from '../components/common/Cards.jsx'
import CtaBanner from '../components/common/CtaBanner.jsx'
import Icon from '../components/common/Icon.jsx'
import PageHero from '../components/common/PageHero.jsx'
import Picture from '../components/common/Picture.jsx'
import Reveal from '../components/common/Reveal.jsx'
import SectionHeading from '../components/common/SectionHeading.jsx'
import PageShell from '../components/layout/PageShell.jsx'

import './Guides.css'
import './KnowledgeBase.css'

const HERO = {
  photo: '/img/hero-explore.webp',
  ratio: 2048 / 792,
  top: 9.6,
  titleSize: 4.6,
  textWidth: 41,
  align: 'left',
  tag: 'Document Knowledge Base',
  tagIcon: 'book',
  title: [[['Trade Document', 'm']], [['Knowledge Base', 'g']]],
  text: 'A unified library of global trade documents, templates, standards, and best practices, built to help you prepare, validate, and manage trade documents with confidence.',
  primary: { label: 'Browse Documents', to: '#categories' },
  secondary: { label: 'Ask AI about a Document', to: '/features', icon: 'sparkle' },
}

const TOP = [
  { icon: 'fileText', title: 'Document Library', text: 'All key trade documents in one place' },
  { icon: 'clipboardCheck', title: 'Templates', text: 'Ready-to-use, editable templates' },
  { icon: 'shield', title: 'Standards & Rules', text: 'UCP 600, ISBP 821, and trade best practices' },
  { icon: 'scale', title: 'Validation Guide', text: 'Key checks and common issues' },
  { icon: 'graduation', title: 'Examples & Cases', text: 'Real-world, annotated trade documents' },
]

const CATEGORIES = [
  { icon: 'fileText', title: 'Commercial Documents', text: 'Invoice, Packing List, Proforma Invoice, Credit Note.' },
  { icon: 'ship', title: 'Transport Documents', text: 'Bill of Lading, Air Waybill, Delivery Order, Goods Receipt.' },
  { icon: 'award', title: 'Certificates', text: 'Certificate of Origin, Phytosanitary, Quality, Compliance.' },
  { icon: 'building', title: 'Payment & L/C', text: 'Letter of Credit (L/C), Amendment, SWIFT, Receipt.' },
]

const KEY_DOCS = [
  ['Commercial Invoice', 'Guide + Template'],
  ['Packing List', 'Guide + Template'],
  ['Letter of Credit (UCP 600)', 'Guide'],
  ['ISBP 821 – Key Requirements', 'Guide'],
  ['Goods Received Note', 'Guide + Example'],
]

const STANDARDS = [
  { icon: 'book', title: 'UCP 600', text: 'Uniform Customs and Practice for Documentary Credits' },
  { icon: 'book', title: 'ISBP 821', text: 'International Standard Banking Practice' },
  { icon: 'award', title: 'ISO 9001', text: 'Quality Management (Trade Context)' },
  { icon: 'handshake', title: 'Incoterms® 2020', text: 'Rules for International Trade Terms' },
]

export default function KnowledgeBase() {
  return (
    <PageShell>
      <PageHero config={HERO} />

      <section className="section section--tight">
        <CardGrid columns={5} className="kb-top">
          {TOP.map((item, index) => (
            <Tile key={item.title} {...item} layout="center" delay={index * 0.06} to="/resources/guides" />
          ))}
        </CardGrid>
      </section>

      <section className="section section--tight" id="categories">
        <SectionHeading title="Browse by Document Category" subtitle="Explore trade documents by type and find everything you need in seconds." />

        <CardGrid columns={4}>
          {CATEGORIES.map((item, index) => (
            <Tile key={item.title} {...item} layout="center" linkLabel="View Documents" delay={index * 0.07} to="/resources/guides" />
          ))}
        </CardGrid>
      </section>

      <section className="section section--tight">
        <div className="kb-split container">
          <Reveal className="card kb-panel">
            <h2 className="kb-panel__title">
              <Icon name="fileText" size={28} strokeWidth={1.5} /> Explore Key Documents
            </h2>

            <ul className="kb-docs">
              {KEY_DOCS.map(([name, kind]) => (
                <li key={name}>
                  <Link to="/resources/guides">
                    <Icon name="fileText" size={22} strokeWidth={1.5} />
                    <span>{name}</span>
                    <em>{kind}</em>
                    <Icon name="arrowRight" size={18} />
                  </Link>
                </li>
              ))}
            </ul>

            <Link to="/resources/guides" className="kb-panel__more">
              View All Documents <Icon name="arrowRight" size={16} />
            </Link>
          </Reveal>

          <Reveal className="card kb-panel" delay={0.08}>
            <h2 className="kb-panel__title">
              <Icon name="award" size={28} strokeWidth={1.5} /> Featured Document Guide
            </h2>

            <div className="kb-feature">
              <Picture src="/img/t-kb-invoice.webp" alt="Commercial invoice with a check mark" sizes="260px" />

              <div className="kb-feature__body">
                <h3>
                  Commercial Invoice:
                  <br />A Complete Guide
                </h3>
                <p>Learn its purpose, required fields, common mistakes, and an editable template.</p>

                <span className="kb-feature__meta">
                  <span>
                    <Icon name="clock" size={16} /> 10 min read
                  </span>
                  <span>
                    <Icon name="download" size={16} /> Download Template
                  </span>
                </span>

                <Button to="/resources/guides" variant="primary" size="sm" iconRight="arrowRight">
                  Read the Guide
                </Button>
              </div>
            </div>
          </Reveal>
        </div>
      </section>

      <section className="section section--tight">
        <div className="side-heading container">
          <h2>
            <Icon name="scale" size={28} strokeWidth={1.5} /> Trade Standards &amp; References
          </h2>
        </div>

        <CardGrid columns={4}>
          {STANDARDS.map((item, index) => (
            <Tile key={item.title} {...item} layout="side" delay={index * 0.07} to="/resources/guides" />
          ))}
        </CardGrid>
      </section>

      <CtaBanner
        art="ship"
        icon="layers"
        title="Need a Specific Document?"
        text="Search our knowledge base or ask Globiq AI for instant guidance on any trade document."
      >
        <div className="kb-cta-search">
          <AskBar icon="search" placeholder="Search documents, standards, or topics..." label="Search documents" />
        </div>
      </CtaBanner>
    </PageShell>
  )
}
