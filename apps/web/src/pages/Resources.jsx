import { useMemo, useState } from 'react'

import AskBar from '../components/common/AskBar.jsx'
import Button from '../components/common/Button.jsx'
import { CardGrid, IconCard } from '../components/common/Cards.jsx'
import Chip from '../components/common/Chip.jsx'
import CtaBanner from '../components/common/CtaBanner.jsx'
import Icon from '../components/common/Icon.jsx'
import Reveal from '../components/common/Reveal.jsx'
import SectionHeading from '../components/common/SectionHeading.jsx'
import WatchButton from '../components/common/WatchButton.jsx'
import Hero, {
  HeroTag,
  HeroText,
  HeroTitle,
} from '../components/illustrations/Hero.jsx'
import PageShell from '../components/layout/PageShell.jsx'

import Picture from '../components/common/Picture.jsx'

import './Resources.css'

const CATEGORIES = [
  {
    icon: 'book',
    title: 'Guides & Tutorials',
    text: 'Step-by-step guides to help you get the most out of Globiq and simplify your trade operations.',
  },
  {
    icon: 'chartUp',
    title: 'Trade Insights',
    text: 'Market trends, regulatory updates, and expert perspectives for global trade teams.',
  },
  {
    icon: 'document',
    title: 'Document Knowledge Base',
    text: 'Understand trade documents, review templates, and learn best practices.',
  },
  {
    icon: 'layers',
    title: 'Case Studies',
    text: 'Real-world examples of how businesses use Globiq to trade faster and more confidently.',
  },
  {
    icon: 'code',
    title: 'API / Product Docs',
    text: 'Technical documentation, API references, integration guides for developers and IT teams.',
  },
  {
    icon: 'video',
    title: 'Webinars',
    text: 'On-demand and upcoming sessions with product experts and trade professionals.',
  },
]

// Placeholder articles. Replace with real content later.
const FEATURED = [
  {
    kind: 'Guide',
    photo: '/img/res-1.jpg',
    title: 'A Practical Guide to UCP 600 Basics',
    text: 'Key practices, use cases, and how to apply them in your trade operations.',
    cta: 'Read Guide',
  },
  {
    kind: 'Tutorial',
    photo: '/img/res-2.jpg',
    title: 'How to Validate Trade Documents with AI',
    text: 'A step-by-step walkthrough to check, extract, and validate key documents in minutes.',
    cta: 'Read Tutorial',
  },
  {
    kind: 'Insight',
    photo: '/img/res-3.jpg',
    title: '5 Trade Compliance Trends to Watch in 2025',
    text: 'Key regulatory shifts and what they mean for global trade teams.',
    cta: 'Read Insight',
  },
  {
    kind: 'Case Study',
    photo: '/img/res-4.jpg',
    title: 'How a Global Buyer Reduced Document Time by 70%',
    text: 'See how a leading buyer used Globiq to streamline document processing and speed up trade.',
    cta: 'Read Case Study',
  },
]

const TOPICS = [
  'Supplier Search',
  'Document Validation',
  'UCP 600 Basics',
  'Onboarding',
  'Compliance',
  'Workspace Setup',
]

