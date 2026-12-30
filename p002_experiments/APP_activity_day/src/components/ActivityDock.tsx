import { useState } from 'react'
import type { ReactNode } from 'react'
import { Activity, ChevronLeft, ChevronRight, Mountain } from 'lucide-react'
import { SPORT_NAME } from '../data/content'
import type { RecordingStatus } from '../types'

export type DockMetrics = {
  minutes: number
  activeKcal: number
  stamina: number
  loadKg: number
  remainingMinutes: number
  segments: number
  events: number
  heartRate?: number | null
  gpsSpeed?: number | null
}

export default function ActivityDock({ status, currentSport, sceneMode, metrics, children }: {
  status: RecordingStatus
  currentSport?: string
  sceneMode: 'flat' | 'ar'
  metrics: DockMetrics
  children: ReactNode
}) {
  const [expanded, setExpanded] = useState(false)
  const statusLabel = status === 'active' ? '记录中' : status === 'paused' ? '已暂停' : status === 'inactive' ? '等待启程' : '回顾时间'
  const currentLabel = currentSport ? SPORT_NAME[currentSport] : '尚未选择活动'

  if (!expanded) return <button className={`activity-dock collapsed ${status === 'inactive' ? '' : 'is-recording'}`} onClick={() => setExpanded(true)} aria-label="展开活动控制" aria-expanded="false">
    <Activity size={17} /><strong>{statusLabel}</strong><span>{currentLabel}</span>{status === 'inactive' ? <ChevronLeft size={14} /> : <ChevronRight size={14} />}
  </button>

  return <aside className={`activity-dock expanded ${status === 'inactive' ? 'is-inactive' : 'is-recording'}`} aria-label="活动状态与控制">
    <header><div><span><i className="live-dot" />{statusLabel}</span><strong>{currentLabel}</strong><small><Mountain size={12} />{sceneMode === 'ar' ? '实景叠加 · 非环境识别' : '数字场景 · 非真实定位'}</small></div><button className="icon-button" onClick={() => setExpanded(false)} aria-label="收起活动控制" aria-expanded="true"><ChevronRight size={18} /></button></header>
    {status !== 'inactive' && <div className="dock-metrics" aria-label="当前活动状态">
      <div><span>时长</span><strong>{metrics.minutes}<small>分钟</small></strong></div>
      <div><span>消耗</span><strong>{metrics.activeKcal}<small>kcal</small></strong></div>
      <div><span>体力</span><strong>{metrics.stamina}<small>%</small></strong></div>
      <div><span>负重</span><strong>{metrics.loadKg}<small>kg</small></strong></div>
      <div><span>运动余量</span><strong>{metrics.remainingMinutes}<small>分钟</small></strong></div>
      <div><span>时间线</span><div className="dock-timeline"><strong>{metrics.segments}<small>段</small></strong><strong>{metrics.events}<small>事件</small></strong></div></div>
      {metrics.heartRate != null && <div><span>手表心率</span><strong>{metrics.heartRate}<small>bpm</small></strong></div>}
      {metrics.gpsSpeed != null && <div><span>GPS 速度</span><strong>{(metrics.gpsSpeed * 3.6).toFixed(1)}<small>km/h</small></strong></div>}
    </div>}
    <div className="activity-dock-content">{children}</div>
  </aside>
}
