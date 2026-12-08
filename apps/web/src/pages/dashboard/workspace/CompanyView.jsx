import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import Flag from '../../../components/common/Flag.jsx'
import Icon from '../../../components/common/Icon.jsx'

import { COMPANY, COMPANY_DOCS } from './wsData.js'
import { Pill, WsHead, WsPanel } from './wsParts.jsx'

import './workspace.css'

function Pair({ label, children, link }) {
  return (
    <>
      <dt>{label}</dt>
      <dd>{link ? <a href={`https://${children}`} target="_blank" rel="noreferrer">{children}</a> : children}</dd>
    </>
  )
}

// ------------------------------------------------------------
// Company Workspace -> Company Profile (read-only view)
// ------------------------------------------------------------
export default function CompanyView() {
  const navigate = useNavigate()
  const [role, setRole] = useState('Exporter')
  const [markets, setMarkets] = useState('Export Markets')
  const list = markets === 'Export Markets' ? COMPANY.exportMarkets : COMPANY.importMarkets

  return (
    <>
      <WsHead kicker="Your Company Workspace" titleA="Company" titleB="Profile" text="Manage your business identity, trade activities, and company information." />

      <div className="ws-body">

      <section className="db-card ws-company" style={{ '--d': '0.1s' }}>
        <span className="ws-company__logo">
          <img src="/img/profile-logo.png" alt="" draggable="false" />
        </span>
        <div className="ws-company__text">
          <h3>{COMPANY.name}</h3>
          <p className="ws-meta">
            <span>
              <Icon name="pin" size={20} strokeWidth={1.8} className="db-text--maroon" /> {COMPANY.city}, {COMPANY.country}
            </span>
            <span>
              <Icon name="briefcase" size={20} strokeWidth={1.8} className="db-text--maroon" /> {COMPANY.type}
            </span>
            <span>
              <Icon name="leaf" size={20} strokeWidth={1.8} className="db-text--green" /> {COMPANY.sector}
            </span>
          </p>
          <p className="ws-completion">
            Profile Completion: <b>{COMPANY.completion}%</b>
            <span className="ws-bar">
              <i style={{ width: `${COMPANY.completion}%` }} />
            </span>
          </p>
          <small>Complete your company information.</small>
        </div>
        <div className="ws-company__buttons">
          <button type="button" className="sr-btn sr-btn--primary ws-btn-lg" onClick={() => navigate('/dashboard/workspace/company/edit')}>
            <Icon name="pen" size={20} strokeWidth={1.9} /> Edit Company Profile
          </button>
          <Link to="/dashboard/search/company" className="sr-btn sr-btn--light ws-btn-lg ws-btn-view">
            <Icon name="eye" size={20} strokeWidth={1.8} /> View Public Profile
          </Link>
        </div>
      </section>

      <div className="ws-grid ws-grid--company">
        <div className="ws-col">
          <WsPanel
            icon="building"
            title="Company Information"
            delay={0.16}
            action={
              <Link to="/dashboard/workspace/company/edit" className="ws-more-link ws-more-link--inline">
                Edit Information <Icon name="arrowRight" size={16} strokeWidth={2.4} />
              </Link>
            }
          >
            <dl className="ws-facts ws-facts--two ws-facts--tight">
              <Pair label="Legal Business Name:">{COMPANY.name}</Pair>
              <Pair label="City:">{COMPANY.city}</Pair>
              <Pair label="Display Name:">{COMPANY.display}</Pair>
              <Pair label="Business Type:">{COMPANY.businessType}</Pair>
              <Pair label="Country:">{COMPANY.country}</Pair>
              <Pair label="Year Established:">{COMPANY.year}</Pair>
            </dl>
            <p className="ws-inline">
              <span>
                <Icon name="globe" size={22} strokeWidth={1.6} /> Website: <a href={`https://${COMPANY.website}`} target="_blank" rel="noreferrer">{COMPANY.website}</a>
              </span>
              <span>
                <Icon name="shield" size={22} strokeWidth={1.6} /> Registration Details: Not provided
              </span>
            </p>
          </WsPanel>

          <WsPanel icon="boxes" title="Products & Industries" delay={0.22}>
            <div className="ws-chips">
              {COMPANY.products.map((p) => (
                <span key={p} className="ws-chip">
                  {p}
                </span>
              ))}
              <i className="ws-chips__rule" />
              <span className="ws-chip ws-chip--green">
                <Icon name="leaf" size={18} strokeWidth={1.8} /> Fresh Produce &amp; Agriculture
              </span>
            </div>
          </WsPanel>

          <WsPanel icon="fileText" title="Company Documents" delay={0.28}>
            <ul className="ws-docs-list">
              {COMPANY_DOCS.map((doc) => (
                <li key={doc.name}>
                  <Icon name="fileText" size={22} strokeWidth={1.6} className="db-text--maroon" />
                  <span>{doc.name}</span>
                  <Pill tone={doc.status === 'Under Review' ? 'gold' : 'green'} icon={doc.status === 'Under Review' ? 'clock' : 'check'}>
                    {doc.status}
                  </Pill>
                </li>
              ))}
            </ul>
          </WsPanel>
        </div>

        <div className="ws-col">
          <WsPanel
            icon="briefcase"
            title="Business Activities"
            delay={0.18}
            action={
              <span className="ws-radios" role="radiogroup" aria-label="Business role">
                {['Importer', 'Exporter', 'Both'].map((r) => (
                  <button key={r} type="button" role="radio" aria-checked={role === r} className={role === r ? 'is-on' : ''} onClick={() => setRole(r)}>
                    <i /> {r}
                  </button>
                ))}
              </span>
            }
          >
            <dl className="ws-facts ws-facts--lines">
              <Pair label="Primary Sector:">{COMPANY.primarySector}</Pair>
              <Pair label="Main Products:">{COMPANY.products.join(', ').replace('Table Grapes', 'Grapes').replace('Fresh Oranges', 'Fresh Oranges')}</Pair>
              <Pair label="Trade Focus:">{COMPANY.focus}</Pair>
            </dl>
          </WsPanel>

          <WsPanel
            icon="globe"
            title="Trade Markets"
            delay={0.24}
            action={
              <label className="ws-mini ws-mini--green">
                {markets}
                <Icon name="chevronDown" size={16} strokeWidth={2.4} />
                <StyledSelect value={markets} onChange={(event) => setMarkets(event.target.value)} aria-label="Markets">
                  <option>Export Markets</option>
                  <option>Import Markets</option>
                </StyledSelect>
              </label>
            }
          >
            <ul className="ws-markets">
              {list.map(([code, label]) => (
                <li key={label}>
                  <Icon name="globe" size={28} strokeWidth={1.4} />
                  <Flag code={code} />
                  {label}
                </li>
              ))}
            </ul>
            <p className="ws-foot-note">Demo selections for illustration purposes only.</p>
          </WsPanel>

          <WsPanel
            icon="mail"
            title="Contact Information"
            delay={0.3}
            action={
              <Link to="/dashboard/workspace/company/edit" className="ws-more-link ws-more-link--inline">
                Edit Contact Details <Icon name="arrowRight" size={16} strokeWidth={2.4} />
              </Link>
            }
          >
            <dl className="ws-facts ws-facts--contact">
              <Pair label="Business Email:">{COMPANY.email}</Pair>
              <Pair label="Phone:">{COMPANY.phone}</Pair>
              <Pair label="Website:">{COMPANY.website}</Pair>
              <Pair label="Office Location:">{COMPANY.city}, {COMPANY.country}</Pair>
            </dl>
          </WsPanel>
        </div>
      </div>
      </div>
    </>
  )
}
