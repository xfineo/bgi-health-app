import { useState } from 'react'
import { Bot, CornerDownLeft, MessageCircle, Sparkles, X } from 'lucide-react'
import type { CoachMessage } from '../types'
import MusicControl from './MusicControl'

export default function CoachPanel({ messages, onCommand, mobileOpen, onClose }: {
  messages: CoachMessage[]
  onCommand: (text: string) => void
  mobileOpen: boolean
  onClose: () => void
}) {
  const [text, setText] = useState('')
  const submit = () => {
    const value = text.trim()
    if (!value) return
    onCommand(value)
    setText('')
  }
  return <aside className={`coach-panel ${mobileOpen ? 'mobile-open' : ''}`} aria-label="小织教练">
    <div className="coach-heading">
      <div className="coach-avatar"><Bot size={22} /><span /></div>
      <div><strong>小织</strong><small>你的随身教练</small></div>
      <MusicControl className="icon-button coach-music" iconOnly />
      <button className="icon-button coach-close" onClick={onClose} aria-label="收起教练"><X size={18} /></button>
    </div>
    <div className="coach-messages" aria-live="polite">
      {messages.slice(-4).map((message) => <div key={message.id} className={`coach-message ${message.tone}`}><Sparkles size={14} /><p>{message.text}</p></div>)}
    </div>
    <div className="coach-prompts">
      {['我喝了一支葡萄糖', '现在开始爬楼梯', '我觉得有点累'].map((prompt) => <button key={prompt} onClick={() => onCommand(prompt)}>{prompt}</button>)}
    </div>
    <div className="coach-input">
      <MessageCircle size={17} />
      <input value={text} onChange={(event) => setText(event.target.value)} onKeyDown={(event) => { if (event.key === 'Enter') submit() }} placeholder="用文字模拟语音插话…" aria-label="给教练发送指令" />
      <button onClick={submit} disabled={!text.trim()} aria-label="发送"><CornerDownLeft size={17} /></button>
    </div>
    <p className="coach-caption">原型使用文字解析指令，尚未接入真实语音识别。</p>
  </aside>
}
