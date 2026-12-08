import { useTheme } from '../context/ThemeContext.jsx'
import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'

import Button from '../components/common/Button.jsx'
import Chip from '../components/common/Chip.jsx'
import Flag from '../components/common/Flag.jsx'
import Icon from '../components/common/Icon.jsx'
import Reveal from '../components/common/Reveal.jsx'
import VerifiedBadge from '../components/common/VerifiedBadge.jsx'
import PageShell from '../components/layout/PageShell.jsx'
import { FEATURES } from '../config/features.js'
import { PRODUCT_PHOTOS, findSupplier } from '../data/exploreMock.js'

import DottedMap from '../components/common/DottedMap.jsx'
import Picture from '../components/common/Picture.jsx'

import './BusinessProfile.css'

const SECTIONS = [
  { id: 'overview', label: 'Overview', icon: 'building' },
  { id: 'products', label: 'Products', icon: 'cube' },
  { id: 'markets', label: 'Export Markets', icon: 'globe' },
  { id: 'verification', label: 'Verification', icon: 'shield' },
  { id: 'contact', label: 'Contact', icon: 'chat' },
]

function Crumbs({ name }) {
  return (
    <nav className="breadcrumbs profile-crumbs container" aria-label="Breadcrumb">
      <ol className="breadcrumbs__list">
        <li className="breadcrumbs__item">
          <Link to="/" className="breadcrumbs__home" aria-label="Home">
            <Icon name="globe" size={18} />
          </Link>
        </li>

        <li className="breadcrumbs__item">
          <span className="breadcrumbs__separator" aria-hidden="true">&rsaquo;</span>
          <Link to="/explore" className="breadcrumbs__link">Explore Trade</Link>
        </li>

        <li className="breadcrumbs__item">
          <span className="breadcrumbs__separator" aria-hidden="true">&rsaquo;</span>
          <Link to="/explore" className="breadcrumbs__link">Search Results</Link>
        </li>

        <li className="breadcrumbs__item">
          <span className="breadcrumbs__separator" aria-hidden="true">&rsaquo;</span>
          <span className="breadcrumbs__current" aria-current="page" title={name}>
            Business Profile
          </span>
        </li>
      </ol>
    </nav>
  )
}

function NotFound() {
  return (
    <PageShell offset>
      <section className="section container profile-missing">
        <Icon name="search" size={48} strokeWidth={1.4} />
        <h1>Supplier not found</h1>
        <p>We could not find the profile you are looking for.</p>

        <Button to="/explore" variant="primary" iconRight="arrowRight">
          Back to Explore Trade
        </Button>
      </section>
    </PageShell>
  )
}

