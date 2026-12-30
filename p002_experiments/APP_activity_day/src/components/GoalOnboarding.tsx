import { useState } from 'react'
import { ArrowLeft, ArrowRight, Check, Compass, ShieldCheck, Sparkles, Target } from 'lucide-react'
import { DEMO_PROFILE, GOALS, INVENTORY, SPORTS } from '../data/content'
import type { GoalType, UserProfile } from '../types'

export default function GoalOnboarding({ onComplete }: { onComplete: (profile: UserProfile) => void }) {
  const [step, setStep] = useState(0)
  const [goalType, setGoalType] = useState<GoalType | null>(null)
  const [minutesPerDay, setMinutesPerDay] = useState(45)
  const [preferredSports, setPreferredSports] = useState<string[]>(['hiking', 'running'])
  const [inventory, setInventory] = useState<string[]>(['水'])
  const [experience, setExperience] = useState<UserProfile['experience']>('regular')
  const [consent, setConsent] = useState(false)
  const [error, setError] = useState('')

  const toggle = (value: string, values: string[], setValues: (next: string[]) => void) => {
    setValues(values.includes(value) ? values.filter((item) => item !== value) : [...values, value])
  }

  const next = () => {
    if (step === 0 && !goalType) { setError('先选一个当前最想推进的方向'); return }
    setError('')
    setStep((value) => Math.min(2, value + 1))
  }

  const finish = () => {
    if (!consent) { setError('请确认演示记录与隐私说明'); return }
    if (!goalType) return
    onComplete({ name: '探索者', goalType, goalVersion: 1, minutesPerDay, preferredSports, inventory, experience, consent })
  }

  const demo = () => onComplete(DEMO_PROFILE)

  return (
    <main className="onboarding-shell">
      <section className="onboarding-intro">
        <div className="brand-mark"><Compass size={22} /><span>DAYWEAVE</span></div>
        <div className="intro-copy">
          <p className="overline">连续活动日 · 独立原型</p>
          <h1>把今天的每一步，<br />织成你的旅程。</h1>
          <p>运动、补给、休息与恢复，都在同一条时间线上。先确定方向，再由教练陪你动态调整。</p>
        </div>
        <div className="intro-note"><ShieldCheck size={18} /><span>演示数据仅保存在当前浏览器，主体 APP 尚未连接。</span></div>
      </section>

      <section className="onboarding-form" aria-label="目标问卷">
        <div className="step-dots" aria-label={`第 ${step + 1} 步，共 3 步`}>
          {[0, 1, 2].map((item) => <span key={item} className={item === step ? 'active' : item < step ? 'done' : ''} />)}
        </div>
        {step === 0 && <div className="form-step">
          <div className="step-heading"><Target size={22} /><div><p>第一步</p><h2>你想推进什么？</h2></div></div>
          <p className="form-help">这会成为每日委托的上层目标，之后可以修改并保留版本。</p>
          <div className="goal-grid">
            {GOALS.map((goal) => <button key={goal.id} className={`goal-option ${goalType === goal.id ? 'selected' : ''}`} onClick={() => { setGoalType(goal.id); setError('') }}>
              <span className="goal-check">{goalType === goal.id && <Check size={15} />}</span>
              <strong>{goal.title}</strong><span>{goal.description}</span><small>{goal.target}</small>
            </button>)}
          </div>
        </div>}
        {step === 1 && <div className="form-step">
          <div className="step-heading"><Sparkles size={22} /><div><p>第二步</p><h2>今天有多少时间？</h2></div></div>
          <label className="range-label">计划活动时长 <strong>{minutesPerDay} 分钟</strong>
            <input type="range" min="15" max="120" step="15" value={minutesPerDay} onChange={(event) => setMinutesPerDay(Number(event.target.value))} />
          </label>
          <p className="form-help">偏好的活动（用于优先推荐，不限制记录）</p>
          <div className="choice-grid">
            {SPORTS.filter((sport) => !['rest', 'vehicle', 'unknown'].includes(sport.id)).map((sport) => <button key={sport.id} className={`choice-chip ${preferredSports.includes(sport.id) ? 'selected' : ''}`} onClick={() => toggle(sport.id, preferredSports, setPreferredSports)}>{sport.name}</button>)}
          </div>
          <p className="form-help">你的运动经验</p>
          <div className="segmented-control">
            {([['new', '刚开始'], ['regular', '规律运动'], ['advanced', '经验丰富']] as const).map(([id, label]) => <button key={id} className={experience === id ? 'selected' : ''} onClick={() => setExperience(id)}>{label}</button>)}
          </div>
        </div>}
        {step === 2 && <div className="form-step">
          <div className="step-heading"><ShieldCheck size={22} /><div><p>第三步</p><h2>今天带了什么？</h2></div></div>
          <p className="form-help">物品栏只用于演示委托准入和安全提醒，可之后修改。</p>
          <div className="choice-grid">
            {INVENTORY.map((item) => <button key={item} className={`choice-chip ${inventory.includes(item) ? 'selected' : ''}`} onClick={() => toggle(item, inventory, setInventory)}>{item}</button>)}
          </div>
          <label className="consent-row"><input type="checkbox" checked={consent} onChange={(event) => setConsent(event.target.checked)} /><span>我了解这是功能原型，使用模拟活动与估算数据，不提供医疗诊断或安全保证。</span></label>
        </div>}
        {error && <p className="form-error" role="alert">{error}</p>}
        <div className="form-actions">
          {step > 0 ? <button className="button-secondary" onClick={() => setStep((value) => value - 1)}><ArrowLeft size={17} />上一步</button> : <button className="button-text" onClick={demo}>使用示例直接体验</button>}
          {step < 2 ? <button className="button-primary" onClick={next}>继续<ArrowRight size={17} /></button> : <button className="button-primary" onClick={finish}>生成我的委托<ArrowRight size={17} /></button>}
        </div>
      </section>
    </main>
  )
}
