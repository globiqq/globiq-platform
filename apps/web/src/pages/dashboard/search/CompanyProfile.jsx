import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'

import DottedMap from '../../../components/common/DottedMap.jsx'
import Flag from '../../../components/common/Flag.jsx'
import Icon from '../../../components/common/Icon.jsx'
import Picture from '../../../components/common/Picture.jsx'
import { findSupplier, PRODUCT_PHOTOS, SUPPLIERS } from '../../../data/exploreMock.js'
import { PageHead, Panel } from '../parts.jsx'

import { COMPARE, PROFILE_AI } from './searchData.js'
import { CompanyLogo, Tags, Verified } from './searchParts.jsx'

import './search.css'

const TABS = [
  { id: 'overview', icon: 'building', label: 'Overview' },
  { id: 'products', icon: 'cube', label: 'Products' },
  { id: 'markets', icon: 'globe', label: 'Export Markets' },
  { id: 'verification', icon: 'shieldCheck', label: 'Verification' },
  { id: 'contact', icon: 'chat', label: 'Contact' },
]

// ------------------------------------------------------------
// Intelligent Search -> Company Profile
// ------------------------------------------------------------
export default function CompanyProfile() {
  const { slug } = useParams()
  const supplier = findSupplier(slug) || SUPPLIERS[0]
  const { profile } = supplier
  const facts = COMPARE[supplier.slug]
  const [tab, setTab] = useState('overview')
  const [saved, setSaved] = useState(false)
  const [contacted, setContacted] = useState(false)

  const jump = (id) => {
    setTab(id)
    document.getElementById(`cp-${id}`)?.scrollIntoView({ behavior: 'smooth', block: 'center' })
  }

  return (
    <>
      <PageHead
        compact
        titleA="Intelligent Search –"
        titleB="Company Profile"
        text="Supplier profile, verification, products, export markets, and AI insights."
      />

      <section className="db-card cp-hero" style={{ '--d': '0.1s' }}>
        <CompanyLogo src={facts.logo} size={128} square />

        <div className="cp-hero__text">
          <h2>
            {supplier.name} <Verified size={26} />
          </h2>
          <p className="cp-hero__meta">
            <span>
              <Icon name="briefcase" size={17} strokeWidth={1.8} /> {profile.type}
            </span>
            <span>
              <Icon name="pin" size={17} strokeWidth={1.8} /> {supplier.city}, {supplier.country}
            </span>
          </p>
          <p className="cp-hero__summary">{profile.summary}</p>
          <Tags items={profile.tags} tone="green" />

          <div className="cp-hero__actions">
            <button type="button" className="sr-btn sr-btn--primary" onClick={() => setContacted(true)}>
              <Icon name="mail" size={18} /> {contacted ? 'Request Sent' : 'Request Contact'}
            </button>
            <Link to="/dashboard/workspace" className="sr-btn sr-btn--outline-green">
              <Icon name="fileText" size={18} /> Create Trade Case
            </Link>
            <button type="button" className={`sr-btn sr-btn--ghost${saved ? ' is-on' : ''}`} aria-pressed={saved} onClick={() => setSaved((v) => !v)}>
              <Icon name="bookmark" size={18} /> {saved ? 'Saved' : 'Save'}
            </button>
            <Link to="/dashboard/search/compare" className="sr-btn sr-btn--ghost">
              <Icon name="swap" size={18} /> Compare
            </Link>
          </div>
        </div>

        <div className="cp-hero__photo">
          <Picture src="/img/profile-tree.webp" alt={`${supplier.name} products`} sizes="520px" priority />
        </div>
      </section>

      <nav className="db-card cp-tabs" aria-label="Company sections" style={{ '--d': '0.18s' }}>
        {TABS.map((item) => (
          <button key={item.id} type="button" className={tab === item.id ? 'is-active' : ''} aria-pressed={tab === item.id} onClick={() => jump(item.id)}>
            <Icon name={item.icon} size={22} strokeWidth={1.7} />
            {item.label}
          </button>
        ))}
      </nav>

      <div className="cp-grid">
        <Panel icon="briefcase" title="Company Overview" className="cp-overview" delay={0.24}>
          <div id="cp-overview" className="cp-overview__cols">
            <dl className="cp-table">
              <dt>Business Type</dt>
              <dd>{profile.type}</dd>
              <dt>Established</dt>
              <dd>{profile.established}</dd>
              <dt>Company Size</dt>
              <dd>{profile.size}</dd>
              <dt>Website</dt>
              <dd>
                <a href={`https://${profile.website}`} target="_blank" rel="noopener noreferrer" className="db-text--maroon">
                  {profile.website} <Icon name="external" size={14} />
                </a>
              </dd>
            </dl>
            <div className="cp-about">
              <h4>About the Company</h4>
              <p>{profile.about}</p>
            </div>
          </div>
        </Panel>

        <section id="cp-verification" className="db-card cp-verified" style={{ '--d': '0.3s' }}>
          <header>
            <Icon name="award" size={40} strokeWidth={1.5} />
            <span>
              <strong>Verified Supplier</strong>
              <small>Company information has been verified by Globiq.</small>
            </span>
          </header>
          <ul>
            {profile.verification.map((item) => (
              <li key={item}>
                <span className="sr-tick">
                  <Icon name="check" size={12} strokeWidth={3.4} />
                </span>
                {item}
              </li>
            ))}
          </ul>
        </section>

        <Panel icon="barChart" title="Company Highlights" className="cp-highlights" delay={0.34}>
          <ul className="cp-highlights__list">
            {profile.highlights.map((item) => (
              <li key={item.label}>
                <Icon name={item.icon} size={34} strokeWidth={1.5} />
                <span>
                  <strong>{item.value}</strong>
                  <small>{item.label}</small>
                </span>
              </li>
            ))}
          </ul>
        </Panel>

        <Panel icon="cube" title="Main Products" className="cp-products" delay={0.38}>
          <ul id="cp-products" className="cp-products__list">
            {profile.products.map((name) => (
              <li key={name}>
                <Picture src={PRODUCT_PHOTOS[name]} alt={name} sizes="160px" />
                <span>{name}</span>
              </li>
            ))}
          </ul>
        </Panel>

        <Panel icon="globe" title="Export Markets" className="cp-markets" delay={0.44}>
          <div id="cp-markets" className="cp-markets__cols">
            <div>
              <p>The company exports to multiple markets worldwide:</p>
              <div className="cp-markets__chips">
                {profile.markets.map((market) => (
                  <span key={market.label} className="sr-market sr-market--pill">
                    <Flag code={market.flag} /> {market.label}
                  </span>
                ))}
                <span className="sr-market sr-market--pill sr-market--more">+ {profile.moreMarkets} More</span>
              </div>
            </div>
            <DottedMap className="cp-markets__map" label={`${supplier.name} export markets`} />
          </div>
        </Panel>

        <section id="cp-contact" className="cp-ai" style={{ '--d': '0.5s' }}>
          <header>
            <Icon name="sparkle" size={30} strokeWidth={1.5} />
            <h3>AI Insight &amp; Recommendation</h3>
            <span className="cp-ai__badge">
              <Icon name="checkCircle" size={16} strokeWidth={2} /> High Confidence
            </span>
          </header>
          <div className="cp-ai__card">
            <h4>
              <Icon name="target" size={24} strokeWidth={1.8} /> {PROFILE_AI.title}
            </h4>
            <p>{PROFILE_AI.text}</p>
            <div className="cp-ai__chips">
              {PROFILE_AI.chips.map((chip) => (
                <span key={chip}>
                  <Icon name="check" size={15} strokeWidth={2.8} /> {chip}
                </span>
              ))}
            </div>
          </div>
        </section>
      </div>
    </>
  )
}
