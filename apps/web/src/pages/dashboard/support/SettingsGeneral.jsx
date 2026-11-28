import { useState } from 'react'

import Icon from '../../../components/common/Icon.jsx'
import { Toast, WsHead, WsPanel } from '../workspace/wsParts.jsx'

import { DEFAULT_SETTINGS, SETTING_OPTIONS, WORKSPACE_INFO } from './supportData.js'
import { PillSelect, Toggle } from './supportParts.jsx'

import './support.css'

const KEY = 'globiq-settings'

function load() {
  try {
    const saved = JSON.parse(localStorage.getItem(KEY))
    return saved ? { ...DEFAULT_SETTINGS, ...saved } : DEFAULT_SETTINGS
  } catch {
    return DEFAULT_SETTINGS
  }
}

// one line: label (and small text) on the left, the control on the right
function Row({ icon, label, text, children, labelOnly = false }) {
  return (
    <div className={`st-row${labelOnly ? ' st-row--plain' : ''}`}>
      {icon && <Icon name={icon} size={30} strokeWidth={1.4} className="st-row__icon" />}
      <span className="st-row__text">
        <strong>{label}</strong>
        {text && <small>{text}</small>}
      </span>
      {children}
    </div>
  )
}

// ------------------------------------------------------------
// Settings -> General Settings
// ------------------------------------------------------------
export default function SettingsGeneral() {
  const [, setSaved] = useState(load)
  const [form, setForm] = useState(load)
  const [toast, setToast] = useState('')
  const [error, setError] = useState('')
  const set = (key) => (value) => setForm((f) => ({ ...f, [key]: value }))

  const save = () => {
    if (!form.name.trim()) {
      setError('Workspace name is required')
      return
    }
    setError('')
    try {
      localStorage.setItem(KEY, JSON.stringify(form))
    } catch {
      /* private mode: keep the values in memory only */
    }
    setSaved(form)
    setToast('Settings saved.')
  }

  const reset = () => {
    setForm(DEFAULT_SETTINGS)
    setError('')
    setToast('Default settings restored. Save to keep them.')
  }

  const select = (key, icon, label) => (
    <PillSelect value={form[key]} options={SETTING_OPTIONS[key]} onChange={set(key)} icon={icon} label={label} />
  )

  return (
    <>
      <WsHead titleSize={35} subSize={18.6} subWidth={483} className="ws-head--settings" headHeight={134} icon="settings" titleA="General Settings" text="Manage your workspace preferences and application settings for a personalized Globiq experience." />

      <div className="ws-body">
        <section className="db-card st-info" style={{ '--d': '0.08s' }}>
          {WORKSPACE_INFO.map((item) => (
            <div key={item.label} className="st-info__item">
              <span className={`st-info__icon${item.tile ? ' is-tile' : ''}`}>
                <Icon name={item.icon} size={item.tile ? 34 : 36} strokeWidth={1.4} />
              </span>
              <span>
                <small>{item.label}</small>
                <strong>{item.value}</strong>
              </span>
            </div>
          ))}
        </section>

        <div className="st-grid">
          <WsPanel icon="sliders" title="Workspace Preferences" delay={0.14}>
            <div className="st-rows">
              <div className="st-row st-row--field">
                <strong>Workspace Name</strong>
                <label className={`st-select st-select--input${error ? ' has-error' : ''}`}>
                  <Icon name="building" size={20} strokeWidth={1.6} />
                  <input value={form.name} onChange={(event) => (set('name')(event.target.value), setError(''))} aria-label="Workspace name" />
                </label>
                {error && <span className="ws-error st-error">{error}</span>}
              </div>
              <div className="st-row st-row--field">
                <strong>Default Trade Region</strong>
                {select('region', 'globe', 'Default trade region')}
              </div>
              <div className="st-row st-row--field">
                <strong>Default Currency</strong>
                {select('currency', 'database', 'Default currency')}
              </div>
              <div className="st-row st-row--field">
                <strong>Default Units (Weight)</strong>
                {select('units', 'scale', 'Default units')}
              </div>
              <div className="st-row st-row--field">
                <strong>Date Format</strong>
                {select('dateFormat', 'calendar', 'Date format')}
              </div>
            </div>
          </WsPanel>

          <WsPanel icon="laptop" title="Application Settings" delay={0.18}>
            <div className="st-rows">
              <Row icon="bell" label="Email Notifications" text="Receive important updates and alerts via email">
                <Toggle checked={form.email} onChange={set('email')} label="Email notifications" />
              </Row>
              <Row icon="phone" label="In-App Notifications" text="Show real-time notifications inside Globiq">
                <Toggle checked={form.inApp} onChange={set('inApp')} label="In-app notifications" />
              </Row>
              <Row icon="refresh" label="Auto-Save" text="Automatically save your work and changes">
                <Toggle checked={form.autoSave} onChange={set('autoSave')} label="Auto-save" />
              </Row>
              <Row icon="clock" label="Session Timeout" text="Log out after a period of inactivity">
                {select('timeout', null, 'Session timeout')}
              </Row>
            </div>
          </WsPanel>

          <WsPanel icon="sliders" title="Trade & Document Preferences" delay={0.22}>
            <div className="st-rows">
              <Row icon="fileText" label="Default Document Language" labelOnly>
                {select('docLanguage', null, 'Document language')}
              </Row>
              <Row icon="checkSquare" label="Auto Document Validation" text="Automatically run compliance and consistency checks">
                <Toggle checked={form.autoValidate} onChange={set('autoValidate')} label="Auto document validation" />
              </Row>
              <Row icon="layers" label="Save Document Versions" text="Keep a version history for all uploaded documents">
                <Toggle checked={form.versions} onChange={set('versions')} label="Save document versions" />
              </Row>
            </div>
          </WsPanel>

          <WsPanel icon="bell" title="System Preferences" delay={0.26}>
            <div className="st-rows">
              <Row icon="laptop" label="Default Landing Page" labelOnly>
                {select('landing', null, 'Default landing page')}
              </Row>
              <Row icon="barChart" label="Dashboard Refresh Interval" text="Update data automatically">
                {select('refresh', null, 'Refresh interval')}
              </Row>
              <Row icon="cloudUpload" label="Data Export Format" labelOnly>
                {select('exportFormat', null, 'Export format')}
              </Row>
            </div>
          </WsPanel>
        </div>

        <div className="ws-form-actions st-actions">
          <button type="button" className="sr-btn sr-btn--outline ws-btn-lg" onClick={reset}>
            <Icon name="refresh" size={20} strokeWidth={2} /> Reset to Default
          </button>
          <button type="button" className="sr-btn sr-btn--primary ws-btn-lg" onClick={save}>
            <Icon name="check" size={22} strokeWidth={2.4} /> Save Changes
          </button>
        </div>
      </div>

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
