import { lazy, Suspense, useCallback, useEffect, useRef, useState } from 'react'
import type { ReactNode } from 'react'
import { Camera, Flame, HeartPulse, PanelsTopLeft, Pause, Play, Square } from 'lucide-react'
import type { ActivityDay, InventoryItem, Task, WatchState } from '../types'
import { dayTotals } from '../lib/engine'
import { calculateGearEffects } from '../lib/gear'
import ActivityDock from './ActivityDock'
import CoachSprite from './CoachSprite'
import GearPanel from './GearPanel'
import GearSlots from './GearSlots'
import MusicControl from './MusicControl'
import QuestOverlay from './QuestOverlay'
import SceneBackdrop, { type SceneEnvironment } from './SceneBackdrop'
import WatchControl from './WatchControl'

const AvatarWorld = lazy(() => import('./AvatarWorld'))

type SceneMode = 'flat' | 'ar'
type CameraState = 'idle' | 'requesting' | 'granted' | 'denied' | 'unsupported' | 'error'

export default function GameScene({ day, stamina, staminaSource, gear, onGearChange, activeKcal, goal, tasks, recoveryFocus, onOpenQuests, onOpenCoach, recordActions, watch, onWatchChange, activity }: {
  day: ActivityDay
  stamina: number
  staminaSource: 'estimate' | 'heart_rate'
  gear: InventoryItem[]
  onGearChange: (items: InventoryItem[]) => void
  activeKcal: number
  goal: { title: string; target: string } | undefined
  tasks: Task[]
  recoveryFocus: string | null
  onOpenQuests: () => void
  onOpenCoach: () => void
  recordActions?: { onPause: () => void; onResume: () => void; onFinish: () => void }
  watch: WatchState
  onWatchChange: (state: WatchState) => void
  activity: ReactNode
}) {
  const [mode, setMode] = useState<SceneMode>('flat')
  const [cameraState, setCameraState] = useState<CameraState>('idle')
  const [gearOpen, setGearOpen] = useState(false)
  const videoRef = useRef<HTMLVideoElement>(null)
  const streamRef = useRef<MediaStream | null>(null)
  const requestRef = useRef(0)
  const current = day.segments.find((segment) => !segment.endedAt) ?? day.segments.at(-1)
  const environment: SceneEnvironment = current?.sportType === 'swimming' ? 'water' : current?.sportType === 'vehicle' ? 'road' : current && ['strength', 'rowing', 'stairs', 'rest'].includes(current.sportType) ? 'indoor' : 'outdoor'
  const moving = day.status === 'active' && current && !['rest', 'vehicle', 'unknown'].includes(current.sportType)
  const totals = dayTotals(day)
  const gearEffects = calculateGearEffects(gear, stamina)
  const dockMetrics = { minutes: totals.minutes, activeKcal: totals.activeKcal, stamina, loadKg: gearEffects.loadKg, remainingMinutes: gearEffects.remainingMinutes, segments: day.segments.length, events: day.events.length, heartRate: watch.heartRate, gpsSpeed: watch.speed }

  const stopCamera = useCallback(() => {
    requestRef.current += 1
    streamRef.current?.getTracks().forEach((track) => track.stop())
    streamRef.current = null
    if (videoRef.current) videoRef.current.srcObject = null
    setCameraState('idle')
  }, [])

  useEffect(() => () => {
    requestRef.current += 1
    streamRef.current?.getTracks().forEach((track) => track.stop())
  }, [])

  const showFlat = () => { stopCamera(); setMode('flat') }
  const showAr = async () => {
    const request = requestRef.current + 1
    requestRef.current = request
    setMode('ar')
    setCameraState('requesting')
    if (!navigator.mediaDevices?.getUserMedia) { setCameraState('unsupported'); return }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: { ideal: 'environment' } }, audio: false })
      if (request !== requestRef.current) { stream.getTracks().forEach((track) => track.stop()); return }
      streamRef.current = stream
      if (videoRef.current) {
        videoRef.current.srcObject = stream
        await videoRef.current.play()
      }
      if (request === requestRef.current) setCameraState('granted')
    } catch (error) {
      if (request !== requestRef.current) return
      const name = error instanceof DOMException ? error.name : ''
      setCameraState(['NotAllowedError', 'SecurityError'].includes(name) ? 'denied' : 'error')
    }
  }

  return <section className={`game-scene env-${environment} ${moving ? 'is-moving' : ''} ${mode === 'ar' ? 'is-ar' : ''}`} aria-label="连续活动虚拟场景">
    <video ref={videoRef} className={`ar-video ${mode === 'ar' ? 'visible' : ''}`} autoPlay playsInline muted aria-hidden="true" />
    <SceneBackdrop environment={environment} />
    <Suspense fallback={<div className="avatar-world loading" data-avatar-state="loading"><small className="avatar-load-state">正在载入虚拟形象…</small></div>}><AvatarWorld active={day.status === 'active'} /></Suspense>
    {(mode === 'flat' || cameraState === 'granted') && <CoachSprite onClick={onOpenCoach} ar={mode === 'ar'} />}
    <QuestOverlay goal={goal} tasks={tasks} recoveryFocus={recoveryFocus} dayStatus={day.status} onOpenQuests={onOpenQuests} />
    <div className="scene-topbar">
      <div className="scene-view-switch" aria-label="场景模式">
        <button className={mode === 'flat' ? 'active' : ''} onClick={showFlat} aria-pressed={mode === 'flat'}><PanelsTopLeft size={15} />平面</button>
        <button className={mode === 'ar' ? 'active' : ''} onClick={() => void showAr()} aria-pressed={mode === 'ar'} disabled={cameraState === 'requesting'}><Camera size={15} />AR</button>
      </div>
      <MusicControl className="icon-button scene-audio" />
      <WatchControl state={watch} onChange={onWatchChange} />
    </div>
    {mode === 'ar' && cameraState !== 'granted' && <div className="ar-notice" role="status"><Camera size={23} /><strong>{cameraState === 'requesting' ? '正在请求摄像头权限…' : cameraState === 'denied' ? '摄像头权限未开启' : cameraState === 'unsupported' ? '当前浏览器不支持摄像头' : '摄像头暂时不可用'}</strong><p>仅在主动开启 AR 后使用摄像头，视频不会上传。你可以在浏览器设置中修改权限。</p>{cameraState !== 'requesting' && <div><button onClick={() => void showAr()}>重试</button><button onClick={showFlat}>返回平面</button></div>}</div>}
    {mode === 'ar' && cameraState === 'granted' && <span className="ar-live-label"><Camera size={13} />AR 实时画面</span>}
    <ActivityDock key={day.status === 'inactive' ? 'inactive' : 'started'} status={day.status} currentSport={current?.sportType} sceneMode={mode} metrics={dockMetrics}>{activity}</ActivityDock>
    {recordActions && ['active', 'paused'].includes(day.status) && <div className="scene-record-actions"><button className="record-pause" onClick={day.status === 'paused' ? recordActions.onResume : recordActions.onPause}>{day.status === 'paused' ? <Play size={17} /> : <Pause size={17} />}{day.status === 'paused' ? '继续记录' : '暂停记录'}</button><button className="record-finish" onClick={recordActions.onFinish}><Square size={15} />结束并回顾</button></div>}
    <div className="scene-hotbar" aria-label="体力、物品与活动消耗">
      <div className="scene-vitals"><HeartPulse size={16} /><span>{staminaSource === 'heart_rate' ? '心率体力' : '体力'}</span><strong>{stamina}%</strong><div className="scene-stamina-track"><i style={{ width: `${stamina}%` }} /></div></div>
      <GearSlots items={gear} onOpen={() => setGearOpen(true)} />
      <div className="scene-kcal"><Flame size={16} /><strong>{activeKcal}</strong><small>kcal</small></div>
    </div>
    {gearOpen && <GearPanel items={gear} stamina={stamina} onChange={onGearChange} onClose={() => setGearOpen(false)} />}
      </section>
}
