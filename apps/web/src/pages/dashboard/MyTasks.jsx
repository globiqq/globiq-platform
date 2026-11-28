import { loadList } from './sentinel/storage.js'
import { useMemo, useState } from 'react'

import Icon from '../../components/common/Icon.jsx'

import { Donut, Legend } from './Charts.jsx'
import { DEADLINES, TASK_PROGRESS, TASK_STATS, TASKS } from './dashboardData.js'
import { Avatar, MiniSelect, PageHead, Panel, StatRow, Status } from './parts.jsx'

const PRIORITY_ICON = { High: 'flame', Medium: 'flag', Low: 'leaf' }
const PRIORITY_RANK = { High: 0, Medium: 1, Low: 2 }

// ------------------------------------------------------------
// Overview -> My Tasks: the task list (filter, sort, tick off),
// progress donut and upcoming deadlines.
// ------------------------------------------------------------
export default function MyTasks() {
  const [tasks, setTasks] = useState(() => [...TASKS, ...loadList('sx-tasks')])
  const [priority, setPriority] = useState('Priority')
  const [status, setStatus] = useState('Status')
  const [team, setTeam] = useState('Team')
  const [sort, setSort] = useState('Sort: Due Date (Asc)')
  const [week, setWeek] = useState('This Week')

  const toggle = (id) =>
    setTasks((list) =>
      list.map((task) =>
        task.id === id
          ? {
              ...task,
              done: !task.done,
              status: task.done ? (TASKS.find((t) => t.id === id)?.status || 'Not Started') : 'Completed',
            }
          : task,
      ),
    )

  const people = [...new Set(tasks.map((task) => task.who))]
  const statuses = [...new Set(tasks.map((task) => task.status))]

  const visible = useMemo(() => {
    let list = tasks.filter(
      (task) =>
        (priority === 'Priority' || task.priority === priority) &&
        (status === 'Status' || task.status === status) &&
        (team === 'Team' || task.who === team),
    )
    if (sort === 'Sort: Priority') {
      list = [...list].sort((a, b) => PRIORITY_RANK[a.priority] - PRIORITY_RANK[b.priority])
    }
    return list
  }, [tasks, priority, status, team, sort])

  return (
    <>
      <PageHead
        icon="clipboardCheck"
        titleA="My"
        titleB="Tasks"
        text="Manage, track, and complete your trade operation tasks in one place."
      />

      <StatRow stats={TASK_STATS} />

      <div className="db-grid db-grid--tasks">
        <Panel
          icon="list"
          title={`Task List (${visible.length})`}
          delay={0.3}
          className="db-panel--feed"
          action={
            <div className="db-task-filters">
              <Icon name="filter" size={20} className="db-text--maroon" />
              <MiniSelect label="Priority" value={priority} onChange={setPriority} options={['Priority', 'High', 'Medium', 'Low']} />
              <MiniSelect label="Status" value={status} onChange={setStatus} options={['Status', ...statuses]} />
              <MiniSelect label="Team" value={team} onChange={setTeam} options={['Team', ...people]} />
              <MiniSelect label="Sort" value={sort} onChange={setSort} options={['Sort: Due Date (Asc)', 'Sort: Priority']} />
            </div>
          }
        >
          {visible.length === 0 ? (
            <p className="db-empty">No tasks match these filters.</p>
          ) : (
            <ul className="db-tasks">
              {visible.map((task, index) => (
                <li key={task.id} className={`db-tasks__row${task.done ? ' is-done' : ''}`} style={{ '--d': `${0.35 + index * 0.05}s` }}>
                  <label className="db-tasks__check">
                    <input type="checkbox" checked={task.done} onChange={() => toggle(task.id)} />
                    <span className="db-check" aria-hidden="true">
                      <Icon name="check" size={14} strokeWidth={3} />
                    </span>
                    <span className="sr-only">Done: {task.title}</span>
                  </label>
                  <span className="db-tasks__main">
                    <strong>{task.title}</strong>
                    <small>{task.meta}</small>
                  </span>
                  <span className={`db-priority db-priority--${task.priority.toLowerCase()}`}>
                    <Icon name={PRIORITY_ICON[task.priority]} size={15} strokeWidth={1.9} />
                    {task.priority}
                  </span>
                  <span className="db-tasks__who">
                    <Avatar initials={task.initials} />
                    <span>
                      <b>{task.who}</b>
                      <small>{task.role}</small>
                    </span>
                  </span>
                  <span className={`db-tasks__due${task.dueTone ? ` db-text--${task.dueTone}` : ''}`}>
                    <Icon name="calendar" size={16} strokeWidth={1.8} />
                    {task.done ? task.due.replace('Due', 'Completed') : task.due}
                  </span>
                  <Status>{task.status}</Status>
                </li>
              ))}
            </ul>
          )}
        </Panel>

        <div className="db-stack">
          <Panel
            icon="barChart"
            title="Task Progress"
            delay={0.36}
            action={<MiniSelect label="Period" value={week} onChange={setWeek} options={['This Week', 'Last Week', 'This Month']} />}
          >
            <div className="db-donut-row">
              <Donut data={TASK_PROGRESS} size={148} />
              <Legend data={TASK_PROGRESS} />
            </div>
          </Panel>

          <Panel icon="calendarCheck" title="Upcoming Deadlines" link={{ label: 'View All', to: '/dashboard/tasks' }} delay={0.42}>
            <ul className="db-deadlines">
              {DEADLINES.map((item) => (
                <li key={item.title}>
                  <span className="db-act-icon db-act-icon--ok">
                    <Icon name="fileText" size={20} strokeWidth={1.7} />
                  </span>
                  <span className="db-deadlines__text">
                    <strong>{item.title}</strong>
                    <small>{item.ref}</small>
                  </span>
                  <span className={`db-status db-status--${item.tone}`}>
                    <Icon name="calendar" size={14} strokeWidth={1.8} />
                    {item.due}
                  </span>
                </li>
              ))}
            </ul>
          </Panel>
        </div>
      </div>
    </>
  )
}
