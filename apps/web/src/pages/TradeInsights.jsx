import { useState } from 'react'

import { ThumbCard } from '../components/common/Blocks.jsx'
import Button from '../components/common/Button.jsx'
import { CardGrid } from '../components/common/Cards.jsx'
import CtaBanner from '../components/common/CtaBanner.jsx'
import DottedMap from '../components/common/DottedMap.jsx'
import Icon from '../components/common/Icon.jsx'
import PageHero from '../components/common/PageHero.jsx'
import Reveal from '../components/common/Reveal.jsx'
import PageShell from '../components/layout/PageShell.jsx'

import './Guides.css'
import './TradeInsights.css'

const HERO = {
  photo: '/img/hero-explore.webp',
  ratio: 2048 / 772,
  top: 9.2,
  titleSize: 3.7,
  textWidth: 38,
  align: 'left',
  tag: 'Trade Insights',
  tagIcon: 'chartUp',
  title: [[['Global Trade Insights', 'm']], [['for Smarter Decisions', 'g']]],
  text: 'Real trade data, market trends, and expert insights to help you find opportunities, reduce risks, and grow your global trade.',
  primary: { label: 'Explore Insights', to: '#latest' },
  secondary: { label: 'Subscribe for Updates', to: '#subscribe', icon: 'bell' },
}

const BENEFITS = [
  { icon: 'database', title: 'Real Trade Data', text: 'Global trade flows and market movement' },
  { icon: 'search', title: 'Actionable Insights', text: 'Turn data into clear business opportunities' },
  { icon: 'shield', title: 'Risk & Compliance', text: 'Identify market and regulatory risks early' },
  { icon: 'trendUp', title: 'Growth Opportunities', text: 'Discover promising products, markets, and partners' },
]

const HIGHLIGHTS = [
  { icon: 'ship', label: 'Global Trade Volume', value: '$22.4T', change: '+3.8%', note: 'YoY' },
  { icon: 'cube', label: 'Top Growing Sector', value: 'Fresh Fruits', change: '+14.2%', note: 'YoY' },
  { icon: 'globe', label: 'Most Active Region', value: 'MENA', change: '+9.6%', note: 'Trade Activity' },
  { icon: 'trendUp', label: 'High-Potential Market', value: 'UAE', change: '+11.8%', note: 'Imports' },
]

const TREND = [100, 107, 106, 109, 113, 117]
const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']

const REGIONS = [
  ['Asia', 38.6],
  ['Europe', 27.4],
  ['MENA', 18.9],
  ['Africa', 9.1],
  ['Americas', 6.0],
]

const ARTICLES = [
  { image: '/img/t-ins-1.webp', tag: 'Market Insight', title: 'Rising Global Demand for Egyptian Citrus', text: 'Key markets, import trends, and growth opportunities in 2025.', meta: 'Nov 18, 2026 · 5 min read' },
  { image: '/img/t-ins-2.webp', tag: 'Trade Trends', title: 'Top Export Opportunities from MENA in 2026', text: 'High-potential products and promising target markets.', meta: 'Nov 16, 2026 · 7 min read' },
  { image: '/img/t-ins-3.webp', tag: 'Compliance', title: 'Key Updates in UCP 600 & ISBP 821', text: 'What changed and how it impacts your trade documents.', meta: 'Nov 12, 2026 · 6 min read' },
  { image: '/img/t-ins-4.webp', tag: 'Analysis', title: 'Global Trade Outlook 2026', text: 'Main trends, risks, and opportunities for importers and exporters.', meta: 'Nov 10, 2026 · 8 min read' },
]

