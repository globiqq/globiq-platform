// ------------------------------------------------------------
// Local Document Agent (Stage 09 Phase 06) - LOCAL, SYNTHETIC TEST workflow only
// ------------------------------------------------------------

// Base URL of the Local Document Agent: a small program the tester starts on their own computer
// (`python -m local_agent serve`, see docs/05-contracts/stage-09-human-review/phase06/). It is NOT the
// Backend: it holds no organization, no authorization and no authoritative record, and it listens on
// the loopback address only. In a development build it defaults to http://127.0.0.1:8765; a production
// build has no default and shows "not configured". Set VITE_LOCAL_AGENT_URL to change it.
const configured = typeof import.meta !== 'undefined' && import.meta.env ? import.meta.env.VITE_LOCAL_AGENT_URL : undefined
const isDev = typeof import.meta !== 'undefined' && import.meta.env ? Boolean(import.meta.env.DEV) : false

export const LOCAL_AGENT_URL = configured || (isDev ? 'http://127.0.0.1:8765' : null)

// How often a running local test is re-read, and when to stop waiting.
export const LOCAL_POLL_MS = 1500
export const LOCAL_POLL_MAX = 240
