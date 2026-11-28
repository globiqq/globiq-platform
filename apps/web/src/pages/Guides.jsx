import { useState } from 'react'
import { Link } from 'react-router-dom'

import { ThumbCard } from '../components/common/Blocks.jsx'
import Button from '../components/common/Button.jsx'
import { CardGrid, FlowRow, StepCard } from '../components/common/Cards.jsx'
import CtaBanner from '../components/common/CtaBanner.jsx'
import Icon from '../components/common/Icon.jsx'
import PageHero from '../components/common/PageHero.jsx'
import Picture from '../components/common/Picture.jsx'
import Reveal from '../components/common/Reveal.jsx'
import PageShell from '../components/layout/PageShell.jsx'

import './Guides.css'

const HERO = {
  photo: '/img/hero-explore.webp',
  ratio: 2048 / 690,
  top: 8.6,
  titleSize: 3.6,
  textWidth: 39,
  align: 'left',
  tag: 'Guides & Tutorials',
  tagIcon: 'play',
  title: [[['Guides & Tutorials', 'm']], [['for Smarter Global Trade', 'g']]],
  text: 'Step-by-step guides, video tutorials, and practical resources to help you get the most out of Globiq.',
  primary: { label: 'Get Started Guide', to: '#featured' },
  secondary: { label: 'Watch Tutorials', to: '#videos' },
}

const CATEGORIES = [
  { icon: 'rocket', label: 'Getting Started' },
  { icon: 'document', label: 'Document Agent' },
  { icon: 'search', label: 'Trade Search' },
  { icon: 'users', label: 'Team & Collaboration' },
  { icon: 'shield', label: 'Compliance & Standards' },
  { icon: 'chartUp', label: 'Trade Insights' },
  { icon: 'settings', label: 'Account & Settings' },
]

const FEATURED = [
  { image: '/img/t-guide-start.webp', tag: 'Guide', title: 'Global Trade with Globiq: A Complete Getting Started Guide', text: 'Set up your account, explore the platform, and start your first trade in minutes.', meta: 'Guide · 10 min read' },
  { image: '/img/t-guide-doc.webp', tag: 'Guide', title: 'Using the Document Agent', text: 'Learn how to upload, analyze, and validate trade documents with AI.', meta: 'Guide · 8 min read' },
  { image: '/img/t-guide-comp.webp', tag: 'Compliance', title: 'Trade Compliance: UCP 600 & ISBP 821 Basics', text: 'A practical guide to the key rules, checks, and best practices for document compliance.', meta: 'Guide · 12 min read' },
]

const VIDEOS = [
  { image: '/img/t-video-1.webp', time: '4:36', title: 'Platform Overview (2 min)' },
  { image: '/img/t-video-2.webp', time: '5:12', title: 'Upload & Analyze Documents' },
  { image: '/img/t-video-3.webp', time: '4:28', title: 'Search for Suppliers & Buyers' },
  { image: '/img/t-video-4.webp', time: '3:57', title: 'Invite Your Team & Collaborate' },
  { image: '/img/t-video-5.webp', time: '4:21', title: 'Track Trade Operations & Insights' },
]

const PATH = [
  { icon: 'userPlus', title: 'Set Up Your Account', text: 'Create your account and complete your profile.' },
  { icon: 'document', title: 'Work with Documents', text: 'Upload, extract, and validate trade documents.' },
  { icon: 'search', title: 'Find Trade Opportunities', text: 'Search for trusted suppliers and buyers globally.' },
  { icon: 'chartUp', title: 'Manage & Grow', text: 'Track operations, collaborate with your team, and gain insights.' },
]

const DOWNLOADS = [
  { title: 'Platform User Guide', text: 'Complete guide to all Globiq features.', meta: 'PDF · 6.2 MB' },
  { title: 'UCP 600 Summary', text: 'Key rules and practical notes.', meta: 'PDF · 1.8 MB' },
  { title: 'ISBP 821 Checklist', text: 'Document verification checklist.', meta: 'PDF · 1.4 MB' },
  { title: 'Trade Documents Templates', text: 'Ready-to-use templates (Invoice, Packing List, etc.).', meta: 'ZIP · 3.9 MB' },
]

