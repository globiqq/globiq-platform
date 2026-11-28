import { Link, useNavigate } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { WsHead, WsPanel } from '../workspace/wsParts.jsx'

import { BROWSE_CATEGORIES, QUICK_ASSIST, SUPPORT_HOURS } from './supportData.js'
import { HelpSearch } from './supportParts.jsx'

import './support.css'

const POPULAR = [
  { slug: 'invoice-vs-packing', title: 'How to analyze and compare an Invoice with a Packing List?', text: 'A step-by-step guide using the Document Agent' },
  { slug: 'lc-compliance', title: 'Understanding L/C compliance (UCP 600 & ISBP 821)', text: 'Key checks and how Globiq validates them' },
  { slug: 'setup-workspace', title: 'Setting up your company workspace and inviting your team', text: 'Create, customize, and manage your workspace' },
  { slug: 'intelligent-search', title: 'How to use the Intelligent Search for trade data?', text: 'Find markets, suppliers, and HS codes faster' },
  { slug: 'trade-case', title: 'Managing trade cases and their workflow', text: 'Create, track, and collaborate on your trade cases' },
]

// ------------------------------------------------------------
// Help & Support -> Help Center (quick assistance and categories)
// ------------------------------------------------------------
export default function HelpCenter() {
  const navigate = useNavigate()
  const search = (q) => navigate(`/dashboard/help/knowledge${q ? `?q=${encodeURIComponent(q)}` : ''}`)

  return (
    <>
      <WsHead className="ws-head--help" headHeight={150} headset icon="headset" titleA="Help" titleB="Center" text="Find answers, get guidance, and solve issues quickly with Globiq support." />

      <div className="ws-body hl-body">
        <HelpSearch placeholder="Search for help articles, guides, or common questions..." onSearch={search} />

        <h3 className="hl-heading">
          <Icon name="lightning" size={28} strokeWidth={1.6} /> Quick Assistance
        </h3>
        <div className="hl-quick">
          {QUICK_ASSIST.map((item, index) => (
            <Link key={item.title} to={`/dashboard/help/knowledge?cat=${encodeURIComponent(item.cat)}`} className="db-card hl-cat hl-cat--quick" style={{ '--d': `${0.1 + index * 0.05}s` }}>
              <span className="hl-cat__icon hl-tone--green">
                <Icon name={item.icon} size={42} strokeWidth={1.3} />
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

        <div className="hl-three hl-three--center">
          <WsPanel
            icon="star"
            title="Popular Articles"
            delay={0.3}
            action={
              <Link to="/dashboard/help/knowledge" className="ws-more-link ws-more-link--inline">
                View All Articles <Icon name="arrowRight" size={16} strokeWidth={2.4} />
              </Link>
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
                    <span className="hl-go hl-go--round">
                      <Icon name="arrowRight" size={18} strokeWidth={2.2} />
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          </WsPanel>

          <WsPanel icon="layers" title="Browse by Category" delay={0.36}>
            <div className="hl-tiles">
              {BROWSE_CATEGORIES.map((cat) => (
                <Link key={cat.title} to={`/dashboard/help/knowledge?cat=${encodeURIComponent(cat.cat)}`} className="hl-tile">
                  <Icon name={cat.icon} size={38} strokeWidth={1.3} />
                  <strong>{cat.title}</strong>
                  <small>{cat.count} Articles</small>
                </Link>
              ))}
            </div>
          </WsPanel>

          <WsPanel icon="headset" title="Need More Help?" delay={0.42}>
            <p className="hl-lead hl-lead--tight">
              Can't find what you're looking for?
              <br />
              Our support team is ready to assist you.
            </p>
            <Link to="/dashboard/help/contact" className="hl-wide hl-wide--solid">
              <Icon name="send" size={22} strokeWidth={1.7} /> Contact Support
            </Link>
            <Link to="/dashboard/help/tickets" className="hl-wide hl-wide--outline">
              <Icon name="ticket" size={22} strokeWidth={1.7} /> My Support Tickets
            </Link>
            <div className="hl-hours">
              <Icon name="clock" size={32} strokeWidth={1.4} />
              <span>
                <strong>Support Hours</strong>
                <small>{SUPPORT_HOURS}</small>
              </span>
              <p>
                <i /> Current Status: <b>Online</b>
              </p>
            </div>
          </WsPanel>
        </div>
      </div>
    </>
  )
}
