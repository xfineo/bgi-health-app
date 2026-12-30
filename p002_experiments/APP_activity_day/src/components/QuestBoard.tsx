import { Activity, BookOpenCheck, Check, Compass, HeartPulse, LockKeyhole, RotateCcw } from 'lucide-react'
import type { ChainType, Task } from '../types'

const CHAINS: Array<{ id: ChainType; title: string; icon: typeof Activity }> = [
  { id: 'recovery', title: '恢复优先', icon: HeartPulse },
  { id: 'main', title: '主目标', icon: BookOpenCheck },
  { id: 'habit', title: '日常习惯', icon: Check },
  { id: 'exploration', title: '探索线', icon: Compass },
]

export default function QuestBoard({ tasks, recoveryFocus, onClearRecovery }: { tasks: Task[]; recoveryFocus: string | null; onClearRecovery: () => void }) {
  return <section className="quest-board">
    <div className="section-heading"><div><p className="overline">QUEST GRAPH</p><h2>今日委托</h2></div><span>{tasks.filter((task) => task.status === 'done').length} / {tasks.length} 已完成</span></div>
    {recoveryFocus && <div className="recovery-banner"><HeartPulse size={18} /><div><strong>{recoveryFocus}恢复已置顶</strong><span>冲突任务已暂停，状态复查后可恢复任务图。</span></div><button onClick={onClearRecovery}><RotateCcw size={15} />重新评估</button></div>}
    <div className="quest-chains">
      {CHAINS.map((chain) => {
        const Icon = chain.icon
        const chainTasks = tasks.filter((task) => task.chain === chain.id)
        if (!chainTasks.length) return null
        return <div className={`quest-chain chain-${chain.id}`} key={chain.id}>
          <div className="chain-title"><Icon size={17} /><strong>{chain.title}</strong><span>{chainTasks.length} 条任务</span></div>
          {chainTasks.map((task) => {
            const percentage = Math.min(100, Math.round(task.progress / task.target * 100))
            return <article className={`quest-task ${task.status}`} key={task.id}>
              <div className="task-top"><div><small className={`task-origin ${task.chain}`}>{task.chain === 'main' ? '主线每日步骤' : task.chain === 'recovery' ? '规则支线 · 恢复置顶' : task.origin === 'ai' ? 'AI 建议 · 演示 · 平行' : '规则支线 · 选做'}</small><strong>{task.title}</strong><span>{task.detail}</span></div>{task.status === 'paused' ? <LockKeyhole size={17} /> : task.status === 'done' ? <Check size={18} /> : <span className="task-count">{task.progress}{['food_logs', 'water_logs', 'recovery_actions'].includes(task.metric) ? '' : '′'} / {task.target}{['food_logs', 'water_logs', 'recovery_actions'].includes(task.metric) ? '' : '′'}</span>}</div>
              <div className="task-progress" aria-label={`${percentage}%`}><span style={{ width: `${percentage}%` }} /></div>
              {task.status === 'paused' && <small className="task-paused-note">等待恢复复核，不计为失败</small>}
            </article>
          })}
        </div>
      })}
    </div>
  </section>
}