function Heading({ icon, title, link, to = '/resources/guides' }) {
  return (
    <div className="side-heading container">
      <h2>
        <Icon name={icon} size={28} strokeWidth={1.5} />
        {title}
      </h2>

      {link && (
        <Link to={to}>
          {link} <Icon name="arrowRight" size={16} />
        </Link>
      )}
    </div>
  )
}

export default function Guides() {
  const [category, setCategory] = useState(CATEGORIES[0].label)

  return (
    <PageShell>
      <PageHero config={HERO} />

      <section className="section section--tight">
        <Heading icon="layers" title="Explore by Category" />

        <div className="guide-cats container" role="tablist" aria-label="Guide categories">
          {CATEGORIES.map((item) => (
            <button
              key={item.label}
              type="button"
              role="tab"
              aria-selected={category === item.label}
              className={`card guide-cat${category === item.label ? ' is-active' : ''}`}
              onClick={() => setCategory(item.label)}
            >
              <Icon name={item.icon} size={30} strokeWidth={1.5} />
              <span>{item.label}</span>
            </button>
          ))}
        </div>
      </section>

      <section className="section section--tight" id="featured">
        <Heading icon="award" title="Featured Guides" />

        <CardGrid columns={3}>
          {FEATURED.map((item, index) => (
            <ThumbCard key={item.title} {...item} metaIcon="document" to="/resources" delay={index * 0.07} />
          ))}
        </CardGrid>
      </section>

      <section className="section section--tight" id="videos">
        <Heading icon="video" title="Video Tutorials" link="View All Videos" />

        <div className="videos container">
          {VIDEOS.map((video, index) => (
            <Reveal key={video.title} delay={index * 0.06}>
              <Link to="/resources" className="video">
                <span className="video__thumb">
                  <Picture src={video.image} alt="" sizes="220px" />
                  <span className="video__play" aria-hidden="true">
                    <Icon name="play" size={34} />
                  </span>
                  <span className="video__time">{video.time}</span>
                </span>
                <span className="video__title">{video.title}</span>
              </Link>
            </Reveal>
          ))}
        </div>
      </section>

      <section className="section section--tight">
        <Heading icon="trendUp" title="Step-by-Step Learning Path" />
        <p className="side-sub container">Follow a structured path to master Globiq, from setup to advanced trade operations.</p>

        <FlowRow columns={4}>
          {PATH.map((item, index) => (
            <StepCard key={item.title} number={index + 1} {...item} compact delay={index * 0.08} />
          ))}
        </FlowRow>
      </section>

      <section className="section section--tight">
        <Heading icon="download" title="Downloadable Resources" />

        <div className="downloads container">
          {DOWNLOADS.map((item, index) => (
            <Reveal key={item.title} delay={index * 0.06}>
              <a href="#downloads" className="card card--hover download" onClick={(event) => event.preventDefault()}>
                <span className="download__icon">
                  <Icon name="fileText" size={34} strokeWidth={1.4} />
                </span>

                <span className="download__body">
                  <strong>{item.title}</strong>
                  <small>{item.text}</small>
                  <em>{item.meta}</em>
                </span>

                <span className="download__go" aria-hidden="true">
                  <Icon name="download" size={18} />
                </span>
              </a>
            </Reveal>
          ))}
        </div>
      </section>

      <CtaBanner
        art="ship"
        icon="book"
        title="Start Learning with Globiq"
        text="Explore our guides and tutorials and make your global trade operations simpler, faster, and more confident."
      >
        <Button to="/resources" variant="light" size="lg" iconRight="arrowRight">
          Explore All Resources
        </Button>
      </CtaBanner>
    </PageShell>
  )
}
