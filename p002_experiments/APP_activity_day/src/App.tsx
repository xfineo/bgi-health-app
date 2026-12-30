import { useEffect, useState } from 'react'
import { Activity, ArrowLeft, Award, Bot, History, LayoutDashboard, ListChecks, MessageCircle, UserRound } from 'lucide-react'
import GoalOnboarding from './components/GoalOnboarding'
import StartScreen from './components/StartScreen'
import GameScene from './components/GameScene'
import QuickSportSwitcher from './components/QuickSportSwitcher'
import CoachPanel from './components/CoachPanel'
import QuestBoard from './components/QuestBoard'
import ActivityPanel from './components/ActivityPanel'
import ReviewDay from './components/ReviewDay'
import { HistoryView, ProfileView } from './components/Views'
import { GOALS, SPORTS, SPORT_KCAL, SPORT_NAME } from './data/content'
import {
  addLifeEvent, advanceDay, clearRecovery as clearRecoveryTasks, coach, currentSegment, dayTotals, emptyDay, finishDay,
  initialSnapshot, nowIso, pauseDay, resumeDay, startDay, switchSegment, triggerRecovery,
  unlockedAchievements, updateTasks,
} from './lib/engine'
import { clearSnapshot, installBridge, loadSnapshot, saveSnapshot } from './lib/store'
import { estimateStamina } from './lib/watch'
import type { AppSnapshot, UserProfile } from './types'
import './App.css'

type View = 'home' | 'activity' | 'quests' | 'review' | 'history' | 'profile'
const NAV = [
  { id: 'activity' as View, label: '活动', icon: Activity },
  { id: 'quests' as View, label: '委托', icon: ListChecks },
  { id: 'home' as View, label: '旅途', icon: LayoutDashboard },
  { id: 'history' as View, label: '历史', icon: History },
  { id: 'profile' as View, label: '我的', icon: UserRound },
]

