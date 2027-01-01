import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { after, before, describe, test } from 'node:test'
import { fileURLToPath } from 'node:url'

import React from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { MemoryRouter } from 'react-router-dom'

import { close, load } from '../helpers/loader.mjs'
import { loadThemeProvider } from '../helpers/theme.mjs'

const fixture = (name) => JSON.parse(readFileSync(fileURLToPath(new URL(`./fixtures/${name}.json`, import.meta.url)), 'utf8'))
const h = React.createElement
const BASE = 'http://127.0.0.1:8765'
const html = (el) => renderToStaticMarkup(el)
const text = (markup) => markup.replace(/<[^>]+>/g, ' ').replace(/&[a-z#0-9]+;/gi, (e) => ({ '&amp;': '&', '&quot;': '"', '&#x27;': "'", '&ldquo;': '“', '&rdquo;': '”', '&gt;': '>', '&lt;': '<' })[e] || ' ').replace(/\s+/g, ' ')

let P, M, Panel, W, Agent, ThemeProvider
before(async () => {
  P = await load('/src/pages/dashboard/documents/local/LocalParts.jsx')
  M = await load('/src/pages/dashboard/documents/local/localModel.js')
  Panel = await load('/src/pages/dashboard/documents/local/LocalRunPanel.jsx')
  W = await load('/src/pages/dashboard/documents/review/ReviewWorkspace.jsx')
  Agent = await load('/src/pages/dashboard/documents/local/LocalAgent.jsx')
  ThemeProvider = await loadThemeProvider()
})
after(close)

const view = (name) => M.buildRunView(fixture(name))
const runHtml = (name) => html(h(P.LocalRunView, { view: view(name), baseUrl: BASE }))
const workspace = (url, props = {}) => html(h(MemoryRouter, { initialEntries: [url] }, h(ThemeProvider, null, h(W.default, { baseUrl: null, ...props }))))

describe('Golden path in the Review Workspace UI (real local run IP03)', () => {
  let t = ''
  before(() => { t = text(runHtml('run-ip03')) })

  test('both document identities, processing status and classifier details are visible', () => {
    assert.match(t, /First document/)
    assert.match(t, /Second document/)
    assert.match(t, /a1082f697f19773dad9253c66536a21f47991005da7114dba7f69de6c392a78e/)
    assert.match(t, /1c71641ddf495eac71288153b301022bd8408bde2d0a527eddb9347ef5b1614a/)
    assert.match(t, /1 Intake/)
    assert.match(t, /7 Output/)
    assert.match(t, /uncalibrated/)
    assert.match(t, /processing only: not approved, not commercially correct, not human-reviewed/)
  })

  test('the Stage 08 outcome, the field finding, raw and normalized values and evidence ids are shown', () => {
    assert.match(t, /Potential mismatch/)
    assert.match(t, /Machine: values differ/)
    assert.match(t, /BK-R201/)
    assert.match(t, /raw 10 interpreted 10 normalized 10/)
    assert.match(t, /raw 9 interpreted 9 normalized 9/)
    assert.match(t, /ev_[0-9a-f]{16}/)
    assert.match(t, /location_verified/)
    assert.match(t, /page 1 · block \d+/)
    assert.match(t, /QUANTITY_DIFFERS/)
  })

  test('the synthetic relationship provenance is stated as an unverified assumption', () => {
    assert.match(t, /ASSUMED - synthetic test fixture/)
    assert.match(t, /Independently verified No/)
    assert.match(t, /a declared relationship is a test assumption, never verification/)
  })

  test('limitations and manual-review reasons are explicit, and nothing says approved', () => {
    assert.match(t, /Limitations of this local run/)
    assert.match(t, /Unresolved issues and reasons for manual review/)
    assert.match(t, /not an approval/)
    const sentences = t.split(/(?<=[.!?])\s/).filter((s) => /\bapproved\b/i.test(s))
    assert.ok(sentences.length > 0)
    for (const s of sentences) assert.match(s, /\b(not|never|no|cannot|nothing|isn.t)\b/i, s)
  })

  test('it is labelled as a local run and never as a Backend record', () => {
    assert.match(t, /Local test run · not a Backend record/)
    assert.doesNotMatch(t, /\bBackend comparison\b|\bBackend finding\b|Read from the Backend/)
    assert.doesNotMatch(runHtml('run-ip03'), /rv-card--owner/)
  })

  test('source viewing offers the PDF and the Stage 06 report through allowlisted links only', () => {
    const markup = runHtml('run-ip03')
    assert.match(markup, /<iframe[^>]+src="http:\/\/127\.0\.0\.1:8765\/api\/local\/runs\/run_[0-9a-f]{16}\/files\/first\.source\.pdf"/)
    assert.match(markup, /files\/report\.md/)
    assert.match(markup, /files\/report\.json/)
    assert.doesNotMatch(markup, /file:\/\/|[A-Z]:\\/)
  })

  test('no overlay is invented when the annotated PDF is unavailable: highlighting is stated unavailable', () => {
    const data = fixture('run-ip03')
    data.run.files['first.evidence_annotated.pdf'] = false
    const markup = html(h(P.EvidenceViewer, { view: M.buildRunView(data), baseUrl: BASE }))
    assert.match(text(markup), /Source highlighting is unavailable for this document/)
    assert.match(text(markup), /evidence identifiers, pages and block locations are still listed/)
  })

  test('a file the agent says does not exist is not offered', () => {
    const data = fixture('run-ip03')
    for (const key of Object.keys(data.run.files)) data.run.files[key] = false
    const markup = html(h(P.EvidenceViewer, { view: M.buildRunView(data), baseUrl: BASE }))
    assert.doesNotMatch(markup, /<iframe/)
    assert.match(text(markup), /This file does not exist for this run, so nothing is shown in its place/)
    assert.match(text(html(h(P.ReportsCard, { view: M.buildRunView(data), baseUrl: BASE }))), /No report exists yet/)
  })
})

describe('Failure and refusal states render honestly', () => {
  test('a classifier refusal shows the refusal, the score below the threshold and no findings', () => {
    const t = text(runHtml('run-refused-classifier'))
    assert.match(t, /not_processed/)
    assert.match(t, /unresolved/)
    assert.match(t, /Refused: DOCUMENT_NOT_PROCESSED/)
    assert.match(t, /Nothing was compared, so there are no findings/)
  })

  test('an unresolved relationship tells the tester why nothing was compared', () => {
    const t = text(runHtml('run-unresolved'))
    assert.match(t, /RELATIONSHIP_UNRESOLVED/)
    assert.match(t, /You did not declare a relationship/)
  })

  test('an unsupported pair is refused', () => {
    assert.match(text(runHtml('run-unsupported-pair')), /PAIR_NOT_CONFIGURED/)
  })

  test('a failed stage says which stage failed and that no Output exists', () => {
    const t = text(runHtml('run-failed-stage'))
    assert.match(t, /failed at extraction/)
    assert.match(t, /No Output result exists for this document\. Nothing was manufactured in its place/)
    assert.match(t, /Not run\./)
  })

  test('a running run shows progress and no result sections', () => {
    const data = fixture('run-ip03')
    data.run.state = 'running'
    const t = text(html(h(P.LocalRunView, { view: M.buildRunView(data), baseUrl: BASE })))
    assert.match(t, /Processing the two documents through the seven NLP stages/)
    assert.doesNotMatch(t, /Field-level findings/)
  })

  test('every client state has a readable, honest notice', () => {
    for (const state of ['idle', 'loading', 'not-configured', 'invalid', 'refused', 'busy', 'unavailable', 'bad-response', 'not-found']) {
      const t = text(html(h(P.LocalStateNotice, { read: { state, error: null } })))
      assert.match(t, new RegExp(M.describeLocalState(state).title), state)
    }
    assert.match(text(html(h(P.LocalStateNotice, { read: { state: 'unavailable' } }))), /python -m local_agent serve/)
    assert.match(text(html(h(P.LocalStateNotice, { read: { state: 'refused', error: { code: 'X', message: 'The file is too large.' } } }))), /The file is too large/)
  })
})

describe('Local run panel states (loading, empty, error)', () => {
  test('without a run id nothing is requested', () => {
    let called = 0
    const t = text(html(h(Panel.default, { runId: '', api: () => { called += 1 }, baseUrl: BASE })))
    assert.match(t, /No local run selected/)
    assert.equal(called, 0)
  })

  test('the first paint is the idle/loading notice, never sample values', () => {
    const t = text(html(h(Panel.default, { runId: 'run_0123456789abcdef', api: async () => ({ state: 'unavailable' }), baseUrl: BASE })))
    assert.doesNotMatch(t, /BK-R201|invoice|packing_slip/)
    assert.match(t, /Local Document Agent run/)
  })
})

describe('Review Workspace keeps local and Backend content separate', () => {
  test('without a local run the workspace shows an empty local section and a link to start one', () => {
    const t = text(workspace('/dashboard/documents/review'))
    assert.match(t, /Local test run \(not a Backend record\)/)
    assert.match(t, /No local run selected/)
    assert.match(t, /Start a local test run/)
    assert.match(t, /Backend-owned review results/)
    assert.match(t, /No Backend configured/)
  })

  test('with a local run id the local panel mounts in its own section, shown first and kept apart from the Backend sections', () => {
    const markup = workspace('/dashboard/documents/review?local=run_0123456789abcdef', { localApi: async () => ({ state: 'idle' }), localBaseUrl: BASE })
    assert.ok(markup.indexOf('Local test run (not a Backend record)') < markup.indexOf('Backend-owned review results'))
    assert.ok(markup.indexOf('Local Document Agent run') < markup.indexOf('Machine advice (not a review result)'))
    assert.doesNotMatch(markup, /lr-empty-title/)
  })

  test('the Backend read path never receives the local run id', async () => {
    const calls = []
    workspace('/dashboard/documents/review?local=run_0123456789abcdef', { api: async (s) => { calls.push(s); return {} } })
    assert.equal(calls.length, 0)
  })
})

describe('Start page', () => {
  const start = (props = {}) => html(h(MemoryRouter, { initialEntries: ['/dashboard/documents/local-agent'] }, h(ThemeProvider, null, h(Agent.default, { baseUrl: BASE, api: { getCatalog: async () => ({ state: 'unavailable' }), uploadPdf: async () => ({}), createRun: async () => ({}) }, ...props }))))
  const slots = (markup) => text(markup)

  test('says it is a local synthetic test and shows the loading state while the catalogue is read', () => {
    const t = slots(start())
    assert.match(t, /Local synthetic test/)
    assert.match(t, /Start a local test run/)
  })

  test('with no agent configured it says so and shows no form', () => {
    const markup = start({ baseUrl: null })
    assert.match(text(markup), /No local agent configured/)
    assert.doesNotMatch(markup, /<form/)
  })

  test('the slot picker offers bundled samples by id and an upload that sends no path', () => {
    const markup = html(h(Agent.SlotPicker, { legend: 'First document', slot: { kind: 'sample', sampleId: '', file: null }, onChange: () => {}, samples: [{ id: 'inv_base', intended_document_type: 'invoice' }], idPrefix: 'x' }))
    assert.match(text(markup), /inv_base — invoice/)
    assert.match(text(markup), /No file path is ever sent/)
    const upload = html(h(Agent.SlotPicker, { legend: 'First document', slot: { kind: 'upload', sampleId: '', file: null }, onChange: () => {}, samples: [], idPrefix: 'x' }))
    assert.match(upload, /type="file"/)
    assert.match(text(upload), /existing Intake rules decide/)
  })
})
