import { useCallback, useEffect, useMemo, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'

import { REVIEW_API_URL } from '../../../../config/review.js'
import { PageHead } from '../../parts.jsx'
import LocalRunPanel from '../local/LocalRunPanel.jsx'

import { emptyWorkspace, loadWorkspace } from './loadWorkspace.js'
import { AdvisoryPanel, ComparisonCard, FindingCard, LimitationsPanel, SelectorForm, VersionsCard } from './ReviewParts.jsx'
import { ADVISORY_MAX_BYTES, parseAdvisory, parseSelectors, SELECTOR_KEYS } from './reviewModel.js'

import './review.css'

const FORM_KEYS = Object.keys(SELECTOR_KEYS)

// ------------------------------------------------------------
// Document Agent -> Review Workspace
//
// Shows what the Backend already holds about one comparison (read-only) and, separately and
// clearly labelled, machine advice from Stage 08. It cannot approve, reject, comment or close
// anything: no Backend operation allows it yet.
// ------------------------------------------------------------
export default function ReviewWorkspace({ api = loadWorkspace, baseUrl = REVIEW_API_URL, localApi, localBaseUrl }) {
  const [params, setParams] = useSearchParams()
  // A LOCAL test run (Stage 09 Phase 06) is selected by its own parameter and shown in its own, separate section below.
  const localRun = String(params.get('local') || '').trim().slice(0, 40)
  const selectors = useMemo(() => parseSelectors(params), [params])
  const [form, setForm] = useState(selectors)
  const [reads, setReads] = useState(emptyWorkspace)
  const [busy, setBusy] = useState(false)
  const [preview, setPreview] = useState({ status: 'none' })

  useEffect(() => setForm(selectors), [selectors])

  useEffect(() => {
    let cancelled = false
    if (!FORM_KEYS.some((key) => selectors[key])) {
      setReads(emptyWorkspace())
      return undefined
    }
    setBusy(true)
    api(selectors, { baseUrl }).then((result) => {
      if (!cancelled) {
        setReads(result)
        setBusy(false)
      }
    })
    return () => {
      cancelled = true
    }
  }, [api, baseUrl, selectors])

  const submit = useCallback((event) => {
    event.preventDefault()
    const next = new URLSearchParams()
    FORM_KEYS.forEach((key) => {
      const value = String(form[key] || '').trim()
      if (value) next.set(SELECTOR_KEYS[key], value)
    })
    if (localRun) next.set('local', localRun)
    setParams(next)
  }, [form, localRun, setParams])

  const onFile = useCallback((event) => {
    const file = event.target.files && event.target.files[0]
    if (!file) return
    if (file.size > ADVISORY_MAX_BYTES) {
      setPreview({ status: 'rejected', errors: ['The file is too large to preview.'] })
      return
    }
    file.text().then((text) => {
      const parsed = parseAdvisory(text)
      setPreview(parsed.ok ? { status: 'ready', view: parsed.view, name: file.name } : { status: 'rejected', errors: parsed.errors })
    }).catch(() => setPreview({ status: 'rejected', errors: ['The file could not be read.'] }))
  }, [])

  const localSection = (
    <>
        <h3 className="rv-group rv-group--local" id="local-test-run">Local test run (not a Backend record)</h3>
        {localRun ? (
          <LocalRunPanel runId={localRun} {...(localApi ? { api: localApi } : {})} {...(localBaseUrl !== undefined ? { baseUrl: localBaseUrl } : {})} />
        ) : (
          <section className="rv-card rv-card--local" aria-labelledby="lr-empty-title">
            <header className="rv-card__head"><h3 id="lr-empty-title">No local run selected</h3></header>
            <p>Run two synthetic PDFs through the NLP stages and the comparison on this computer, then read the result here. It stays separate from Backend records.</p>
            <p><Link to="/dashboard/documents/local-agent">Start a local test run</Link></p>
          </section>
        )}
    </>
  )

  return (
    <>
      <PageHead titleA="Review" titleB="Workspace" text="What the Backend holds about a comparison, and what the machine suggested. Read-only." />

      <div className="rv-banner" role="note">
        <strong>Synthetic internal slice.</strong> Everything here comes from synthetic test data and is not production evidence.
        You cannot approve, reject, comment or close anything from this page.
      </div>

      {localRun && localSection}

      <div className="rv-grid">
        <div className="rv-col">
          <section className="rv-card" aria-labelledby="rv-open-title">
            <header className="rv-card__head"><h3 id="rv-open-title">Open a review</h3></header>
            {!baseUrl && (
              <div className="rv-state rv-state--gold" role="status">
                <strong>No Backend configured.</strong> This build cannot read from a Backend, so the Backend sections below will say so. No sample values are shown instead.
              </div>
            )}
            <SelectorForm values={form} onChange={(key, value) => setForm((old) => ({ ...old, [key]: value }))} onSubmit={submit} busy={busy} />
          </section>
          <LimitationsPanel />
        </div>

        <div className="rv-col">
          <h3 className="rv-group rv-group--owner">Backend-owned review results</h3>
          <ComparisonCard read={reads.detail} summary={reads.summary} />
          <FindingCard read={reads.finding} />
          <VersionsCard invoice={reads.invoice} packing={reads.packing} link={reads.link} />
          <h3 className="rv-group rv-group--advice">Machine advice (not a review result)</h3>
          <AdvisoryPanel preview={preview} onFile={onFile} onClear={() => setPreview({ status: 'none' })} />
        </div>
      </div>

      {!localRun && localSection}
    </>
  )
}
