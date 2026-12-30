let context: AudioContext | null = null
let gain: GainNode | null = null
let oscillators: OscillatorNode[] = []

export function startAmbient() {
  const AudioContextClass = window.AudioContext
  if (!AudioContextClass) return false
  if (context) stopAmbient()
  context = new AudioContextClass()
  gain = context.createGain()
  gain.gain.setValueAtTime(0.018, context.currentTime)
  gain.connect(context.destination)
  oscillators = [174.61, 220].map((frequency, index) => {
    const oscillator = context!.createOscillator()
    oscillator.type = index ? 'sine' : 'triangle'
    oscillator.frequency.value = frequency
    oscillator.connect(gain!)
    oscillator.start()
    return oscillator
  })
  return true
}

export function stopAmbient() {
  oscillators.forEach((oscillator) => { try { oscillator.stop() } catch { /* already stopped */ } })
  oscillators = []
  gain?.disconnect()
  void context?.close()
  context = null
  gain = null
}
