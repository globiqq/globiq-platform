// ------------------------------------------------------------
// Human Review workspace (Document Agent -> Review Workspace)
// ------------------------------------------------------------

// Base URL of the Backend API that serves the reviewer read routes, for example
// 'https://api.example.test/api/v1'. While it is null the workspace sends nothing
// and says plainly that no Backend is configured: it never shows sample values
// in place of Backend data.
//
// The routes it calls are read-only (GET): see docs/05-contracts/stage-09-human-review/phase03/.
export const REVIEW_API_URL = null

// Capabilities the Backend does not offer yet. They are shown as unavailable, never as buttons.
export const UNAVAILABLE_CAPABILITIES = [
  {
    id: 'inventory',
    label: 'Browse the documents of a case',
    reason: 'The Backend has no authorized list of a case’s documents yet. Open a case by its identifiers.',
  },
  {
    id: 'field-review',
    label: 'Field-level review values and history',
    reason: 'The existing Backend read needs internal revision selectors and has no reviewer-safe contract yet.',
  },
  {
    id: 'evidence-viewer',
    label: 'Source document preview and evidence highlighting',
    reason: 'No authorized evidence dereference exists (storage and extraction contracts are not in place). Only identifiers are shown.',
  },
  {
    id: 'decision',
    label: 'Approve, reject, request clarification, comment',
    reason: 'No Backend operation or approved policy allows these actions. Finding disposition is blocked by policy (WP-G-01).',
  },
]
