import { describe, expect, it } from 'vitest'
import {
  addLifeEvent, advanceDay, clearRecovery, cloneTasks, dayTotals, emptyDay, initialSnapshot,
  pauseDay, resumeDay, snapshotForBridge, startDay, switchSegment, triggerRecovery, updateTasks,
} from './engine'

describe('连续活动日核心规则', () => {
  it('暂停后不再累计活动，继续后才恢复', () => {
    let day = startDay(emptyDay(), 'running')
    day = advanceDay(day, 5)
    const beforePause = dayTotals(day)
    day = pauseDay(day)
    day = advanceDay(day, 20)
    day = addLifeEvent(day, { type: 'food', label: '暂停期食物', kcal: 100, estimated: true })
    expect(dayTotals(day)).toEqual({ ...beforePause, intakeKcal: 0 })
    expect(day.events).toHaveLength(0)
    day = resumeDay(day, 'running')
    day = advanceDay(day, 5)
    expect(dayTotals(day).minutes).toBe(10)
  })

  it('切换项目不会更换活动日，也不会重复计算热量', () => {
    const original = emptyDay()
    let day = startDay(original, 'hiking')
    day = advanceDay(day, 10)
    day = switchSegment(day, 'cycling')
    day = advanceDay(day, 5)
    expect(day.id).toBe(original.id)
    expect(day.segments).toHaveLength(2)
    expect(dayTotals(day).activeKcal).toBe(110)
    expect(dayTotals(day).minutes).toBe(15)
  })

  it('一次活动可推进多链，但来源一致且能量只有一份', () => {
    let day = startDay(emptyDay(), 'hiking')
    day = advanceDay(day, 30)
    const tasks = updateTasks(cloneTasks(), day)
    const main = tasks.find((task) => task.id === 'main-active')
    const explore = tasks.find((task) => task.id === 'explore-time')
    expect(main?.progress).toBe(30)
    expect(explore?.progress).toBe(30)
    expect(main?.sourceIds).toEqual(explore?.sourceIds)
    expect(dayTotals(day).activeKcal).toBe(210)
  })

  it('任意恢复对象都能抢占冲突任务，非冲突习惯保留', () => {
    const tasks = triggerRecovery(cloneTasks(), '上肢推拉')
    expect(tasks.find((task) => task.chain === 'recovery')?.title).toContain('上肢推拉')
    expect(tasks.find((task) => task.chain === 'main')?.status).toBe('paused')
    expect(tasks.find((task) => task.chain === 'exploration')?.status).toBe('paused')
    expect(tasks.find((task) => task.chain === 'habit')?.status).not.toBe('paused')
    const restored = clearRecovery(tasks)
    expect(restored.find((task) => task.chain === 'main')?.status).toBe('active')
  })

  it('选做补水只统计饮水事件，不把食物算成饮水', () => {
    let day = startDay(emptyDay(), 'walking')
    day = addLifeEvent(day, { type: 'food', label: '小吃', kcal: 300, estimated: true })
    day = addLifeEvent(day, { type: 'water', label: '喝水', kcal: 0, estimated: false })
    const tasks = updateTasks(cloneTasks(), day)
    expect(tasks.find((task) => task.id === 'habit-water')?.progress).toBe(1)
    expect(tasks.find((task) => task.id === 'habit-food')?.progress).toBe(2)
  })

  it('桥接快照是深拷贝，不会被调用方改写原状态', () => {
    const snapshot = initialSnapshot()
    const exported = snapshotForBridge(snapshot)
    exported.tokens = 999
    expect(snapshot.tokens).toBe(0)
  })
})
