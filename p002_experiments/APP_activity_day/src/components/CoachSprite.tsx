export default function CoachSprite({ onClick, ar = false }: { onClick: () => void; ar?: boolean }) {
  return <button className={`coach-sprite ${ar ? 'ar-coach' : ''}`} onClick={onClick} aria-label="切换小织教练">
    <svg viewBox="0 0 70 70" aria-hidden="true"><circle cx="35" cy="35" r="25" className="coach-halo" /><path d="M23 30 5 21l8 19-8 14 20-5m22-19 18-9-8 19 8 14-20-5" className="coach-wing" /><circle cx="35" cy="33" r="14" className="coach-body" /><circle cx="30" cy="31" r="2" /><circle cx="40" cy="31" r="2" /></svg>
    <span>小织</span>
  </button>
}