export default function App() {
  const [snapshot, setSnapshot] = useState<AppSnapshot>(initialSnapshot)
  const [loaded, setLoaded] = useState(false)
  const [view, setView] = useState<View>('home')
  const [coachOpen, setCoachOpen] = useState(false)
  const [showGoalSetup, setShowGoalSetup] = useState(false)
  const [pendingSport, setPendingSport] = useState<string | null>(null)

  useEffect(() => {
    void loadSnapshot().then((stored) => {
      if (stored?.schemaVersion === 'activity-day-v1') {
        const defaults = initialSnapshot()
        const missingTasks = defaults.tasks.filter((task) => !stored.tasks.some((storedTask) => storedTask.id === task.id))
        setSnapshot({ ...stored, tasks: [...stored.tasks, ...missingTasks], gear: stored.gear ?? defaults.gear, watch: { ...defaults.watch, ...stored.watch, status: 'disconnected', heartRate: null, gpsStatus: 'off', message: null } })
      }
      setLoaded(true)
    })
  }, [])

  useEffect(() => { if (loaded) void saveSnapshot(snapshot) }, [snapshot, loaded])
  useEffect(() => { installBridge(() => snapshot) }, [snapshot])
  // Music playback belongs to the preferred external music app.

  const update = (fn: (previous: AppSnapshot) => AppSnapshot) => {
    setSnapshot((previous) => {
      const next = fn(previous)
      next.tasks = updateTasks(next.tasks, next.day)
      next.achievements = unlockedAchievements(next)
      return next
    })
  }
  const say = (text: string, tone: 'info' | 'success' | 'warning' = 'info') => update((previous) => ({
    ...previous, coachMessages: [...previous.coachMessages, coach(text, tone)],
  }))
  const navigate = (next: View) => { setView(next); window.scrollTo({ top: 0, behavior: 'smooth' }) }

  const completeProfile = (profile: UserProfile) => {
    update((previous) => ({
      ...previous, profile,
      day: pendingSport ? startDay(previous.day, pendingSport) : previous.day,
      tasks: previous.tasks.map((task) => task.id === 'main-active' ? { ...task, target: profile.minutesPerDay } : task),
      coachMessages: [...previous.coachMessages, coach(pendingSport ? `目标已建立，${SPORT_NAME[pendingSport]}已开始记录。` : '目标已建立。我会根据每次活动和恢复状态，重新安排接下来的委托。', 'success')],
    }))
    setPendingSport(null)
    window.scrollTo({ top: 0, behavior: 'instant' })
  }

  const changeGoal = (profile: UserProfile) => {
    update((previous) => ({
      ...previous, profile,
      tasks: previous.tasks.map((task) => task.id === 'main-active' ? { ...task, target: profile.minutesPerDay } : task),
      coachMessages: [...previous.coachMessages, coach(`主线已更新为“${GOALS.find((item) => item.id === profile.goalType)?.title}”，后续小任务会按新目标推进。`, 'success')],
    }))
  }

  const musicHint = () => say('音乐播放由你偏好的音乐 App 负责。请点场景右上角“音乐”设置 App 和歌单；当前原型不会直接播放。')

  const start = (sport: string) => {
    update((previous) => ({ ...previous, day: startDay(previous.day, sport), coachMessages: [...previous.coachMessages, coach(`探索开始，当前记为${SPORT_NAME[sport]}。你可以随时切换项目或插话。`, 'success')] }))
  }
  const pause = () => update((previous) => ({ ...previous, day: pauseDay(previous.day), coachMessages: [...previous.coachMessages, coach('已暂停。之后发生的活动不会计入本次日活，准备好时再继续。')] }))
  const resume = () => update((previous) => ({ ...previous, day: resumeDay(previous.day, currentSegment(previous.day)?.sportType), coachMessages: [...previous.coachMessages, coach('继续记录，新的活动会从新的分段开始。', 'success')] }))
  const finish = () => {
    update((previous) => ({ ...previous, day: finishDay(previous.day), coachMessages: [...previous.coachMessages, coach('采集已结束。先检查和编辑，再确认加入历史。')] }))
    navigate('review')
  }
  const advance = () => update((previous) => ({
    ...previous, day: advanceDay(previous.day, 5),
    coachMessages: [...previous.coachMessages, coach('已用模拟流推进 5 分钟，任务进度和热量同步更新。')],
  }))
  const switchSport = (sport: string, source: 'manual' | 'voice' = 'manual') => update((previous) => ({
    ...previous, day: switchSegment(previous.day, sport, source),
    coachMessages: [...previous.coachMessages, coach(`已切换为${SPORT_NAME[sport]}，连续日活没有中断。`)],
  }))
  const addEvent = (kind: 'food' | 'water' | 'feeling') => update((previous) => {
    const event = kind === 'water'
      ? { type: 'water' as const, label: '喝水', kcal: 0, estimated: false }
      : kind === 'food'
        ? { type: 'food' as const, label: '一份小吃（演示估算）', kcal: 300, estimated: true }
        : { type: 'feeling' as const, label: '主观感受：有点累', kcal: null, estimated: false }
    return { ...previous, day: addLifeEvent(previous.day, event), coachMessages: [...previous.coachMessages, coach(kind === 'feeling' ? '已记录疲劳感，恢复任务会参考这条信息。' : '已插入时间线，不需要切换或结束当前运动。', 'success')] }
  })
  const recovery = (focus: string) => update((previous) => ({
    ...previous, recoveryFocus: focus, tasks: triggerRecovery(previous.tasks, focus),
    coachMessages: [...previous.coachMessages, coach(`检测到${focus}恢复需求。相关冲突任务已暂停，先完成恢复与复查。`, 'warning')],
  }))
  const clearRecovery = () => update((previous) => ({
    ...previous, recoveryFocus: null, tasks: clearRecoveryTasks(previous.tasks),
    coachMessages: [...previous.coachMessages, coach('已重新评估并恢复任务图，后续仍会随状态动态调整。', 'success')],
  }))

  const command = (raw: string) => {
    const text = raw.trim()
    if (snapshot.day.status === 'paused' && !/继续|恢复记录|结束|回顾|音乐|放歌/.test(text)) {
      say('当前已暂停，先继续记录再插入活动或生活事件。', 'warning')
      return
    }
    if (/暂停/.test(text)) { pause(); return }
    if (/继续|恢复记录/.test(text) && snapshot.day.status === 'paused') { resume(); return }
    if (/结束|回顾/.test(text) && ['active', 'paused'].includes(snapshot.day.status)) { finish(); return }
    if (/音乐|放歌/.test(text)) { musicHint(); return }
    if (/累|疲劳|恢复/.test(text)) { addEvent('feeling'); return }
    if (/葡萄糖/.test(text)) {
      update((previous) => ({ ...previous, day: addLifeEvent(previous.day, { type: 'food', label: '一支葡萄糖（演示估算）', kcal: 60, estimated: true }), coachMessages: [...previous.coachMessages, coach('已记录一支葡萄糖，活动继续。', 'success')] }))
      return
    }
    if (/喝水|水/.test(text)) { addEvent('water'); return }
    if (/吃|小吃|补给/.test(text)) { addEvent('food'); return }
    const sport = SPORTS.find((item) => text.includes(item.name))
    if (sport) { switchSport(sport.id, 'voice'); return }
    say('我还不确定你的意思。可以说活动名称、吃喝、疲劳、暂停、继续或结束，也可以用左侧切换条。', 'warning')
  }

  const changeSport = (segmentId: string, sport: string) => update((previous) => ({
    ...previous,
    day: { ...previous.day, segments: previous.day.segments.map((segment) => segment.id === segmentId ? { ...segment, sportType: sport, activeKcal: Number((segment.minutes * (SPORT_KCAL[sport] ?? 0)).toFixed(1)), labelStatus: 'confirmed' } : segment) },
    achievements: previous.achievements.map((item) => item.id === 'editor' && !item.unlockedAt ? { ...item, unlockedAt: nowIso(), sourceId: segmentId } : item),
  }))
  const deleteEvent = (eventId: string) => update((previous) => ({ ...previous, day: { ...previous.day, events: previous.day.events.filter((event) => event.id !== eventId) } }))

  const confirm = () => {
    const totals = dayTotals(snapshot.day)
    const summary = {
      id: snapshot.day.id, endedAt: snapshot.day.endedAt ?? nowIso(), ...totals,
      sportTypes: [...new Set(snapshot.day.segments.map((segment) => segment.sportType))], confirmed: true,
      segments: snapshot.day.segments.map((segment) => ({ ...segment, labelStatus: 'confirmed' as const })),
      events: snapshot.day.events.map((event) => ({ ...event })),
    }
    update((previous) => ({
      ...previous,
      day: emptyDay(), tasks: previous.tasks.map((task) => ({ ...task, title: task.chain === 'recovery' ? '状态复查' : task.title, detail: task.chain === 'recovery' ? '完成一次恢复相关记录或休息段' : task.detail, progress: 0, sourceIds: [], status: task.chain === 'recovery' ? 'available' : 'active', priority: task.chain === 'recovery' ? 60 : task.priority })),
      history: [summary, ...previous.history], tokens: previous.tokens + 20 + snapshot.day.events.length * 2,
      recoveryFocus: null,
      achievements: previous.achievements.map((item) => item.id === 'first-day' && !item.unlockedAt ? { ...item, unlockedAt: nowIso(), sourceId: summary.id } : item),
      coachMessages: [...previous.coachMessages, coach('报告已确认并加入历史，代币与勋章也已结算。', 'success')],
    }))
    navigate('history')
  }

  const exportData = () => {
    const blob = new Blob([JSON.stringify(snapshot, null, 2)], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const anchor = document.createElement('a')
    anchor.href = url
    anchor.download = `activity-day-${new Date().toISOString().slice(0, 10)}.json`
    anchor.click()
    URL.revokeObjectURL(url)
  }
  const reset = () => {
    if (!window.confirm('确定重置独立原型吗？这不会删除主体 APP 数据。')) return
    void clearSnapshot()
    setSnapshot(initialSnapshot())
    setView('home')
  }

  const goal = GOALS.find((item) => item.id === snapshot.profile?.goalType)
  const totals = dayTotals(snapshot.day)
  const stamina = estimateStamina(snapshot.day, snapshot.watch)
  const current = currentSegment(snapshot.day)
  const activityPanel = <ActivityPanel day={snapshot.day} onStart={start} onPause={pause} onResume={resume} onFinish={finish} onAdvance={advance} onAddEvent={addEvent} onRecovery={recovery} onOpenReview={() => navigate('review')} externalRecordActions={view === 'home'} />
  const questBoard = <QuestBoard tasks={snapshot.tasks} recoveryFocus={snapshot.recoveryFocus} onClearRecovery={clearRecovery} />
  const content = (() => {
    if (view === 'history') return <HistoryView history={snapshot.history} />
    if (view === 'profile') return <ProfileView snapshot={snapshot} onSaveGoal={changeGoal} onExport={exportData} onReset={reset} />
    if (view === 'review') return <ReviewDay day={snapshot.day} onChangeSport={changeSport} onDeleteEvent={deleteEvent} onConfirm={confirm} />
    if (view === 'quests') return questBoard
    if (view === 'home') return <GameScene day={snapshot.day} stamina={stamina} staminaSource={snapshot.watch.heartRate !== null ? 'heart_rate' : 'estimate'} gear={snapshot.gear} onGearChange={(gear) => update((previous) => ({ ...previous, gear }))} activeKcal={totals.activeKcal} goal={goal} tasks={snapshot.tasks} recoveryFocus={snapshot.recoveryFocus} onOpenQuests={() => navigate('quests')} onOpenCoach={() => setCoachOpen((value) => !value)} recordActions={{ onPause: pause, onResume: resume, onFinish: finish }} watch={snapshot.watch} onWatchChange={(watch) => update((previous) => ({ ...previous, watch }))} activity={activityPanel} />
    return <>{activityPanel}{questBoard}</>
  })()

  if (!loaded) return <div className="loading-screen"><Bot size={28} /><span>正在恢复你的活动日…</span></div>
  if (!snapshot.profile && !showGoalSetup) return <StartScreen onStart={() => setShowGoalSetup(true)} onStartDay={(sport) => { setPendingSport(sport); setShowGoalSetup(true) }} onDemo={completeProfile} />
  if (!snapshot.profile) return <GoalOnboarding onComplete={completeProfile} />

  return <div className="app-shell">
    <header className="app-header">
      <button className="app-brand" onClick={() => navigate('home')}><span className="brand-symbol"><Activity size={19} /></span><span>DAYWEAVE<small>连续活动日</small></span></button>
      <div className="header-state"><a className="back-app-button" href="/?demo=p002" aria-label="返回 APP 首页"><ArrowLeft size={16} /><span>首页</span></a><span className={`recording-dot ${snapshot.day.status}`} />{snapshot.day.status === 'active' ? '记录中' : snapshot.day.status === 'paused' ? '已暂停' : snapshot.day.status === 'review' ? '待回顾' : '待命'}<span className="header-divider" /><Award size={16} /><strong>{snapshot.tokens}</strong></div>
    </header>
    <nav className="desktop-nav" aria-label="主导航">{NAV.map((item) => { const Icon = item.icon; return <button key={item.id} className={view === item.id ? 'active' : ''} onClick={() => navigate(item.id)}><Icon size={18} /><span>{item.label}</span></button> })}</nav>
    <main className="app-content">{content}</main>
    <CoachPanel messages={snapshot.coachMessages} onCommand={command} mobileOpen={coachOpen} onClose={() => setCoachOpen(false)} />
    {!coachOpen && view !== 'home' && <button className="coach-fab" onClick={() => setCoachOpen(true)} aria-label="打开小织教练"><MessageCircle size={20} /><span>小织</span></button>}
    {snapshot.day.status === 'active' && <QuickSportSwitcher current={current?.sportType} onSwitch={(sport) => switchSport(sport)} onEvent={addEvent} />}
    <nav className="mobile-nav" aria-label="移动导航">{NAV.map((item) => { const Icon = item.icon; return <button key={item.id} className={view === item.id ? 'active' : ''} onClick={() => navigate(item.id)}><Icon size={19} /><span>{item.label}</span></button> })}</nav>
  </div>
}
