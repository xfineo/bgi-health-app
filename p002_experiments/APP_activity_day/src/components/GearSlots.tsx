import { Backpack, Flashlight, GlassWater, Hand, Package, PackageOpen, ShieldPlus, Soup } from 'lucide-react'
import type { GearKind, InventoryItem } from '../types'

const ICONS: Record<GearKind, typeof Package> = {
  water: GlassWater,
  food: Soup,
  light: Flashlight,
  support: Hand,
  safety: ShieldPlus,
  equipment: Backpack,
  other: Package,
}

export default function GearSlots({ items, onOpen }: { items: InventoryItem[]; onOpen: () => void }) {
  const slots = Array.from({ length: 5 }, (_, index) => items[index] ?? null)
  return <button className="scene-inventory gear-slots" onClick={onOpen} aria-label={`编辑物品与负重，共 ${items.length} 种物品`}>
    {slots.map((item, index) => {
      if (!item) return <span className="gear-slot empty" key={`empty-${index}`} title="空物品格"><PackageOpen size={15} /></span>
      const Icon = ICONS[item.kind]
      const amount = item.kind === 'water' ? `${item.quantity * 500}ml` : `×${item.quantity}`
      return <span className="gear-slot filled" key={item.id} title={`${item.name}，${item.kind === 'water' ? `${item.quantity * 500} ml` : `${item.quantity} 件`}`}><Icon size={18} /><small>{amount}</small>{items.length > 5 && index === 4 && <i>+{items.length - 5}</i>}</span>
    })}
  </button>
}
