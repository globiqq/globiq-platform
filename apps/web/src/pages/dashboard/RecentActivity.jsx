import StyledSelect from '../../components/common/StyledSelect.jsx'
import { useMemo, useState } from 'react'

import Icon from '../../components/common/Icon.jsx'

import { Donut, Legend, LineChart } from './Charts.jsx'
import {
  ACTIVITY_BREAKDOWN,
  ACTIVITY_FEED,
  ACTIVITY_STATS,
  ACTIVITY_STATUSES,
  ACTIVITY_TREND,
  ACTIVITY_TYPES,
} from './dashboardData.js'
import { ActivityIcon, Avatar, MiniSelect, PageHead, Panel, StatRow, Status } from './parts.jsx'

const RANGES = ['Last 7 Days', 'Last 30 Days', 'This Month']
const RANGE_TEXT = {
  'Last 7 Days': 'Jan 17, 2025 – Jan 23, 2025',
  'Last 30 Days': 'Dec 25, 2024 – Jan 23, 2025',
  'This Month': 'Jan 1, 2025 – Jan 23, 2025',
}

function FilterSelect({ icon, value, options, onChange, label, sub }) {
  return (
    <label className="db-card db-filter">
      <Icon name={icon} size={24} strokeWidth={1.7} className="db-filter__icon" />
      <span className="db-filter__text">
        <span className="sr-only">{label}</span>
        <strong>{value}</strong>
        {sub && <small>{sub}</small>}
      </span>
      <Icon name="chevronDown" size={18} className="db-filter__chevron" />
      <StyledSelect value={value} onChange={(event) => onChange(event.target.value)}>
        {options.map((option) => (
          <option key={option}>{option}</option>
        ))}
      </StyledSelect>
    </label>
  )
}

// ------------------------------------------------------------
// Overview -> Recent Activity: filters, the activity table,
// a breakdown donut and the daily trend.
// ------------------------------------------------------------
export default function RecentActivity() {
  const [range, setRange] = useState(RANGES[0])
  const [type, setType] = useState(ACTIVITY_TYPES[0])
  const [status, setStatus] = useState(ACTIVITY_STATUSES[0])
  const [query, setQuery] = useState('')
  const [chartRange, setChartRange] = useState('Last 7 Days')
  const [trendMode, setTrendMode] = useState('Daily')

  const rows = useMemo(() => {
    const q = query.trim().toLowerCase()
    return ACTIVITY_FEED.filter((row) => {
      if (type !== ACTIVITY_TYPES[0] && row.type !== type) return false
      if (status !== ACTIVITY_STATUSES[0] && row.status !== status) return false
      if (q && !`${row.title} ${row.detail} ${row.ref} ${row.who}`.toLowerCase().includes(q)) return false
      return true
    })
  }, [type, status, query])

  return (
    <>
      <PageHead
        titleA="Recent"
        titleB="Activity"
        text="A real-time view of the latest actions, updates, and events across your trade operations."
      />

      <StatRow stats={ACTIVITY_STATS} />

      <div className="db-filters">
        <FilterSelect icon="calendar" label="Date range" value={range} sub={RANGE_TEXT[range]} options={RANGES} onChange={setRange} />
        <FilterSelect icon="layers" label="Activity type" value={type} options={ACTIVITY_TYPES} onChange={setType} />
        <FilterSelect icon="activity" label="Status" value={status} options={ACTIVITY_STATUSES} onChange={setStatus} />
        <label className="db-card db-search">
          <Icon name="search" size={22} strokeWidth={1.8} />
          <span className="sr-only">Search activity</span>
          <input
            type="search"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Search by document, case ID, supplier, or team member..."
          />
        </label>
      </div>

      <div className="db-grid db-grid--activity">
        <Panel icon="list" title="Activity Feed" link={{ label: 'View All Activity', to: '/dashboard/activity' }} delay={0.3} className="db-panel--feed">
          {rows.length === 0 ? (
            <p className="db-empty">No activity matches these filters.</p>
          ) : (
            <ul className="db-feed">
              {rows.map((row, index) => (
                <li key={`${row.title}-${index}`} className={`db-feed__row db-timeline__row--${row.kind}`} style={{ '--d': `${0.35 + index * 0.04}s` }}>
                  <ActivityIcon kind={row.kind} icon={row.icon} />
                  <span className="db-feed__main">
                    <strong>{row.title}</strong>
                    <small>{row.detail}</small>
                  </span>
                  <span className="db-feed__ref">
                    <Icon name="briefcase" size={15} strokeWidth={1.7} />
                    {row.ref}
                  </span>
                  <span className="db-feed__who">
                    <Avatar initials={row.initials} />
                    {row.who}
                  </span>
                  <span className="db-feed__time">{row.time}</span>
                  <Status>{row.status}</Status>
                </li>
              ))}
            </ul>
          )}
        </Panel>

        <div className="db-stack">
          <Panel
            icon="barChart"
            title="Activity Breakdown"
            delay={0.36}
            action={<MiniSelect label="Period" value={chartRange} onChange={setChartRange} options={RANGES} />}
          >
            <div className="db-donut-row">
              <Donut data={ACTIVITY_BREAKDOWN} size={148} />
              <Legend data={ACTIVITY_BREAKDOWN} />
            </div>
          </Panel>

          <Panel
            icon="trendUp"
            title="Activity Trend"
            delay={0.42}
            action={<MiniSelect label="Grouping" value={trendMode} onChange={setTrendMode} options={['Daily', 'Weekly']} />}
          >
            <LineChart data={ACTIVITY_TREND} width={420} height={210} label="Actions per day" />
          </Panel>
        </div>
      </div>
    </>
  )
}
