import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'

import { AI_FINDINGS, CASE_DETAIL, CASE_DOCUMENTS, NEXT_ACTIONS, caseView, findCase } from './wsData.js'
import { CaseBar, CaseTabs, Pill, WsHead, WsPanel, caseTabs, downloadDemo } from './wsParts.jsx'

import './workspace.css'

function Pair({ label, children }) {
  return (
    <>
      <dt>{label}</dt>
      <dd>{children}</dd>
    </>
  )
}

// ------------------------------------------------------------
// Company Workspace -> Case Details (overview of one trade case)
// ------------------------------------------------------------
export default function CaseOverview() {
  const { id = 'TC-024' } = useParams()
  const navigate = useNavigate()
  const item = caseView(findCase(id))
  const [done, setDone] = useState(() => new Set())
  const shown = CASE_DOCUMENTS.slice(0, 3)

  const toggle = (index) =>
    setDone((set) => {
      const next = new Set(set)
      if (next.has(index)) next.delete(index)
      else next.add(index)
      return next
    })

  return (
    <>
      <WsHead
        crumbs={[
          ['Trade Cases', '/dashboard/workspace'],
          ['Case Details', ''],
        ]}
        kicker="Trade Case Details"
        titleA={item.headA}
        titleB={item.headB}
        text="Review case details, documents, analysis results, and required actions."
      />

      <div className="ws-body">

      <CaseBar item={item} updated="Today, 01:15 PM">
        <button type="button" className="sr-btn sr-btn--primary ws-btn-sm" onClick={() => navigate(`/dashboard/workspace/case/${item.id}/edit`)}>
          <Icon name="settings" size={18} strokeWidth={1.9} /> Manage Case
        </button>
        <Link to="/dashboard/workspace" className="sr-btn sr-btn--outline ws-btn-sm">
          <Icon name="eye" size={18} strokeWidth={1.9} /> View All Cases
        </Link>
      </CaseBar>

      <CaseTabs tabs={caseTabs(item.id)} end={[0]} />

      <div className="ws-grid ws-grid--overview">
        <div className="ws-col">
          <WsPanel icon="receipt" title="Case Summary" delay={0.2}>
            <dl className="ws-facts ws-facts--two">
              <Pair label="Case ID:">{item.id}</Pair>
              <Pair label="Destination:">{CASE_DETAIL.destination}</Pair>
              <Pair label="Trade Direction:">{item.flow}</Pair>
              <Pair label="Product:">{CASE_DETAIL.product}</Pair>
              <Pair label="Origin:">{CASE_DETAIL.origin}</Pair>
              <Pair label="Case Status:">
                <Pill tone="rose">{item.status}</Pill>
              </Pair>
              <Pair label="Created:">{CASE_DETAIL.created}</Pair>
              <Pair label="Assigned Owner:">{CASE_DETAIL.owner}</Pair>
            </dl>

            <h4 className="ws-sub">
              <Icon name="users" size={26} strokeWidth={1.7} /> Trade Parties
            </h4>
            <div className="ws-parties">
              <dl className="ws-facts">
                <Pair label="Exporter:">{CASE_DETAIL.exporter}</Pair>
                <Pair label="Role:">{CASE_DETAIL.exporterRole}</Pair>
              </dl>
              <dl className="ws-facts">
                <Pair label="Importer:">{CASE_DETAIL.importer}</Pair>
                <Pair label="Role:">{CASE_DETAIL.importerRole}</Pair>
              </dl>
            </div>
            <Link to="/dashboard/search/company" className="ws-more-link">
              View Party Details <Icon name="arrowRight" size={16} strokeWidth={2.2} />
            </Link>
          </WsPanel>

          <WsPanel icon="fileText" title="Case Documents" delay={0.26}>
            <div className="ws-table-wrap" role="region" aria-label="Case documents overview, scroll horizontally to view all columns" tabIndex={0}>
          <table className="ws-table ws-table--mini">
              <thead>
                <tr>
                  <th>Document Name</th>
                  <th>File Name</th>
                  <th>Processing Status</th>
                  <th>Review Status</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {shown.map((doc) => (
                  <tr key={doc.file}>
                    <td>
                      <span className="ws-id ws-id--plain">
                        <Icon name="fileText" size={20} strokeWidth={1.6} />
                        {doc.name}
                      </span>
                    </td>
                    <td>{doc.file}</td>
                    <td>
                      <Pill>{doc.processing}</Pill>
                    </td>
                    <td>
                      <Pill>{doc.review}</Pill>
                    </td>
                    <td>
                      <span className="ws-icons">
                        <Link to={`/dashboard/workspace/case/${item.id}/documents`} aria-label={`View ${doc.name}`}>
                          <Icon name="eye" size={20} strokeWidth={1.7} />
                        </Link>
                        <button type="button" aria-label={`Download ${doc.name}`} onClick={() => downloadDemo(doc.file)}>
                          <Icon name="download" size={20} strokeWidth={1.7} />
                        </button>
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          </WsPanel>
        </div>

        <div className="ws-col">
          <WsPanel
            icon="sparkle"
            title="AI Analysis & Findings"
            delay={0.22}
            action={
              <Link to="/dashboard/documents/validation" className="ws-more-link ws-more-link--inline">
                View Full Analysis <Icon name="arrowRight" size={16} strokeWidth={2.2} />
              </Link>
            }
          >
            <div className="ws-analysis">
              <span className="ws-ring" role="img" aria-label="2 of 3 documents analyzed">
                <svg viewBox="0 0 120 120">
                  <circle cx="60" cy="60" r="50" fill="none" stroke="#d9d4cd" strokeWidth="13" />
                  <circle cx="60" cy="60" r="50" fill="none" stroke="#3d6119" strokeWidth="13" strokeLinecap="round" strokeDasharray="209 314" transform="rotate(-90 60 60)" className="ws-ring__arc" />
                </svg>
                <span>
                  <strong>
                    2<small> / 3</small>
                  </strong>
                  <em>
                    Documents
                    <br />
                    Analyzed
                  </em>
                </span>
              </span>
              <ul className="ws-findings">
                {AI_FINDINGS.map((f) => (
                  <li key={f.label}>
                    <span className={`ws-dot ws-dot--${f.tone}`}>
                      <Icon name={f.tone === 'ok' ? 'check' : f.tone === 'warn' ? 'alert' : 'clock'} size={16} strokeWidth={2.6} />
                    </span>
                    <b>{f.label}</b>
                    {f.tone === 'warn' ? <Pill tone="rose">{f.value}</Pill> : <span>{f.value}</span>}
                  </li>
                ))}
              </ul>
            </div>
          </WsPanel>

          <section className="db-card ws-issue" style={{ '--d': '0.28s' }}>
            <Icon name="alert" size={32} strokeWidth={1.8} />
            <div>
              <h3>Key Issue – Quantity Discrepancy</h3>
              <p>Mismatch between Commercial Invoice (100 cartons) and Packing List (110 cartons).</p>
            </div>
            <Link to="/dashboard/documents/validation" className="sr-btn sr-btn--outline ws-btn-sm">
              Review Issue <Icon name="arrowRight" size={16} strokeWidth={2.2} />
            </Link>
          </section>

          <WsPanel icon="listCheck" title="Next Actions" delay={0.34}>
            <ul className="ws-actions-list">
              {NEXT_ACTIONS.map((action, index) => (
                <li key={action.text} className={done.has(index) ? 'is-done' : ''}>
                  <label className="ws-tick ws-tick--big">
                    <input type="checkbox" checked={done.has(index)} onChange={() => toggle(index)} />
                    <span aria-hidden="true">
                      <Icon name="check" size={15} strokeWidth={3.2} />
                    </span>
                    {action.text}
                  </label>
                  {action.tag && <Pill tone="rose">{action.tag}</Pill>}
                </li>
              ))}
            </ul>
          </WsPanel>
        </div>
      </div>
      </div>
    </>
  )
}
