import { useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { Check, Headphones, Music2, X } from 'lucide-react'

const STORAGE_KEY = 'bgi-activity-day-music-preference'
const APPS = ['Apple Music', 'Spotify', 'QQ 音乐', '网易云音乐']

type MusicPreference = { app: string; playlist: string }
const DEFAULT_PREFERENCE: MusicPreference = { app: 'Apple Music', playlist: '我的运动歌单' }

function loadPreference(): MusicPreference {
  try {
    const stored = JSON.parse(localStorage.getItem(STORAGE_KEY) ?? 'null') as Partial<MusicPreference> | null
    if (stored?.app && stored.playlist) return { app: stored.app, playlist: stored.playlist }
  } catch { /* use the default preference */ }
  return DEFAULT_PREFERENCE
}

export default function MusicControl({ className = '', iconOnly = false }: { className?: string; iconOnly?: boolean }) {
  const [open, setOpen] = useState(false)
  const [saved, setSaved] = useState(false)
  const [preference, setPreference] = useState<MusicPreference>(loadPreference)
  const [draft, setDraft] = useState<MusicPreference>(preference)
  const triggerRef = useRef<HTMLButtonElement>(null)

  useEffect(() => {
    const sync = (event: Event) => {
      const next = (event as CustomEvent<MusicPreference>).detail
      if (next) setPreference(next)
    }
    window.addEventListener('activity-day-music-change', sync)
    return () => window.removeEventListener('activity-day-music-change', sync)
  }, [])

  useEffect(() => {
    if (!open) return
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setOpen(false)
        window.requestAnimationFrame(() => triggerRef.current?.focus())
      }
    }
    window.addEventListener('keydown', onKeyDown)
    return () => window.removeEventListener('keydown', onKeyDown)
  }, [open])

  const openSettings = () => {
    setDraft(preference)
    setSaved(false)
    setOpen(true)
  }
  const close = () => {
    setOpen(false)
    window.requestAnimationFrame(() => triggerRef.current?.focus())
  }
  const save = (event: FormEvent) => {
    event.preventDefault()
    const next = { app: draft.app, playlist: draft.playlist.trim() }
    if (!next.playlist) return
    localStorage.setItem(STORAGE_KEY, JSON.stringify(next))
    setPreference(next)
    setSaved(true)
    window.dispatchEvent(new CustomEvent('activity-day-music-change', { detail: next }))
  }

  return <>
    <button ref={triggerRef} className={`${className} music-trigger`} onClick={openSettings} aria-label="耳机与音乐歌单设置" aria-haspopup="dialog">
      <Headphones size={18} />{!iconOnly && <span>音乐</span>}
    </button>
    {open && <div className="music-modal-backdrop" onMouseDown={(event) => { if (event.target === event.currentTarget) close() }}>
      <section className="music-modal" role="dialog" aria-modal="true" aria-labelledby="music-settings-title">
        <header><div className="music-modal-title"><span><Music2 size={20} /></span><div><h2 id="music-settings-title">耳机与音乐</h2><p>让教练陪你，也让喜欢的歌陪你。</p></div></div><button className="icon-button" onClick={close} aria-label="关闭音乐设置" autoFocus><X size={19} /></button></header>
        <div className="music-output"><Headphones size={21} /><div><strong>跟随系统音频输出</strong><p>耳机连接和切换交给手机系统，不需要在这里重新配对。</p></div></div>
        <form onSubmit={save}>
          <label>偏好的音乐 App<select value={draft.app} onChange={(event) => { setDraft({ ...draft, app: event.target.value }); setSaved(false) }}>{APPS.map((app) => <option key={app}>{app}</option>)}</select></label>
          <label>默认运动歌单<input value={draft.playlist} maxLength={60} required onChange={(event) => { setDraft({ ...draft, playlist: event.target.value }); setSaved(false) }} placeholder="例如：夜跑｜节奏 170" /></label>
          <button className="button-primary" type="submit" disabled={!draft.playlist.trim()}>{saved ? <Check size={18} /> : <Music2 size={18} />}{saved ? '音乐偏好已保存' : '保存音乐偏好'}</button>
        </form>
        {saved && <p className="music-saved" role="status">{preference.app} · {preference.playlist}</p>}
        <p className="music-boundary">当前原型只保存偏好，不检测耳机、不读取曲库，也不表示已经连接。正式版需接入对应音乐 App 授权与系统媒体会话；教练提醒时降低音乐音量也属于正式版能力。</p>
      </section>
    </div>}
  </>
}
