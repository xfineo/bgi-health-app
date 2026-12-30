import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import vm from 'node:vm'

function createMap() {
  const sandbox = {
    window: { LIVE_MAP_CONFIG: { provider: 'placeholder', amapKey: '', amapSecurityJsCode: '' } },
  }
  vm.runInNewContext(readFileSync(new URL('../live-map.js', import.meta.url), 'utf8'), sandbox)
  const container = {
    textContent: '',
    classList: { add() {}, remove() {} },
  }
  return { map: sandbox.window.LiveMap, container }
}

test('本地地图保留坐标和临时检查点文本', () => {
  const { map, container } = createMap()
  map.mount(container, { lastPos: { lat: 22.5431, lng: 114.0579 }, points: [], checkpoints: [] })
  assert.match(container.textContent, /22.5431/)
  map.setCheckpoints([{ id: 'cp1', label: '临时点 1', lat: 22.54, lng: 114.06, temporary: true }])
  assert.match(container.textContent, /临时点 1/)
  map.setCheckpoints([])
  assert.doesNotMatch(container.textContent, /临时点 1/)
  map.destroy()
})
