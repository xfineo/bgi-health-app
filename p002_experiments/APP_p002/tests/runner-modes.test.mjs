import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import vm from 'node:vm'
const sandbox = { module: { exports: {} }, globalThis: {} }
vm.runInNewContext(readFileSync(new URL('../runner-modes.js', import.meta.url), 'utf8'), sandbox)
const modes = sandbox.module.exports

test('三种模式均有明确的训练前和证据说明', () => {
  assert.equal(modes.MODES.map((mode) => mode.id).join(','), 'free_run,planned_route,race')
  for (const mode of modes.MODES) {
    assert.ok(mode.title)
    assert.ok(mode.preNote)
    assert.ok(mode.liveTitle)
  }
  assert.equal(modes.getMode('missing').id, 'free_run')
})

test('计划版本、路线目标与比赛数据缺口被保留', () => {
  const route = modes.createSessionPlan('planned_route', { plan_version: 4, target_distance_m: 8000, target_finish_elapsed_sec: 3600 })
  assert.equal(route.plan_version, 4)
  assert.equal(route.target_distance_m, 8000)
  assert.equal(route.goal_mode, 'distance')
  const race = modes.createSessionPlan('race', { plan_version: 2, race_id: 'unassigned' })
  assert.equal(race.race_id, 'unassigned')
  assert.equal(race.checkpoints.length, 0)
})

test('路线进度被限制在合法范围且检查点单调', () => {
  assert.equal(modes.routeCheckpoints(5000).map((item) => item.distanceM).join(','), '0,2500,5000')
  const early = modes.routeProgress(1000, 5000)
  assert.equal(early.next.id, 'half')
  assert.equal(early.percent, 20)
  const finished = modes.routeProgress(7000, 5000)
  assert.equal(finished.percent, 100)
  assert.equal(finished.remainingM, 0)
  assert.equal(finished.next.id, 'finish')
})

test('到达检查点使用已经经过的节点而不是下一节点', () => {
  assert.equal(modes.reachedCheckpoint(0, 5000).id, 'start')
  assert.equal(modes.reachedCheckpoint(2600, 5000).id, 'half')
  assert.equal(modes.reachedCheckpoint(5200, 5000).id, 'finish')
})

test('预测日志不会把 Planned 或 Coverage 误写成已验证', () => {
  const plan = modes.createSessionPlan('planned_route', { plan_version: 3 })
  const log = modes.predictionLog('F05', 'planned_route', plan, null)
  assert.equal(log.registry_status, 'COVERAGE_ONLY')
  assert.equal(log.evidence_level, 'S0')
  assert.equal(log.plan_version, 3)
  assert.equal(JSON.stringify(log.reason_codes), '["MISSING_DATA"]')
  assert.equal(modes.EVIDENCE.F09, 'BLOCKED')
})
