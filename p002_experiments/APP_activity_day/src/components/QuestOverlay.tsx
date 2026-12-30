import { useState } from 'react'
import { ArrowUpRight, Check, ChevronDown, ChevronUp, Flag, HeartPulse, LockKeyhole, Sparkles } from 'lucide-react'
import type { RecordingStatus, Task } from '../types'

function taskBadge(task: Task, recoveryFocus: string | null) {
  if (task.chain === 'recovery') return recoveryFocus ? '恢复置顶' : '规则支线'
  if (task.chain === 'habit') return '选做'
  if (task.origin === 'ai') return 'AI 建议 · 演示'
  return '平行支线'
}

export default function QuestOverlay({ goal, tasks, recoveryFocus, dayStatus, onOpenQuests }: {
  goal: { title: string; target: string } | undefined
  tasks: Task[]
  recoveryFocus: string | null
  dayStatus: RecordingStatus
  onOpenQuests: () => void
}) {
  const [expanded, setExpanded] = useState(false)
  const mainTasks = tasks.filter((task) => task.chain === 'main')
  const mainTask = tasks.find((task) => task.id === 'main-active') ?? mainTasks[0]
  const currentTask = dayStatus === 'active'
    ? recoveryFocus
      ? tasks.find((task) => task.chain === 'recovery' && task.status === 'active')
      : tasks.find((task) => task.id === 'main-active' && task.status === 'active') ?? tasks.filter((task) => task.status === 'active').sort((a, b) => b.priority - a.priority)[0]
    : undefined
  const focusTask = currentTask ?? mainTask
  const percentage = focusTask ? Math.min(100, Math.round(focusTask.progress / focusTask.target * 100)) : 0
  const sideTasks = tasks.filter((task) => task.chain !== 'main').sort((a, b) => b.priority - a.priority).slice(0, 3)

  if (!expanded) return <aside className="quest-overlay collapsed" aria-label="当前任务摘要">
    <button className="quest-collapsed-toggle" onClick={() => setExpanded(true)} aria-expanded="false">
      <Flag size={15} /><div><span>{currentTask ? '当前任务' : '主线进度'}</span><strong>{currentTask?.title ?? goal?.title ?? '建立今天的目标'}</strong><small>{focusTask ? `${Math.min(focusTask.progress, focusTask.target)} / ${focusTask.target}${['food_logs', 'recovery_actions', 'water_logs'].includes(focusTask.metric) ? ' 次' : ' 分钟'}` : goal?.target}</small><div className="quest-collapsed-progress"><i style={{ width: `${percentage}%` }} /></div></div><ChevronDown size={15} />
    </button>
    <button className="quest-collapsed-detail" onClick={onOpenQuests}>详细</button>
  </aside>

  return <aside className="quest-overlay expanded" aria-label="主线与今日任务">
    <button className="quest-overlay-main" onClick={onOpenQuests}>
      <Flag size={16} /><div><span>主线任务</span><strong>{goal?.title ?? '建立今天的目标'}</strong><small>{goal?.target ?? '从一次自由活动开始'}</small></div><ArrowUpRight size={15} />
    </button>
    <button className="quest-overlay-collapse" onClick={() => setExpanded(false)} aria-expanded="true"><ChevronUp size={14} />收起任务栏</button>
    <div className="quest-overlay-section"><div className="quest-overlay-heading"><span>今日小任务</span><small>主线在「我的」修改</small></div>
      {mainTasks.map((task) => <div className={`overlay-task ${task.status}`} key={task.id}>
        <span className="overlay-task-check">{task.status === 'done' ? <Check size={11} /> : task.status === 'paused' ? <LockKeyhole size={10} /> : null}</span>
        <div><strong>{task.title}</strong><small>{task.status === 'paused' ? '恢复后重新评估' : `${Math.min(task.progress, task.target)} / ${task.target}${['food_logs', 'recovery_actions', 'water_logs'].includes(task.metric) ? ' 次' : ' 分钟'}`}</small></div>
      </div>)}
    </div>
    <div className="quest-overlay-section side"><div className="quest-overlay-heading"><span>今日支线</span><small>{recoveryFocus ? '恢复优先' : '按今日状态调整'}</small></div>
      {sideTasks.map((task) => <div className={`overlay-task side-task ${task.status}`} key={task.id}>
        {task.chain === 'recovery' ? <HeartPulse size={12} /> : <Sparkles size={12} />}
        <div><span className={`side-badge ${task.chain}`}>{taskBadge(task, recoveryFocus)}</span><strong>{task.title}</strong><small>{task.status === 'paused' ? '已暂停，不影响主线' : task.detail}</small></div>
      </div>)}
    </div>
    <button className="quest-overlay-more" onClick={onOpenQuests}>委托详细<ArrowUpRight size={13} /></button>
  </aside>
}
