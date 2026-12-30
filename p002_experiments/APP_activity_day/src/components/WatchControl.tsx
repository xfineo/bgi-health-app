import { useEffect, useRef, useState } from 'react'
import { Bluetooth, HeartPulse, MapPin, Navigation, Watch, X } from 'lucide-react'
import { parseHeartRateMeasurement } from '../lib/watch'
import type { WatchState } from '../types'

export default function WatchControl({ state, onChange }: { state: WatchState; onChange: (state: WatchState) => void }) {
  const [open, setOpen] = useState(false)
  const stateRef = useRef(state)
  stateRef.current = state
  const deviceRef = useRef<BluetoothDevice | null>(null)
  const characteristicRef = useRef<BluetoothRemoteGATTCharacteristic | null>(null)
  const geoWatchRef = useRef<number | null>(null)

  const update = (patch: Partial<WatchState>) => {
    const next = { ...stateRef.current, ...patch }
    stateRef.current = next
    onChange(next)
  }
  const disconnect = () => {
    const characteristic = characteristicRef.current
    if (characteristic) void characteristic.stopNotifications().catch(() => undefined)
    characteristicRef.current = null
    deviceRef.current?.gatt?.disconnect()
    deviceRef.current = null
    update({ status: 'disconnected', deviceName: null, heartRate: null, message: null })
  }

  useEffect(() => () => {
    const characteristic = characteristicRef.current
    if (characteristic) void characteristic.stopNotifications().catch(() => undefined)
    deviceRef.current?.gatt?.disconnect()
    if (geoWatchRef.current !== null) navigator.geolocation.clearWatch(geoWatchRef.current)
  }, [])

  const connect = async () => {
    if (!navigator.bluetooth) { update({ status: 'unsupported', message: '当前浏览器不支持 Web Bluetooth，请使用支持蓝牙的 Chrome 或原生容器。' }); return }
    update({ status: 'connecting', message: null })
    try {
      const device = await navigator.bluetooth.requestDevice({ filters: [{ services: ['heart_rate'] }], optionalServices: ['heart_rate'] })
      deviceRef.current = device
      device.addEventListener('gattserverdisconnected', () => update({ status: 'disconnected', deviceName: null, heartRate: null, message: '手表已断开，体力回退到活动估算。' }))
      const server = await device.gatt?.connect()
      if (!server) throw new Error('无法连接手表 GATT 服务')
      const service = await server.getPrimaryService('heart_rate')
      const characteristic = await service.getCharacteristic('heart_rate_measurement')
      characteristicRef.current = characteristic
      characteristic.addEventListener('characteristicvaluechanged', (event) => {
        const value = (event.target as BluetoothRemoteGATTCharacteristic).value
        const heartRate = value ? parseHeartRateMeasurement(value) : null
        if (heartRate !== null) update({ heartRate })
      })
      await characteristic.startNotifications()
      update({ status: 'connected', deviceName: device.name || '心率手表', message: null })
    } catch (error) {
      update({ status: 'error', deviceName: null, heartRate: null, message: error instanceof Error ? error.message : '手表连接失败' })
    }
  }

  const toggleGps = () => {
    if (geoWatchRef.current !== null) {
      navigator.geolocation.clearWatch(geoWatchRef.current)
      geoWatchRef.current = null
      update({ gpsStatus: 'off', latitude: null, longitude: null, speed: null, accuracy: null })
      return
    }
    if (!navigator.geolocation) { update({ gpsStatus: 'error', message: '当前环境不支持定位。' }); return }
    update({ gpsStatus: 'watching', message: null })
    geoWatchRef.current = navigator.geolocation.watchPosition((position) => {
      update({ gpsStatus: 'watching', latitude: position.coords.latitude, longitude: position.coords.longitude, speed: position.coords.speed, accuracy: position.coords.accuracy, message: null })
    }, (error) => update({ gpsStatus: 'error', message: error.message }), { enableHighAccuracy: true, maximumAge: 1000, timeout: 12000 })
  }

  return <>
    <button className="icon-button watch-trigger" onClick={() => setOpen(true)} aria-label="连接蓝牙手表与 GPS"><Watch size={18} /><span>手表</span></button>
    {open && <div className="watch-modal-backdrop" onMouseDown={(event) => { if (event.target === event.currentTarget) setOpen(false) }}>
      <section className="watch-modal" role="dialog" aria-modal="true" aria-labelledby="watch-title">
        <header><div><Bluetooth size={21} /><div><h2 id="watch-title">手表与实时状态</h2><p>标准蓝牙心率＋手机 GPS</p></div></div><button className="icon-button" onClick={() => setOpen(false)} aria-label="关闭手表设置"><X size={18} /></button></header>
        <div className="watch-live-grid"><div><HeartPulse size={20} /><span>手表心率</span><strong>{state.heartRate ?? '--'}<small>{state.heartRate ? ' bpm' : ''}</small></strong><small>{state.status === 'connected' ? state.deviceName : '未连接'}</small></div><div><Navigation size={20} /><span>GPS 速度</span><strong>{state.speed !== null ? (state.speed * 3.6).toFixed(1) : '--'}<small>{state.speed !== null ? ' km/h' : ''}</small></strong><small>{state.gpsStatus === 'watching' ? '手机 GPS' : '未开启'}</small></div></div>
        <button className="button-primary watch-connect" onClick={state.status === 'connected' ? disconnect : () => void connect()} disabled={state.status === 'connecting'}><Bluetooth size={17} />{state.status === 'connected' ? '断开手表' : state.status === 'connecting' ? '正在连接…' : '连接心率手表'}</button>
        <div className="watch-calibration"><label>静息心率<input type="number" min={40} max={100} value={state.restingHeartRate} onChange={(event) => update({ restingHeartRate: Number(event.target.value) })} /></label><label>最大心率<input type="number" min={120} max={220} value={state.maxHeartRate} onChange={(event) => update({ maxHeartRate: Number(event.target.value) })} /></label></div>
        <p className="watch-rule-note">连接成功后，体力根据心率储备强度和主观疲劳修正；无实时心率时回退到活动估算。这是规则估计，不是医疗指标。</p>
        <div className="watch-gps"><div><MapPin size={18} /><div><strong>手机高精度定位</strong><p>{state.latitude !== null && state.longitude !== null ? `${state.latitude.toFixed(5)}, ${state.longitude.toFixed(5)}${state.accuracy !== null ? ` · ±${Math.round(state.accuracy)} m` : ''}` : '用于位置与速度，不伪造手表轨迹'}</p></div></div><button onClick={toggleGps}>{state.gpsStatus === 'watching' ? '停止 GPS' : '开启手机 GPS'}</button></div>
        <p className="watch-boundary">通用 Web Bluetooth 只统一了标准心率服务。手表自身 GPS、离线轨迹和厂商健康数据需要对应厂商 SDK 或原生容器；当前明确显示为手机 GPS。</p>
        {state.message && <p className="watch-message" role="status">{state.message}</p>}
      </section>
    </div>}
  </>
}
