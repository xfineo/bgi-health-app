import { useState } from 'react'
import { ArrowRight, Award, Compass, Map, Play, Sparkles, Swords, Target } from 'lucide-react'
import { DEFAULT_GEAR, DEMO_PROFILE, INITIAL_TASKS, SPORTS } from '../data/content'
import { emptyDay } from '../lib/engine'
import { estimateStamina, initialWatchState } from '../lib/watch'
import GameScene from './GameScene'
import type { UserProfile, WatchState } from '../types'

export default function StartScreen({ onStart, onStartDay, onDemo }: { onStart: () => void; onStartDay: (sport: string) => void; onDemo: (profile: UserProfile) => void }) {
  const [gear, setGear] = useState(DEFAULT_GEAR)
  const [sport, setSport] = useState('hiking')
  const [coachHint, setCoachHint] = useState(false)
  const [watch, setWatch] = useState<WatchState>(initialWatchState)
  const [day] = useState(emptyDay)
  const stamina = estimateStamina(day, watch)
  return <main className="start-screen">
    <header className="start-brand"><span><Compass size={23} />DAYWEAVE</span><small>连续世界 · 独立原型</small></header>
    <div className="start-layout">
      <section className="start-hero">
        <GameScene day={day} stamina={stamina} staminaSource={watch.heartRate !== null ? 'heart_rate' : 'estimate'} gear={gear} onGearChange={setGear} activeKcal={0} goal={{ title: '建立今天的目标', target: '从 45 分钟自由活动开始' }} tasks={INITIAL_TASKS} recoveryFocus={null} onOpenQuests={onStart} onOpenCoach={() => setCoachHint((value) => !value)} watch={watch} onWatchChange={setWatch} activity={<section className="activity-panel start-panel"><div><p className="overline">CONTINUOUS DAY</p><h2>开始今天的连续活动</h2><p>首次先建立目标，随后按所选项目开始记录。</p></div><div className="start-controls"><select value={sport} onChange={(event) => setSport(event.target.value)} aria-label="选择开始的活动">{SPORTS.filter((item) => !['rest', 'vehicle', 'unknown'].includes(item.id)).map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}</select><button className="button-primary" onClick={() => onStartDay(sport)}><Play size={17} />开始日活</button></div></section>} />
        {coachHint && <div className="start-coach-popover" role="status"><Sparkles size={17} /><div><strong>小织</strong><p>我会陪你安排运动、补给和恢复。点右侧边条，就可以选择项目开始。</p></div><button onClick={() => setCoachHint(false)} aria-label="关闭小织介绍">知道了</button></div>}
      </section>
      <section className="start-menu">
        <p className="overline">CONTINUOUS WORLD</p>
        <h1>你的连续世界</h1>
        <p className="start-lead">不是完成一次运动，而是把一整天玩成一段旅程。切换活动、随手补给、接受委托，累了就先恢复。</p>
        <div className="start-quest-preview">
          <article className="quest-main"><Target size={19} /><div><span>主线委托</span><strong>建立今天的目标</strong><small>从 45 分钟自由活动开始</small></div><ArrowRight size={17} /></article>
          <article><Sparkles size={19} /><div><span>随行教练</span><strong>小织已经就位</strong><small>语音提醒、恢复改派和安全陪伴</small></div></article>
          <article><Map size={19} /><div><span>自由探索</span><strong>运动、饮食、休息连续发生</strong><small>一次开始，不反复切换项目</small></div></article>
        </div>
        <div className="start-actions">
          <button className="button-primary" onClick={onStart}><Play size={18} />开始新旅程<ArrowRight size={18} /></button>
          <button className="button-secondary" onClick={() => onDemo(DEMO_PROFILE)}><Swords size={17} />使用示例直接探索</button>
        </div>
        <details className="start-howto"><summary>先了解这个世界怎么玩<ArrowRight size={15} /></summary><div><p><strong>一次开始，连续记录：</strong>爬山、骑行、跑步、饮食和休息都在同一条时间线上。</p><p><strong>目标驱动任务：</strong>完成小任务会改变后续委托，恢复需求会优先覆盖冲突训练。</p><p><strong>演示边界：</strong>当前使用模拟活动和估算数据，不提供医疗诊断或安全保证。</p></div></details>
        <div className="start-footnote"><Award size={15} /><span>完成活动可推进任务、解锁勋章和收集代币。</span></div>
      </section>
    </div>
  </main>
}
