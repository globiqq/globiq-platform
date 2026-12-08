import { useEffect, useMemo, useRef, useState } from 'react'
import { Link } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { MiniSelect, PageHead, Panel, Status } from '../parts.jsx'

import { BATCH_STEPS, GUIDELINES, PROCESS_STEPS, QUEUE } from './docData.js'

import './documents.css'

const ACCEPT = '.pdf,.jpg,.jpeg,.png,.tif,.tiff'
const MAX_MB = 25

function sizeText(bytes) {
  return bytes > 1024 * 1024 ? `${(bytes / 1024 / 1024).toFixed(1)} MB` : `${Math.max(1, Math.round(bytes / 1024))} KB`
}

// Guess the document type from the file name (the Backend does this properly)
function guessType(name) {
  const n = name.toLowerCase()
  if (/inv/.test(n)) return 'Invoice'
  if (/pl|packing/.test(n)) return 'Packing List'
  if (/po|order/.test(n)) return 'Purchase Order'
  if (/lc|credit/.test(n)) return 'Letter of Credit'
  if (/receipt|rc/.test(n)) return 'Receipt'
  return 'Document'
}

// ------------------------------------------------------------
// Document Agent -> Processing
// Upload (choose or drag files) -> the files join the queue and are
// "processed" (simulated until the Backend exists).
// ------------------------------------------------------------
export default function DocProcessing() {
  const [queue, setQueue] = useState(QUEUE)
  const [dragging, setDragging] = useState(false)
  const [message, setMessage] = useState('')
  const [statusFilter, setStatusFilter] = useState('All Statuses')
  const [period, setPeriod] = useState('This Week')
  const [batch, setBatch] = useState(87)
  const input = useRef(null)

  // the running batch and the uploaded files move forward a little every moment
  useEffect(() => {
    const timer = window.setInterval(() => {
      setBatch((value) => (value >= 99 ? 99 : value + 1))
      setQueue((list) =>
        list.map((item) => {
          if (!item.live) return item
          const progress = Math.min(100, item.progress + 9 + Math.round(Math.random() * 8))
          const status = progress >= 100 ? 'Completed' : progress > 45 ? 'Analyzing' : 'Processing'
          return { ...item, progress, status, live: progress < 100 }
        }),
      )
    }, 900)
    return () => window.clearInterval(timer)
  }, [])

  const addFiles = (files) => {
    const list = [...files]
    const ok = list.filter((file) => file.size <= MAX_MB * 1024 * 1024)
    const tooBig = list.length - ok.length

    if (ok.length) {
      setQueue((current) => [
        ...ok.map((file, i) => ({
          id: Date.now() + i,
          name: file.name,
          meta: `1 file • ${sizeText(file.size)}`,
          types: [guessType(file.name)],
          at: 'Just now',
          status: 'Processing',
          progress: 4,
          live: true,
        })),
        ...current,
      ])
    }

    setMessage(
      `${ok.length} file${ok.length === 1 ? '' : 's'} added to the processing queue.` +
        (tooBig ? ` ${tooBig} file${tooBig === 1 ? ' is' : 's are'} larger than ${MAX_MB} MB and ${tooBig === 1 ? 'was' : 'were'} skipped.` : ''),
    )
  }

  const shown = useMemo(() => queue.filter((item) => statusFilter === 'All Statuses' || item.status === statusFilter), [queue, statusFilter])

  return (
    <>
      <PageHead titleA="Document" titleB="Processing" text="Upload, analyze, and validate your trade documents with AI." />

      <ol className="db-card dc-steps" style={{ '--d': '0.1s' }}>
        {PROCESS_STEPS.map((step, index) => (
          <li key={step.title} className={index === 0 ? 'is-current' : ''}>
            <span className="dc-steps__icon">
              <Icon name={step.icon} size={26} strokeWidth={1.7} />
            </span>
            <span>
              <strong>{step.title}</strong>
              <small>{step.text}</small>
            </span>
            {index < PROCESS_STEPS.length - 1 && <Icon name="chevronDown" size={22} className="dc-steps__arrow" />}
          </li>
        ))}
      </ol>

      <div className="dc-grid dc-grid--processing">
        <div className="dc-col">
          <section className="db-card dc-upload" style={{ '--d': '0.2s' }}>
            <div
              className={`dc-drop${dragging ? ' is-over' : ''}`}
              onDragOver={(event) => {
                event.preventDefault()
                setDragging(true)
              }}
              onDragLeave={() => setDragging(false)}
              onDrop={(event) => {
                event.preventDefault()
                setDragging(false)
                addFiles(event.dataTransfer.files)
              }}
            >
              <Icon name="cloudUpload" size={50} strokeWidth={1.4} className="dc-drop__icon" />
              <strong>Drag &amp; drop your documents here</strong>
              <span>or</span>
              <button type="button" className="sr-btn sr-btn--primary" onClick={() => input.current?.click()}>
                <Icon name="upload" size={18} /> Choose Files
              </button>
              <input
                ref={input}
                type="file"
                multiple
                accept={ACCEPT}
                hidden
                onChange={(event) => {
                  addFiles(event.target.files)
                  event.target.value = ''
                }}
              />
              <small>
                Supported formats: PDF, JPG, PNG, TIFF <i /> Max size: {MAX_MB} MB per file
              </small>
            </div>

            <div className="dc-guide">
              <h3>
                <Icon name="info" size={22} strokeWidth={1.8} /> Upload Guidelines
              </h3>
              <ul>
                {GUIDELINES.map((text) => (
                  <li key={text}>
                    <Icon name="check" size={16} strokeWidth={2.6} />
                    {text}
                  </li>
                ))}
              </ul>
            </div>
          </section>

          {message && (
            <p className="dc-message" role="status">
              <Icon name="checkCircle" size={18} /> {message}
            </p>
          )}

          <Panel
            icon="layers"
            title={
              <>
                Processing Queue <span className="dc-count">{shown.length} Documents</span>
              </>
            }
            delay={0.3}
            action={
              <div className="dc-actions-row">
                <MiniSelect label="Status" value={statusFilter} onChange={setStatusFilter} options={['All Statuses', 'Processing', 'Analyzing', 'Pending', 'Completed']} />
                <MiniSelect label="Period" value={period} onChange={setPeriod} options={['This Week', 'Today', 'This Month']} />
              </div>
            }
          >
            <div className="dc-table-wrap" role="region" aria-label="Processing queue, scroll horizontally to view all columns" tabIndex={0}>
              <table className="dc-table">
                <thead>
                  <tr>
                    <th aria-label="Select" />
                    <th>#</th>
                    <th>Document Set</th>
                    <th>Document Type</th>
                    <th>Uploaded At</th>
                    <th>Status</th>
                    <th>Progress</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {shown.map((item, index) => (
                    <tr key={item.id} className="dc-row">
                      <td>
                        <label className="dc-check">
                          <input type="checkbox" />
                          <span className="db-check db-check--sm" aria-hidden="true">
                            <Icon name="check" size={11} strokeWidth={3.2} />
                          </span>
                          <span className="sr-only">Select {item.name}</span>
                        </label>
                      </td>
                      <td>{index + 1}</td>
                      <td>
                        <span className="dc-file">
                          <Icon name="fileText" size={24} strokeWidth={1.6} className="db-text--green" />
                          <span>
                            <strong>{item.name}</strong>
                            <small>{item.meta}</small>
                          </span>
                        </span>
                      </td>
                      <td>
                        <span className="sr-tags">
                          {item.types.map((type) => (
                            <span key={type} className="sr-tag sr-tag--gold">
                              {type}
                            </span>
                          ))}
                        </span>
                      </td>
                      <td className="dc-muted dc-nowrap">{item.at}</td>
                      <td>
                        <Status>{item.status}</Status>
                      </td>
                      <td>
                        <span className="dc-progress">
                          <b>{item.progress}%</b>
                          <i>
                            <em style={{ width: `${item.progress}%` }} />
                          </i>
                        </span>
                      </td>
                      <td>
                        <span className="dc-icons">
                          <Link to="/dashboard/documents/validation" aria-label={`View ${item.name}`}>
                            <Icon name="eye" size={20} />
                          </Link>
                          <button type="button" aria-label="More actions">
                            <Icon name="dots" size={20} />
                          </button>
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Panel>
        </div>

        <div className="db-stack">
          <Panel icon="cpu" title="AI Processing Status" delay={0.26}>
            <div className="dc-batch">
              <strong>{batch}%</strong>
              <span>Processing Batch (4 files)</span>
              <span className="dc-spinner" aria-hidden="true" />
            </div>
            <span className="dc-bar">
              <em style={{ width: `${batch}%` }} />
            </span>
            <ul className="dc-batch__steps">
              {BATCH_STEPS.map((step, index) => {
                const state = index < 3 ? 'done' : index === 3 ? 'active' : 'todo'
                return (
                  <li key={step.label} className={`is-${state}`}>
                    <span className="dc-batch__dot">{state === 'done' && <Icon name="check" size={12} strokeWidth={3.4} />}</span>
                    {step.label}
                    {step.value && <b>{step.value}</b>}
                    {state === 'active' && <span className="dc-spinner dc-spinner--sm" aria-hidden="true" />}
                  </li>
                )
              })}
            </ul>
          </Panel>

          <section className="db-card dc-review-card" style={{ '--d': '0.34s' }}>
            <h3>
              <span className="dc-review-card__icon">
                <Icon name="user" size={22} strokeWidth={1.8} />
              </span>
              Human Review Required
            </h3>
            <p>
              AI has detected <b>2 items</b> that need human verification before final approval.
            </p>
            <Link to="/dashboard/documents/validation" className="sr-btn sr-btn--primary">
              Go to Review <Icon name="arrowRight" size={18} strokeWidth={2.2} />
            </Link>
          </section>
        </div>
      </div>
    </>
  )
}
