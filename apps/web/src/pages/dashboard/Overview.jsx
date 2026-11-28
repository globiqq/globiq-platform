import { useState } from 'react'
import { Link } from 'react-router-dom'

import Icon from '../../components/common/Icon.jsx'

import { Donut, Legend } from './Charts.jsx'
import { DOC_STATUS, OVERVIEW_STATS, QUICK_ACTIONS, RECENT_SHORT, TASKS_SHORT, USER } from './dashboardData.js'
import { ActivityIcon, MiniSelect, PageHead, Panel, StatRow } from './parts.jsx'

// ------------------------------------------------------------
// Overview -> Dashboard: numbers, quick actions, recent activity,
// my tasks and the documents donut.
// ------------------------------------------------------------
export default function Overview() {
  const [tasks, setTasks] = useState(TASKS_SHORT)
  const [period, setPeriod] = useState('This Month')

  const toggle = (id) => setTasks((list) => list.map((task) => (task.id === id ? { ...task, done: !task.done } : task)))

  return (
    <>
      <PageHead
        titleA="Welcome back,"
        titleB={USER.firstName}
        extra={
          <span className="db-wave" role="img" aria-label="waving hand">
            👋
          </span>
        }
        text="Here’s what’s happening with your trade operations today."
      />

      <StatRow stats={OVERVIEW_STATS} />

      <h3 className="db-section-title">
        <Icon name="lightning" size={26} strokeWidth={1.8} /> Quick Actions
      </h3>

      <div className="db-quick">
        {QUICK_ACTIONS.map((action, index) => (
          <Link
            key={action.title}
            to={action.to}
            className={`db-card db-quick__item${action.primary ? ' is-primary' : ''}`}
            style={{ '--d': `${0.25 + index * 0.06}s` }}
          >
            <Icon name={action.icon} size={34} strokeWidth={1.6} className="db-quick__icon" />
            <span className="db-quick__text">
              <strong>{action.title}</strong>
              <small>{action.text}</small>
            </span>
            <span className="db-quick__go">
              <Icon name="arrowRight" size={18} strokeWidth={2.2} />
            </span>
          </Link>
        ))}
      </div>

      <div className="db-grid db-grid--overview">
        <Panel icon="list" title="Recent Activity" link={{ label: 'View All', to: '/dashboard/activity' }} delay={0.35}>
          <ul className="db-timeline">
            {RECENT_SHORT.map((item) => (
              <li key={item.title} className={`db-timeline__row db-timeline__row--${item.kind}`}>
                <ActivityIcon kind={item.kind} icon={item.icon} />
                <span className="db-timeline__text">
                  <strong>{item.title}</strong>
                  <small>
                    {item.meta}
                    {item.note && (
                      <>
                        {' • '}
                        <span className={item.noteTone ? `db-text--${item.noteTone}` : ''}>{item.note}</span>
                      </>
                    )}
                  </small>
                </span>
                <span className="db-timeline__time">{item.time}</span>
              </li>
            ))}
          </ul>
        </Panel>

        <Panel icon="clipboardCheck" title="My Tasks" link={{ label: 'View All', to: '/dashboard/tasks' }} delay={0.42}>
          <ul className="db-checklist">
            {tasks.map((task) => (
              <li key={task.id} className={task.done ? 'is-done' : ''}>
                <label>
                  <input type="checkbox" checked={task.done} onChange={() => toggle(task.id)} />
                  <span className="db-check" aria-hidden="true">
                    <Icon name="check" size={14} strokeWidth={3} />
                  </span>
                  <span className="db-checklist__title">{task.title}</span>
                </label>
                <span className={`db-status db-status--${task.done ? 'green' : task.tone}`}>{task.done ? 'Completed' : task.due}</span>
              </li>
            ))}
          </ul>
        </Panel>

        <Panel
          icon="barChart"
          title="Trade Insights"
          delay={0.49}
          action={<MiniSelect label="Period" value={period} onChange={setPeriod} options={['This Month', 'Last Month', 'This Quarter']} />}
        >
          <div className="db-donut-row">
            <Donut data={DOC_STATUS} size={150} />
            <Legend data={DOC_STATUS} />
          </div>
        </Panel>
      </div>
    </>
  )
}
