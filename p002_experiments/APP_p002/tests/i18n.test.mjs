import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import vm from 'node:vm'

const sandbox = { module: { exports: {} }, exports: {} }
vm.runInNewContext(readFileSync(new URL('../i18n.js', import.meta.url), 'utf8'), sandbox)
const i18n = sandbox.module.exports

test('translates exact interface labels without touching layout markup', () => {
  assert.equal(i18n.translate('跑步', 'en'), 'Run')
  assert.equal(i18n.translate('连续活动', 'en'), 'Activity Day')
  assert.equal(i18n.translate('首页', 'en'), 'Home')
})

test('translates dynamic metrics and units', () => {
  assert.equal(i18n.translate('平均距离 7.83 公里 · 平均配速 6\'29"', 'en'), 'average distance 7.83 km · average pace 6\'29"')
  assert.equal(i18n.translate('剩余 5.00 公里', 'en'), 'remaining 5.00 km')
})

test('uses natural product English and correct singular forms', () => {
  assert.equal(i18n.translate('开跑建议', 'en'), 'Pre-run guidance')
  assert.equal(i18n.translate('我的', 'en'), 'Profile')
  assert.equal(i18n.translate('1 quests', 'en'), '1 quest')
  assert.equal(i18n.translate('实际运动记录', 'en'), 'Workout log')
})

test('Chinese mode preserves original copy and English is not retranslated', () => {
  assert.equal(i18n.translate('跑步', 'zh'), '跑步')
  assert.equal(i18n.translate('Run', 'en'), 'Run')
  assert.equal(i18n.translate('P002', 'en'), 'P002')
})
