// 高德地图接入开关。Key 留空时，运动中页继续用本地占位，不会请求高德。
// 以后要接入时：把 provider 改成 "amap"，并填入 Web 端 JS API 的 key 和安全密钥。
window.LIVE_MAP_CONFIG = {
  provider: "placeholder",
  amapKey: "",
  amapSecurityJsCode: "",
};
