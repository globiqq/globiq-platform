import { useState } from 'react'
import { Link } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { Donut } from '../Charts.jsx'
import { PageHead, Panel } from '../parts.jsx'

import { CASE, CASE_DOCS, CHECKS, COMPARISON, CONFIDENCE, EXTRACTED, FINDINGS, SUMMARY } from './docData.js'

import './documents.css'
import './review/review.css'

const DECISIONS = {
  approve: { label: 'Approved', tone: 'green', text: 'Documents approved. The trade case can move to the next stage.' },
  clarify: { label: 'Clarification Requested', tone: 'gold', text: 'A clarification request was sent to the supplier.' },
  reject: { label: 'Rejected', tone: 'maroon', text: 'Documents rejected. The supplier will be asked to resubmit.' },
}

// ------------------------------------------------------------
// Document Agent -> Validation Results (one trade case)
// ------------------------------------------------------------
export default function DocValidation() {
  const [active, setActive] = useState(0)
  const [decision, setDecision] = useState(null)
  const [noteOpen, setNoteOpen] = useState(false)
  const [note, setNote] = useState('')
  const [notes, setNotes] = useState([])

  const status = decision ? DECISIONS[decision] : { label: 'Needs Review', tone: 'gold' }

  return (
    <>
      <PageHead titleA="Validation" titleB="Results" text="AI validation and cross-document comparison results." />

      <div className="rv-banner" role="note">
        <strong>Sample data.</strong> The values and the decision buttons on this page are a design sample. They are not read from the Backend and
        nothing you click here is recorded. For real Backend review data, open the <Link to="/dashboard/documents/review">Review Workspace</Link>.
      </div>

      <div className="db-card dc-case" style={{ '--d': '0.1s' }}>
        <Link to="/dashboard/documents/processing" className="dc-case__back" aria-label="Back to processing">
          <Icon name="arrowLeft" size={20} />
        </Link>
        <span className="dc-case__item dc-case__item--main">
          <Icon name="briefcase" size={22} /> Trade Case: <b>{CASE.id}</b>
        </span>
        <span className="dc-case__item">
          <Icon name="cube" size={22} /> Shipment #: {CASE.shipment}
        </span>
        <span className="dc-case__item">
          <Icon name="fileText" size={22} /> Documents: {CASE.documents}
        </span>
        <span className="dc-case__item">
          <Icon name="calendar" size={22} /> Processed: {CASE.processed}
        </span>
        <span className={`dc-case__status db-status db-status--${status.tone}`}>
          <Icon name={decision === 'approve' ? 'checkCircle' : decision === 'reject' ? 'xCircle' : 'alert'} size={18} /> {status.label}
        </span>
      </div>

      <div className="dc-docs">
        {CASE_DOCS.map((doc, index) => (
          <button key={doc.file} type="button" className={`db-card dc-doc${active === index ? ' is-active' : ''}`} onClick={() => setActive(index)} style={{ '--d': `${0.15 + index * 0.05}s` }}>
            <Icon name="documentCheck" size={30} strokeWidth={1.6} className="db-text--green" />
            <span>
              <strong>{doc.title}</strong>
              <small>{doc.file}</small>
            </span>
            <em className="db-status db-status--green">Processed</em>
          </button>
        ))}
        <Link to="/dashboard/documents/processing" className="db-card dc-doc dc-doc--add" style={{ '--d': '0.25s' }}>
          <Icon name="plus" size={22} strokeWidth={2} /> Add Document
        </Link>
      </div>

      <div className="dc-grid dc-grid--validation">
        <Panel icon="shieldCheck" title="Validation Summary" className="dc-v-summary" delay={0.28}>
          <div className="dc-summary">
            <Donut
              data={{ total: `${SUMMARY.score}%`, label: 'Validation Score', parts: [{ label: 'Score', value: SUMMARY.score, color: '#4d7326' }, { label: 'Rest', value: 100 - SUMMARY.score, color: '#efe9e2' }] }}
              size={150}
              thickness={16}
            />
            <div className="dc-summary__side">
              <ul>
                <li>
                  <Icon name="checkCircle" size={20} className="db-text--green" /> Passed Checks <b>{SUMMARY.passed}</b>
                </li>
                <li>
                  <Icon name="alert" size={20} className="dc-gold" /> Warnings <b>{SUMMARY.warnings}</b>
                </li>
                <li>
                  <Icon name="xCircle" size={20} className="db-text--maroon" /> Errors <b>{SUMMARY.errors}</b>
                </li>
              </ul>
              <p>Overall Status</p>
              <span className={`dc-overall db-status--${status.tone}`}>
                <Icon name={decision === 'approve' ? 'checkCircle' : decision === 'reject' ? 'xCircle' : 'alert'} size={22} /> {status.label}
              </span>
            </div>
          </div>
        </Panel>

        <Panel icon="swap" title="Document Comparison" className="dc-v-compare" delay={0.34}>
          <div className="dc-table-wrap" role="region" aria-label="Document comparison, scroll horizontally to view all columns" tabIndex={0}>
          <table className="dc-table dc-table--compact">
            <thead>
              <tr>
                <th>Field</th>
                <th>Commercial Invoice</th>
                <th>Packing List</th>
                <th>Result</th>
              </tr>
            </thead>
            <tbody>
              {COMPARISON.map(([field, a, b, match]) => (
                <tr key={field}>
                  <td>{field}</td>
                  <td>{a}</td>
                  <td>{match ? b : <mark className="dc-mismatch">{b}</mark>}</td>
                  <td>
                    <span className={`dc-result dc-result--${match ? 'ok' : 'bad'}`}>
                      <Icon name={match ? 'checkCircle' : 'xCircle'} size={16} strokeWidth={2} />
                      {match ? 'Match' : 'Mismatch'}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          </div>
        </Panel>

        <div className="db-stack dc-v-side">
          <Panel icon="layers" title="AI Extraction & Confidence" delay={0.38}>
            <ul className="dc-confidence">
              {CONFIDENCE.map(([label, value], index) => (
                <li key={label}>
                  <span>{label}</span>
                  <i>
                    <em style={{ width: `${value}%`, '--d': `${0.6 + index * 0.15}s` }} />
                  </i>
                  <b>{value}%</b>
                </li>
              ))}
            </ul>
          </Panel>

          <Panel icon="shieldCheck" title="Applicable Checks" delay={0.42}>
            <ul className="dc-checks">
              {CHECKS.map((check) => (
                <li key={check}>
                  <Icon name="checkSquare" size={18} strokeWidth={1.8} className="db-text--green" />
                  {check}
                  <span className="sr-tick">
                    <Icon name="check" size={12} strokeWidth={3.4} />
                  </span>
                </li>
              ))}
            </ul>
          </Panel>
        </div>

        <Panel icon="search" title="Key Findings" className="dc-v-findings" delay={0.44}>
          <ul className="dc-findings">
            {FINDINGS.map((item) => (
              <li key={item.title} className={`is-${item.level}`}>
                <Icon name={item.level === 'error' ? 'xCircle' : 'alert'} size={26} strokeWidth={1.9} />
                <span>
                  <strong>{item.title}</strong>
                  <small>{item.text}</small>
                </span>
                <em className={`db-status db-status--${item.level === 'error' ? 'maroon' : 'gold'}`}>{item.level === 'error' ? 'Error' : 'Warning'}</em>
              </li>
            ))}
          </ul>
        </Panel>

        <Panel icon="list" title="Extracted Fields (All)" className="dc-v-fields" delay={0.48}>
          <div className="dc-scroll" role="region" aria-label="Extracted fields, scroll to view all fields and columns" tabIndex={0}>
            <table className="dc-table dc-table--compact">
              <thead>
                <tr>
                  <th>Field</th>
                  <th>Extracted Value</th>
                  <th>Source</th>
                  <th>Confidence</th>
                </tr>
              </thead>
              <tbody>
                {EXTRACTED.map(([field, value, source, conf]) => (
                  <tr key={field}>
                    <td>{field}</td>
                    <td>{value}</td>
                    <td>{source}</td>
                    <td>
                      <span className="db-status db-status--green">{conf}%</span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Panel>

        <Panel icon="user" title="Human Review" className="dc-v-human" delay={0.52}>
          <div className="dc-human-actions">
            <button type="button" className="sr-btn sr-btn--primary" onClick={() => setDecision('approve')}>
              <Icon name="check" size={18} strokeWidth={2.6} /> Approve Documents
            </button>
            <button type="button" className="sr-btn sr-btn--outline" onClick={() => setDecision('clarify')}>
              <Icon name="pen" size={18} /> Request Clarification
            </button>
            <button type="button" className="sr-btn sr-btn--outline" onClick={() => setDecision('reject')}>
              <Icon name="x" size={18} /> Reject
            </button>
            <button type="button" className="sr-btn sr-btn--outline" onClick={() => setNoteOpen((v) => !v)}>
              <Icon name="comment" size={18} /> Add Review Note
            </button>
          </div>

          {decision && (
            <p className={`dc-decision db-status--${DECISIONS[decision].tone}`} role="status">
              {DECISIONS[decision].text}
              <button type="button" onClick={() => setDecision(null)}>
                Undo
              </button>
            </p>
          )}

          {noteOpen && (
            <form
              className="dc-note"
              onSubmit={(event) => {
                event.preventDefault()
                if (!note.trim()) return
                setNotes((list) => [note.trim(), ...list])
                setNote('')
                setNoteOpen(false)
              }}
            >
              <textarea value={note} onChange={(event) => setNote(event.target.value)} placeholder="Write a note for the review history..." rows={3} />
              <button type="submit" className="sr-btn sr-btn--primary sr-btn--sm">
                Save Note
              </button>
            </form>
          )}

          {notes.length > 0 && (
            <ul className="dc-notes">
              {notes.map((text, index) => (
                <li key={index}>
                  <Icon name="comment" size={16} /> {text}
                </li>
              ))}
            </ul>
          )}
        </Panel>
      </div>
    </>
  )
}
