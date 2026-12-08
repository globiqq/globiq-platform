import { useRef, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { Donut } from '../Charts.jsx'

import { CASE_DOCUMENTS, caseView, findCase } from './wsData.js'
import { CaseBar, CaseTabs, Pill, Toast, WsHead, WsPanel, caseTabs, downloadDemo } from './wsParts.jsx'

import './workspace.css'

const SUMMARY = [
  ['Verified Documents', 1, 'ok', 'check'],
  ['Pending Review', 1, 'wait', 'clock'],
  ['Processing', 1, 'load', 'loader'],
  ['Not Submitted', 3, 'bad', 'info'],
]

// ------------------------------------------------------------
// Company Workspace -> Case Details -> Documents
// ------------------------------------------------------------
export default function CaseDocuments() {
  const { id = 'TC-024' } = useParams()
  const navigate = useNavigate()
  const item = caseView(findCase(id))
  const inputRef = useRef(null)
  const uploadFor = useRef(null)
  const [docs, setDocs] = useState(CASE_DOCUMENTS)
  const [menu, setMenu] = useState(null)
  const [toast, setToast] = useState('')

  const upload = (file) => {
    if (!file) return
    const target = uploadFor.current
    setDocs((list) =>
      target === null
        ? [...list, { name: file.name.replace(/\.[^.]+$/, ''), file: file.name, processing: 'Processing', review: 'Not Available' }]
        : list.map((doc, index) => (index === target ? { ...doc, file: file.name, processing: 'Processing', review: 'Not Available' } : doc)),
    )
    setToast(`${file.name} uploaded.`)
  }
  const pick = (index) => {
    uploadFor.current = index
    inputRef.current?.click()
  }

  return (
    <>
      <WsHead
        crumbs={[
          ['Trade Cases', '/dashboard/workspace'],
          ['Case Details', `/dashboard/workspace/case/${item.id}`],
          ['Documents', ''],
        ]}
        badge="file"
        titleA="Case Details –"
        titleB={item.id}
        text={`${item.title} (${item.route})`}
      />

      <div className="ws-body">

      <CaseBar item={item} pin updated="Today, 10:24 AM">
        <button type="button" className="sr-btn sr-btn--outline ws-btn-sm" onClick={() => navigate(`/dashboard/workspace/case/${item.id}/edit`)}>
          <Icon name="pen" size={18} strokeWidth={1.9} /> Manage Case
        </button>
      </CaseBar>

      <CaseTabs tabs={caseTabs(item.id, docs.length, 'short')} end={[0]} />

      <div className="ws-grid ws-grid--docs">
        <WsPanel
          icon="fileText"
          title="Trade Documents"
          sub="Required documents for this trade case and their current status."
          delay={0.2}
          action={
            <button type="button" className="sr-btn sr-btn--outline-green ws-btn-sm" onClick={() => pick(null)}>
              <Icon name="plus" size={18} strokeWidth={2.2} /> Upload Document
            </button>
          }
        >
          <div className="ws-table-wrap" role="region" aria-label="Case documents, scroll horizontally to view all columns" tabIndex={0}>
          <table className="ws-table ws-table--docs">
            <thead>
              <tr>
                <th>#</th>
                <th>Document Name</th>
                <th>File Name</th>
                <th>Processing Status</th>
                <th>Review Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {docs.map((doc, index) => {
                const missing = doc.review === 'Not Submitted'
                return (
                  <tr key={`${doc.file}-${index}`}>
                    <td className="ws-num">{index + 1}</td>
                    <td>
                      <span className="ws-id ws-id--plain">
                        <Icon name="fileText" size={22} strokeWidth={1.6} />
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
                        {missing ? (
                          <button type="button" aria-label={`Upload ${doc.name}`} onClick={() => pick(index)}>
                            <Icon name="upload" size={20} strokeWidth={1.8} />
                          </button>
                        ) : (
                          <>
                            <button type="button" aria-label={`View ${doc.name}`} onClick={() => setToast(`${doc.name}: ${doc.processing}, ${doc.review}.`)}>
                              <Icon name="eye" size={20} strokeWidth={1.7} />
                            </button>
                            <button type="button" aria-label={`Download ${doc.name}`} onClick={() => downloadDemo(doc.file)}>
                              <Icon name="download" size={20} strokeWidth={1.7} />
                            </button>
                          </>
                        )}
                        <span className="ws-menu">
                          <button type="button" aria-label={`More for ${doc.name}`} aria-expanded={menu === index} onClick={() => setMenu(menu === index ? null : index)}>
                            <Icon name="dots" size={20} />
                          </button>
                          {menu === index && (
                            <ul className="db-pop ws-menu__pop">
                              <li>
                                <button type="button" onClick={() => (setMenu(null), pick(index))}>
                                  Replace file
                                </button>
                              </li>
                              <li>
                                <button
                                  type="button"
                                  onClick={() => {
                                    setDocs((list) => list.filter((_, i) => i !== index))
                                    setMenu(null)
                                  }}
                                >
                                  Remove
                                </button>
                              </li>
                            </ul>
                          )}
                        </span>
                      </span>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
          </div>
          <input ref={inputRef} type="file" hidden accept=".pdf,.jpg,.jpeg,.png" onChange={(event) => (upload(event.target.files[0]), (event.target.value = ''))} />
        </WsPanel>

        <div className="ws-col">
          <WsPanel icon="sparkle" title="Document Agent Findings" delay={0.24}>
            <div className="ws-finding-box">
              <Icon name="alert" size={30} strokeWidth={1.9} />
              <div>
                <strong>Review Quantity Discrepancy</strong>
                <small>Related Commercial Invoice / Packing List</small>
                <small>Issue: 100 Cartons vs 110 Cartons</small>
              </div>
              <Link to="/dashboard/documents/validation" className="sr-btn sr-btn--outline ws-btn-xs">
                Review Issue <Icon name="arrowRight" size={14} strokeWidth={2.4} />
              </Link>
            </div>
          </WsPanel>

          <WsPanel icon="clipboardCheck" title="Document Status Summary" delay={0.3}>
            <div className="ws-summary">
              <ul>
                {SUMMARY.map(([label, value, tone, icon]) => (
                  <li key={label}>
                    <span className={`ws-dot ws-dot--${tone}`}>
                      <Icon name={icon} size={16} strokeWidth={2.6} />
                    </span>
                    {label}
                    <b>{value}</b>
                  </li>
                ))}
              </ul>
              <Donut
                size={150}
                thickness={20}
                data={{
                  total: String(docs.length),
                  label: 'Documents',
                  parts: [
                    { label: 'Verified', value: 1, color: '#4d7326' },
                    { label: 'Pending', value: 1, color: '#f2b01e' },
                    { label: 'Processing', value: 1, color: '#c9c5c0' },
                    { label: 'Not submitted', value: 3, color: '#d9444f' },
                  ],
                }}
              />
            </div>
            <Link to="/dashboard/documents/validation" className="sr-btn sr-btn--outline-green ws-report">
              <Icon name="fileText" size={20} strokeWidth={1.7} /> View Document Analysis Report <Icon name="arrowRight" size={16} strokeWidth={2.2} />
            </Link>
          </WsPanel>
        </div>
      </div>

      </div>

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
