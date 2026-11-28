import { Link, useNavigate } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { WsHead, WsPanel } from '../workspace/wsParts.jsx'

import { ARTICLES, HELP_CATEGORIES, SUPPORT_HOURS } from './supportData.js'
import { HelpSearch, StatusPill } from './supportParts.jsx'

import './support.css'

const POPULAR = ARTICLES.slice(0, 5)
const RECENT = [
  { id: 'TK-4587', subject: 'Issue with document upload', status: 'Open', when: 'Today, 10:24 AM' },
  { id: 'TK-4586', subject: 'Request for workspace access', status: 'In Progress', when: 'Yesterday, 03:21 PM' },
  { id: 'TK-4581', subject: 'Intelligent search result clarification', status: 'Resolved', when: 'Nov 18, 10:07 AM' },
]

// ------------------------------------------------------------
// Help & Support -> overview (Help Center tab)
// ------------------------------------------------------------
export default function HelpOverview() {
  const navigate = useNavigate()
  const search = (q) => navigate(`/dashboard/help/knowledge${q ? `?q=${encodeURIComponent(q)}` : ''}`)

  return (
    <>
      <WsHead className="ws-head--help" headHeight={155} headset icon="headset" titleA="Help &" titleB="Support" text="Find answers, learn how to use Globiq, or get direct support from our team." />

      <div className="ws-body hl-body">
        <HelpSearch placeholder="Search for help articles, guides, or common questions..." onSearch={search} />

        <h3 className="hl-heading">
          <Icon name="layers" size={30} strokeWidth={1.6} /> Help Categories
        </h3>
        <div className="hl-cats">
          {HELP_CATEGORIES.map((cat, index) => (
            <Link key={cat.title} to={`/dashboard/help/knowledge?cat=${encodeURIComponent(cat.title)}`} className="db-card hl-cat" style={{ '--d': `${0.1 + index * 0.05}s` }}>
              <span className={`hl-cat__icon hl-tone--${cat.tone}`}>
                <Icon name={cat.icon} size={36} strokeWidth={1.4} />
              </span>
              <span className="hl-cat__text">
                <strong>{cat.title}</strong>
                <small>{cat.text}</small>
              </span>
              <span className="hl-go">
                <Icon name="arrowRight" size={18} strokeWidth={2.2} />
              </span>
            </Link>
          ))}
        </div>

        <div className="hl-three">
          <WsPanel
            icon="book"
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
                      <small>{article.short || article.text}</small>
                    </span>
                    <span className="hl-go hl-go--plain">
                      <Icon name="arrowRight" size={18} strokeWidth={2.2} />
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          </WsPanel>

          <WsPanel icon="headset" title="Contact Support" delay={0.36}>
            <p className="hl-lead">Need more help? Our support team is ready to assist you.</p>
            <ul className="hl-contact">
              <li>
                <span className="hl-doc hl-doc--round">
                  <Icon name="chat" size={26} strokeWidth={1.5} />
                </span>
                <span>
                  <strong>Live Chat</strong>
                </span>
                <Link to="/dashboard/help/contact" className="hl-pillbtn">
                  Chat Now <Icon name="arrowRight" size={16} strokeWidth={2.4} />
                </Link>
              </li>
              <li>
                <span className="hl-doc hl-doc--round">
                  <Icon name="mail" size={26} strokeWidth={1.5} />
                </span>
                <span>
                  <strong>Email Support</strong>
                  <small>support@globiq.com</small>
                </span>
                <a href="mailto:support@globiq.com" className="hl-pillbtn">
                  Send Email <Icon name="arrowRight" size={16} strokeWidth={2.4} />
                </a>
              </li>
              <li>
                <span className="hl-doc hl-doc--round">
                  <Icon name="phone" size={26} strokeWidth={1.5} />
                </span>
                <span>
                  <strong>Call Us</strong>
                  <small>+20 50 123 4567</small>
                </span>
                <a href="tel:+20501234567" className="hl-pillbtn">
                  Call Now <Icon name="arrowRight" size={16} strokeWidth={2.4} />
                </a>
              </li>
              <li>
                <span className="hl-doc hl-doc--round">
                  <Icon name="calendar" size={26} strokeWidth={1.5} />
                </span>
                <span>
                  <strong>Book a Support Meeting</strong>
                  <small>Schedule a call with our experts.</small>
                </span>
                <Link to="/dashboard/help/contact" className="hl-pillbtn" title={SUPPORT_HOURS}>
                  Schedule <Icon name="arrowRight" size={16} strokeWidth={2.4} />
                </Link>
              </li>
            </ul>
          </WsPanel>

          <WsPanel
            icon="ticket"
            title="My Support Tickets"
            delay={0.42}
            action={
              <Link to="/dashboard/help/tickets" className="ws-more-link ws-more-link--inline">
                View All <Icon name="arrowRight" size={16} strokeWidth={2.4} />
              </Link>
            }
          >
            <div className="hl-counts">
              <span className="hl-count hl-tone--rose">
                <i>
                  <Icon name="ticket" size={26} strokeWidth={1.5} />
                </i>
                <b>2</b>
                <small>Open</small>
              </span>
              <span className="hl-count hl-tone--gold">
                <i>
                  <Icon name="hourglass" size={26} strokeWidth={1.5} />
                </i>
                <b>1</b>
                <small>In Progress</small>
              </span>
              <span className="hl-count hl-tone--green">
                <i>
                  <Icon name="check" size={28} strokeWidth={2} />
                </i>
                <b>5</b>
                <small>Resolved</small>
              </span>
            </div>
            <h4 className="hl-sub">Recent Tickets</h4>
            <ul className="hl-recent">
              {RECENT.map((ticket) => (
                <li key={ticket.id}>
                  <Link to="/dashboard/help/tickets">
                    <span className="hl-doc hl-doc--ticket">
                      <Icon name="ticket" size={18} strokeWidth={1.6} />
                    </span>
                    <span className="hl-recent__text">
                      <strong>{ticket.subject}</strong>
                      <small>
                        #{ticket.id} • <StatusPill status={ticket.status} />
                      </small>
                    </span>
                    <time>{ticket.when}</time>
                  </Link>
                </li>
              ))}
            </ul>
          </WsPanel>
        </div>
      </div>
    </>
  )
}
