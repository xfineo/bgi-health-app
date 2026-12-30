import { DEFAULT_GEAR, INITIAL_ACHIEVEMENTS, INITIAL_TASKS, SPORT_KCAL } from '../data/content'
import type { ActivityDay, ActivitySegment, AppSnapshot, CoachMessage, LifeEvent, Task } from '../types'

export const uid = (prefix: string) => `${prefix}-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`
export const nowIso = () => new Date().toISOString()
export const cloneTasks = () => INITIAL_TASKS.map((task) => ({ ...task, sourceIds: [] }))
export const cloneAchievements = () => INITIAL_ACHIEVEMENTS.map((item) => ({ ...item }))

export function emptyDay(): ActivityDay {
  return { id: uid('day'), status: 'inactive', segments: [], events: [], pauseIntervals: [] }
}

export function initialSnapshot(): AppSnapshot {
  return {
    schemaVersion: 'activity-day-v1', profile: null, day: emptyDay(), tasks: cloneTasks(), tokens: 0,
    achievements: cloneAchievements(), history: [], coachMessages: [{
      id: uid('msg'), tone: 'info', createdAt: nowIso(),
      text: '先建立目标，我会把大目标拆成今天能完成的小委托。',
    }], recoveryFocus: null, gear: DEFAULT_GEAR.map((item) => ({ ...item })),
    watch: { status: 'disconnected', deviceName: null, heartRate: null, restingHeartRate: 60, maxHeartRate: 190, gpsStatus: 'off', latitude: null, longitude: null, speed: null, accuracy: null, message: null },
  }
}

export function coach(text: string, tone: CoachMessage['tone'] = 'info'): CoachMessage {
  return { id: uid('msg'), text, tone, createdAt: nowIso() }
}

export function currentSegment(day: ActivityDay): ActivitySegment | undefined {
  return day.segments.find((segment) => !segment.endedAt)
}

export function startDay(day: ActivityDay, sportType: string): ActivityDay {
  if (day.status === 'active' || day.status === 'paused') return day
  const startedAt = nowIso()
  return {
    ...day, status: 'active', startedAt, endedAt: undefined,
    segments: [{ id: uid('seg'), sportType, startedAt, minutes: 0, labelSource: 'manual', labelStatus: 'provisional', activeKcal: 0 }],
    pauseIntervals: [],
  }
}

export function switchSegment(day: ActivityDay, sportType: string, source: 'manual' | 'voice' = 'manual'): ActivityDay {
  if (day.status !== 'active') return day
  const current = currentSegment(day)
  if (current?.sportType === sportType) return day
  const endedAt = nowIso()
  return {
    ...day,
    segments: [
      ...day.segments.map((segment) => segment.id === current?.id ? { ...segment, endedAt } : segment),
      { id: uid('seg'), sportType, startedAt: endedAt, minutes: 0, labelSource: source, labelStatus: 'provisional', activeKcal: 0 },
    ],
  }
}

export function pauseDay(day: ActivityDay): ActivityDay {
  if (day.status !== 'active') return day
  const pausedAt = nowIso()
  return {
    ...day, status: 'paused',
    segments: day.segments.map((segment) => !segment.endedAt ? { ...segment, endedAt: pausedAt } : segment),
    pauseIntervals: [...day.pauseIntervals, { startedAt: pausedAt }],
  }
}

export function resumeDay(day: ActivityDay, sportType = 'walking'): ActivityDay {
  if (day.status !== 'paused') return day
  const resumedAt = nowIso()
  return {
    ...day, status: 'active',
    segments: [...day.segments, { id: uid('seg'), sportType, startedAt: resumedAt, minutes: 0, labelSource: 'manual', labelStatus: 'provisional', activeKcal: 0 }],
    pauseIntervals: day.pauseIntervals.map((item, index) => index === day.pauseIntervals.length - 1 ? { ...item, endedAt: resumedAt } : item),
  }
}

export function finishDay(day: ActivityDay): ActivityDay {
  if (!['active', 'paused'].includes(day.status)) return day
  const endedAt = nowIso()
  return {
    ...day, status: 'review', endedAt,
    segments: day.segments.map((segment) => !segment.endedAt ? { ...segment, endedAt } : segment),
    pauseIntervals: day.pauseIntervals.map((item) => !item.endedAt ? { ...item, endedAt } : item),
  }
}

export function addLifeEvent(day: ActivityDay, event: Pick<LifeEvent, 'type' | 'label' | 'kcal' | 'estimated'>): ActivityDay {
  if (day.status !== 'active') return day
  return { ...day, events: [...day.events, { id: uid('evt'), occurredAt: nowIso(), ...event }] }
}