export default function BusinessProfile() {
  const { isDark } = useTheme()
  const { slug } = useParams()
  const supplier = findSupplier(slug)
  const [saved, setSaved] = useState(false)

  if (!supplier) {
    return <NotFound />
  }

  const { profile } = supplier

  return (
    <PageShell offset>
      <Crumbs name={supplier.name} />

      {/* ---------------- Header card ---------------- */}
      <section className="container">
        <Reveal>
          <div className="profile-card">
            <div className="profile-card__logo">
              <img src={isDark ? '/img/public-night/profile-logo-night.webp' : '/img/public-night/profile-logo-day.webp'} alt="" />
            </div>

            <div className="profile-card__info">
              <div className="profile-card__title">
                <h1>{supplier.name}</h1>
                {FEATURES.verifiedBadges && <VerifiedBadge size={26} />}
              </div>

              <p className="profile-card__meta">
                <span>
                  <Icon name="briefcase" size={18} />
                  {profile.type}
                </span>

                <span className="profile-card__bar" aria-hidden="true" />

                <span>
                  <Icon name="pin" size={18} />
                  {supplier.city}, {supplier.country}
                </span>
              </p>

              <p className="profile-card__summary">{profile.summary}</p>

              <div className="profile-card__tags">
                {profile.tags.map((tag) => (
                  <Chip key={tag} variant="green">
                    {tag}
                  </Chip>
                ))}

                {!FEATURES.verifiedBadges && <Chip variant="outline">Demo / Synthetic supplier</Chip>}
              </div>

              {FEATURES.supplierActions && (
                <div className="profile-card__actions">
                  <Button href="#contact" variant="primary" icon="mail">
                    Request Contact
                  </Button>

                  <Button href="#contact" variant="outline" icon="document">
                    Request Quote
                  </Button>

                  <button
                    type="button"
                    className={`save-btn ${saved ? 'is-saved' : ''}`}
                    aria-pressed={saved}
                    onClick={() => setSaved((current) => !current)}
                  >
                    <Icon name="bookmark" size={18} />
                    {saved ? 'Saved' : 'Save'}
                  </button>
                </div>
              )}
            </div>

            <Picture className="profile-card__photo" src="/img/profile-tree.webp" alt="" priority sizes="(max-width: 900px) 92vw, 520px" />
          </div>
        </Reveal>
      </section>

      {/* ---------------- Section tabs (anchors) ---------------- */}
      <nav className="container profile-tabs" aria-label="Profile sections">
        {SECTIONS.map((section, index) => (
          <a key={section.id} href={`#${section.id}`} className={index === 0 ? 'is-active' : ''}>
            <Icon name={section.icon} size={20} />
            {section.label}
          </a>
        ))}
      </nav>

      <div className="container profile-layout">
        <div className="profile-main">
          {/* Overview */}
          <Reveal as="section" id="overview" className="p-card">
            <div className="overview">
              <div>
                <h2 className="p-card__title">
                  <Icon name="briefcase" size={24} />
                  Company Overview
                </h2>

                <dl className="overview__table">
                  <div>
                    <dt>Business Type</dt>
                    <dd>{profile.type}</dd>
                  </div>
                  <div>
                    <dt>Location</dt>
                    <dd>{supplier.city}, {supplier.country}</dd>
                  </div>
                  <div>
                    <dt>Established</dt>
                    <dd>{profile.established}</dd>
                  </div>
                  <div>
                    <dt>Company Size</dt>
                    <dd>{profile.size}</dd>
                  </div>
                  <div>
                    <dt>Website</dt>
                    <dd>
                      <a href={`https://${profile.website}`} target="_blank" rel="noreferrer">
                        {profile.website}
                        <Icon name="external" size={14} />
                      </a>
                    </dd>
                  </div>
                </dl>
              </div>

              <div className="overview__about">
                <h3>About the Company</h3>
                <p>{profile.about}</p>
              </div>
            </div>
          </Reveal>

          {/* Products */}
          <Reveal as="section" id="products" className="p-card">
            <h2 className="p-card__title">
              <Icon name="cube" size={24} />
              Main Products
            </h2>

            <ul className="product-tiles">
              {profile.products.map((product) => (
                <li key={product} className="product-tile">
                  <Picture src={PRODUCT_PHOTOS[product]} alt="" sizes="(max-width: 700px) 46vw, 220px" />
                  <span>{product}</span>
                </li>
              ))}
            </ul>
          </Reveal>

          {/* Export markets */}
          <Reveal as="section" id="markets" className="p-card markets">
            <div>
              <h2 className="p-card__title">
                <Icon name="globe" size={24} />
                Export Markets
              </h2>

              <p>The company exports to multiple markets worldwide:</p>

              <ul className="market-pills">
                {profile.markets.map((market) => (
                  <li key={market.label}>
                    <Flag code={market.flag} />
                    {market.label}
                  </li>
                ))}

                <li className="market-pills__more">+ {profile.moreMarkets} More</li>
              </ul>
            </div>

            <DottedMap className="markets__map" label="World map of export markets" />
          </Reveal>
        </div>

        {/* ---------------- Sidebar ---------------- */}
        <aside className="profile-side">
          <Reveal direction="right" as="section" id="verification" className="p-card p-card--green">
            {FEATURES.verifiedBadges ? (
              <>
                <div className="verified-head">
                  <span className="verified-head__seal">
                    <Icon name="award" size={30} />
                  </span>

                  <div>
                    <h2>Verified Supplier</h2>
                    <p>Company information has been verified by Globiq.</p>
                  </div>
                </div>

                <ul className="verified-list">
                  {profile.verification.map((item) => (
                    <li key={item}>
                      <VerifiedBadge size={20} />
                      {item}
                    </li>
                  ))}
                </ul>
              </>
            ) : (
              <>
                <h2 className="demo-title">
                  <Icon name="eye" size={22} />
                  Demo / Synthetic
                </h2>
                <p>This profile uses sample data and is not a real company.</p>
              </>
            )}
          </Reveal>

          <Reveal direction="right" delay={0.1} as="section" className="p-card">
            <h2 className="p-card__title p-card__title--small">
              <Icon name="chartUp" size={22} />
              Company Highlights
            </h2>

            <ul className="highlights">
              {profile.highlights.map((item) => (
                <li key={item.label}>
                  <Icon name={item.icon} size={34} strokeWidth={1.4} />

                  <span>
                    <strong>{item.value}</strong>
                    {item.label}
                  </span>
                </li>
              ))}
            </ul>
          </Reveal>
        </aside>
      </div>

      {/* ---------------- Bottom banner ---------------- */}
      <section className="container" id="contact">
        <Reveal direction="zoom">
          <div className="supplier-banner">
            <div className="supplier-banner__ship" aria-hidden="true">
              <Icon name="ship" size={54} strokeWidth={1.5} />
            </div>

            <div className="supplier-banner__text">
              <h2>Interested in this Supplier?</h2>
              <p>
                Contact {supplier.name} through Globiq and start your trade
                inquiry today.
              </p>
            </div>

            {FEATURES.supplierActions && (
              <Button href={`mailto:info@globiq.trade?subject=Inquiry%20about%20${encodeURIComponent(supplier.name)}`} variant="light" size="lg" iconRight="arrowRight">
                Request Contact
              </Button>
            )}
          </div>
        </Reveal>
      </section>
    </PageShell>
  )
}
