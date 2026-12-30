export type SceneEnvironment = 'outdoor' | 'indoor' | 'water' | 'road'

export default function SceneBackdrop({ environment }: { environment: SceneEnvironment }) {
  if (environment === 'indoor') return <svg className="scene-landscape indoor" viewBox="0 0 800 410" preserveAspectRatio="xMidYMid slice" role="img" aria-label="室内训练空间">
    <rect className="indoor-wall" x="0" y="0" width="800" height="270" /><rect className="indoor-window" x="500" y="45" width="220" height="130" /><path className="indoor-window-line" d="M610 45v130M500 110h220" /><rect className="indoor-floor" x="0" y="270" width="800" height="140" /><path className="indoor-floor-line" d="M0 310h800M0 360h800M170 270 90 410M400 270v140M630 270l80 140" /><path className="indoor-mat" d="m250 330 260-15 120 85-310 10Z" /><path className="indoor-rack" d="M85 160v160m70-160v160M65 205h110M75 245h90" /><circle className="indoor-weight" cx="70" cy="205" r="22" /><circle className="indoor-weight" cx="170" cy="205" r="22" /><circle className="indoor-weight" cx="80" cy="245" r="17" /><circle className="indoor-weight" cx="160" cy="245" r="17" />
  </svg>
  if (environment === 'water') return <svg className="scene-landscape water" viewBox="0 0 800 410" preserveAspectRatio="xMidYMid slice" role="img" aria-label="室内泳池">
    <rect className="pool-wall" x="0" y="0" width="800" height="120" /><rect className="pool-water" x="0" y="120" width="800" height="290" /><path className="pool-lane" d="M0 190h800M0 280h800M0 370h800" /><path className="pool-lane-dash" d="M120 120v290M400 120v290M680 120v290" /><path className="pool-edge" d="M0 120h800" />
  </svg>
  if (environment === 'road') return <svg className="scene-landscape road" viewBox="0 0 800 410" preserveAspectRatio="xMidYMid slice" role="img" aria-label="道路与乘车场景">
    <path className="scene-skyline" d="M0 210L100 108l74 65 98-114 116 132 88-76 122 105 82-56 120 80v266H0Z" /><path className="scene-hill-back" d="M0 250c120-50 188-20 284-62 105-46 196-20 278 22 89 46 153 16 238-14v214H0Z" /><path className="road-surface" d="M270 410 370 170h60l100 240Z" /><path className="road-line" d="M400 405v-55m0-45v-55m0-45v-35" />
  </svg>
  return <svg className="scene-landscape" viewBox="0 0 800 410" preserveAspectRatio="xMidYMid slice" role="img" aria-label="户外山径">
    <path className="scene-skyline" d="M0 210L100 108l74 65 98-114 116 132 88-76 122 105 82-56 120 80v266H0Z" />
    <path className="scene-hill-back" d="M0 250c120-50 188-20 284-62 105-46 196-20 278 22 89 46 153 16 238-14v214H0Z" />
    <path className="scene-hill-front" d="M0 298c131-50 222-5 338-22 125-19 218-5 296 22 65 22 115 11 166-5v117H0Z" />
    <path className="scene-route-shadow" d="M344 410c-7-62 122-82 105-132-16-48-135-54-96-99 24-28 91-20 112-53" />
    <path className="scene-route" d="M344 410c-7-62 122-82 105-132-16-48-135-54-96-99 24-28 91-20 112-53" />
    <circle className="scene-checkpoint" cx="465" cy="126" r="8" />
  </svg>
}
