import StyledSelect from '../../../components/common/StyledSelect.jsx'
import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'

import Icon from '../../../components/common/Icon.jsx'
import { Toast, WsHead, WsPanel } from '../workspace/wsParts.jsx'

import IntegrationLogo from './IntegrationLogo.jsx'
import { AVAILABLE, CONNECTED, CONNECT_TEXT } from './settingsData.js'
import { DotsMenu } from './supportParts.jsx'

import './support.css'
import './settings.css'

const newKey = () => `glb_live_${Array.from({ length: 24 }, () => 'abcdefghijklmnopqrstuvwxyz0123456789'[Math.floor(Math.random() * 36)]).join('')}`

// ------------------------------------------------------------
// Settings -> Integrations
// ------------------------------------------------------------
export default function SettingsIntegrations() {
  const [connected, setConnected] = useState(CONNECTED)
  const [available, setAvailable] = useState(AVAILABLE)
  const [lastSync, setLastSync] = useState('Today, 10:24 AM')
  const [apiKey, setApiKey] = useState('glb_live_9f3a1c7e52b84d06a1f7c2e8')
  const [showKey, setShowKey] = useState(false)
  const [env, setEnv] = useState('Production')
  const [history, setHistory] = useState(false)
  const [toast, setToast] = useState('')
  const connectedRef = useRef(null)
  const availableRef = useRef(null)
  const dialogRef = useRef(null)
  const note = (message) => setToast(message)

  useEffect(() => {
    if (!history) return undefined
    const esc = (event) => event.key === 'Escape' && setHistory(false)
    document.addEventListener('keydown', esc)
    dialogRef.current?.focus()
    return () => document.removeEventListener('keydown', esc)
  }, [history])

  const connect = (item) => {
    setAvailable((list) => list.filter((a) => a.id !== item.id))
    setConnected((list) => [...list, { id: item.id, name: item.name, text: CONNECT_TEXT[item.id], sync: 'Just now' }])
    setLastSync('Just now')
    note(`${item.name} connected.`)
  }

  const disconnect = (item) => {
    setConnected((list) => list.filter((c) => c.id !== item.id))
    setAvailable((list) => [...list, { id: item.id, name: item.name, text: 'Reconnect anytime' }])
    note(`${item.name} disconnected.`)
  }

  const sync = (item) => {
    setConnected((list) => list.map((c) => (c.id === item.id ? { ...c, sync: 'Just now' } : c)))
    setLastSync('Just now')
    note(`${item.name} synced.`)
  }

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(apiKey)
      note('API key copied.')
    } catch {
      note('Select the key and copy it manually.')
    }
  }

  const scrollTo = (ref) => ref.current?.scrollIntoView({ behavior: 'smooth', block: 'center' })
  const availableCount = 12 - (connected.length - 4)

  return (
    <>
      <WsHead titleSize={38} subSize={18.9} subWidth={570} className="ws-head--settings" headHeight={145} overlay="cloud" iconLeft="link" titleA="Integrations" text="Connect Globiq with your favorite tools and trade platforms to streamline document exchange, data sync, and operations." />

      <div className="ws-body">
        <div className="ig-stats">
          {[
            ['Connected Integrations', connected.length, 'layers', 'green', 'Active'],
            ['Available Integrations', availableCount, 'lock', 'rose'],
            ['API Connections', 1, 'cloudUpload', 'gold', 'Enabled'],
          ].map(([label, value, icon, tone, chip], index) => (
            <article key={label} className="db-card ig-stat" style={{ '--d': `${0.06 + index * 0.05}s` }}>
              <span className={`ig-stat__icon hl-tone--${tone}`}>
                <Icon name={icon} size={36} strokeWidth={1.4} />
              </span>
              <span>
                <small>{label}</small>
                <strong>
                  {value}
                  {chip && <em>{chip}</em>}
                </strong>
              </span>
            </article>
          ))}
          <article className="db-card ig-stat" style={{ '--d': '0.21s' }}>
            <span className="ig-stat__icon hl-tone--green">
              <Icon name="refresh" size={36} strokeWidth={1.4} />
            </span>
            <span>
              <small>Last Sync</small>
              <strong className="ig-stat__time">
                {lastSync} <Icon name="checkCircle" size={30} strokeWidth={1.6} />
              </strong>
            </span>
          </article>
        </div>

        <div className="ig-grid">
          <div className="ig-main">
            <WsPanel
              icon="layers"
              title="Connected Integrations"
              delay={0.2}
              action={
                <button type="button" className="ws-more-link ws-more-link--inline" onClick={() => note(`${connected.length} integrations connected and syncing.`)}>
                  Manage All <Icon name="arrowRight" size={16} strokeWidth={2.4} />
                </button>
              }
            >
              <ul className="ig-list" ref={connectedRef}>
                {connected.map((item) => (
                  <li key={item.id}>
                    <IntegrationLogo id={item.id} />
                    <span className="ig-list__text">
                      <strong>{item.name}</strong>
                      <small>{item.text}</small>
                    </span>
                    <span className="ig-connected">
                      <i /> Connected
                    </span>
                    <span className="ig-sync">Last Sync: {item.sync}</span>
                    <DotsMenu
                      label={`Options for ${item.name}`}
                      items={[
                        { label: 'Sync now', onClick: () => sync(item) },
                        { label: 'Disconnect', danger: true, onClick: () => disconnect(item) },
                      ]}
                    />
                  </li>
                ))}
                {connected.length === 0 && <li className="ws-empty">No integrations connected yet.</li>}
              </ul>
            </WsPanel>

            <WsPanel
              icon="rocket"
              title="Available Integrations"
              delay={0.26}
              action={
                <button type="button" className="ws-more-link ws-more-link--inline" onClick={() => note(`${availableCount} integrations are available to connect.`)}>
                  View All Integrations <Icon name="arrowRight" size={16} strokeWidth={2.4} />
                </button>
              }
            >
              <ul className="ig-avail" ref={availableRef}>
                {available.map((item) => (
                  <li key={item.id}>
                    <IntegrationLogo id={item.id} className="ig-logo--big" />
                    <strong>{item.name}</strong>
                    <small>{item.text}</small>
                    <button type="button" onClick={() => connect(item)}>
                      Connect
                    </button>
                  </li>
                ))}
                {available.length === 0 && <li className="ws-empty">Everything is connected.</li>}
              </ul>
            </WsPanel>
          </div>

          <div className="ig-side">
            <section className="db-card ig-api" style={{ '--d': '0.24s' }}>
              <header>
                <h3>
                  <Icon name="code" size={26} strokeWidth={1.7} /> API Connection
                </h3>
                <span className="ig-enabled">Enabled</span>
              </header>
              <p>Use Globiq APIs to integrate your systems, automate workflows, and exchange trade data securely.</p>
              <span className="ig-label">API Key</span>
              <div className="ig-key">
                <code>{showKey ? apiKey : '•'.repeat(26)}</code>
                <button type="button" aria-label={showKey ? 'Hide API key' : 'Show API key'} aria-pressed={showKey} onClick={() => setShowKey(!showKey)}>
                  <Icon name="eye" size={22} strokeWidth={1.7} />
                </button>
                <button type="button" aria-label="Copy API key" onClick={copy}>
                  <Icon name="document" size={22} strokeWidth={1.7} />
                </button>
              </div>
              <div className="ig-env">
                <span>
                  <span className="ig-label">Environment</span>
                  <label className="ig-env__select">
                    {env}
                    <Icon name="chevronDown" size={18} strokeWidth={2} />
                    <StyledSelect value={env} onChange={(event) => setEnv(event.target.value)} aria-label="Environment">
                      <option>Production</option>
                      <option>Sandbox</option>
                    </StyledSelect>
                  </label>
                </span>
                <span className="ig-env__ok">
                  <Icon name="checkCircle" size={26} strokeWidth={1.6} /> Connected
                </span>
              </div>
              <div className="ig-api-actions">
                <button
                  type="button"
                  className="ig-regen"
                  onClick={() => {
                    setApiKey(newKey())
                    setShowKey(true)
                    note('A new API key was generated. The old key no longer works.')
                  }}
                >
                  <Icon name="refresh" size={22} strokeWidth={1.8} /> Regenerate Key
                </button>
                <Link to="/resources/documents" target="_blank" rel="noreferrer" className="ig-docs">
                  <Icon name="document" size={22} strokeWidth={1.7} /> View API Docs
                </Link>
              </div>
            </section>

            <WsPanel icon="lightning" title="Quick Actions" delay={0.3}>
              <ul className="ig-quick">
                <li>
                  <button type="button" onClick={() => scrollTo(availableRef)}>
                    <span>
                      <Icon name="plus" size={26} strokeWidth={1.8} />
                    </span>
                    <b>
                      <strong>Add Integration</strong>
                      <small>Connect a new external service</small>
                    </b>
                    <Icon name="arrowRight" size={22} strokeWidth={1.8} />
                  </button>
                </li>
                <li>
                  <button type="button" onClick={() => scrollTo(connectedRef)}>
                    <span>
                      <Icon name="settings" size={26} strokeWidth={1.6} />
                    </span>
                    <b>
                      <strong>Manage Integrations</strong>
                      <small>Update, configure, or remove integrations</small>
                    </b>
                    <Icon name="arrowRight" size={22} strokeWidth={1.8} />
                  </button>
                </li>
                <li>
                  <button type="button" onClick={() => setHistory(true)}>
                    <span>
                      <Icon name="clock" size={26} strokeWidth={1.6} />
                    </span>
                    <b>
                      <strong>View Sync History</strong>
                      <small>Check data sync logs and activity</small>
                    </b>
                    <Icon name="arrowRight" size={22} strokeWidth={1.8} />
                  </button>
                </li>
              </ul>
            </WsPanel>
          </div>
        </div>
      </div>

      {history && (
        <div className="ig-modal" onMouseDown={(event) => event.target === event.currentTarget && setHistory(false)}>
          <div className="ig-dialog" role="dialog" aria-modal="true" aria-label="Sync history" tabIndex={-1} ref={dialogRef}>
            <header>
              <h3>Sync History</h3>
              <button type="button" aria-label="Close" onClick={() => setHistory(false)}>
                <Icon name="x" size={22} strokeWidth={2} />
              </button>
            </header>
            <ul>
              {connected.map((item) => (
                <li key={item.id}>
                  <IntegrationLogo id={item.id} />
                  <span>
                    <strong>{item.name}</strong>
                    <small>Synced successfully · {item.sync}</small>
                  </span>
                  <Icon name="checkCircle" size={24} strokeWidth={1.8} className="db-text--green" />
                </li>
              ))}
              {connected.length === 0 && <li className="ws-empty">No sync activity yet.</li>}
            </ul>
          </div>
        </div>
      )}

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
