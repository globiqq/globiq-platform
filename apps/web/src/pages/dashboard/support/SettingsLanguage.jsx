import { useState } from 'react'
import { useTheme } from '../../../context/ThemeContext.jsx'

import Flag from '../../../components/common/Flag.jsx'
import Icon from '../../../components/common/Icon.jsx'
import { Toast, WsHead, WsPanel } from '../workspace/wsParts.jsx'

import { APPEARANCE_DEFAULT, APPEARANCE_OPTIONS, REGION_FLAGS } from './settingsData.js'
import { PillSelect, Toggle } from './supportParts.jsx'

import './support.css'
import './settings.css'

const THEMES = [
  ['light', 'Daytime (Light)', 'Clean, bright, and professional look.', 'lightning'],
  ['dark', 'Dark Mode', 'A focused, eye-friendly experience.', 'clock'],
  ['system', 'Follow System', 'Automatically match your device theme.', 'laptop'],
]

const flagFor = (language) => (language.startsWith('English') ? 'US' : language.startsWith('Arabic') ? 'EG' : 'EU')

function Row({ icon, title, text, children, tone = 'green' }) {
  return (
    <li className="ap-row">
      <span className={`ap-row__icon ap-row__icon--${tone}`}>
        <Icon name={icon} size={26} strokeWidth={1.5} />
      </span>
      <span className="ap-row__text">
        <strong>{title}</strong>
        <small>{text}</small>
      </span>
      {children}
    </li>
  )
}

function Segmented({ value, options, onChange, label }) {
  return (
    <span className="ap-seg" role="radiogroup" aria-label={label}>
      {options.map((option) => (
        <button key={option} type="button" role="radio" aria-checked={value === option} className={value === option ? 'is-on' : ''} onClick={() => onChange(option)}>
          {option}
        </button>
      ))}
    </span>
  )
}

