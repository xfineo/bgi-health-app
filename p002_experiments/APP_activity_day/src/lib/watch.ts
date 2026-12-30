import type { ActivityDay, WatchState } from '../types'
import { dayTotals } from './engine'

const clamp = (value: number, min: number, max: number) => Math.max(min, Math.min(max, value))

export const initialWatchState = (): WatchState => ({
  status: 'disconnected', deviceName: null, heartRate: null, restingHeartRate: 60, maxHeartRate: 190,
  gpsStatus: 'off', latitude: null, longitude: null, speed: null, accuracy: null, message: null,
})

export function parseHeartRateMeasurement(value: DataView): number | null {
  if (value.byteLength < 2) return null
  const flags = value.getUint8(0)
  const sixteenBit = (flags & 0x01) === 1
  if (sixteenBit && value.byteLength < 3) return null
  return sixteenBit ? value.getUint16(1, true) : value.getUint8(1)
}

export function estimateStamina(day: ActivityDay, watch: WatchState): number {
  const feelingFatigue = day.events.some((event) => event.type === 'feeling') ? 12 : 0
  if (watch.status === 'connected' && watch.heartRate !== null) {
    const range = Math.max(1, watch.maxHeartRate - watch.restingHeartRate)
    const intensity = clamp((watch.heartRate - watch.restingHeartRate) / range, 0, 1)
    return clamp(Math.round(100 - intensity * 55 - feelingFatigue), 5, 100)
  }
  return Math.max(12, Math.round(100 - dayTotals(day).minutes * 0.75 - feelingFatigue))
}
