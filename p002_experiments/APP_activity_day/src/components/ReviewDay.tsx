import { Check, CheckCircle2, Pencil, Trash2 } from 'lucide-react'
import { SPORTS, SPORT_NAME } from '../data/content'
import { dayTotals } from '../lib/engine'
import type { ActivityDay } from '../types'

export default function ReviewDay({ day, onChangeSport, onDeleteEvent, onConfirm }: {
  day: ActivityDay
  onChangeSport: (segmentId: string, sport: string) => void
  onDeleteEvent: (eventId: string) => void
  onConfirm: () => void
}) {
  const totals = dayTotals(day)
  return <section className="review-page">
    <div className="section-heading"><div><p className="overline">REVIEW BEFORE HISTORY</p><h2>回顾并确认这一天</h2><p>所有数字都是演示估算。修正分类会重算热量，确认后才写入历史。</p></div><CheckCircle2 size={28} /></div>
    <div className="review-metrics"><div><strong>{totals.minutes}</strong><span>记录分钟</span></div><div><strong>{totals.activeKcal}</strong><span>活动消耗 kcal</span></div><div><strong>{totals.intakeKcal}</strong><span>摄入 kcal</span></div></div>
    <div className="review-timeline">
      <h3>活动时间线</h3>
      {!day.segments.length && <p className="empty-note">本次还没有活动段，可以直接确认空记录或返回首页。</p>}
      {day.segments.map((segment) => <article key={segment.id} className="review-row">
        <span className="timeline-dot" /><div className="review-row-main"><small>{new Date(segment.startedAt).toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })} · {segment.minutes} 分钟</small><div><Pencil size={14} /><select value={segment.sportType} onChange={(event) => onChangeSport(segment.id, event.target.value)} aria-label="修改活动类型">{SPORTS.map((sport) => <option key={sport.id} value={sport.id}>{sport.name}</option>)}</select></div></div><strong>{segment.activeKcal} kcal</strong>
      </article>)}
      {day.events.map((event) => <article key={event.id} className="review-row event-row"><span className="timeline-dot" /><div className="review-row-main"><small>{new Date(event.occurredAt).toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })} · 生活事件</small><strong>{event.label}</strong></div><span>{event.kcal == null ? '未估算' : `${event.kcal} kcal`}</span><button className="icon-button" onClick={() => onDeleteEvent(event.id)} aria-label={`删除${event.label}`}><Trash2 size={16} /></button></article>)}
    </div>
    <div className="review-confirm"><div><Check size={19} /><p>确认后生成历史、代币与勋章；之后的修改仍会保留新版本。</p></div><button className="button-primary" onClick={onConfirm}>确认并加入历史<CheckCircle2 size={17} /></button></div>
    <p className="review-sport-note">包含项目：{[...new Set(day.segments.map((segment) => SPORT_NAME[segment.sportType]))].join('、') || '暂无'}</p>
  </section>
}
