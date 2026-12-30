import type { InventoryItem } from '../types'

export type MuscleGroup = 'legs' | 'core' | 'back' | 'shoulders'
export type MuscleEffect = { score: number; label: string; direction: 'buff' | 'debuff' | 'neutral'; description: string }

const clamp = (value: number, min: number, max: number) => Math.max(min, Math.min(max, value))
const validItems = (items: InventoryItem[]) => items.filter((item) => item.quantity > 0 && item.weightKg >= 0)
const count = (items: InventoryItem[], kind: InventoryItem['kind']) => items.filter((item) => item.kind === kind).reduce((sum, item) => sum + item.quantity, 0)

function muscleEffect(score: number): MuscleEffect {
  return {
    score,
    label: score > 0 ? `BUFF +${score}` : score < 0 ? `DEBUFF ${score}` : '中性',
    direction: score > 0 ? 'buff' : score < 0 ? 'debuff' : 'neutral',
    description: score > 0 ? '训练参与或支撑收益' : score < 0 ? '恢复压力高于平时' : '无明显额外影响',
  }
}

export function calculateGearEffects(input: InventoryItem[], stamina: number) {
  const items = validItems(input)
  const loadKg = items.reduce((sum, item) => sum + item.quantity * item.weightKg, 0)
  const waterMinutes = Math.min(3, count(items, 'water')) * 8
  const foodMinutes = Math.min(3, count(items, 'food')) * 6
  const supportCount = Math.min(2, count(items, 'support'))
  const supportMinutes = waterMinutes + foodMinutes + supportCount * 4
  const remainingMinutes = clamp(Math.round(clamp(stamina, 0, 100) * 0.6 + supportMinutes - Math.max(0, loadKg - 2) * 2 - Math.max(0, loadKg - 8) * 3), 0, 180)

  let scores: Record<MuscleGroup, number>
  if (loadKg <= 3) scores = { legs: loadKg >= 0.5 ? 1 : 0, core: loadKg >= 1 ? 1 : 0, back: 0, shoulders: 0 }
  else if (loadKg <= 8) scores = { legs: 3, core: 2, back: 1, shoulders: 1 }
  else if (loadKg <= 12) scores = { legs: 1, core: 1, back: -2, shoulders: -2 }
  else scores = { legs: -3, core: -2, back: -4, shoulders: -4 }

  if (supportCount) {
    scores = {
      legs: clamp(scores.legs + 1, -5, 5),
      core: scores.core,
      back: clamp(scores.back + 1, -5, 5),
      shoulders: clamp(scores.shoulders + (loadKg > 8 ? 1 : 0), -5, 5),
    }
  }

  return {
    loadKg: Number(loadKg.toFixed(1)),
    waterMinutes,
    foodMinutes,
    supportMinutes,
    remainingMinutes,
    muscles: Object.fromEntries(Object.entries(scores).map(([group, score]) => [group, muscleEffect(score)])) as Record<MuscleGroup, MuscleEffect>,
    supportNotes: [
      count(items, 'water') ? '饮水补给已计入运动余量' : '未携带饮水补给',
      count(items, 'food') ? '食物补给已计入运动余量' : '未携带食物补给',
      count(items, 'light') ? '照明提供夜间安全支持' : '夜间活动缺少照明支持',
      supportCount ? '支撑装备降低部分负重压力' : '无支撑装备修正',
    ],
  }
}