// ------------------------------------------------------------
// Settings -> Language & Appearance (changes are saved as you make them)
// ------------------------------------------------------------
export default function SettingsLanguage() {
  const { appearance, setAppearance: setPrefs } = useTheme()
  const prefs = { ...APPEARANCE_DEFAULT, ...appearance }
  const [toast, setToast] = useState('')
  const change = (patch, message = 'Preference saved.') => {
    setPrefs(patch)
    setToast(message)
  }
  const pickTheme = (id) => {
    change({ theme: id }, 'Theme saved on this device.')
  }

  return (
    <>
      <WsHead titleSize={42} subSize={17.4} subWidth={700} className="ws-head--settings" headHeight={147} iconLeft="laptop" titleA="Language" titleB="& Appearance" text="Customize your language, regional settings, and the look and feel of your Globiq workspace." />

      <div className="ws-body">
        <div className="ap-top">
          <WsPanel icon="globe" title="Language & Region" delay={0.08}>
            <ul className="ap-rows">
              <Row icon="globe" title="Application Language" text="Choose your preferred language.">
                <PillSelect value={prefs.language} options={APPEARANCE_OPTIONS.language} onChange={(v) => change({ language: v })} label="Application language" className="ap-select" flagCode={flagFor(prefs.language)} />
              </Row>
              <Row icon="pin" title="Region" text="Set your country or trading region.">
                <PillSelect value={prefs.region} options={APPEARANCE_OPTIONS.region} onChange={(v) => change({ region: v })} label="Region" className="ap-select" flagCode={REGION_FLAGS[prefs.region]} />
              </Row>
              <Row icon="clock" title="Timezone" text="Set your local timezone for accurate dates and notifications.">
                <PillSelect value={prefs.timezone} options={APPEARANCE_OPTIONS.timezone} onChange={(v) => change({ timezone: v })} label="Timezone" className="ap-select ap-select--wide" />
              </Row>
            </ul>
          </WsPanel>

          <WsPanel icon="laptop" title="Theme & Appearance" delay={0.12}>
            <ul className="ap-themes" role="radiogroup" aria-label="Theme">
              {THEMES.map(([id, title, text, icon]) => (
                <li key={id}>
                  <button type="button" role="radio" aria-checked={id === prefs.theme} className={`ap-theme${id === prefs.theme ? ' is-on' : ''}`} onClick={() => pickTheme(id)}>
                    <Icon name={icon} size={34} strokeWidth={1.4} />
                    <span>
                      <strong>{title}</strong>
                      <small>{text}</small>
                    </span>
                    <i>{id === prefs.theme && <Icon name="check" size={16} strokeWidth={3.2} />}</i>
                  </button>
                </li>
              ))}
            </ul>
          </WsPanel>

          <WsPanel icon="eye" title="Live Preview" delay={0.16}>
            <div className={`ap-preview ap-preview--${prefs.density.toLowerCase()} ap-preview--${prefs.fontSize === 'A+' ? 'big' : prefs.fontSize === 'A−' ? 'small' : 'normal'}`} aria-hidden="true">
              <div className="ap-preview__side">
                <b>Globiq</b>
                {Array.from({ length: 7 }, (_, i) => (
                  <i key={i} className={i === 4 ? 'is-on' : ''} />
                ))}
              </div>
              <div className="ap-preview__main">
                <div className="ap-preview__bar">
                  <i />
                  <i />
                  <i />
                  <span />
                </div>
                <div className="ap-preview__cards">
                  <i />
                  <i />
                  <i />
                </div>
                <div className="ap-preview__charts">
                  <svg viewBox="0 0 120 50" preserveAspectRatio="none">
                    <path d="M0 40 L20 34 L40 38 L60 22 L80 26 L100 12 L120 8" fill="none" stroke="#3d6119" strokeWidth="1.6" />
                    <path d="M0 40 L20 34 L40 38 L60 22 L80 26 L100 12 L120 8 V50 H0Z" fill="rgba(61,97,25,0.14)" />
                  </svg>
                  <span />
                </div>
              </div>
            </div>
          </WsPanel>
        </div>

        <div className="ap-bottom">
          <WsPanel icon="laptop" title="Display Settings" delay={0.2}>
            <ul className="ap-rows">
              <Row icon="layers" title="Interface Density" text="Adjust spacing and content density.">
                <Segmented value={prefs.density} options={['Comfort', 'Balanced', 'Compact']} onChange={(v) => change({ density: v })} label="Interface density" />
              </Row>
              <Row icon="fileText" title="Font Size" text="Set a comfortable text size.">
                <Segmented value={prefs.fontSize} options={['A−', 'A', 'A+']} onChange={(v) => change({ fontSize: v })} label="Font size" />
              </Row>
            </ul>
          </WsPanel>

          <WsPanel icon="calendar" title="Date & Time" delay={0.24}>
            <ul className="ap-rows">
              <Row icon="calendar" title="Date Format" text="Choose how dates are displayed.">
                <PillSelect value={prefs.dateFormat} options={APPEARANCE_OPTIONS.dateFormat} onChange={(v) => change({ dateFormat: v })} label="Date format" className="ap-select ap-select--small" />
              </Row>
              <Row icon="clock" title="Time Format" text="Choose 12-hour or 24-hour format.">
                <PillSelect value={prefs.timeFormat} options={APPEARANCE_OPTIONS.timeFormat} onChange={(v) => change({ timeFormat: v })} label="Time format" className="ap-select ap-select--small" />
              </Row>
            </ul>
          </WsPanel>

          <WsPanel icon="userCheck" title="Accessibility" delay={0.28}>
            <ul className="ap-rows">
              <Row icon="target" title="High Contrast" text="Increase contrast for better readability.">
                <Toggle checked={prefs.contrast} onChange={(v) => change({ contrast: v }, `High contrast ${v ? 'on' : 'off'}.`)} label="High contrast" />
              </Row>
              <Row icon="layers" title="Reduce Motion" text="Minimize animations and transitions.">
                <Toggle checked={prefs.motion} onChange={(v) => change({ motion: v }, `Reduce motion ${v ? 'on' : 'off'}.`)} label="Reduce motion" />
              </Row>
            </ul>
          </WsPanel>
        </div>
      </div>

      <Toast message={toast} onDone={() => setToast('')} />
    </>
  )
}
