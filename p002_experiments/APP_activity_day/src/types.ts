export type GoalType = 'fat_loss' | 'muscle_gain' | 'endurance' | 'habit' | 'exploration'
export type RecordingStatus = 'inactive' | 'active' | 'paused' | 'review' | 'confirmed' | 'archived'
export type ChainType = 'main' | 'recovery' | 'habit' | 'exploration'
export type TaskStatus = 'available' | 'active' | 'paused' | 'done'

export interface UserProfile {
  name: string
  goalType: GoalType
  goalVersion: number
  minutesPerDay: number
  preferredSports: string[]
  inventory: string[]
  experience: 'new' | 'regular' | 'advanced'
  consent: boolean
}

export interface ActivitySegment {
  id: string
  sportType: string
  startedAt: string
  endedAt?: string
  minutes: number
  labelSource: 'auto' | 'manual' | 'voice'
  labelStatus: 'provisional' | 'confirmed'
  activeKcal: number
}

export interface LifeEvent {
  id: string
  type: 'food' | 'water' | 'feeling' | 'note'
  label: string
  occurredAt: string
  kcal: number | null
  estimated: boolean
}

export type GearKind = 'water' | 'food' | 'light' | 'support' | 'safety' | 'equipment' | 'other'

export interface InventoryItem {
  id: string
  name: string
  kind: GearKind
  quantity: number
  weightKg: number
}

export interface ActivityDay {
  id: string
  status: RecordingStatus
  startedAt?: string
  endedAt?: string
  segments: ActivitySegment[]
  events: LifeEvent[]
  pauseIntervals: Array<{ startedAt: string; endedAt?: string }>
}

export interface Task {
  id: string
  chain: ChainType
  title: string
  detail: string
  metric: 'active_minutes' | 'food_logs' | 'water_logs' | 'recovery_actions' | 'explore_minutes'
  origin?: 'rule' | 'ai'
  placement?: 'main' | 'priority' | 'parallel' | 'optional'
  target: number
  progress: number
  status: TaskStatus
  priority: number
  conflictsWith?: string[]
  sourceIds: string[]
}

export interface Achievement {
  id: string
  title: string
  description: string
  unlockedAt?: string
  sourceId?: string
}

export interface CoachMessage {
  id: string
  text: string
  tone: 'info' | 'success' | 'warning'
  createdAt: string
}

export interface DaySummary {
  id: string
  endedAt: string
  minutes: number
  activeKcal: number
  intakeKcal: number
  sportTypes: string[]
  confirmed: boolean
  segments: ActivitySegment[]
  events: LifeEvent[]
}

export interface WatchState {
  status: 'disconnected' | 'connecting' | 'connected' | 'error' | 'unsupported'
  deviceName: string | null
  heartRate: number | null
  restingHeartRate: number
  maxHeartRate: number
  gpsStatus: 'off' | 'watching' | 'error'
  latitude: number | null
  longitude: number | null
  speed: number | null
  accuracy: number | null
  message: string | null
}

export interface AppSnapshot {
  schemaVersion: 'activity-day-v1'
  profile: UserProfile | null
  day: ActivityDay
  tasks: Task[]
  tokens: number
  achievements: Achievement[]
  history: DaySummary[]
  coachMessages: CoachMessage[]
  recoveryFocus: string | null
  gear: InventoryItem[]
  watch: WatchState
}
