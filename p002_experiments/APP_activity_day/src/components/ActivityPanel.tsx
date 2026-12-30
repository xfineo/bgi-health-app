import { useState } from 'react'
import { Activity, CheckCircle2, ChevronRight, Coffee, FastForward, HeartPulse, Pause, Play, Plus, Square, TimerReset } from 'lucide-react'
import { SPORTS } from '../data/content'
import type { ActivityDay } from '../types'

export default function ActivityPanel({ day, onStart, onPause, onResume, onFinish, onAdvance, onAddEvent, onRecovery, onOpenReview, externalRecordActions = false }: {
  day: ActivityDay
  onStart: (sport: string) => void
  onPause: () => void
  onResume: () => void
  onFinish: () => void
  onAdvance: () => void
  onAddEvent: (kind: 'food' | 'water' | 'feeling') => void
  onRecovery: (focus: string) => void
  onOpenReview: () => void
  externalRecordActions?: boolean
}) {
  const [sport, setSport] = useState('hiking')
  const [focus, setFocus] = useState('下肢肌群')
  if (day.status === 'inactive') return <section className="activity-panel start-panel">
    <div><p className="overline">CONTINUOUS DAY</p><h2>开始今天的连续活动</h2><p>开始后可随时切换项目、插话记录，只有主动暂停才停止计入。</p></div>
    <div className="start-controls"><select value={sport} onChange={(event) => setSport(event.target.value)} aria-label="选择开始的活动">{SPORTS.filter((item) => !['rest', 'vehicle', 'unknown'].includes(item.id)).map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}</select><button className="button-primary" onClick={() => onStart(sport)}><Play size={17} />开始日活</button></div>
  </section>

  if (day.status === 'review') return <section className="activity-panel"><div><p className="overline">DAY REVIEW</p><h2>今天等待你的回顾</h2><p>检查分段、修正分类，确认后再写入历史并结算奖励。</p></div><button className="button-primary" onClick={onOpenReview}>打开回顾<CheckCircle2 size={17} /></button></section>

  const paused = day.status === 'paused'
  return <section className={`activity-panel ${paused ? 'is-paused' : ''}`}>
    <div className="activity-status-row"><div><p className="overline">CONTINUOUS DAY</p><h2>{paused ? '记录已暂停' : '连续记录中'}</h2><p>{paused ? '暂停后的活动不会计入本次热量、任务、代币或勋章。' : '模拟传感器正在生成本次活动数据。'}</p></div><span className={`status-pill ${paused ? 'paused' : 'active'}`}>{paused ? <Pause size={14} /> : <Activity size={14} />}{paused ? '已暂停' : '记录中'}</span></div>
    {!externalRecordActions && <div className="activity-actions">
      {!paused ? <button className="button-secondary activity-pause" onClick={onPause}><Pause size={17} />暂停记录</button> : <button className="button-primary activity-pause" onClick={onResume}><Play size={17} />继续记录</button>}
      <button className="button-secondary activity-advance" onClick={onAdvance} disabled={paused}><FastForward size={17} />演示推进 5 分钟</button>
      <button className="button-danger-quiet activity-finish" onClick={onFinish}><Square size={15} />结束并回顾</button>
    </div>}
    {externalRecordActions && <button className="button-secondary activity-advance-inline" onClick={onAdvance} disabled={paused}><FastForward size={17} />演示推进 5 分钟</button>}
    <div className="event-actions"><span><Plus size={15} />插入事件</span><button onClick={() => onAddEvent('water')} disabled={paused}>喝水</button><button onClick={() => onAddEvent('food')} disabled={paused}><Coffee size={14} />吃点东西</button><button onClick={() => onAddEvent('feeling')} disabled={paused}>有点累</button></div>
    <details className="demo-tools"><summary><TimerReset size={15} />演示：注入恢复信号<ChevronRight size={14} /></summary><div><select value={focus} onChange={(event) => setFocus(event.target.value)} aria-label="选择恢复对象">{['下肢肌群', '上肢推拉', '核心肌群', '心肺负荷', '整体疲劳'].map((item) => <option key={item}>{item}</option>)}</select><button onClick={() => onRecovery(focus)} disabled={paused}><HeartPulse size={15} />触发恢复改派</button></div></details>
  </section>
}
