import { useState } from 'react'
import { Link } from 'react-router-dom'

import Icon from '../../components/common/Icon.jsx'

import { BarChart, Donut, Legend, LineChart } from './Charts.jsx'
import {
  ALERTS,
  CASES_BY_REGION,
  CHANGES,
  COMPLIANCE,
  DOCS_OVER_TIME,
  INSIGHT_STATS,
  OPPORTUNITIES,
  TAKEAWAYS,
} from './dashboardData.js'
import { MiniSelect, PageHead, Panel, StatRow } from './parts.jsx'

const PERIODS = ['This Month', 'Last Month', 'This Quarter']

// ------------------------------------------------------------
// Overview -> Insights: charts, AI recommendations, compliance
// and the top trade opportunities.
// ------------------------------------------------------------
export default function Insights() {
  const [p1, setP1] = useState(PERIODS[0])
  const [p2, setP2] = useState(PERIODS[0])
  const [p3, setP3] = useState(PERIODS[0])
  const [p4, setP4] = useState(PERIODS[0])

  return (
    <>
      <PageHead
        titleA="Trade"
        titleB="Insights"
        extra={<Icon name="barChart" size={34} strokeWidth={2} className="db-head__after" />}
        text="Monitor trade performance, document flow, and compliance at a glance."
      />

      <StatRow stats={INSIGHT_STATS} />

      <div className="db-grid db-grid--insights">
        <Panel
          icon="barChart"
          title="Documents Processed Over Time"
          delay={0.3}
          className="db-area-a"
          action={<MiniSelect label="Period" value={p1} onChange={setP1} options={PERIODS} />}
        >
          <LineChart data={DOCS_OVER_TIME} width={460} height={210} label="Documents processed per day" />
        </Panel>

        <Panel
          icon="globe"
          title="Trade Cases by Region"
          delay={0.36}
          className="db-area-b"
          action={<MiniSelect label="Period" value={p2} onChange={setP2} options={PERIODS} />}
        >
          <BarChart data={CASES_BY_REGION} label="Trade cases by region" />
        </Panel>

        <Panel icon="sparkle" title="AI Insights & Recommendations" delay={0.42} className="db-area-c db-ai">
          <div className="db-ai__box db-ai__box--green">
            <h4>
              <Icon name="target" size={20} strokeWidth={1.9} /> Key Takeaways
            </h4>
            <ul className="db-ai__list">
              {TAKEAWAYS.map((text) => (
                <li key={text}>{text}</li>
              ))}
            </ul>
          </div>

          <div className="db-ai__box db-ai__box--rose">
            <h4>
              <Icon name="bell" size={20} strokeWidth={1.9} /> Active Alerts
            </h4>
            <ul className="db-ai__alerts">
              {ALERTS.map((alert) => (
                <li key={alert.title}>
                  <Link to="/dashboard/tasks">
                    <Icon name="alert" size={24} strokeWidth={1.8} className={`db-text--${alert.tone}`} />
                    <span>
                      <strong>{alert.title}</strong>
                      <small>{alert.text}</small>
                    </span>
                    <span className="db-round-go">
                      <Icon name="arrowRight" size={15} strokeWidth={2.2} />
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          </div>

          <div className="db-ai__box db-ai__box--green">
            <h4>
              <Icon name="trendUp" size={20} strokeWidth={1.9} /> Notable Changes
            </h4>
            <ul className="db-ai__changes">
              {CHANGES.map((change) => (
                <li key={change.text}>
                  <b className={change.up ? 'db-text--green' : 'db-text--maroon'}>
                    <Icon name="chevronDown" size={16} strokeWidth={2.6} className={change.up ? 'is-up' : ''} />
                    {change.value}
                  </b>
                  <span>{change.text}</span>
                </li>
              ))}
            </ul>
          </div>
        </Panel>

        <Panel
          icon="shieldCheck"
          title="Compliance Breakdown"
          delay={0.48}
          className="db-area-d"
          action={<MiniSelect label="Period" value={p3} onChange={setP3} options={PERIODS} />}
        >
          <div className="db-donut-row">
            <Donut data={COMPLIANCE} size={170} thickness={22} />
            <Legend data={COMPLIANCE} />
          </div>
        </Panel>

        <Panel
          icon="trendUp"
          title="Top Trade Opportunities"
          delay={0.54}
          className="db-area-e"
          action={<MiniSelect label="Period" value={p4} onChange={setP4} options={PERIODS} />}
        >
          <ul className="db-opps">
            {OPPORTUNITIES.map((item) => (
              <li key={item.title}>
                <Link to="/dashboard/search">
                  <span className="db-act-icon db-act-icon--ok">
                    <Icon name="cube" size={20} strokeWidth={1.7} />
                  </span>
                  <span className="db-opps__text">
                    <strong>{item.title}</strong>
                    <small>{item.text}</small>
                  </span>
                  <span className="db-status db-status--green">{item.value}</span>
                  <span className="db-round-go">
                    <Icon name="arrowRight" size={15} strokeWidth={2.2} />
                  </span>
                </Link>
              </li>
            ))}
          </ul>
        </Panel>
      </div>
    </>
  )
}
