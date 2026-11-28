import { Link } from 'react-router-dom'

import Accordion from '../components/common/Accordion.jsx'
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

import './HelpCenter.css'

const HERO = {
  image: '/img/hero-resources.jpg',
  ratio: 2048 / 624,
  artTop: 0.86,
  top: 9.3,
  titleSize: 4.6,
  tag: 'Help Center',
  tagIcon: 'settings',
  title: ['How Can We Help You?'],
  text: 'Find quick answers, step-by-step guides, and support resources to get the most out of Globiq.',
  search: { placeholder: 'Search for help (e.g., "upload documents", "UCP 600", "invite team")', label: 'Search help' },
}

const CATEGORIES = [
  { icon: 'rocket', title: 'Getting Started', text: 'Set up your account and company.' },
  { icon: 'document', title: 'Document Agent', text: 'Upload, analyze, and validate trade documents.' },
  { icon: 'search', title: 'Trade Search', text: 'Find suppliers, buyers, and trade opportunities.' },
  { icon: 'users', title: 'Team & Collaboration', text: 'Invite members, assign roles, and work together.' },
  { icon: 'shield', title: 'Security & Privacy', text: 'Understand how we protect your data.' },
  { icon: 'settings', title: 'Account & Settings', text: 'Manage your profile, company, and preferences.' },
]

const ARTICLES = [
  'How to get started with Globiq',
  'How to upload and review trade documents',
  'Understanding the AI document analysis results',
  'How to search for suppliers or buyers',
  'How to invite and manage your trade team',
  'Trade compliance basics (UCP 600 & ISBP 821)',
]

const GUIDES = [
  { image: '/img/t-help-1.webp', title: 'Platform Quick Start Guide', text: 'A step-by-step guide to set up and use Globiq in minutes.' },
  { image: '/img/t-help-2.webp', title: 'Document Agent Guide', text: 'Learn how to upload, analyze, and validate your trade documents with AI.' },
  { image: '/img/t-help-3.webp', title: 'Trade Search Guide', text: 'Discover how to find trusted suppliers and buyers worldwide.' },
]

const FAQ = [
  { question: 'What is Globiq?', answer: 'Globiq is an AI-powered global trade platform that helps you find trading partners, validate trade documents, and run your trade operations in one place.' },
  { question: 'Who can use Globiq?', answer: 'Importers, exporters, sourcing teams, trade operations, and document review teams of any size can use Globiq.' },
  { question: 'How does the Document Agent work?', answer: 'Upload a trade document and the Document Agent extracts key data, checks it against the rules that apply, and flags issues so you can fix them before they cause delays.' },
  { question: 'Is my data secure on Globiq?', answer: 'Yes. Your data is encrypted in transit and at rest, access is controlled by roles, and every important action is recorded in an audit trail.' },
  { question: 'Can I invite my team members?', answer: 'Yes. You can invite teammates, assign roles, and collaborate on trade cases and document reviews in one workspace.' },
  { question: 'Do you support trade compliance (UCP 600 / ISBP 821)?', answer: 'Globiq checks letters of credit and related documents against UCP 600 and ISBP 821 practices and highlights discrepancies.' },
]

const CONTACT = [
  { icon: 'chat', title: 'Chat with Us', text: 'Get instant support from our team.', action: 'Start Chat', to: '/contact' },
  { icon: 'mail', title: 'Contact Support', text: "Send us a message and we'll get back to you soon.", action: 'Send a Request', to: '/contact' },
  { icon: 'calendar', title: 'Book a Demo', text: 'Get a guided tour of Globiq for your business.', action: 'Book a Demo', to: '/contact#demo' },
]

export default function HelpCenter() {
  return (
    <PageShell>
      <PageHero config={HERO} />

      <section className="section section--tight">
        <CardGrid columns={6} className="help-cats">
          {CATEGORIES.map((item, index) => (
            <Tile key={item.title} {...item} layout="center" delay={index * 0.06} to="/resources/guides" />
          ))}
        </CardGrid>
      </section>

      <section className="section section--tight">
        <div className="help-split container">
          <Reveal className="card help-panel">
            <h2 className="help-panel__title">
              <Icon name="layers" size={30} strokeWidth={1.5} /> Popular Help Articles
            </h2>

            <ul className="help-articles">
              {ARTICLES.map((article) => (
                <li key={article}>
                  <Link to="/resources/guides">
                    <Icon name="document" size={22} strokeWidth={1.5} />
                    <span>{article}</span>
                    <Icon name="arrowRight" size={18} />
                  </Link>
                </li>
              ))}
            </ul>

            <Link to="/resources/guides" className="help-panel__more">
              View All Articles <Icon name="arrowRight" size={16} />
            </Link>
          </Reveal>

          <Reveal className="card help-panel" delay={0.08}>
            <h2 className="help-panel__title">
              <Icon name="book" size={30} strokeWidth={1.5} /> Featured Guides
            </h2>

            <ul className="help-guides">
              {GUIDES.map((guide) => (
                <li key={guide.title}>
                  <Link to="/resources/guides">
                    <Picture src={guide.image} alt="" sizes="130px" />
                    <span>
                      <strong>{guide.title}</strong>
                      <small>{guide.text}</small>
                    </span>
                    <span className="help-guides__go">
                      <Icon name="arrowRight" size={16} />
                    </span>
                  </Link>
                </li>
              ))}
            </ul>

            <Link to="/resources/guides" className="help-panel__more">
              Browse All Guides <Icon name="arrowRight" size={16} />
            </Link>
          </Reveal>
        </div>
      </section>

      <section className="section section--tight">
        <SectionHeading title="Need More Help?" subtitle="Can't find what you're looking for? Our support team is here to help." />

        <div className="help-contact container">
          {CONTACT.map((item, index) => (
            <Reveal key={item.title} delay={index * 0.07} className="help-contact__item">
              <span className="tile__icon">
                <Icon name={item.icon} size={44} strokeWidth={1.4} />
              </span>

              <div>
                <h3 className="tile__title tile__title--maroon">{item.title}</h3>
                <p className="tile__text">{item.text}</p>
                <Button to={item.to} variant="outline" size="sm" iconRight="arrowRight">
                  {item.action}
                </Button>
              </div>
            </Reveal>
          ))}
        </div>
      </section>

      <section className="section section--tight">
        <div className="help-faq container">
          <div className="help-faq__head">
            <h2 className="help-panel__title">
              <Icon name="info" size={30} strokeWidth={1.5} /> Frequently Asked Questions
            </h2>

            <Link to="/features#faq" className="help-panel__more">
              View All FAQs <Icon name="arrowRight" size={16} />
            </Link>
          </div>

          <div className="help-faq__cols">
            <Accordion items={FAQ.slice(0, 3)} idPrefix="help-a" />
            <Accordion items={FAQ.slice(3)} idPrefix="help-b" />
          </div>
        </div>
      </section>

      <CtaBanner art="ship" icon="headset" title="Still Need Help?" text="Our team is ready to support your global trade journey.">
        <Button to="/contact" variant="light" size="lg" iconRight="arrowRight">
          Contact Support
        </Button>
      </CtaBanner>
    </PageShell>
  )
}
