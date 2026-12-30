import { useEffect } from 'react'
import { Backpack, Check, Dumbbell, PackagePlus, Scale, Timer, Trash2, X } from 'lucide-react'
import { calculateGearEffects, type MuscleGroup } from '../lib/gear'
import type { GearKind, InventoryItem } from '../types'

const KIND_OPTIONS: Array<{ id: GearKind; label: string }> = [
  { id: 'water', label: '饮水' }, { id: 'food', label: '食物' }, { id: 'light', label: '照明' },
  { id: 'support', label: '支撑装备' }, { id: 'safety', label: '安全用品' }, { id: 'equipment', label: '其他装备' }, { id: 'other', label: '其他物品' },
]
const MUSCLE_LABELS: Record<MuscleGroup, string> = { legs: '下肢', core: '核心', back: '背部', shoulders: '肩部' }

export default function GearPanel({ items, stamina, onChange, onClose }: {
  items: InventoryItem[]
  stamina: number
  onChange: (items: InventoryItem[]) => void
  onClose: () => void
}) {
  const effects = calculateGearEffects(items, stamina)
  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => { if (event.key === 'Escape') onClose() }
    window.addEventListener('keydown', onKeyDown)
    return () => window.removeEventListener('keydown', onKeyDown)
  }, [onClose])
  const update = (id: string, patch: Partial<InventoryItem>) => onChange(items.map((item) => item.id === id ? { ...item, ...patch } : item))
  const add = () => onChange([...items, { id: `gear-${Date.now()}`, name: '新装备', kind: 'equipment', quantity: 1, weightKg: 0.5 }])

  return <div className="gear-panel-backdrop" onMouseDown={(event) => { if (event.target === event.currentTarget) onClose() }}>
    <section className="gear-panel" role="dialog" aria-modal="true" aria-labelledby="gear-panel-title">
      <header><div><Backpack size={21} /><div><h2 id="gear-panel-title">物品与负重</h2><p>输入实际携带物品，估算这次活动的支持与压力。</p></div></div><button className="icon-button" onClick={onClose} aria-label="关闭物品栏"><X size={18} /></button></header>
      <div className="gear-summary"><div><Scale size={17} /><span>总负重</span><strong>{effects.loadKg} kg</strong></div><div><Timer size={17} /><span>运动余量</span><strong>{effects.remainingMinutes} 分钟</strong></div><div><PackagePlus size={17} /><span>补给支持</span><strong>+{effects.supportMinutes} 分钟</strong></div></div>
      <p className="gear-rule-note">规则估计，不是医学、体力或肌肉测量；余量已结合当前体力、补给和负重修正。</p>
      <div className="muscle-effects">{Object.entries(effects.muscles).map(([group, effect]) => <article key={group} className={effect.direction}><Dumbbell size={15} /><div><strong>{MUSCLE_LABELS[group as MuscleGroup]}</strong><small>{effect.description}</small></div><span>{effect.label}</span></article>)}</div>
      <div className="gear-support-notes">{effects.supportNotes.map((note) => <span key={note}>{note}</span>)}</div>
      <div className="gear-editor-heading"><strong>携带物品</strong><button onClick={add}><PackagePlus size={15} />添加物品</button></div>
      <div className="gear-items">{items.map((item) => <div className="gear-item" key={item.id}>
        <input value={item.name} maxLength={20} onChange={(event) => update(item.id, { name: event.target.value })} aria-label="物品名称" />
        <select value={item.kind} onChange={(event) => update(item.id, { kind: event.target.value as GearKind })} aria-label={`${item.name}类型`}>{KIND_OPTIONS.map((kind) => <option key={kind.id} value={kind.id}>{kind.label}</option>)}</select>
        <label>数量<input type="number" min={0} max={99} step={1} value={item.quantity} onChange={(event) => update(item.id, { quantity: Math.max(0, Number(event.target.value)) })} /></label>
        <label>单件 kg<input type="number" min={0} max={100} step={0.1} value={item.weightKg} onChange={(event) => update(item.id, { weightKg: Math.max(0, Number(event.target.value)) })} /></label>
        <button className="gear-delete" onClick={() => onChange(items.filter((candidate) => candidate.id !== item.id))} aria-label={`移除${item.name}`}><Trash2 size={15} /></button>
      </div>)}</div>
      <footer><span>修改会随活动档案保存</span><button className="button-primary" onClick={onClose}><Check size={16} />完成</button></footer>
    </section>
  </div>
}
