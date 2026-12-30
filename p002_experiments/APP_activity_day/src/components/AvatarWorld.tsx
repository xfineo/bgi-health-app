import { useEffect, useRef, useState } from 'react'
import * as THREE from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'

type LoadState = 'loading' | 'ready' | 'error'

export default function AvatarWorld({ active }: { active: boolean }) {
  const hostRef = useRef<HTMLDivElement>(null)
  const modelRef = useRef<THREE.Group | null>(null)
  const renderRef = useRef<((time?: number) => void) | null>(null)
  const activeRef = useRef(active)
  const [loadState, setLoadState] = useState<LoadState>('loading')

  useEffect(() => { activeRef.current = active }, [active])

  useEffect(() => {
    const host = hostRef.current
    if (!host) return
    let disposed = false
    let renderer: THREE.WebGLRenderer | null = null
    try {
      renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true, powerPreference: 'low-power' })
    } catch {
      queueMicrotask(() => { if (!disposed) setLoadState('error') })
      return
    }
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.75))
    renderer.outputColorSpace = THREE.SRGBColorSpace
    renderer.setClearColor(0x000000, 0)
    renderer.domElement.className = 'avatar-world-canvas'
    renderer.domElement.setAttribute('aria-hidden', 'true')
    host.appendChild(renderer.domElement)

    const scene = new THREE.Scene()
    const camera = new THREE.PerspectiveCamera(34, 1, 0.05, 30)
    camera.position.set(0, 1.32, 3.75)
    camera.lookAt(0, 0.88, 0)
    scene.add(new THREE.HemisphereLight(0xf4f7ef, 0x527363, 1.35))
    const key = new THREE.DirectionalLight(0xffffff, 1.2)
    key.position.set(1.8, 3.2, 2.6)
    scene.add(key)
    const fill = new THREE.DirectionalLight(0xd8eee2, 0.5)
    fill.position.set(-2.2, 1.5, -1.8)
    scene.add(fill)

    const shadow = new THREE.Mesh(
      new THREE.CircleGeometry(0.36, 40),
      new THREE.MeshBasicMaterial({ color: 0x234638, transparent: true, opacity: 0.2, depthWrite: false }),
    )
    shadow.rotation.x = -Math.PI / 2
    shadow.scale.set(1, 0.55, 1)
    shadow.position.y = 0.006
    scene.add(shadow)

    const render = (time = 0) => {
      if (disposed || !renderer) return
      const model = modelRef.current
      const isActive = activeRef.current
      camera.position.y = isActive ? 2.15 : 1.32
      camera.position.z = isActive ? 4.6 : 3.75
      camera.lookAt(0, isActive ? 0.58 : 0.88, 0)
      shadow.scale.x = isActive ? 0.55 : 1
      if (model) {
        model.rotation.y = isActive ? Math.PI : 0
        model.scale.setScalar(isActive ? 0.55 : 1)
        model.position.y = isActive ? Math.sin(time / 105) * 0.007 : 0
        model.rotation.z = isActive ? Math.sin(time / 210) * 0.008 : 0
      }
      renderer.render(scene, camera)
    }
    renderRef.current = render

    const resize = () => {
      if (!renderer || !host.clientWidth || !host.clientHeight) return
      renderer.setSize(host.clientWidth, host.clientHeight, false)
      camera.aspect = host.clientWidth / host.clientHeight
      camera.updateProjectionMatrix()
      const avatarX = host.clientWidth < 500 ? 0.18 : 0
      if (modelRef.current) modelRef.current.position.x = avatarX
      shadow.position.x = avatarX
      render()
    }
    const observer = new ResizeObserver(resize)
    observer.observe(host)
    resize()

    new GLTFLoader().load('./models/human-body-full.glb', (gltf) => {
      if (disposed) return
      const source = gltf.scene
      const bounds = new THREE.Box3().setFromObject(source)
      const center = bounds.getCenter(new THREE.Vector3())
      source.position.set(-center.x, -bounds.min.y, -center.z)
      const model = new THREE.Group()
      model.add(source)
      model.rotation.y = activeRef.current ? Math.PI : 0
      model.position.x = host.clientWidth < 500 ? 0.18 : 0
      modelRef.current = model
      scene.add(model)
      setLoadState('ready')
      render()
    }, undefined, () => { if (!disposed) setLoadState('error') })

    return () => {
      disposed = true
      observer.disconnect()
      renderRef.current = null
      modelRef.current = null
      scene.traverse((object) => {
        if (object instanceof THREE.Mesh) {
          object.geometry.dispose()
          const materials = Array.isArray(object.material) ? object.material : [object.material]
          materials.forEach((material) => material.dispose())
        }
      })
      renderer?.dispose()
      renderer?.domElement.remove()
    }
  }, [])

  useEffect(() => {
    let frame = 0
    const tick = (time: number) => {
      renderRef.current?.(time)
      if (active) frame = requestAnimationFrame(tick)
    }
    if (active) frame = requestAnimationFrame(tick)
    else renderRef.current?.()
    return () => cancelAnimationFrame(frame)
  }, [active])

  return <div className={`avatar-world ${loadState}`} data-avatar-state={loadState} data-avatar-active={active}>
    <div className="avatar-three" ref={hostRef} />
    {loadState !== 'ready' && <div className="avatar-fallback" aria-hidden="true"><span className="fallback-head" /><span className="fallback-body" /><span className="fallback-arm left" /><span className="fallback-arm right" /><span className="fallback-leg left" /><span className="fallback-leg right" /></div>}
    {loadState === 'loading' && <small className="avatar-load-state">正在载入虚拟形象…</small>}
    {loadState === 'error' && <small className="avatar-load-state">3D 暂未载入，显示平面形象</small>}
  </div>
}
