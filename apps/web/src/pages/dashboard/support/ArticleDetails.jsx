import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import Picture from '../../../components/common/Picture.jsx'
import { Toast, WsPanel, downloadDemo } from '../workspace/wsParts.jsx'

import { ARTICLES, ARTICLE_TOC, DOWNLOADS, LC_FLOW, RELATED } from './supportData.js'

import './support.css'

const ids = ARTICLE_TOC.map((label) => label.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''))

// ------------------------------------------------------------
// Help & Support -> Knowledge Base -> one article
// ------------------------------------------------------------
export default function ArticleDetails() {
  const { slug = 'lc-compliance' } = useParams()
  const article = ARTICLES.find((a) => a.slug === slug) || ARTICLES.find((a) => a.slug === 'lc-compliance')
  const isLc = article.slug === 'lc-compliance'
  const [active, setActive] = useState(0)
  const [saved, setSaved] = useState(false)
  const [toast, setToast] = useState('')

  const go = (index) => {
    setActive(index)
    document.getElementById(`art-${ids[index]}`)?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }

  const share = async () => {
    try {
      await navigator.clipboard.writeText(window.location.href)
      setToast('Article link copied.')
    } catch {
      setToast('Copy the link from the address bar.')
    }
  }

  return (
    <div className="ws-body hl-body hl-article">
      <nav className="ws-crumbs hl-crumbs" aria-label="Breadcrumb">
        <Link to="/dashboard" aria-label="Dashboard home">
          <Icon name="home" size={22} strokeWidth={1.8} />
        </Link>
        <span className="ws-crumbs__sep" aria-hidden="true">
          ›
        </span>
        <Link to="/dashboard/help/knowledge">Knowledge Base</Link>
        <span className="ws-crumbs__sep" aria-hidden="true">
          ›
        </span>
        <Link to={`/dashboard/help/knowledge?cat=${encodeURIComponent(article.cat)}`}>{article.cat.replace(' & Trade', ' Operations').replace('Getting Started', 'Trade Operations')}</Link>
        <span className="ws-crumbs__sep" aria-hidden="true">
          ›
        </span>
        <span className="ws-crumbs__here">Article Details</span>
      </nav>

      <div className="hl-art-grid">
        <div className="hl-art-main">
          <section className="db-card hl-art-head" style={{ '--d': '0.06s' }}>
            <span className="hl-art-head__icon">
              <Icon name="fileText" size={44} strokeWidth={1.4} />
            </span>
            <div className="hl-art-head__text">
              <h2>{isLc ? 'Understanding L/C Compliance (UCP 600 & ISBP 821)' : article.title}</h2>
              <p>{isLc ? 'A practical guide to Letters of Credit (L/C) and how to ensure full compliance with UCP 600 and ISBP 821 in your trade documents.' : article.text}</p>
            </div>
            <div className="hl-art-head__art" aria-hidden="true">
              <Picture src="/img/hero-explore.webp" alt="" sizes="480px" className="db-head__img" />
            </div>
          </section>

          <div className="db-card hl-meta" style={{ '--d': '0.1s' }}>
            <span>
              <Icon name="book" size={24} strokeWidth={1.5} /> Trade Operations
            </span>
            <span>
              <Icon name="calendar" size={24} strokeWidth={1.5} /> {article.date.replace('Nov 22', 'Nov 18')}
            </span>
            <span>
              <Icon name="clock" size={24} strokeWidth={1.5} /> 8 min read
            </span>
            <span>
              <Icon name="eye" size={24} strokeWidth={1.5} /> 8.7K views
            </span>
            <button type="button" className={`hl-meta__btn${saved ? ' is-on' : ''}`} aria-pressed={saved} onClick={() => (setSaved(!saved), setToast(saved ? 'Removed from saved articles.' : 'Article saved.'))}>
              <Icon name="bookmark" size={20} strokeWidth={1.8} /> {saved ? 'Saved' : 'Save'}
            </button>
            <button type="button" className="hl-meta__btn" onClick={share}>
              <Icon name="share" size={20} strokeWidth={1.8} /> Share
            </button>
          </div>

          <div className="hl-art-cols">
            <aside className="db-card hl-toc" style={{ '--d': '0.14s' }}>
              <h3>
                <Icon name="list" size={24} strokeWidth={1.8} /> In This Article
              </h3>
              <ol>
                {ARTICLE_TOC.map((label, index) => (
                  <li key={label}>
                    <button type="button" className={active === index ? 'is-active' : ''} aria-current={active === index ? 'true' : undefined} onClick={() => go(index)}>
                      {label}
                    </button>
                  </li>
                ))}
              </ol>
            </aside>

            <article className="db-card hl-content" style={{ '--d': '0.18s' }}>
              <h3 id="art-overview">Overview</h3>
              <p>
                {isLc
                  ? 'Letters of Credit (L/C) are a key payment method in international trade, providing security for both buyers and sellers. This article explains the role of UCP 600 and ISBP 821, and how to ensure your trade documents are compliant to avoid costly discrepancies and shipment delays.'
                  : `${article.text} This guide walks you through the main steps and shows where Globiq helps along the way.`}
              </p>
              <div className="hl-takeaway">
                <Icon name="info" size={28} strokeWidth={1.6} />
                <span>
                  <strong>Key Takeaway</strong>
                  UCP 600 sets the rules for L/Cs, while ISBP 821 provides practical guidance on how banks examine documents.
                </span>
              </div>
              <h3 id="art-what-is-an-l-c">What is an L/C?</h3>
              <p>A Letter of Credit is a commitment from a bank to pay the seller (exporter) a specified amount, provided that the required documents are presented and comply with the L/C terms.</p>
              <ol className="hl-flow" id="art-ucp-600-vs-isbp-821">
                {LC_FLOW.map((step, index) => (
                  <li key={step.title}>
                    <span className="hl-flow__card">
                      <Icon name={step.icon} size={34} strokeWidth={1.4} />
                      <strong>{step.title}</strong>
                      <small>{step.note}</small>
                    </span>
                    {index < LC_FLOW.length - 1 && <Icon name="arrowRight" size={20} strokeWidth={2} className="hl-flow__arrow" />}
                  </li>
                ))}
              </ol>
              <h3 id="art-key-compliance-checks">Key Compliance Checks</h3>
              <ul className="hl-bullets">
                <li>Documents are presented within the validity and presentation period.</li>
                <li>Data in the invoice, packing list and transport documents is consistent.</li>
                <li>Descriptions of goods match the L/C wording exactly.</li>
              </ul>
              <h3 id="art-common-discrepancies">Common Discrepancies</h3>
              <ul className="hl-bullets">
                <li>Quantity or weight differences between documents.</li>
                <li>Missing signatures, stamps or required endorsements.</li>
                <li>Late shipment or expired documents.</li>
              </ul>
              <h3 id="art-best-practices">Best Practices</h3>
              <p>Run the Document Agent validation before presenting documents, and review every warning with your team.</p>
              <h3 id="art-summary">Summary</h3>
              <p>Following UCP 600 and ISBP 821 reduces refusals and speeds up payment.</p>
            </article>
          </div>
        </div>

        <div className="hl-art-side">
          <WsPanel icon="fileText" title="Download Resources" delay={0.12}>
            <ul className="hl-downloads">
              {DOWNLOADS.map((name) => (
                <li key={name}>
                  <span className="hl-pdf">PDF</span>
                  {name}
                  <button type="button" aria-label={`Download ${name}`} onClick={() => (downloadDemo(`${name}.pdf`), setToast(`${name} downloaded.`))}>
                    <Icon name="download" size={22} strokeWidth={1.7} />
                  </button>
                </li>
              ))}
            </ul>
          </WsPanel>

          <WsPanel
            icon="layers"
            title="Related Articles"
            delay={0.18}
            action={
              <Link to="/dashboard/help/knowledge" className="ws-more-link ws-more-link--inline">
                View All <Icon name="arrowRight" size={16} strokeWidth={2.4} />
              </Link>
            }
          >
            <ul className="hl-list hl-list--compact">
              {RELATED.map((title) => (
                <li key={title}>
                  <Link to={`/dashboard/help/knowledge?q=${encodeURIComponent(title.split(' ').slice(0, 2).join(' '))}`}>
                    <span className="hl-doc hl-doc--small">
                      <Icon name="fileText" size={20} strokeWidth={1.6} />
                    </span>
                    <span className="hl-list__text">
                      <strong>{title}</strong>
                    </span>
                    <Icon name="chevronDown" size={20} strokeWidth={2} className="hl-chev" />
                  </Link>
                </li>
              ))}
            </ul>
          </WsPanel>

          <section className="db-card hl-still" style={{ '--d': '0.24s' }}>
            <Icon name="headset" size={46} strokeWidth={1.3} />
            <div>
              <h3>Still Need Help?</h3>
              <p>
                Can't find what you're looking for?
                <br />
                Our support team is here to assist you.
              </p>
            </div>
            <Link to="/dashboard/help/contact" className="hl-wide hl-wide--solid">
              <Icon name="send" size={22} strokeWidth={1.7} /> Contact Support
            </Link>
          </section>
        </div>
      </div>

      <Toast message={toast} onDone={() => setToast('')} />
    </div>
  )
}