export function advanceDay(day: ActivityDay, minutes: number): ActivityDay {
  if (day.status !== 'active') return day
  const current = currentSegment(day)
  if (!current) return day
  return {
    ...day,
    segments: day.segments.map((segment) => segment.id === current.id ? {
      ...segment,
      minutes: segment.minutes + minutes,
      activeKcal: Number(((segment.minutes + minutes) * (SPORT_KCAL[segment.sportType] ?? 0)).toFixed(1)),
    } : segment),
  }
}

export function updateTasks(tasks: Task[], day: ActivityDay): Task[] {
  const confirmed = day.segments.filter((segment) => segment.minutes > 0 && !['rest', 'vehicle', 'unknown'].includes(segment.sportType))
  const outdoor = confirmed.filter((segment) => ['hiking', 'cycling', 'walking', 'running', 'stairs'].includes(segment.sportType))
  const recoveryActions = day.segments.filter((segment) => segment.sportType === 'rest').length + day.events.filter((event) => event.type === 'feeling').length
  return tasks.map((task) => {
    let progress = task.progress
    let sourceIds = task.sourceIds
    if (task.metric === 'active_minutes') {
      progress = confirmed.reduce((sum, segment) => sum + segment.minutes, 0)
      sourceIds = confirmed.map((segment) => segment.id)
    } else if (task.metric === 'explore_minutes') {
      progress = outdoor.reduce((sum, segment) => sum + segment.minutes, 0)
      sourceIds = outdoor.map((segment) => segment.id)
    } else if (task.metric === 'food_logs') {
      progress = day.events.length
      sourceIds = day.events.map((event) => event.id)
    } else if (task.metric === 'water_logs') {
      const waterEvents = day.events.filter((event) => event.type === 'water')
      progress = waterEvents.length
      sourceIds = waterEvents.map((event) => event.id)
    } else if (task.metric === 'recovery_actions') {
      progress = recoveryActions
      sourceIds = [...day.segments.filter((s) => s.sportType === 'rest').map((s) => s.id), ...day.events.filter((e) => e.type === 'feeling').map((e) => e.id)]
    }
    return { ...task, progress, sourceIds, status: task.status === 'paused' ? 'paused' : progress >= task.target ? 'done' : task.status }
  })
}

export function triggerRecovery(tasks: Task[], focus: string): Task[] {
  return tasks.map((task) => {
    if (task.chain === 'recovery') return { ...task, title: `${focus}恢复与复查`, detail: '恢复优先，完成后重新评估后续任务', priority: 100, status: task.progress >= task.target ? 'done' : 'active' }
    if (task.chain === 'main' || task.chain === 'exploration') return { ...task, status: 'paused' }
    return task
  })
}

export function clearRecovery(tasks: Task[]): Task[] {
  return tasks.map((task) => {
    if (task.chain === 'recovery') return { ...task, priority: 60 }
    if (task.status === 'paused') return { ...task, status: task.progress >= task.target ? 'done' : 'active' }
    return task
  })
}

export function dayTotals(day: ActivityDay) {
  return {
    minutes: day.segments.reduce((sum, segment) => sum + segment.minutes, 0),
    activeKcal: Number(day.segments.reduce((sum, segment) => sum + segment.activeKcal, 0).toFixed(1)),
    intakeKcal: Number(day.events.reduce((sum, event) => sum + (event.kcal ?? 0), 0).toFixed(1)),
  }
}

export function unlockedAchievements(snapshot: AppSnapshot): AppSnapshot['achievements'] {
  const types = new Set(snapshot.day.events.map((event) => event.type))
  const multi = snapshot.tasks.filter((task) => task.progress > 0).length >= 2
  return snapshot.achievements.map((item) => {
    if (item.unlockedAt) return item
    const unlock =
      (item.id === 'honest-log' && types.size >= 2) ||
      (item.id === 'multi-chain' && multi) ||
      (item.id === 'wise-rest' && snapshot.recoveryFocus && snapshot.tasks.some((task) => task.chain === 'recovery' && task.progress > 0)) ||
      (item.id === 'safe-return' && snapshot.recoveryFocus && ['paused', 'review'].includes(snapshot.day.status))
    return unlock ? { ...item, unlockedAt: nowIso(), sourceId: snapshot.day.id } : item
  })
}

export function snapshotForBridge(snapshot: AppSnapshot): AppSnapshot {
  return JSON.parse(JSON.stringify(snapshot)) as AppSnapshot
}
