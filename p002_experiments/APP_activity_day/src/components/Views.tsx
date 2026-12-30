import { useState } from 'react'
import type { FormEvent } from 'react'
import { Award, Check, Database, Download, Flag, History, Lock, ShieldCheck, UserRound } from 'lucide-react'
import { GOALS, SPORT_NAME } from '../data/content'
import type { AppSnapshot, GoalType, UserProfile } from '../types'

export function HistoryView({ history }: { history: AppSnapshot['history'] }) {
  return <section><div className="section-heading"><div><p className="overline">ARCHIVE</p><h2>当日历史</h2><p>只有经过回顾确认的记录才会出现在这里。</p></div><History size={27} /></div>
    {!history.length ? <div className="empty-state"><History size={28} /><strong>还没有已确认的历史</strong><p>完成一次连续活动并确认报告后，再来这里查看。</p></div> : <div className="history-list">{history.map((day) => <article key={day.id}><div><small>{new Date(day.endedAt).toLocaleString('zh-CN')}</small><strong>{day.sportTypes.map((type) => SPORT_NAME[type]).filter(Boolean).join('、') || '空记录'}</strong><span><Check size={14} />已确认</span></div><dl><div><dt>时长</dt><dd>{day.minutes} 分钟</dd></div><div><dt>活动消耗</dt><dd>{day.activeKcal} kcal</dd></div><div><dt>摄入</dt><dd>{day.intakeKcal} kcal</dd></div></dl></article>)}</div>}
  </section>
}

export function AchievementsView({ achievements, tokens }: { achievements: AppSnapshot['achievements']; tokens: number }) {
  return <section><div className="section-heading"><div><p className="overline">MILESTONES</p><h2>成就勋章墙</h2><p>恢复、真实记录和安全选择同样值得被看见。</p></div><div className="token-balance"><Award size={18} /><strong>{tokens}</strong><span>代币</span></div></div>
    <div className="medal-grid">{achievements.map((item) => <article className={`medal-card ${item.unlockedAt ? 'unlocked' : 'locked'}`} key={item.id}><div className="medal-emblem">{item.unlockedAt ? <Award size={30} /> : <Lock size={24} />}</div><strong>{item.title}</strong><p>{item.description}</p><small>{item.unlockedAt ? `${new Date(item.unlockedAt).toLocaleDateString('zh-CN')} 解锁` : '尚未解锁'}</small></article>)}</div>
  </section>
}

export function DataView({ snapshot, onExport, onReset }: { snapshot: AppSnapshot; onExport: () => void; onReset: () => void }) {
  return <section><div className="section-heading"><div><p className="overline">DATA BRIDGE</p><h2>数据与主体桥接</h2><p>原型暂不修改主体 APP，通过版本化 JSON 快照预留后续连接。</p></div><Database size={27} /></div>
    <div className="data-bridge-card"><div><ShieldCheck size={22} /><div><strong>当前契约：activity-day-v1</strong><p>包含目标、活动段、生活事件、任务、恢复、代币、勋章与历史。浏览器内使用 IndexedDB 持久化。</p></div></div><dl><div><dt>活动段</dt><dd>{snapshot.day.segments.length}</dd></div><div><dt>生活事件</dt><dd>{snapshot.day.events.length}</dd></div><div><dt>历史记录</dt><dd>{snapshot.history.length}</dd></div><div><dt>主体连接</dt><dd>未连接</dd></div></dl><button className="button-primary" onClick={onExport}><Download size={17} />导出 JSON 快照</button></div>
    <div className="bridge-code"><code>window.ActivityDayBridge.getSnapshot()</code><span>供后续主体 APP 读取同一数据契约</span></div>
    <details className="reset-zone"><summary>原型数据管理</summary><p>重置会清除此浏览器中的问卷、活动和历史，不影响其他 APP。</p><button className="button-danger-quiet" onClick={onReset}>重置独立原型</button></details>
  </section>
}


export function ProfileView({ snapshot, onSaveGoal, onExport, onReset }: {
  snapshot: AppSnapshot
  onSaveGoal: (profile: UserProfile) => void
  onExport: () => void
  onReset: () => void
}) {
  const [goalType, setGoalType] = useState<GoalType>(snapshot.profile?.goalType ?? 'endurance')
  const [minutes, setMinutes] = useState(snapshot.profile?.minutesPerDay ?? 45)
  const [saved, setSaved] = useState(false)
  const selectedGoal = GOALS.find((goal) => goal.id === goalType)
  const saveGoal = (event: FormEvent) => {
    event.preventDefault()
    if (!snapshot.profile || minutes < 10 || minutes > 300) return
    onSaveGoal({ ...snapshot.profile, goalType, minutesPerDay: minutes, goalVersion: snapshot.profile.goalVersion + 1 })
    setSaved(true)
  }
  return <div className="profile-view">
    <section className="profile-goal-card"><div className="section-heading"><div><p className="overline">MY MAIN QUEST</p><h2>我的主线目标</h2><p>问卷建立的主线会固定显示在旅途左上角，只有在这里保存后才会改写。</p></div><UserRound size={27} /></div>
      <form onSubmit={saveGoal}>
        <label><span><Flag size={15} />主线方向</span><select value={goalType} onChange={(event) => { setGoalType(event.target.value as GoalType); setSaved(false) }}>{GOALS.map((goal) => <option key={goal.id} value={goal.id}>{goal.title}</option>)}</select></label>
        <label><span>每日活动目标（分钟）</span><input type="number" min={10} max={300} step={5} value={minutes} required onChange={(event) => { setMinutes(Number(event.target.value)); setSaved(false) }} /></label>
        <div className="profile-goal-preview"><strong>{selectedGoal?.title}</strong><p>{selectedGoal?.description}。{selectedGoal?.target}</p></div>
        <button className="button-primary" type="submit" disabled={!snapshot.profile || minutes < 10 || minutes > 300}>{saved ? <Check size={17} /> : <Flag size={17} />}{saved ? '主线已更新' : '保存主线目标'}</button>
        {saved && <p className="goal-save-note" role="status">已保存为新版本，今日活动和历史未清空；后续每日小任务按新目标推进。</p>}
      </form>
    </section>
    <AchievementsView achievements={snapshot.achievements} tokens={snapshot.tokens} />
    <DataView snapshot={snapshot} onExport={onExport} onReset={onReset} />
  </div>
}
