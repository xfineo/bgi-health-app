import { describe, expect, it } from 'vitest'
import { calculateGearEffects } from './gear'
import type { InventoryItem } from '../types'

const item = (kind: InventoryItem['kind'], quantity: number, weightKg: number): InventoryItem => ({ id: `${kind}-${quantity}`, name: kind, kind, quantity, weightKg })

describe('物品负重与运动支持规则', () => {
  it('空物品栏只按当前体力估算，不虚构补给支持', () => {
    const effects = calculateGearEffects([], 80)
    expect(effects.loadKg).toBe(0)
    expect(effects.supportMinutes).toBe(0)
    expect(effects.remainingMinutes).toBe(48)
  })

  it('饮水和食物增加运动余量，负重按数量与单件重量计算', () => {
    const effects = calculateGearEffects([item('water', 2, 0.5), item('food', 1, 0.3)], 100)
    expect(effects.loadKg).toBe(1.3)
    expect(effects.waterMinutes).toBe(16)
    expect(effects.foodMinutes).toBe(6)
    expect(effects.remainingMinutes).toBe(82)
    expect(effects.muscles.legs.direction).toBe('buff')
  })

  it('高负重给出恢复压力 debuff，支撑装备只修正部分压力', () => {
    const overloaded = calculateGearEffects([item('equipment', 1, 14)], 100)
    expect(overloaded.muscles.back.direction).toBe('debuff')
    expect(overloaded.remainingMinutes).toBeLessThan(60)
    const supported = calculateGearEffects([item('equipment', 1, 14), item('support', 1, 0.4)], 100)
    expect(supported.muscles.back.score).toBeGreaterThan(overloaded.muscles.back.score)
    expect(supported.muscles.back.direction).toBe('debuff')
  })
})
