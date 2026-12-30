import { useState } from 'react'
import { ChevronRight, Coffee, GlassWater, HeartPulse, Repeat2, X } from 'lucide-react'
import { SPORTS } from '../data/content'

type EventKind = 'food' | 'water' | 'feeling'
const EVENTS: Array<{ id: EventKind; label: string; detail: string; icon: typeof GlassWater }> = [
  { id: 'water', label: '喝水', detail: '插入饮水，不切换运动', icon: GlassWater },
  { id: 'food', label: '吃点东西', detail: '插入饮食，不切换运动', icon: Coffee },
  { id: 'feeling', label: '有点累', detail: '记录主观感受', icon: HeartPulse },
]

export default function QuickSportSwitcher({ current, onSwitch, onEvent }: {
  current?: string
  onSwitch: (sport: string) => void
  onEvent: (kind: EventKind) => void
}) {
  const [open, setOpen] = useState(false)
  return <>
    <button className={`sport-rail ${open ? 'rail-hidden' : ''}`} onClick={() => setOpen(true)} aria-label="展开快速切换活动与生活事件">
      <Repeat2 size={18} /><span>切换</span><ChevronRight size={14} />
    </button>
    {open && <div className="sport-switcher" role="dialog" aria-label="快速切换活动与生活事件">
      <div className="switcher-heading"><div><small>当前日活不中断</small><strong>运动与生活事件</strong></div><button className="icon-button" onClick={() => setOpen(false)} aria-label="关闭快速切换"><X size={18} /></button></div>
      <div className="switcher-group-heading"><strong>运动项目</strong><span>切换后创建新运动分段</span></div>
      <div className="switcher-list">
        {SPORTS.map((sport) => <button key={sport.id} className={current === sport.id ? 'current' : ''} onClick={() => { onSwitch(sport.id); setOpen(false) }}>
          <span>{sport.name}</span><small>{current === sport.id ? '当前' : sport.category}</small>
        </button>)}
      </div>
      <div className="switcher-group-heading events"><strong>生活事件</strong><span>只插入时间线，不改变当前运动</span></div>
      <div className="switcher-list event-list">
        {EVENTS.map((event) => { const Icon = event.icon; return <button key={event.id} onClick={() => { onEvent(event.id); setOpen(false) }}><span><Icon size={15} />{event.label}</span><small>{event.detail}</small></button> })}
      </div>
    </div>}
  </>
}
