import { useMemo } from 'react'
import { Link, useSearchParams } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { WsHead, WsPanel } from '../workspace/wsParts.jsx'

import { ARTICLES, KB_CATEGORIES, LEARNING } from './supportData.js'
import { HelpSearch } from './supportParts.jsx'

import './support.css'

const POPULAR = ['upload-review-documents', 'lc-compliance', 'trade-case', 'agent-extraction'].map((slug) => ARTICLES.find((a) => a.slug === slug))
const RECENT = ['incoterms-2020', 'security-policies', 'team-access', 'upload-ocr-issues'].map((slug) => ARTICLES.find((a) => a.slug === slug))

// ------------------------------------------------------------
// Help & Support -> Knowledge Base (search, categories, articles)
// ------------------------------------------------------------
export default function KnowledgeBase() {
  const [params, setParams] = useSearchParams()
  const q = params.get('q') || ''
  const cat = params.get('cat') || ''

  const results = useMemo(() => {
    if (!q && !cat) return null
    const needle = q.toLowerCase()
    return ARTICLES.filter((a) => (!cat || a.cat === cat || (cat === 'Documents & Compliance' && a.cat === 'Documents & Trade')) && (!needle || `${a.title} ${a.text} ${a.cat}`.toLowerCase().includes(needle)))
  }, [q, cat])

  const setQuery = (value) => {
    const next = new URLSearchParams(params)
    if (value) next.set('q', value)
    else next.delete('q')
    setParams(next, { replace: true })
  }
  const clear = () => setParams({}, { replace: true })

  return (
    <>
      <WsHead className="ws-head--help" headHeight={134} icon="layers" titleA="Knowledge" titleB="Base" text="Guides, how-tos, and best practices to help you get the most out of Globiq." />

      <div className="ws-body hl-body">
        <HelpSearch key={q} initial={q} placeholder={'Search the knowledge base (e.g., “upload invoice”, “UCP 600”, “trade case”)...'} onSearch={setQuery} />

        {results ? (
          <section className="db-card hl-results" style={{ '--d': '0.1s' }}>
            <header>
              <h3>
                {results.length} result{results.length === 1 ? '' : 's'}
                {q && (
                  <>
                    {' '}
                    for “{q}”
                  </>
                )}
                {cat && <> in {cat}</>}
              </h3>
              <button type="button" className="ws-more-link" onClick={clear}>
                Clear search
              </button>
            </header>
            <ul className="hl-list hl-list--wide">
              {results.map((article) => (
                <li key={article.slug}>
                  <Link to={`/dashboard/help/article/${article.slug}`}>
                    <span className="hl-doc">
                      <Icon name="fileText" size={22} strokeWidth={1.6} />
                    </span>
                    <span className="hl-list__text">
                      <strong>{article.title}</strong>
                      <small>
                        {article.cat} · {article.text}
                      </small>
                    </span>
                    <span className="hl-go hl-go--plain">
                      <Icon name="arrowRight" size={18} strokeWidth={2.2} />
                    </span>
                  </Link>
                </li>
              ))}
              {results.length === 0 && <li className="ws-empty">No articles found. Try other words or contact support.</li>}
            </ul>
          </section>
        ) : (
          <>
            <div className="hl-heading hl-heading--split">
              <h3>
                <Icon name="layers" size={30} strokeWidth={1.6} /> Browse by Category
              </h3>
              <Link to="/dashboard/help/center" className="ws-more-link ws-more-link--inline">
                View All Categories <Icon name="arrowRight" size={16} strokeWidth={2.4} />
              </Link>
            </div>

            <div className="hl-quick">
              {KB_CATEGORIES.map((item, index) => (
                <Link key={item.title} to={`/dashboard/help/knowledge?cat=${encodeURIComponent(item.cat)}`} className="db-card hl-cat hl-cat--kb" style={{ '--d': `${0.1 + index * 0.05}s` }}>
                  <span className="hl-cat__icon hl-tone--green">
                    <Icon name={item.icon} size={36} strokeWidth={1.4} />
                  </span>
                  <span className="hl-cat__text">
                    <strong>{item.title}</strong>
                    <small>{item.text}</small>
                  </span>
                  <span className="hl-go">
                    <Icon name="arrowRight" size={18} strokeWidth={2.2} />
                  </span>
                </Link>
              ))}
            </div>

            <div className="hl-three hl-three--kb">
              <WsPanel
                icon="star"
                title="Popular Articles"
                delay={0.3}
                action={
                  <button type="button" className="ws-more-link ws-more-link--inline" onClick={() => setQuery('guide')}>
                    View All <Icon name="arrowRight" size={16} strokeWidth={2.4} />
                  </button>
                }
              >
                <ul className="hl-list">
                  {POPULAR.map((article) => (
                    <li key={article.slug}>
                      <Link to={`/dashboard/help/article/${article.slug}`}>
                        <span className="hl-doc">
                          <Icon name="fileText" size={22} strokeWidth={1.6} />
                        </span>
                        <span className="hl-list__text">
                          <strong>{article.title}</strong>
                          <small>{article.text}</small>
                        </span>
                        <Icon name="chevronDown" size={20} strokeWidth={2} className="hl-chev" />
                      </Link>
                    </li>
                  ))}
                </ul>
              </WsPanel>

              <WsPanel
                icon="clock"
                title="Recently Updated"
                delay={0.36}
                action={
                  <button type="button" className="ws-more-link ws-more-link--inline" onClick={() => setQuery('updated')}>
                    View All <Icon name="arrowRight" size={16} strokeWidth={2.4} />
                  </button>
                }
              >
                <ul className="hl-list">
                  {RECENT.map((article) => (
                    <li key={article.slug}>
                      <Link to={`/dashboard/help/article/${article.slug}`}>
                        <span className="hl-doc">
                          <Icon name="fileText" size={22} strokeWidth={1.6} />
                        </span>
                        <span className="hl-list__text">
                          <strong>{article.title}</strong>
                          <small>{article.text}</small>
                        </span>
                        <time className="hl-date">{article.date}</time>
                      </Link>
                    </li>
                  ))}
                </ul>
              </WsPanel>

              <WsPanel icon="playCircle" title="Learning Resources" delay={0.42}>
                <Link to="/dashboard/help/article/setup-workspace" className="hl-video" aria-label="Play Getting Started with Globiq">
                  <strong>
                    Getting Started
                    <br />
                    with Globiq
                  </strong>
                  <span className="hl-video__play">
                    <Icon name="play" size={26} />
                  </span>
                  <time>04:32</time>
                </Link>
                <ul className="hl-resources">
                  {LEARNING.map(([icon, label]) => (
                    <li key={label}>
                      <Link to={`/dashboard/help/knowledge?q=${encodeURIComponent(label.split(' ')[0])}`}>
                        <Icon name={icon} size={24} strokeWidth={1.5} />
                        {label}
                        <Icon name="chevronDown" size={18} strokeWidth={2} className="hl-chev" />
                      </Link>
                    </li>
                  ))}
                </ul>
              </WsPanel>
            </div>
          </>
        )}
      </div>
    </>
  )
}
