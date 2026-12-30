import { describe, expect, it } from 'vitest'
import { estimateStamina, initialWatchState, parseHeartRateMeasurement } from './watch'
import { advanceDay, emptyDay, startDay } from './engine'

describe('标准蓝牙心率与体力规则', () => {
  it('解析标准 8 位心率测量值', () => {
    expect(parseHeartRateMeasurement(new DataView(Uint8Array.from([0, 150]).buffer))).toBe(150)
  })

  it('解析标准 16 位心率测量值', () => {
    expect(parseHeartRateMeasurement(new DataView(Uint8Array.from([1, 44, 1]).buffer))).toBe(300)
  })

  it('心率强度上升会降低心率体力估计', () => {
    const day = startDay(emptyDay(), 'running')
    const resting = { ...initialWatchState(), status: 'connected' as const, heartRate: 60 }
    const working = { ...initialWatchState(), status: 'connected' as const, heartRate: 160 }
    expect(estimateStamina(day, working)).toBeLessThan(estimateStamina(day, resting))
  })

  it('没有实时心率时回退到活动时长估算', () => {
    let day = startDay(emptyDay(), 'running')
    day = advanceDay(day, 20)
    expect(estimateStamina(day, initialWatchState())).toBe(85)
  })
})
