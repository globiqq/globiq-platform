import { useState } from 'react'

import Icon from '../../../components/common/Icon.jsx'
import { Donut, Legend } from '../Charts.jsx'
import { ActivityIcon, MiniSelect, PageHead, Panel, StatRow, Status } from '../parts.jsx'

import { DOC_ACTIVITY, DOC_INSIGHTS, OVERVIEW_STATS, PIPELINE, PROCESSING_STATUS } from './docData.js'

import './documents.css'

// ------------------------------------------------------------
// Document Agent -> Overview
// ------------------------------------------------------------
export default function DocOverview() {
  const [period, setPeriod] = useState('Today')

  return (
    <>
      <PageHead
        icon="layers"
        titleA="Document"
        titleB="Agent"
        text="AI-powered document processing and trade compliance review."
      />

      <StatRow stats={OVERVIEW_STATS} />

      <div className="dc-grid dc-grid--overview">
        <div className="db-stack">
          <Panel
            icon="layers"
            title="Processing Status"
            className="dc-status"
            delay={0.3}
            action={
              <MiniSelect
                label="Period"
                value={period}
                onChange={setPeriod}
                options={['Today', 'This Week', 'This Month']}
              />
            }
          >
            <div className="dc-status__body">
              <div className="db-donut-row">
                <Donut data={PROCESSING_STATUS} size={150} />
                <Legend data={PROCESSING_STATUS} />
              </div>

              <ol className="dc-pipeline">
                {PIPELINE.map((step, index) => (
                  <li key={step.label} className={`is-${step.state}`} style={{ '--d': `${0.6 + index * 0.12}s` }}>
                    <span className="dc-pipeline__icon">
                      <Icon name={step.icon} size={24} strokeWidth={1.7} />
                      {step.state === 'done' && (
                        <i>
                          <Icon name="check" size={10} strokeWidth={3.4} />
                        </i>
                      )}
                    </span>
                    <span>{step.label}</span>
                  </li>
                ))}
              </ol>
            </div>
          </Panel>

          <Panel
            icon="list"
            title="Recent Activity"
            link={{ label: 'View All', to: '/dashboard/documents/history' }}
            className="dc-activity"
            delay={0.42}
          >
            <ul className="db-timeline">
              {DOC_ACTIVITY.map((item) => (
                <li key={item.title} className={`db-timeline__row dc-timeline__row db-timeline__row--${item.kind}`}>
                  <ActivityIcon kind={item.kind === 'warn' ? 'warn' : 'ok'} icon={item.icon} />
                  <span className="db-timeline__text">
                    <strong>{item.title}</strong>
                    <small>{item.meta}</small>
                  </span>
                  <span className="db-timeline__time">{item.time}</span>
                  <Status>{item.status}</Status>
                </li>
              ))}
            </ul>
          </Panel>
        </div>

        <div className="db-stack">
          <Panel icon="sparkle" title="AI Document Insights" className="dc-insights" delay={0.36}>
            <ul className="dc-insights__list">
              {DOC_INSIGHTS.map((item) => (
                <li key={item.title}>
                  <span className={`db-act-icon db-tone--${item.tone}`}>
                    <Icon name={item.icon} size={22} strokeWidth={2} />
                  </span>
                  <span>
                    <strong>{item.title}</strong>
                    <small>{item.text}</small>
                  </span>
                  <em className={`db-status db-status--${item.tone}`}>{item.value}</em>
                </li>
              ))}
            </ul>
          </Panel>

          <section className="db-card dc-human" style={{ '--d': '0.48s' }}>
            <h3>
              <Icon name="users" size={30} strokeWidth={1.6} />
              AI Results Require Human Review
              <Icon name="info" size={22} strokeWidth={1.7} className="dc-human__info" />
            </h3>
            <p>
              AI analysis provides a structured review and flags potential issues, but the final decision and approval
              must be made by a human reviewer.
            </p>
          </section>
        </div>
      </div>
    </>
  )
}
