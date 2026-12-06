import { useCallback, useEffect, useState } from 'react'

import { LOCAL_AGENT_URL, LOCAL_POLL_MAX, LOCAL_POLL_MS } from '../../../../config/localAgent.js'
import { deleteRun, getRun } from '../../../../services/localAgentApi.js'

import { LocalBadge, LocalRunView, LocalStateNotice } from './LocalParts.jsx'
import { buildRunView, isTerminal } from './localModel.js'

const IDLE = { state: 'idle', httpStatus: null, data: null, error: null }

// Reads one LOCAL run from the Local Document Agent and keeps re-reading it until it has finished.
// It is a separate section on purpose: nothing here comes from the Backend and nothing here is written to it.
export default function LocalRunPanel({ runId, api = getRun, remove = deleteRun, baseUrl = LOCAL_AGENT_URL, pollMs = LOCAL_POLL_MS, maxPolls = LOCAL_POLL_MAX }) {
  const [read, setRead] = useState(IDLE)

  useEffect(() => {
    let cancelled = false
    let timer = null
    let polls = 0
    if (!runId) {
      setRead(IDLE)
      return undefined
    }
    setRead({ ...IDLE, state: 'loading' })
    const load = () => {
      api(runId, { baseUrl }).then((result) => {
        if (cancelled) return
        const missing = result.state === 'refused' && result.error && result.error.code === 'RUN_UNKNOWN'
        setRead(missing ? { ...result, state: 'not-found' } : result)
        polls += 1
        if (result.state === 'ok' && !isTerminal(result.data.run) && polls < maxPolls) timer = setTimeout(load, pollMs)
      })
    }
    load()
    return () => {
      cancelled = true
      if (timer) clearTimeout(timer)
    }
  }, [api, baseUrl, runId, pollMs, maxPolls])

  const discard = useCallback(() => {
    remove(runId, { baseUrl }).then(() => setRead({ state: 'not-found', httpStatus: null, data: null, error: null }))
  }, [remove, runId, baseUrl])

  return (
    <section className="rv-card rv-card--local lr-panel" aria-labelledby="lr-title">
      <header className="rv-card__head"><h3 id="lr-title">Local Document Agent run</h3><LocalBadge /></header>
      {read.state !== 'ok' ? <LocalStateNotice read={read} /> : (
        <>
          <LocalRunView view={buildRunView(read.data)} baseUrl={baseUrl} />
          <button type="button" className="rv-link" onClick={discard}>Delete this local run now</button>
        </>
      )}
    </section>
  )
}