function TrendChart() {
  const w = 460
  const h = 190
  const left = 38
  const bottom = 28
  const min = 100
  const max = 120
  const x = (i) => left + (i * (w - left - 16)) / (TREND.length - 1)
  const y = (v) => 10 + ((max - v) / (max - min)) * (h - bottom - 10)
  const line = TREND.map((v, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)} ${y(v).toFixed(1)}`).join(' ')

  return (
    <svg className="trend__chart" viewBox={`0 0 ${w} ${h}`} role="img" aria-label="Global trade volume index, last 6 months">
      {[100, 105, 110, 115, 120].map((tick) => (
        <g key={tick}>
          <line x1={left} x2={w - 10} y1={y(tick)} y2={y(tick)} stroke="var(--border)" strokeDasharray="3 4" />
          <text x={left - 8} y={y(tick) + 4} textAnchor="end" fontSize="11" fill="var(--text-muted)">
            {tick}
          </text>
        </g>
      ))}

      {MONTHS.map((m, i) => (
        <text key={m} x={x(i)} y={h - 6} textAnchor="middle" fontSize="11" fill="var(--text-muted)">
          {m}
        </text>
      ))}

      <path d={`${line} L${x(5)} ${y(100)} L${x(0)} ${y(100)} Z`} fill="var(--green-bright)" opacity="0.12" />
      <path className="trend__line" d={line} fill="none" stroke="var(--green-bright)" strokeWidth="2.4" strokeLinejoin="round" />

      {TREND.map((v, i) => (
        <circle key={i} cx={x(i)} cy={y(v)} r="3.6" fill="var(--bg-elevated)" stroke="var(--green-bright)" strokeWidth="2" />
      ))}

      <g transform={`translate(${x(5) - 22} ${y(TREND[5]) - 30})`}>
        <rect width="46" height="22" rx="6" fill="var(--green-mid)" />
        <text x="23" y="15" textAnchor="middle" fontSize="11.5" fontWeight="700" fill="#fff">
          +13.2%
        </text>
      </g>
    </svg>
  )
}

export default function TradeInsights() {
  const [email, setEmail] = useState('')
  const [done, setDone] = useState(false)

  const subscribe = (event) => {
    event.preventDefault()
    if (/\S+@\S+\.\S+/.test(email)) setDone(true)
  }

  return (
    <PageShell>
      <PageHero config={HERO} />

      <section className="section section--tight">
        <Reveal className="card insight-benefits container">
          {BENEFITS.map((item) => (
            <div key={item.title} className="insight-benefit">
              <span className="tile__icon">
                <Icon name={item.icon} size={36} strokeWidth={1.5} />
              </span>
              <div>
                <h3 className="tile__title tile__title--maroon">{item.title}</h3>
                <p className="tile__text">{item.text}</p>
              </div>
            </div>
          ))}
        </Reveal>
      </section>

      <section className="section section--tight">
        <div className="side-heading container">
          <h2>
            <Icon name="chartUp" size={28} strokeWidth={1.5} /> Today&apos;s Trade Highlights
          </h2>
        </div>

        <CardGrid columns={4}>
          {HIGHLIGHTS.map((item, index) => (
            <Reveal key={item.label} delay={index * 0.07} className="tile-wrap">
              <article className={`card card--hover highlight highlight--${index % 2 ? 'rose' : 'sage'}`}>
                <span className="tile__icon">
                  <Icon name={item.icon} size={38} strokeWidth={1.4} />
                </span>

                <div>
                  <small>{item.label}</small>
                  <strong>{item.value}</strong>
                  <span className="highlight__change">
                    <Icon name="trendUp" size={14} strokeWidth={2.4} /> {item.change} <em>{item.note}</em>
                  </span>
                </div>
              </article>
            </Reveal>
          ))}
        </CardGrid>
      </section>

      <section className="section section--tight">
        <div className="trend container">
          <Reveal className="card trend__panel">
            <div className="trend__head">
              <h2 className="trend__title">
                <Icon name="cube" size={26} strokeWidth={1.5} /> Trade Trends
              </h2>
              <span className="trend__select">
                Last 6 Months <Icon name="chevronDown" size={14} />
              </span>
            </div>

            <p className="trend__sub">Global trade volume (Index: 100 = Jan 2025)</p>
            <TrendChart />
          </Reveal>

          <Reveal className="card trend__panel" delay={0.08}>
            <h2 className="trend__title">
              <Icon name="globe" size={26} strokeWidth={1.5} /> Trade Flows by Region
            </h2>

            <div className="flows">
              <DottedMap className="flows__map" label="Trade flows by region" />

              <ul className="flows__bars">
                {REGIONS.map(([name, value]) => (
                  <li key={name}>
                    <span>
                      {name}
                      <b>{value}%</b>
                    </span>
                    <i style={{ '--w': `${(value / 38.6) * 100}%` }} />
                  </li>
                ))}
              </ul>
            </div>
          </Reveal>
        </div>
      </section>

      <section className="section section--tight" id="latest">
        <div className="side-heading container">
          <h2>
            <Icon name="fileText" size={28} strokeWidth={1.5} /> Latest Insights &amp; Analysis
          </h2>
          <a href="#latest" onClick={(event) => event.preventDefault()}>
            View All Insights <Icon name="arrowRight" size={16} />
          </a>
        </div>

        <CardGrid columns={4}>
          {ARTICLES.map((item, index) => (
            <ThumbCard key={item.title} {...item} metaIcon="calendar" to="/resources" delay={index * 0.07} />
          ))}
        </CardGrid>
      </section>

      <div id="subscribe">
        <CtaBanner
          art="ship"
          icon="mail"
          title="Get Trade Insights in Your Inbox"
          text="Subscribe to receive the latest market trends, trade updates, and insights from Globiq."
        >
          {done ? (
            <p className="subscribe__done" role="status">
              Thank you! You are on the list.
            </p>
          ) : (
            <form className="subscribe" onSubmit={subscribe} noValidate>
              <Icon name="mail" size={18} />
              <input
                type="email"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                placeholder="Enter your email address"
                aria-label="Email address"
              />
              <Button type="submit" variant="primary" size="sm" iconRight="arrowRight">
                Subscribe
              </Button>
            </form>
          )}
        </CtaBanner>
      </div>
    </PageShell>
  )
}