export default function Resources() {
  const [query, setQuery] = useState('')

  // Filter the featured cards by what the visitor typed.
  const visible = useMemo(() => {
    const text = query.trim().toLowerCase()

    if (!text) {
      return FEATURED
    }

    return FEATURED.filter((item) =>
      `${item.kind} ${item.title} ${item.text}`.toLowerCase().includes(text),
    )
  }, [query])

  return (
    <PageShell>
      <Hero image="/img/hero-resources.jpg" tall>
        <HeroTag icon={<Icon name="book" size={16} />}>Resources</HeroTag>

        <HeroTitle>
          Resources for
          <br />
          Global Trade Teams
        </HeroTitle>

        <HeroText>
          Practical guides, expert insights, product documentation, and
          real-world examples to help you trade globally with confidence.
        </HeroText>

        <AskBar
          icon="search"
          label="Search resources"
          placeholder={'Search guides, tutorials, or topics (e.g., "UCP 600", "supplier search")'}
          value={query}
          onChange={setQuery}
          onSubmit={() => {
            document.getElementById('featured')?.scrollIntoView({ behavior: 'smooth' })
          }}
        />
      </Hero>

      {/* ---------------- Categories ---------------- */}
      <section className="section" id="explore">
        <SectionHeading
          title="Explore Our Resources"
          subtitle="Find the right knowledge, tools, and insights for every stage of your global trade journey."
        />

        <CardGrid columns={3}>
          {CATEGORIES.map((category, index) => (
            <IconCard
              key={category.title}
              {...category}
              layout="top"
              delay={(index % 3) * 0.08}
            />
          ))}
        </CardGrid>
      </section>

      {/* ---------------- Featured ---------------- */}
      <section className="section" id="featured">
        <SectionHeading
          title="Featured Resources"
          subtitle="Handpicked guides, insights, and stories to help you stay ahead in global trade."
        />

        {visible.length > 0 ? (
          <div className="featured container">
            {visible.map((item, index) => (
              <Reveal key={item.title} delay={index * 0.08}>
                <article className="article card card--hover">
                  <Picture className="article-art" src={item.photo} alt="" sizes="(max-width: 700px) 92vw, 420px" />

                  <div className="article__body">
                    <Chip variant="green">{item.kind}</Chip>
                    <h3>{item.title}</h3>
                    <p>{item.text}</p>

                    <Button to="/resources" variant="outlineMaroon" size="sm" iconRight="arrowRight" className="article__cta">
                      {item.cta}
                    </Button>
                  </div>
                </article>
              </Reveal>
            ))}
          </div>
        ) : (
          <p className="empty-note container">
            No resources match “{query}”. Try another topic.
          </p>
        )}
      </section>

      {/* ---------------- Popular topics ---------------- */}
      <section className="section section--tight">
        <SectionHeading
          title="Popular Topics"
          subtitle="Quickly explore high-interest topics across trade, compliance, and the Globiq platform."
        />

        <Reveal className="topics container">
          {TOPICS.map((topic) => (
            <button
              key={topic}
              type="button"
              className="topic"
              onClick={() => {
                setQuery(topic)
                document.getElementById('featured')?.scrollIntoView({ behavior: 'smooth' })
              }}
            >
              <Icon name="tag" size={16} />
              {topic}
            </button>
          ))}
        </Reveal>
      </section>

      {/* ---------------- Newsletter ---------------- */}
      <Newsletter />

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

function Newsletter() {
  const [email, setEmail] = useState('')
  const [status, setStatus] = useState('idle')

  const handleSubmit = (event) => {
    event.preventDefault()

    const valid = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)

    // No newsletter service is connected yet.
    setStatus(valid ? 'demo' : 'error')
  }

  return (
    <Reveal className="newsletter container">
      <div className="newsletter__card">
        <Icon name="mail" size={44} strokeWidth={1.4} className="newsletter__icon" />

        <div className="newsletter__text">
          <h2>Stay Updated</h2>
          <p>Get the latest guides, product updates, and global trade insights delivered to your inbox.</p>
        </div>

        <form className="newsletter__form" onSubmit={handleSubmit} noValidate>
          <label className="sr-only" htmlFor="newsletter-email">
            Email address
          </label>

          <div className={`newsletter__field ${status === 'error' ? 'has-error' : ''}`}>
            <Icon name="mail" size={18} />

            <input
              id="newsletter-email"
              type="email"
              placeholder="Enter your email address"
              value={email}
              onChange={(event) => {
                setEmail(event.target.value)
                setStatus('idle')
              }}
              aria-invalid={status === 'error'}
            />
          </div>

          <Button type="submit" variant="primary">
            Subscribe
          </Button>
        </form>

        {status === 'error' && (
          <p className="newsletter__message newsletter__message--error" role="alert">
            Please enter a valid email address.
          </p>
        )}

        {status === 'demo' && (
          <p className="newsletter__message" role="status">
            Thanks! Subscriptions are not connected yet, so nothing was saved.
          </p>
        )}
      </div>
    </Reveal>
  )
}
