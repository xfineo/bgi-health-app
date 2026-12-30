(function () {
  const config = window.LIVE_MAP_CONFIG || {};
  let container = null;
  let provider = "placeholder";
  let map = null;
  let marker = null;
  let polyline = null;
  let checkpointMarkers = [];
  let loading = null;
  let mapType = "normal";
  let lastData = { lastPos: null, points: [] };

  function hasAmapKeys() {
    return Boolean(config.amapKey && config.amapSecurityJsCode);
  }

  function wantedProvider() {
    if (config.provider === "amap" && hasAmapKeys()) return "amap";
    return "placeholder";
  }

  function placeholderText(data) {
    const lines = [];
    if (data && data.lastPos) lines.push(`当前位置 ${data.lastPos.lat.toFixed(4)}, ${data.lastPos.lng.toFixed(4)}`);
    else lines.push("等待定位");
    (data && data.checkpoints ? data.checkpoints : []).forEach((checkpoint) => {
      lines.push(`${checkpoint.label}：${checkpoint.lat.toFixed(4)}, ${checkpoint.lng.toFixed(4)}`);
    });
    return lines.join("\n");
  }

  function renderPlaceholder(data) {
    if (!container) return;
    container.classList.remove("amap-on");
    container.textContent = placeholderText(data);
  }

  function clearCheckpointMarkers() {
    checkpointMarkers.forEach((marker) => {
      if (marker && typeof marker.setMap === "function") marker.setMap(null);
    });
    checkpointMarkers = [];
  }

  function drawCheckpointMarkers(data) {
    if (!map || !window.AMap) return;
    clearCheckpointMarkers();
    const checkpoints = data && data.checkpoints ? data.checkpoints : [];
    checkpointMarkers = checkpoints.map((checkpoint) => new window.AMap.Marker({
      map,
      position: [checkpoint.lng, checkpoint.lat],
      title: checkpoint.label,
      label: { content: checkpoint.label, direction: "top" },
    }));
  }

  function loadAmap() {
    if (window.AMap) return Promise.resolve();
    if (loading) return loading;
    window._AMapSecurityConfig = { securityJsCode: config.amapSecurityJsCode };
    loading = new Promise((resolve, reject) => {
      const script = document.createElement("script");
      script.src = `https://webapi.amap.com/maps?v=2.0&key=${encodeURIComponent(config.amapKey)}`;
      script.async = true;
      script.onload = () => resolve();
      script.onerror = () => reject(new Error("amap load failed"));
      document.head.appendChild(script);
    });
    return loading;
  }

  function convertGps(points) {
    return new Promise((resolve) => {
      if (!points.length || !window.AMap || !window.AMap.convertFrom) {
        resolve(points.map((item) => [item.lng, item.lat]));
        return;
      }
      window.AMap.convertFrom(
        points.map((item) => [item.lng, item.lat]),
        "gps",
        (status, result) => {
          if (status === "complete" && result.locations) {
            resolve(result.locations.map((item) => [item.lng, item.lat]));
            return;
          }
          resolve(points.map((item) => [item.lng, item.lat]));
        },
      );
    });
  }

  async function drawAmap(data) {
    if (!container || !window.AMap) return;
    const points = data.points || [];
    const path = await convertGps(points);
    const center = path.length ? path[path.length - 1] : [116.397428, 39.90923];
    if (!map) {
      container.classList.add("amap-on");
      container.innerHTML = "";
      map = new window.AMap.Map(container, {
        zoom: 16,
        center,
        viewMode: "2D",
      });
      marker = new window.AMap.Marker({ map, position: center });
      polyline = new window.AMap.Polyline({
        map,
        path,
        strokeColor: "#2f6fed",
        strokeWeight: 5,
        strokeOpacity: 0.9,
      });
      drawCheckpointMarkers(data);
      return;
    }
    marker.setPosition(center);
    polyline.setPath(path);
    drawCheckpointMarkers(data);
    map.setCenter(center);
  }

  async function mountAmap(data) {
    try {
      await loadAmap();
      provider = "amap";
      await drawAmap(data);
    } catch (err) {
      provider = "placeholder";
      destroyAmap();
      renderPlaceholder(data);
    }
  }

  function destroyAmap() {
    clearCheckpointMarkers();
    if (map) {
      map.destroy();
      map = null;
    }
    marker = null;
    polyline = null;
    mapType = "normal";
  }

  function centerOnUser() {
    if (!lastData.lastPos) return false;
    if (map) map.setCenter([lastData.lastPos.lng, lastData.lastPos.lat]);
    else renderPlaceholder(lastData);
    return true;
  }

  function zoomIn() {
    if (!map) return false;
    map.zoomIn();
    return true;
  }

  function zoomOut() {
    if (!map) return false;
    map.zoomOut();
    return true;
  }

  function fitView() {
    if (!map) return false;
    map.setFitView();
    return true;
  }

  function toggleMapType() {
    if (!map) return null;
    mapType = mapType === "normal" ? "darkblue" : "normal";
    map.setMapStyle(mapType === "darkblue" ? "amap://styles/darkblue" : "amap://styles/normal");
    return mapType;
  }

  window.LiveMap = {
    mount(el, data) {
      container = el;
      lastData = data || lastData;
      provider = wantedProvider();
      if (provider === "amap") {
        renderPlaceholder(lastData);
        mountAmap(lastData);
        return;
      }
      renderPlaceholder(lastData);
    },
    update(data) {
      lastData = data || lastData;
      if (!container) return;
      if (provider === "amap" && map) {
        drawAmap(lastData);
        return;
      }
      if (provider === "amap") return;
      renderPlaceholder(lastData);
    },
    setCheckpoints(checkpoints) {
      lastData.checkpoints = checkpoints || [];
      if (!container) return;
      if (provider === "amap" && map) {
        drawCheckpointMarkers(lastData);
        return;
      }
      if (provider === "placeholder") renderPlaceholder(lastData);
    },
    destroy() {
      destroyAmap();
      container = null;
      provider = "placeholder";
      lastData = { lastPos: null, points: [] };
    },
    activeProvider() {
      return provider;
    },
    centerOnUser,
    zoomIn,
    zoomOut,
    fitView,
    toggleMapType,
  };
})();
