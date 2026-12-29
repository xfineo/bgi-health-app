(function () {
  let runtime = null;

  function classifyPoint(x, y, z) {
    if (y < 0.085) return "底座";
    if (z < -0.14 && y > 0.82 && y < 1.08 && Math.abs(x) < 0.07) return "支架";
    if (y >= 1.52) return "头";
    if (Math.abs(x) > 0.125 && y >= 0.72 && y < 1.50) {
      const side = x > 0 ? "左" : "右";
      if (y < 0.88) return side + "手";
      if (y < 1.12) return side + "前臂";
      return side + "上臂";
    }
    if (y < 0.95) {
      const side = x >= 0 ? "左" : "右";
      if (y < 0.20) return side + "脚";
      if (y < 0.52) return side + "小腿";
      return side + "大腿";
    }
    if (y < 1.22) return "腹";
    return "胸";
  }

  function geometryForTriangles(src, triIds) {
    const pos = src.attributes.position;
    const nrm = src.attributes.normal;
    const uv = src.attributes.uv;
    const idx = src.index;
    const positions = [];
    const normals = [];
    const uvs = [];
    triIds.forEach((tri) => {
      for (let k = 0; k < 3; k += 1) {
        const i = idx ? idx.getX(tri * 3 + k) : tri * 3 + k;
        positions.push(pos.getX(i), pos.getY(i), pos.getZ(i));
        if (nrm) normals.push(nrm.getX(i), nrm.getY(i), nrm.getZ(i));
        if (uv) uvs.push(uv.getX(i), uv.getY(i));
      }
    });
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
    if (normals.length) geo.setAttribute("normal", new THREE.Float32BufferAttribute(normals, 3));
    if (uvs.length) geo.setAttribute("uv", new THREE.Float32BufferAttribute(uvs, 2));
    geo.computeBoundingSphere();
    return geo;
  }

  function splitBody(mesh) {
    const src = mesh.geometry;
    const pos = src.attributes.position;
    const idx = src.index;
    const triCount = idx ? idx.count / 3 : pos.count / 3;
    const buckets = {};
    for (let tri = 0; tri < triCount; tri += 1) {
      let x = 0;
      let y = 0;
      let z = 0;
      for (let k = 0; k < 3; k += 1) {
        const i = idx ? idx.getX(tri * 3 + k) : tri * 3 + k;
        x += pos.getX(i);
        y += pos.getY(i);
        z += pos.getZ(i);
      }
      const name = classifyPoint(x / 3, y / 3, z / 3);
      if (!buckets[name]) buckets[name] = [];
      buckets[name].push(tri);
    }
    const group = new THREE.Group();
    Object.keys(buckets).forEach((name) => {
      const material = mesh.material.clone();
      material.emissive = new THREE.Color(0x000000);
      const part = new THREE.Mesh(geometryForTriangles(src, buckets[name]), material);
      part.name = name;
      part.userData.segment = name;
      group.add(part);
    });
    return group;
  }

  function highlight(name) {
    if (!runtime) return;
    runtime.parts.forEach((part) => {
      const on = part.userData.segment === name;
      part.material.emissive.setHex(on ? 0x2f6fed : 0x000000);
      part.material.emissiveIntensity = on ? 0.42 : 0;
    });
  }

  function disposeAvatarScene() {
    if (!runtime) return;
    cancelAnimationFrame(runtime.raf);
    runtime.renderer.dispose();
    runtime.parts.forEach((part) => {
      part.geometry.dispose();
      part.material.dispose();
    });
    if (runtime.canvas && runtime.canvas.parentNode) runtime.canvas.parentNode.removeChild(runtime.canvas);
    runtime = null;
  }

  function mountAvatarScene(stage, options) {
    disposeAvatarScene();
    if (!stage || !window.THREE) return;
    const opts = options || {};
    const canvas = document.createElement("canvas");
    canvas.className = "avatar-canvas";
    stage.appendChild(canvas);
    const width = stage.clientWidth || 320;
    const height = stage.clientHeight || 360;
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(width, height, false);
    renderer.outputEncoding = THREE.sRGBEncoding;
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(32, width / height, 0.1, 20);
    camera.position.set(0, 0.95, 3.15);
    camera.lookAt(0, 0.9, 0);
    scene.add(new THREE.HemisphereLight(0xffffff, 0xc5d0de, 1.05));
    const key = new THREE.DirectionalLight(0xffffff, 0.85);
    key.position.set(1.4, 2.2, 2.4);
    scene.add(key);
    const fill = new THREE.DirectionalLight(0xdbe7f7, 0.35);
    fill.position.set(-1.6, 1.2, -1.2);
    scene.add(fill);
    const pivot = new THREE.Group();
    scene.add(pivot);
    runtime = {
      canvas,
      renderer,
      scene,
      camera,
      pivot,
      parts: [],
      raf: 0,
      yaw: ((opts.yaw || -18) * Math.PI) / 180,
      pitch: ((opts.pitch || -8) * Math.PI) / 180,
    };
    const loader = new THREE.GLTFLoader();
    loader.load("./models/human-body-full.glb", (gltf) => {
      if (!runtime) return;
      const root = gltf.scene;
      let source = null;
      root.traverse((node) => {
        if (!source && node.isMesh) source = node;
      });
      if (!source) return;
      const body = splitBody(source);
      pivot.add(body);
      runtime.parts = body.children.slice();
      highlight(opts.segment || "胸");
    }, undefined, () => {
      stage.insertAdjacentHTML("beforeend", "<p class='note avatar-load-note'>3D 模型没有载入。</p>");
    });

    const raycaster = new THREE.Raycaster();
    const pointer = new THREE.Vector2();
    let dragging = false;
    let moved = false;
    let lastX = 0;
    let lastY = 0;

    function applyPose() {
      pivot.rotation.y = runtime.yaw;
      pivot.rotation.x = runtime.pitch;
    }
    applyPose();

    function pick(event) {
      const rect = canvas.getBoundingClientRect();
      pointer.x = ((event.clientX - rect.left) / rect.width) * 2 - 1;
      pointer.y = -((event.clientY - rect.top) / rect.height) * 2 + 1;
      raycaster.setFromCamera(pointer, camera);
      const hits = raycaster.intersectObjects(runtime.parts, false);
      if (!hits.length) return;
      const name = hits[0].object.userData.segment;
      if (opts.onSelect) opts.onSelect(name);
    }

    canvas.addEventListener("pointerdown", (event) => {
      dragging = true;
      moved = false;
      lastX = event.clientX;
      lastY = event.clientY;
      canvas.setPointerCapture(event.pointerId);
    });
    canvas.addEventListener("pointermove", (event) => {
      if (!dragging || !runtime) return;
      const dx = event.clientX - lastX;
      const dy = event.clientY - lastY;
      if (Math.abs(dx) + Math.abs(dy) > 4) moved = true;
      runtime.yaw += dx * 0.01;
      runtime.pitch = Math.max(-0.45, Math.min(0.35, runtime.pitch - dy * 0.008));
      lastX = event.clientX;
      lastY = event.clientY;
      applyPose();
      if (opts.onRotate) opts.onRotate(runtime.yaw * 180 / Math.PI, runtime.pitch * 180 / Math.PI);
    });
    const stop = (event) => {
      if (dragging && !moved) pick(event);
      dragging = false;
    };
    canvas.addEventListener("pointerup", stop);
    canvas.addEventListener("pointercancel", () => { dragging = false; });

    const tick = () => {
      if (!runtime) return;
      runtime.raf = requestAnimationFrame(tick);
      renderer.render(scene, camera);
    };
    tick();
    runtime.highlight = highlight;
  }

  window.AvatarScene = {
    mount: mountAvatarScene,
    dispose: disposeAvatarScene,
    highlight,
  };
})();
