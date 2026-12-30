const TODAY = { y: 2026, m: 12, d: 25 };
const FALLBACK_AGE = 40.6;
const SPORTS = [
  "跑步", "公路全马", "公路半马", "越野跑",
  "骑行", "游泳", "登山", "徒步", "户外探险",
  "椭圆机", "划船机", "爬楼", "力量训练", "自由训练", "乒乓球", "球类",
  "自由潜水", "水肺潜水",
];
const RUNNER_SPORTS = ["跑步", "公路全马", "公路半马", "越野跑"];
const DISHES = [
  { id: "rice", name: "米饭", type: "主食", unit: "g", amount: 150, grams: 150, kcalPer100: 116, carbPer100: 25.9, proteinPer100: 2.6, fatPer100: 0.3, waterPer100: 70.6, sodiumPer100: 3.3, source: "中国食物成分表" },
  { id: "mantou", name: "馒头", type: "主食", unit: "g", amount: 100, grams: 100, kcalPer100: 223, carbPer100: 47.0, proteinPer100: 7.0, fatPer100: 1.1, waterPer100: 40.3, sodiumPer100: 165, source: "中国食物成分表" },
  { id: "noodle", name: "煮面条", type: "主食", unit: "g", amount: 200, grams: 200, kcalPer100: 110, carbPer100: 24.3, proteinPer100: 2.7, fatPer100: 0.2, waterPer100: 72.7, sodiumPer100: 26.9, source: "中国食物成分表" },
  { id: "soy", name: "豆浆", type: "肉蛋奶", unit: "mL", amount: 250, grams: 250, kcalPer100: 31, carbPer100: 1.8, proteinPer100: 3.0, fatPer100: 1.6, waterPer100: 93.8, sodiumPer100: 3.7, source: "中国食物成分表" },
  { id: "milk", name: "牛奶", type: "肉蛋奶", unit: "mL", amount: 250, grams: 250, kcalPer100: 54, carbPer100: 3.4, proteinPer100: 3.0, fatPer100: 3.2, waterPer100: 89.8, sodiumPer100: 37.2, source: "中国食物成分表" },
  { id: "egg", name: "鸡蛋", type: "肉蛋奶", unit: "个", amount: 1, grams: 50, kcalPer100: 144, carbPer100: 2.8, proteinPer100: 13.3, fatPer100: 8.8, waterPer100: 74.1, sodiumPer100: 131.5, source: "中国食物成分表" },
  { id: "apple", name: "苹果", type: "蔬果", unit: "g", amount: 150, grams: 150, kcalPer100: 53, carbPer100: 13.7, proteinPer100: 0.2, fatPer100: 0.2, waterPer100: 86.1, sodiumPer100: 1.3, source: "中国食物成分表" },
  { id: "banana", name: "香蕉", type: "蔬果", unit: "g", amount: 120, grams: 120, kcalPer100: 93, carbPer100: 22.0, proteinPer100: 1.4, fatPer100: 0.2, waterPer100: 75.8, sodiumPer100: 0.8, source: "中国食物成分表" },
  { id: "cucumber", name: "黄瓜", type: "蔬果", unit: "g", amount: 150, grams: 150, kcalPer100: 16, carbPer100: 2.9, proteinPer100: 0.8, fatPer100: 0.2, waterPer100: 95.8, sodiumPer100: 4.9, source: "中国食物成分表" },
  { id: "greens", name: "小白菜", type: "蔬果", unit: "g", amount: 150, grams: 150, kcalPer100: 15, carbPer100: 2.7, proteinPer100: 1.5, fatPer100: 0.3, waterPer100: 94.8, sodiumPer100: 132.2, source: "中国食物成分表" },
  { id: "tomatoegg", name: "番茄炒蛋", type: "肉蛋奶", unit: "份", amount: 1, grams: 150, kcalPer100: 120, carbPer100: 4.2, proteinPer100: 7.1, fatPer100: 8.4, waterPer100: 76, sodiumPer100: 350, source: "菜品参考值，营养随调味变化" },
  { id: "pork", name: "红烧肉", type: "肉蛋奶", unit: "份", amount: 1, grams: 100, kcalPer100: 350, carbPer100: 6.0, proteinPer100: 12.0, fatPer100: 30.0, waterPer100: 48, sodiumPer100: 600, source: "菜品参考值，营养随调味变化" },
  { id: "chicken", name: "鸡胸肉", type: "肉蛋奶", unit: "g", amount: 150, grams: 150, kcalPer100: 133, carbPer100: 2.5, proteinPer100: 19.4, fatPer100: 5.0, waterPer100: 72.0, sodiumPer100: 44.8, source: "中国食物成分表" },
];
const FOOD_COMBOS = [
  { id: "combo-breakfast", name: "早餐组合", items: [{ dishId: "milk", amount: 250 }, { dishId: "egg", amount: 2 }, { dishId: "mantou", amount: 100 }] },
  { id: "combo-lunch", name: "午餐组合", items: [{ dishId: "rice", amount: 150 }, { dishId: "tomatoegg", amount: 1 }, { dishId: "greens", amount: 150 }] },
  { id: "combo-dinner", name: "晚餐组合", items: [{ dishId: "rice", amount: 150 }, { dishId: "pork", amount: 1 }, { dishId: "cucumber", amount: 150 }] },
];
const FOOD_TABS = ["常用", "收藏", "套餐", "蔬果", "肉蛋奶", "主食"];
const DIET_MEALS = ["早餐", "早加餐", "午餐", "午加餐", "晚餐", "晚加餐"];
const SNACK_MEALS = ["早加餐", "午加餐", "晚加餐"];
const MICRO_ROWS = [
  ["膳食纤维", "fiber"],
  ["GI值", "gi"],
  ["GL值", "gl"],
  ["维生素A", "vita"],
  ["维生素C", "vitc"],
  ["维生素E", "vite"],
  ["胡萝卜素", "carotene"],
  ["维生素B1", "b1"],
  ["维生素B2", "b2"],
  ["烟酸", "niacin"],
  ["碘", "iodine"],
  ["钙", "calcium"],
  ["镁", "magnesium"],
  ["铁", "iron"],
  ["锌", "zinc"],
  ["铜", "copper"],
  ["锰", "manganese"],
  ["钾", "potassium"],
  ["磷", "phosphorus"],
  ["硒", "selenium"],
  ["胆固醇", "cholesterol"],
];

const state = {
  step: 0,
  cvd: "",
  meds: "",
  birthUnknown: false,
  birthTouched: false,
  year: null,
  month: null,
  day: null,
  sex: "",
  sports: [],
  primary: [],
  rhrMode: "",
  rhr: "",
  rhrSource: "",
  heightUnknown: false,
  weightUnknown: false,
  height: "",
  weight: "",
  goalWeight: "",
  goalUnknown: false,
  goalTouched: false,
  startWeight: "",
  exp: "",
  freqUnknown: false,
  hoursUnknown: false,
  freq: "",
  hours: "",
  bleStatus: "",
  liveHr: null,
  phase: "onboarding",
  tab: "train",
  trainSport: "跑步",
  trainPhase: "pre",
  raceSport: "公路全马",
  racePhase: "pre",
  sessionCount: 0,
  monitoring: false,
  monitorSport: "",
  lastHr: null,
  lastHrAt: 0,
  overSince: 0,
  overSeconds: 0,
  alertLevel: "",
  lastSpokenLevel: "",
  lastSpokenAt: 0,
  alertMuted: false,
  alertPaused: false,
  voiceAlerts: true,
  vibrationAlerts: true,
  systemNotifications: false,
  checkpointAlerts: true,
  notificationPermission: typeof Notification !== "undefined" ? Notification.permission : "unsupported",
  mapExpanded: false,
  routeDockCollapsed: false,
  tempCheckpoints: [],
  hrQualityBad: false,
  monitorNote: "",
  view: "home",
  runView: "pre",
  raceView: "pre",
  runMode: "free_run",
  runPlanVersion: 1,
  runTargetDistanceKm: 5,
  runTargetTimeMin: 35,
  predictionLog: [],
  homeTab: "status",
  mePage: "archive",
  reportTab: "metrics",
  avatarYaw: -18,
  avatarPitch: -8,
  avatarSegment: "胸",
  recordOpen: false,
  recordView: "menu",
  mealName: "",
  preDetail: "",
  raceDetail: "",
  weightLogs: [],
  updates: [],
  waterLogs: [],
  mealLogs: [],
  mealDish: "",
  macroCarb: null,
  macroProtein: null,
  macroFat: null,
  macroTouched: false,
  kcalBudget: null,
  budgetTouched: false,
  budgetEditing: false,
  foodType: "",
  foodTab: "常用",
  foodQuery: "",
  foodFavs: [],
  foodCombos: [],
  foodCombosReady: false,
  convertOpen: false,
  convertSide: "right",
  convertY: 0.62,
  comboPickDish: "",
  comboEditId: "",
  comboNewName: "",
  reportFrom: "",
  foodSheetDish: "",
  foodSheetAmount: "",
  foodSheetUnit: "",
  foodSheetEditId: "",
  foodSheetMealOpen: false,
  foodDetailUnit: "serving",
  foodComboOpen: "",
  dietMeal: "",
  editMealId: "",
  editSessionId: "",
  refillFromMe: false,
  sessions: [],
  live: null,
  lastSession: null,
  paramBefore: null,
  paramAfter: null,
  gpsNote: "",
  watchId: null,
  tickId: null,
  demoNote: "",
  postFrom: "",
  otherView: "",
  calDay: "",
  calOpen: false,
  calMonthY: null,
  calMonthM: null,
  sumPeriod: "day",
  historyAnchor: "",
  historySlot: "",
};

const screen = document.getElementById("screen");
const progress = document.getElementById("progress");
const backBtn = document.getElementById("backBtn");
const nextBtn = document.getElementById("nextBtn");

function daysInMonth(year, month) {
  return new Date(year, month, 0).getDate();
}

function ageFromBirth() {
  if (state.birthUnknown || !state.year || !state.month || !state.day) return null;
  let age = TODAY.y - state.year;
  if (TODAY.m < state.month || (TODAY.m === state.month && TODAY.d < state.day)) age -= 1;
  if (age < 10 || age > 100) return null;
  return age;
}

function safetyBlocked() {
  return state.cvd !== "no" || state.meds !== "no";
}

function rhrNumber() {
  const n = Number(state.rhr);
  return Number.isFinite(n) && n >= 35 && n <= 120 ? n : null;
}

function novice() {
  return (
    state.exp === "novice" ||
    state.exp === "unknown" ||
    state.freqUnknown ||
    state.hoursUnknown
  );
}

function landHrmax(age) {
  return 208 - 0.7 * age;
}

function zoneFromHrmax(hrmax, rhr) {
  if (rhr != null && rhr < hrmax) {
    return {
      lo: Math.round(rhr + 0.4 * (hrmax - rhr)),
      hi: Math.round(rhr + 0.59 * (hrmax - rhr)),
      method: "心率储备 40–59%",
    };
  }
  return {
    lo: Math.round(0.64 * hrmax),
    hi: Math.round(0.76 * hrmax),
    method: "最大心率 64–76%",
  };
}

function sportKind(sport) {
  if (sport === "游泳") return "swim";
  if (sport === "力量训练") return "strength";
  if (sport === "乒乓球" || sport === "球类") return "ball";
  if (sport === "自由潜水" || sport === "水肺潜水") return "dive";
  return "land";
}

function isRunnerSport(sport) {
  return RUNNER_SPORTS.includes(sport);
}

function sportReference(sport) {
  const age = state.birthUnknown ? FALLBACK_AGE : ageFromBirth();
  const hrmax = landHrmax(age ?? FALLBACK_AGE);
  const rhr = rhrNumber();
  const kind = sportKind(sport);
  if (safetyBlocked()) return { zone: "不出区间", note: "先咨询医生", lo: null, hi: null, hrmax };
  if (kind === "dive") return { zone: "不出区间", note: "只做安全监测", lo: null, hi: null, hrmax };
  if (kind === "swim") {
    const hi = zoneFromHrmax(hrmax - 10, rhr);
    const lo = zoneFromHrmax(hrmax - 15, rhr);
    return { zone: `${lo.lo}–${hi.hi} bpm`, note: "游泳最大心率下移 10–15 bpm", lo: lo.lo, hi: hi.hi, hrmax: hrmax - 10 };
  }
  const z = zoneFromHrmax(hrmax, rhr);
  if (kind === "strength") return { zone: `辅助 ${z.lo}–${z.hi} bpm`, note: "主建议看主观用力", lo: z.lo, hi: z.hi, hrmax };
  if (kind === "ball") return { zone: `平均 ${z.lo}–${z.hi} bpm`, note: "看平均强度", lo: z.lo, hi: z.hi, hrmax };
  return { zone: `${z.lo}–${z.hi} bpm`, note: "默认中等有氧带", lo: z.lo, hi: z.hi, hrmax };
}

function vigorousZone(hrmax, rhr) {
  if (rhr != null && rhr < hrmax) {
    return {
      lo: Math.round(rhr + 0.6 * (hrmax - rhr)),
      hi: Math.round(rhr + 0.89 * (hrmax - rhr)),
    };
  }
  return {
    lo: Math.round(0.77 * hrmax),
    hi: Math.round(0.95 * hrmax),
  };
}

function maxSafeZone(sport) {
  if (safetyBlocked()) return null;
  const kind = sportKind(sport);
  if (kind === "dive") return null;
  const age = state.birthUnknown ? FALLBACK_AGE : ageFromBirth();
  let hrmax = landHrmax(age ?? FALLBACK_AGE);
  if (kind === "swim") hrmax -= 12;
  return vigorousZone(hrmax, rhrNumber());
}

function overspeedAlert(sport, hr) {
  const zone = maxSafeZone(sport);
  if (!zone || hr == null || hr <= zone.hi) return null;
  const over = hr - zone.hi;
  const pct = Math.round((over / zone.hi) * 1000) / 10;
  return `你已超出“${sport}”最大安全心率上限 ${zone.hi} bpm：当前 ${hr} bpm，超出 ${over} bpm（约 ${pct}%）。请适当减速休整。`;
}

function resetAlertClock() {
  state.overSince = 0;
  state.overSeconds = 0;
  state.alertLevel = "";
}

function speakAlert(text) {
  if (state.alertMuted || !state.voiceAlerts || !text || !window.speechSynthesis) return;
  window.speechSynthesis.cancel();
  const utter = new SpeechSynthesisUtterance(text);
  utter.lang = "zh-CN";
  window.speechSynthesis.speak(utter);
}

function buzzAlert(level) {
  if (state.alertMuted || !state.vibrationAlerts || !navigator.vibrate) return;
  if (level === "red") navigator.vibrate([180, 80, 180, 80, 240]);
  else if (level === "orange") navigator.vibrate([160, 70, 160]);
  else navigator.vibrate(80);
}

function showLiveToast(text) {
  const phone = document.querySelector(".phone");
  if (!phone || !text) return;
  const old = phone.querySelector(".live-toast");
  if (old) old.remove();
  const toast = document.createElement("div");
  toast.className = "live-toast";
  toast.setAttribute("role", "status");
  toast.textContent = text;
  phone.appendChild(toast);
  window.setTimeout(() => toast.remove(), 3600);
}

async function requestSystemNotifications() {
  if (typeof Notification === "undefined") {
    state.notificationPermission = "unsupported";
    state.systemNotifications = false;
    showLiveToast("当前浏览器不支持系统通知栏，继续使用页面内提醒。");
    render();
    return;
  }
  if (Notification.permission === "default") {
    try {
      state.notificationPermission = await Notification.requestPermission();
    } catch {
      state.notificationPermission = "unsupported";
    }
  } else {
    state.notificationPermission = Notification.permission;
  }
  state.systemNotifications = state.notificationPermission === "granted";
  showLiveToast(state.systemNotifications ? "系统通知栏已开启。" : "未获得系统通知权限，继续使用页面内提醒。");
  render();
}

function systemAlert(level, text) {
  if (!state.systemNotifications || state.notificationPermission !== "granted" || typeof Notification === "undefined" || !text) return;
  try {
    const title = level === "checkpoint" ? "路线检查点提醒" : level === "red" ? "心率超限提醒" : "运动状态提醒";
    new Notification(title, { body: text, tag: `bgi-${level}`, silent: !state.vibrationAlerts });
  } catch {
    state.systemNotifications = false;
    showLiveToast("系统通知调用失败，已回退到页面内提醒。");
  }
}

function maybeAnnounce(level, text) {
  if (!level || state.alertMuted || state.alertPaused) return;
  const now = Date.now();
  const upgraded = level !== state.lastSpokenLevel;
  const cooled = now - state.lastSpokenAt >= 120000;
  if (!upgraded && !cooled) return;
  state.lastSpokenLevel = level;
  state.lastSpokenAt = now;
  speakAlert(text);
  buzzAlert(level);
  systemAlert(level, text);
}

function activeMonitorSport() {
  if (state.monitorSport) return state.monitorSport;
  if (state.tab === "race" && state.racePhase === "in") return state.raceSport;
  return state.trainSport;
}

function ingestHr(hr) {
  const now = Date.now();
  if (!state.monitorSport) state.monitorSport = activeMonitorSport();
  if (!Number.isFinite(hr) || hr < 40 || hr > 220) {
    state.hrQualityBad = true;
    state.alertLevel = "quality";
    return;
  }
  if (state.lastHr != null && now - state.lastHrAt < 2500 && Math.abs(hr - state.lastHr) >= 35) {
    state.hrQualityBad = true;
    state.alertLevel = "quality";
    state.lastHr = hr;
    state.lastHrAt = now;
    return;
  }
  state.hrQualityBad = false;
  state.lastHr = hr;
  state.lastHrAt = now;
  state.liveHr = hr;
  if (state.live && !state.live.paused) {
    state.live.hrSamples = state.live.hrSamples || [];
    state.live.hrSamples.push(hr);
  }

  const zone = maxSafeZone(activeMonitorSport());
  if (!zone || state.alertPaused) {
    resetAlertClock();
    return;
  }

  if (hr > zone.hi) {
    if (!state.overSince) state.overSince = now;
    state.overSeconds = Math.floor((now - state.overSince) / 1000);
    if (state.overSeconds >= 60) state.alertLevel = "red";
    else if (state.overSeconds >= 15) state.alertLevel = "orange";
    else state.alertLevel = "pending";
  } else if (hr <= zone.hi - 3) {
    resetAlertClock();
    state.lastSpokenLevel = "";
    if (hr >= zone.hi - 5) state.alertLevel = "yellow";
  } else if (state.overSince) {
    state.overSeconds = Math.floor((now - state.overSince) / 1000);
  } else if (hr >= zone.hi - 5) {
    state.alertLevel = "yellow";
  }

  const text = alertText(activeMonitorSport());
  if (state.alertLevel === "yellow" || state.alertLevel === "orange" || state.alertLevel === "red") {
    maybeAnnounce(state.alertLevel, text);
  }
}

function alertText(sport) {
  const zone = maxSafeZone(sport);
  if (state.alertLevel === "quality") return "心率数据异常，暂不判断超限。请检查设备。";
  if (!zone || state.liveHr == null) return "";
  if (state.alertLevel === "yellow") {
    return `心率接近“${sport}”最大安全上限 ${zone.hi} bpm：当前 ${state.liveHr} bpm。请留意强度。`;
  }
  if (state.alertLevel === "orange" || state.alertLevel === "red") {
    const base = overspeedAlert(sport, state.liveHr);
    if (state.alertLevel === "red") {
      return `${base} 已持续超出 ${state.overSeconds} 秒。若出现胸痛、晕厥或异常心悸，请停止并就医。`;
    }
    return `${base} 已持续超出 ${state.overSeconds} 秒。`;
  }
  return "";
}

async function startHrMonitor(sport) {
  state.monitorSport = sport;
  state.monitoring = true;
  state.monitorNote = "正在连接手表心率。";
  render();
  if (!navigator.bluetooth) {
    state.monitorNote = "当前浏览器不能后台读取手表心率。";
    state.monitoring = false;
    render();
    return;
  }
  try {
    const device = await navigator.bluetooth.requestDevice({
      acceptAllDevices: true,
      optionalServices: ["heart_rate"],
    });
    const server = await device.gatt.connect();
    const service = await server.getPrimaryService("heart_rate");
    const characteristic = await service.getCharacteristic("heart_rate_measurement");
    const onChange = (event) => {
      const value = event.target.value;
      const flags = value.getUint8(0);
      const hr = flags & 0x1 ? value.getUint16(1, true) : value.getUint8(1);
      ingestHr(hr);
      if (state.phase === "app" && (state.runView === "live" || state.raceView === "live")) {
        if (state.live && Number.isFinite(hr)) {
          state.live.hrSum += hr;
          state.live.hrN += 1;
          state.live.hrMax = Math.max(state.live.hrMax || 0, hr);
          if (state.alertLevel === "orange" || state.alertLevel === "red") state.live.overCount += 1;
        }
        render();
      }
    };
    await characteristic.startNotifications();
    characteristic.addEventListener("characteristicvaluechanged", onChange);
    state.monitorNote = `已连接 ${device.name || "手表"}，后台持续比对心率。`;
    render();
  } catch (err) {
    state.monitoring = false;
    state.monitorNote = "没有读到手表心率。可以重试连接。";
    render();
  }
}

function renderLiveMonitor(sport) {
  const wrap = document.createElement("div");
  wrap.className = "stack";
  const zone = maxSafeZone(sport);
  const status = document.createElement("p");
  status.className = "note";
  if (!zone) {
    status.textContent = "安全筛查未通过，后台不计算心率提醒。";
    wrap.appendChild(status);
    return wrap;
  }

  const actions = document.createElement("div");
  actions.className = "choices";
  actions.append(
    chip(state.monitoring && state.monitorSport === sport ? "监测中" : "开始心率监测", state.monitoring && state.monitorSport === sport, () => {
      if (!(state.monitoring && state.monitorSport === sport)) startHrMonitor(sport);
    }),
    chip(state.alertMuted ? "已静音" : "静音提醒", state.alertMuted, () => {
      state.alertMuted = !state.alertMuted;
      render();
    }),
    chip(state.alertPaused ? "已暂停判断" : "暂停判断", state.alertPaused, () => {
      state.alertPaused = !state.alertPaused;
      if (state.alertPaused) resetAlertClock();
      render();
    }),
  );
  wrap.appendChild(actions);

  if (state.liveHr == null) {
    status.textContent = state.monitorNote || "心率在后台按该项目最大安全区间监测。开始监测后持续比对。";
  } else {
    status.textContent = `后台监测中，当前心率 ${state.liveHr} bpm。安全区间 ${zone.lo}–${zone.hi} bpm。`;
  }
  wrap.appendChild(status);

  const text = alertText(sport);
  if (text) {
    const banner = document.createElement("div");
    banner.className = "overspeed " + (state.alertLevel || "");
    banner.textContent = text;
    wrap.appendChild(banner);
  }
  const bound = document.createElement("p");
  bound.className = "note";
  bound.textContent = "这不是医疗诊断。提醒可静音或暂停。";
  wrap.appendChild(bound);
  return wrap;
}

function defaultTrainSport() {
  if (state.primary.length) return state.primary[0];
  if (state.sports.length) return state.sports[0];
  return "跑步";
}

function defaultRaceSport() {
  const picked = [...state.primary, ...state.sports].find((sport) => isRunnerSport(sport));
  return picked || "公路全马";
}

function canNext() {
  if (state.step === 0) return state.cvd && state.meds;
  if (state.step === 1) return state.birthUnknown || ageFromBirth() != null;
  if (state.step === 2) return Boolean(state.sex);
  if (state.step === 3) return true;
  if (state.step === 4) return state.primary.every((s) => state.sports.includes(s));
  if (state.step === 5) {
    if (state.rhrMode === "later") return true;
    if (state.rhrMode === "watch" || state.rhrMode === "type") return rhrNumber() != null;
    return false;
  }
  if (state.step === 6) {
    const hOk = state.heightUnknown || (Number(state.height) >= 100 && Number(state.height) <= 230);
    const wOk = state.weightUnknown || (Number(state.weight) >= 30 && Number(state.weight) <= 200);
    return hOk && wOk;
  }
  if (state.step === 7) {
    if (state.goalUnknown) return true;
    const goal = Number(state.goalWeight);
    return Number.isFinite(goal) && goal >= 30 && goal <= 200;
  }
  if (state.step === 8) {
    const fOk = state.freqUnknown || (state.freq !== "" && Number(state.freq) >= 0 && Number(state.freq) <= 21);
    const hOk = state.hoursUnknown || (state.hours !== "" && Number(state.hours) >= 0 && Number(state.hours) <= 40);
    return Boolean(state.exp) && fOk && hOk;
  }
  return true;
}

function chip(label, on, onClick) {
  const btn = document.createElement("button");
  btn.type = "button";
  btn.className = "chip" + (on ? " on" : "");
  btn.textContent = label;
  btn.addEventListener("click", onClick);
  return btn;
}

function renderProgress() {
  progress.innerHTML = "";
  for (let i = 0; i < 9; i += 1) {
    const span = document.createElement("span");
    if (i <= Math.min(state.step, 8)) span.className = "on";
    progress.appendChild(span);
  }
}

function centerWheel(el, value) {
  const items = [...el.querySelectorAll(".item")];
  const selected =
    items.find((item) => (value == null ? item.dataset.value === "" : Number(item.dataset.value) === value)) ||
    items[0];
  if (!selected) return;
  el._ignoreScroll = true;
  const apply = () => {
    el.scrollTop = selected.offsetTop - el.clientHeight / 2 + selected.offsetHeight / 2;
    items.forEach((item) => item.classList.toggle("on", item === selected));
  };
  apply();
  requestAnimationFrame(() => {
    apply();
    requestAnimationFrame(() => {
      el._ignoreScroll = false;
    });
  });
}

function renderWheel(el, values, current, onPick) {
  el.innerHTML = "";
  el._ignoreScroll = true;
  const padTop = document.createElement("div");
  padTop.className = "pad";
  el.appendChild(padTop);
  const placeholder = document.createElement("div");
  placeholder.className = "item" + (current == null ? " on" : "");
  placeholder.textContent = "请选择";
  placeholder.dataset.value = "";
  el.appendChild(placeholder);
  values.forEach((value) => {
    const item = document.createElement("div");
    item.className = "item" + (value === current ? " on" : "");
    item.textContent = String(value);
    item.dataset.value = String(value);
    el.appendChild(item);
  });
  const padBot = document.createElement("div");
  padBot.className = "pad";
  el.appendChild(padBot);

  const snap = () => {
    if (el._ignoreScroll) return;
    const items = [...el.querySelectorAll(".item")];
    const mid = el.scrollTop + el.clientHeight / 2;
    let best = items[0];
    let bestDist = Infinity;
    items.forEach((item) => {
      const center = item.offsetTop + item.offsetHeight / 2;
      const dist = Math.abs(center - mid);
      if (dist < bestDist) {
        best = item;
        bestDist = dist;
      }
    });
    items.forEach((item) => item.classList.toggle("on", item === best));
    const next = best.dataset.value ? Number(best.dataset.value) : null;
    if (next === current) return;
    onPick(next);
  };

  el.querySelectorAll(".item").forEach((item) => {
    item.addEventListener("click", () => {
      const next = item.dataset.value ? Number(item.dataset.value) : null;
      if (next === current) return;
      onPick(next);
    });
  });

  centerWheel(el, current);
  el.onscroll = () => {
    if (el._ignoreScroll) return;
    clearTimeout(el._snapTimer);
    el._snapTimer = setTimeout(snap, 80);
  };
}

function renderBirth() {
  const wrap = document.createElement("div");
  wrap.className = "stack";
  wrap.innerHTML = "<h2>出生日期</h2><p class='hint'>上下滚动选择年、月、日。后台按当天计算周岁。</p>";

  if (!state.birthUnknown) {
    const labels = document.createElement("div");
    labels.className = "wheel-labels";
    labels.innerHTML = "<span>年</span><span>月</span><span>日</span>";
    wrap.appendChild(labels);
    const wheels = document.createElement("div");
    wheels.className = "wheels";
    const yearEl = document.createElement("div");
    const monthEl = document.createElement("div");
    const dayEl = document.createElement("div");
    yearEl.className = monthEl.className = dayEl.className = "wheel";
    wheels.append(yearEl, monthEl, dayEl);
    wrap.appendChild(wheels);

    const years = [];
    for (let y = TODAY.y - 10; y >= TODAY.y - 100; y -= 1) years.push(y);
    const months = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12];
    const year = state.year;
    const month = state.month;
    const maxDay = daysInMonth(year || 1990, month || 1);
    const days = Array.from({ length: maxDay }, (_, i) => i + 1);
    const day = state.day && state.day <= maxDay ? state.day : null;

    renderWheel(yearEl, years, year, (v) => {
      state.year = v;
      state.birthTouched = Boolean(state.year && state.month && state.day);
      if (state.year && state.day && state.day > daysInMonth(state.year, state.month || 1)) {
        state.day = daysInMonth(state.year, state.month || 1);
      }
      render();
    });
    renderWheel(monthEl, months, month, (v) => {
      state.month = v;
      state.birthTouched = Boolean(state.year && state.month && state.day);
      if (state.month && state.day && state.day > daysInMonth(state.year || 1990, state.month)) {
        state.day = daysInMonth(state.year || 1990, state.month);
      }
      render();
    });
    renderWheel(dayEl, days, day, (v) => {
      state.day = v;
      state.birthTouched = Boolean(state.year && state.month && state.day);
      render();
    });

    if (state.birthTouched && ageFromBirth() != null) {
      const age = document.createElement("p");
      age.className = "note";
      age.textContent = `当前周岁：${ageFromBirth()}`;
      wrap.appendChild(age);
    } else {
      const note = document.createElement("p");
      note.className = "note";
      note.textContent = "请滚动选择完整日期。未选择前，不会记成不知道。";
      wrap.appendChild(note);
    }
  }

  const unknown = document.createElement("button");
  unknown.type = "button";
  unknown.className = "textbtn";
  unknown.textContent = state.birthUnknown ? "改为选择出生日期" : "不知道出生日期";
  unknown.addEventListener("click", () => {
    state.birthUnknown = !state.birthUnknown;
    if (state.birthUnknown) {
      state.year = state.month = state.day = null;
      state.birthTouched = false;
    }
    render();
  });
  wrap.appendChild(unknown);
  if (state.birthUnknown) {
    const note = document.createElement("p");
    note.className = "note";
    note.textContent = "已选择不知道。初期区间将按平均年龄估计，并标明。";
    wrap.appendChild(note);
  }
  return wrap;
}

async function connectWatch() {
  if (!navigator.bluetooth) {
    state.bleStatus = "当前浏览器不支持蓝牙读取。请改用自己填写，或之后再测。";
    render();
    return;
  }
  try {
    state.bleStatus = "请在系统弹窗里选择手表或心率带。";
    render();
    const device = await navigator.bluetooth.requestDevice({
      acceptAllDevices: true,
      optionalServices: ["heart_rate"],
    });
    state.bleStatus = `已连接 ${device.name || "设备"}，正在读取心率。`;
    render();
    const server = await device.gatt.connect();
    const service = await server.getPrimaryService("heart_rate");
    const characteristic = await service.getCharacteristic("heart_rate_measurement");
    const samples = [];
    const onChange = (event) => {
      const value = event.target.value;
      const flags = value.getUint8(0);
      const hr = flags & 0x1 ? value.getUint16(1, true) : value.getUint8(1);
      state.liveHr = hr;
      if (hr >= 35 && hr <= 120) samples.push(hr);
      if (samples.length >= 8) {
        const sorted = [...samples].sort((a, b) => a - b);
        const mid = sorted[Math.floor(sorted.length / 2)];
        state.rhr = String(mid);
        state.rhrSource = "watch";
        state.bleStatus = `手表已写入静息心率 ${mid} bpm。`;
        characteristic.removeEventListener("characteristicvaluechanged", onChange);
      } else {
        state.bleStatus = `正在读取手表心率 ${hr} bpm，请保持安静。`;
      }
      render();
    };
    await characteristic.startNotifications();
    characteristic.addEventListener("characteristicvaluechanged", onChange);
  } catch (err) {
    state.bleStatus = "没有读到手表数据。可以重试，或改成自己填写。";
    render();
  }
}

function renderRhr() {
  const wrap = document.createElement("div");
  wrap.className = "stack";
  wrap.innerHTML = "<h2>静息心率</h2><p class='hint'>优先连接蓝牙手表，读到后直接写入。只有你选择自己填写时，才需要打字。</p>";
  const choices = document.createElement("div");
  choices.className = "choices";
  choices.append(
    chip("连接手表读取", state.rhrMode === "watch", () => {
      state.rhrMode = "watch";
      render();
      connectWatch();
    }),
    chip("自己填写", state.rhrMode === "type", () => {
      state.rhrMode = "type";
      state.rhrSource = "type";
      render();
    }),
    chip("之后再测", state.rhrMode === "later", () => {
      state.rhrMode = "later";
      state.rhr = "";
      state.rhrSource = "";
      render();
    }),
  );
  wrap.appendChild(choices);

  if (state.rhrMode === "watch") {
    const card = document.createElement("div");
    card.className = "card";
    card.innerHTML = `
      <p class="hint">请在安静环境坐下休息几分钟，再连接手表。</p>
      <div class="live">${state.liveHr != null ? state.liveHr : "--"} <span style="font-size:16px">bpm</span></div>
      <p class="note">${state.bleStatus || "尚未连接手表。"}</p>
    `;
    wrap.appendChild(card);
    if (rhrNumber() != null) {
      const written = document.createElement("p");
      written.className = "note";
      written.textContent = `已写入：${state.rhr} bpm`;
      wrap.appendChild(written);
    }
  }

  if (state.rhrMode === "type") {
    const label = document.createElement("label");
    label.className = "field";
    label.innerHTML = "静息心率 bpm";
    const input = document.createElement("input");
    input.type = "number";
    input.value = state.rhr;
    input.addEventListener("input", () => {
      state.rhr = input.value;
      nextBtn.disabled = !canNext();
    });
    label.appendChild(input);
    wrap.appendChild(label);
  }

  if (state.rhrMode === "later") {
    const note = document.createElement("p");
    note.className = "note";
    note.textContent = "先按没有静息心率计算。之后测到再重算。";
    wrap.appendChild(note);
  }
  return wrap;
}

function renderResult() {
  const wrap = document.createElement("div");
  wrap.className = "stack";
  const age = state.birthUnknown ? FALLBACK_AGE : ageFromBirth();
  const hrmax = landHrmax(age ?? FALLBACK_AGE);
  const rhr = rhrNumber();

  wrap.innerHTML = "<h2>初期区间</h2>";
  if (safetyBlocked()) {
    const warn = document.createElement("div");
    warn.className = "warn";
    warn.textContent = "安全项不是“否”。先咨询医生，暂不输出最佳心率区间。";
    wrap.appendChild(warn);
  } else {
    const card = document.createElement("div");
    card.className = "card";
    card.innerHTML = `
      <p>估计陆上最大心率 ${Math.round(hrmax)} bpm</p>
      <p class="note">${state.birthUnknown ? "年龄按平均估计。" : `周岁 ${age}。`}
      ${rhr != null ? `静息心率 ${rhr} bpm，来源：${state.rhrSource === "watch" ? "手表" : "手填"}。` : "尚未测静息心率，先按最大心率百分比。"}
      ${novice() ? "训练背景按保守档。" : "训练背景按标准档。"}
      个体误差可能 ±10 bpm。</p>
    `;
    wrap.appendChild(card);
  }

  const groups = [];
  SPORTS.forEach((sport) => {
    const kind = sportKind(sport);
    let zone = "";
    let note = "";
    if (safetyBlocked()) {
      zone = "不出区间";
      note = "先咨询医生";
    } else if (kind === "dive") {
      zone = "不出区间";
      note = "只做安全监测";
    } else if (kind === "swim") {
      const hi = zoneFromHrmax(hrmax - 10, rhr);
      const lo = zoneFromHrmax(hrmax - 15, rhr);
      zone = `${lo.lo}–${hi.hi} bpm`;
      note = "游泳最大心率下移 10–15 bpm";
    } else {
      const z = zoneFromHrmax(hrmax, rhr);
      if (kind === "strength") {
        zone = `辅助 ${z.lo}–${z.hi} bpm`;
        note = "主建议看主观用力";
      } else if (kind === "ball") {
        zone = `平均 ${z.lo}–${z.hi} bpm`;
        note = "看平均强度";
      } else {
        zone = `${z.lo}–${z.hi} bpm`;
        note = "默认中等有氧带";
      }
    }
    let group = groups.find((item) => item.zone === zone && item.note === note);
    if (!group) {
      group = { zone, note, sports: [] };
      groups.push(group);
    }
    group.sports.push(sport);
  });

  const table = document.createElement("table");
  table.className = "table";
  table.innerHTML = "<thead><tr><th>运动</th><th class='zone'>初期参考</th></tr></thead>";
  const body = document.createElement("tbody");
  groups.forEach((group) => {
    const tr = document.createElement("tr");
    const names = document.createElement("td");
    const list = document.createElement("div");
    list.className = "sport-list";
    group.sports.forEach((sport) => {
      const line = document.createElement("div");
      line.textContent = sport;
      if (state.primary.includes(sport)) {
        const mark = document.createElement("span");
        mark.className = "primary-mark";
        mark.textContent = "主要";
        line.appendChild(mark);
      }
      list.appendChild(line);
    });
    names.appendChild(list);
    const zoneCell = document.createElement("td");
    zoneCell.className = "zone";
    zoneCell.innerHTML = `${group.zone}<span class="zone-note">${group.note}</span>`;
    tr.append(names, zoneCell);
    body.appendChild(tr);
  });
  table.appendChild(body);
  wrap.appendChild(table);
  if (!safetyBlocked()) {
    const same = document.createElement("p");
    same.className = "note";
    same.textContent = "跑步含户外和室内，骑行含户外骑行和室内单车。风、坡度、气温和跑步机皮带改变的是这个心率下的配速。";
    wrap.appendChild(same);
  }
  return wrap;
}

function sportPicker(current, onPick) {
  const grid = document.createElement("div");
  grid.className = "grid";
  SPORTS.forEach((sport) => {
    const btn = document.createElement("button");
    btn.type = "button";
    const mine = state.sports.includes(sport);
    btn.className = "sport" + (sport === current ? " on" : "");
    btn.textContent = mine ? sport : `${sport}`;
    if (!mine) btn.classList.add("idle");
    btn.addEventListener("click", () => onPick(sport));
    grid.appendChild(btn);
  });
  return grid;
}

function renderTrain() {
  const wrap = document.createElement("div");
  wrap.className = "stack";
  wrap.innerHTML = "<h2>训练</h2><p class='hint'>训练前、中、后都保留。当前先打磨跑者。</p>";
  wrap.appendChild(sportPicker(state.trainSport, (sport) => {
    state.trainSport = sport;
    render();
  }));

  const phases = document.createElement("div");
  phases.className = "choices";
  [["pre", "训练前"], ["in", "训练中"], ["post", "恭喜完成运动！"]].forEach(([id, label]) => {
    phases.appendChild(chip(label, state.trainPhase === id, () => {
      state.trainPhase = id;
      render();
    }));
  });
  wrap.appendChild(phases);

  const ref = sportReference(state.trainSport);
  const card = document.createElement("div");
  card.className = "card";
  if (!isRunnerSport(state.trainSport)) {
    card.innerHTML = `
      <p>${state.trainSport}</p>
      <p class="zone-big">${ref.zone}</p>
      <p class="note">${ref.note}。该项目的训练前中后保留，先打磨跑者。</p>
    `;
    wrap.appendChild(card);
    return wrap;
  }

  if (state.trainPhase === "pre") {
    card.innerHTML = `
      <p>${state.trainSport} · 训练前</p>
      <p class="note">开跑前不用先看心率数字。心率区间在后台计算，训练中超出该项目最大安全心率时再提醒。</p>
      <p class="note">已完成 ${state.sessionCount} 场有效跑步。问卷锚点和后续场次都会在后台改写这条安全上限。</p>
    `;
  } else if (state.trainPhase === "in") {
    card.innerHTML = `
      <p>${state.trainSport} · 训练中</p>
      <p class="note">实时曲线：实际配速对照预测。心率在后台比对，超出最大安全区间时弹出提醒。</p>
      <div class="curve-slot">GPS / 心率实际与预测曲线，接入训练流后在这里滚动更新</div>
    `;
    wrap.appendChild(card);
    wrap.appendChild(renderLiveMonitor(state.trainSport));
    return wrap;
  } else {
    card.innerHTML = `
      <p>${state.trainSport} · 恭喜完成运动！</p>
      <p class="note">对照本场实际曲线和开跑前的预测。后台用本场有效心率改写最大安全区间。</p>
      <p class="note">恢复天数先不给。静息心率、睡眠、HRV 还没有连续记录。</p>
    `;
  }
  wrap.appendChild(card);
  return wrap;
}

function renderRace() {
  const wrap = document.createElement("div");
  wrap.className = "stack";
  wrap.innerHTML = "<h2>比赛</h2><p class='hint'>赛前、赛中、赛后都保留。跑者路径先打磨，其他项目入口先留着。</p>";
  wrap.appendChild(sportPicker(state.raceSport, (sport) => {
    state.raceSport = sport;
    render();
  }));

  const phases = document.createElement("div");
  phases.className = "choices";
  [["pre", "赛前"], ["in", "赛中"], ["post", "赛后"]].forEach(([id, label]) => {
    phases.appendChild(chip(label, state.racePhase === id, () => {
      state.racePhase = id;
      render();
    }));
  });
  wrap.appendChild(phases);

  const card = document.createElement("div");
  card.className = "card";
  if (!isRunnerSport(state.raceSport)) {
    card.innerHTML = `
      <p>${state.raceSport}</p>
      <p class="note">该项目的比赛框架保留。成绩、检查点和赛后复盘先打磨跑者。</p>
    `;
  } else if (state.racePhase === "pre") {
    card.innerHTML = `
      <p>${state.raceSport} · 赛前</p>
      <p class="note">参考成绩需要同距离历史成绩。没有历史时显示数据不足，不编造冷启动完赛时间。</p>
      <p class="note">给定目标后，可以拆成检查点参考时间。这是参考分配，不称最优配速，也不保证完赛。</p>
    `;
  } else if (state.racePhase === "in") {
    card.innerHTML = `
      <p>${state.raceSport} · 赛中</p>
      <p class="note">实时曲线：实际配速对照预测。预计完赛、下一检查点时间和关门余量随 GPS 更新。心率在后台比对，超出最大安全区间时弹出提醒。</p>
      <div class="curve-slot">GPS / 心率实际与预测曲线，接入比赛流后在这里滚动更新</div>
    `;
    wrap.appendChild(card);
    wrap.appendChild(renderLiveMonitor(state.raceSport));
    return wrap;
  } else {
    card.innerHTML = `
      <p>${state.raceSport} · 赛后</p>
      <p class="note">框架已留：对照赛前参考和实际成绩，再写下一次历史。分段复盘要等赛中回放成立。</p>
    `;
  }
  wrap.appendChild(card);
  return wrap;
}

function renderProfile() {
  const wrap = renderResult();
  wrap.querySelector("h2").textContent = "结果详情";
  const summary = document.createElement("div");
  summary.className = "card";
  const sports = state.sports.length ? state.sports.join("、") : "未选运动";
  const primary = state.primary.length ? state.primary.join("、") : "未选主要运动";
  summary.innerHTML = `
    <p>会做的运动：${sports}</p>
    <p class="note">主要运动：${primary}</p>
    <p class="note">手表训练记录未接入。一体机数据以后作为低频增强。</p>
  `;
  wrap.insertBefore(summary, wrap.children[1] || null);
  return wrap;
}

function renderTabs() {
  const tabs = document.getElementById("tabs");
  tabs.innerHTML = "";
  [["train", "训练"], ["race", "比赛"], ["profile", "档案"]].forEach(([id, label]) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "tab" + (state.tab === id ? " on" : "");
    btn.textContent = label;
    btn.addEventListener("click", () => {
      state.tab = id;
      render();
    });
    tabs.appendChild(btn);
  });
}

function formatClock(ms) {
  const total = Math.max(0, Math.floor(ms / 1000));
  const h = String(Math.floor(total / 3600)).padStart(2, "0");
  const m = String(Math.floor((total % 3600) / 60)).padStart(2, "0");
  const s = String(total % 60).padStart(2, "0");
  return `${h}:${m}:${s}`;
}

function formatPace(distanceM, elapsedMs) {
  if (!distanceM || distanceM < 20 || !elapsedMs) return "--";
  const total = Math.round(elapsedMs / 1000 / (distanceM / 1000));
  const m = Math.floor(total / 60);
  const s = total % 60;
  return `${m}'${String(s).padStart(2, "0")}"`;
}

function haversine(a, b) {
  const toRad = (x) => (x * Math.PI) / 180;
  const dLat = toRad(b.lat - a.lat);
  const dLng = toRad(b.lng - a.lng);
  const s = Math.sin(dLat / 2) ** 2 + Math.cos(toRad(a.lat)) * Math.cos(toRad(b.lat)) * Math.sin(dLng / 2) ** 2;
  return 6371000 * 2 * Math.atan2(Math.sqrt(s), Math.sqrt(1 - s));
}

function sportSessions(sport) {
  return state.sessions.filter((item) => item.sport === sport);
}

function historyStatsFrom(rows) {
  if (!rows.length) {
    return { n: 0, distanceKm: null, pace: null, hr: null, durationMin: null };
  }
  const distanceKm = rows.reduce((sum, row) => sum + row.distanceKm, 0) / rows.length;
  const durationMin = rows.reduce((sum, row) => sum + row.durationMin, 0) / rows.length;
  const paceRows = rows.filter((row) => row.paceSec);
  const hrRows = rows.filter((row) => row.avgHr);
  return {
    n: rows.length,
    distanceKm,
    durationMin,
    pace: paceRows.length ? paceRows.reduce((sum, row) => sum + row.paceSec, 0) / paceRows.length : null,
    hr: hrRows.length ? hrRows.reduce((sum, row) => sum + row.avgHr, 0) / hrRows.length : null,
  };
}

function historyStats(sport) {
  return historyStatsFrom(sportSessions(sport));
}

function paramsFromRows(sport, rows) {
  const stats = historyStatsFrom(rows);
  const zone = maxSafeZone(sport);
  return {
    sessions: stats.n,
    avgDistance: stats.distanceKm,
    avgPace: stats.pace,
    avgHr: stats.hr,
    safeHi: zone ? zone.hi : null,
  };
}

function currentParams(sport) {
  return paramsFromRows(sport, sportSessions(sport));
}

function isRaceSport(sport) {
  return sport === "公路全马" || sport === "公路半马" || sport === "越野跑";
}

function ensureSessionIds() {
  state.sessions.forEach((session, index) => {
    if (!session.id) session.id = `s${index}-${session.endedAt || 0}`;
  });
}

function linkSportUpdates() {
  ensureSessionIds();
  const used = new Set(state.updates.map((item) => item.sessionId).filter(Boolean));
  state.updates.forEach((item) => {
    if (item.type !== "运动" || item.sessionId) return;
    const hit = state.sessions.find((session) => session.endedAt === item.at && !used.has(session.id));
    if (!hit) return;
    item.sessionId = hit.id;
    used.add(hit.id);
  });
}

function sessionById(id) {
  return state.sessions.find((session) => session.id === id) || null;
}

function sessionForUpdate(item) {
  if (item.sessionId) return sessionById(item.sessionId);
  if (item.type !== "运动") return null;
  return state.sessions.find((session) => session.endedAt === item.at) || null;
}

function openSessionPost(session, from) {
  if (!session) return;
  ensureSessionIds();
  const index = state.sessions.indexOf(session);
  const beforeRows = state.sessions.filter((item, i) => item.sport === session.sport && i < index);
  const afterRows = state.sessions.filter((item, i) => item.sport === session.sport && i <= index);
  state.lastSession = session;
  state.paramBefore = paramsFromRows(session.sport, beforeRows);
  state.paramAfter = paramsFromRows(session.sport, afterRows);
  state.postFrom = from || "history";
  if (isRaceSport(session.sport)) {
    state.view = "race";
    state.raceSport = session.sport;
    state.raceView = "post";
    state.raceDetail = "";
  } else if (session.sport === "跑步") {
    state.view = "run";
    state.runView = "post";
    state.preDetail = "";
  } else {
    state.view = "other";
    state.trainSport = session.sport;
    state.otherView = "post";
  }
  render();
}

function liveElapsed() {
  if (!state.live) return 0;
  const now = state.live.paused ? state.live.pausedAt : Date.now();
  return state.live.elapsedMs + (now - state.live.tickAt);
}

function estimateKcal(distanceM) {
  const weight = Number(state.weight);
  if (!Number.isFinite(weight) || weight < 30) return null;
  return weight * (distanceM / 1000) * 1.036;
}

function liveMapData() {
  return {
    lastPos: state.live ? state.live.lastPos : null,
    points: state.live && state.live.points ? state.live.points : [],
    checkpoints: state.tempCheckpoints,
  };
}

function stopLiveTracks() {
  if (state.watchId != null && navigator.geolocation) navigator.geolocation.clearWatch(state.watchId);
  if (state.tickId != null) clearInterval(state.tickId);
  state.watchId = null;
  state.tickId = null;
  state.mapExpanded = false;
  if (window.LiveMap) window.LiveMap.destroy();
}

function startLiveSession(kind, sport) {
  stopLiveTracks();
  const sessionMode = kind === "race" ? "race" : state.runMode;
  const sessionPlan = currentRunPlan(sessionMode);
  state.live = {
    kind,
    sport,
    sessionMode,
    sessionPlan,
    checkpointNotifiedIds: ["start"],
    startedAt: Date.now(),
    tickAt: Date.now(),
    pausedAt: 0,
    paused: false,
    elapsedMs: 0,
    distanceM: 0,
    lastPos: null,
    hrSum: 0,
    hrN: 0,
    hrMax: 0,
    overCount: 0,
    points: [],
    hrSamples: [],
  };
  state.gpsNote = "正在获取位置";
  state.monitorSport = sport;
  if (navigator.geolocation) {
    state.watchId = navigator.geolocation.watchPosition(
      (pos) => {
        if (!state.live || state.live.paused) return;
        const next = { lat: pos.coords.latitude, lng: pos.coords.longitude };
        if (state.live.lastPos) {
          const step = haversine(state.live.lastPos, next);
          if (step < 80) state.live.distanceM += step;
        }
        state.live.lastPos = next;
        state.live.points.push(next);
        state.gpsNote = pos.coords.accuracy > 40 ? "当前信号弱，位置刷新可能不及时" : "GPS 已连接";
        render();
      },
      () => {
        state.gpsNote = "当前信号弱，位置刷新可能不及时";
        render();
      },
      { enableHighAccuracy: true, maximumAge: 1000, timeout: 8000 },
    );
  } else {
    state.gpsNote = "当前设备没有定位";
  }
  state.tickId = setInterval(() => {
    if (state.live && !state.live.paused) render();
  }, 1000);
  startHrMonitor(sport);
}

function pauseLiveSession() {
  if (!state.live || state.live.paused) return;
  state.live.elapsedMs = liveElapsed();
  state.live.paused = true;
  state.live.pausedAt = Date.now();
  state.live.tickAt = state.live.pausedAt;
  render();
}

function resumeLiveSession() {
  if (!state.live || !state.live.paused) return;
  state.live.paused = false;
  state.live.tickAt = Date.now();
  render();
}

function finishLiveSession() {
  if (!state.live) return;
  const elapsedMs = liveElapsed();
  const distanceKm = state.live.distanceM / 1000;
  const session = {
    id: `live-${Date.now()}`,
    kind: state.live.kind,
    sport: state.live.sport,
    sessionMode: state.live.sessionMode,
    planVersion: state.live.sessionPlan ? state.live.sessionPlan.plan_version : 1,
    distanceKm,
    durationMin: elapsedMs / 60000,
    paceSec: distanceKm > 0.02 ? elapsedMs / 1000 / distanceKm : null,
    avgHr: state.live.hrN ? state.live.hrSum / state.live.hrN : null,
    maxHr: state.live.hrMax || null,
    overCount: state.live.overCount,
    kcal: estimateKcal(state.live.distanceM),
    endedAt: Date.now(),
  };
  state.paramBefore = currentParams(session.sport);
  state.sessions.push(session);
  addUpdate("运动", `${session.sport} ${session.distanceKm.toFixed(2)} 公里 · ${session.durationMin.toFixed(1)} 分钟`, { sessionId: session.id });
  state.sessionCount = sportSessions("跑步").length + sportSessions("公路全马").length + sportSessions("公路半马").length + sportSessions("越野跑").length;
  state.paramAfter = currentParams(session.sport);
  state.lastSession = session;
  state.postFrom = "live";
  stopLiveTracks();
  state.live = null;
  state.monitoring = false;
  if (session.kind === "race") {
    state.raceView = "post";
    state.raceDetail = "";
  } else {
    state.runView = "post";
    state.preDetail = "";
  }
  render();
}

function moduleButton(title, note, onClick) {
  const btn = document.createElement("button");
  btn.type = "button";
  btn.className = "module";
  btn.innerHTML = `<strong>${title}</strong><span>${note}</span>`;
  btn.addEventListener("click", onClick);
  return btn;
}

function sexLabel() {
  if (state.sex === "female") return "女";
  if (state.sex === "male") return "男";
  if (state.sex === "undisclosed") return "不愿透露";
  if (state.sex === "unknown") return "不清楚";
  return "--";
}

function ageLabel() {
  if (state.birthUnknown) return "年龄未知";
  const age = ageFromBirth();
  return age == null ? "--" : `${age}岁`;
}

function heightText() {
  return state.heightUnknown || !state.height ? "--" : `${state.height}cm`;
}

function weightText() {
  return state.weightUnknown || !state.weight ? "--" : `${Number(state.weight).toFixed(1)} 公斤`;
}

function bmiValue() {
  if (state.heightUnknown || state.weightUnknown || !state.height || !state.weight) return null;
  const height = Number(state.height);
  const weight = Number(state.weight);
  if (!(height > 0) || !(weight > 0)) return null;
  return weight / ((height / 100) ** 2);
}

function suggestedGoalWeight() {
  const bmi = bmiValue();
  if (bmi == null) return null;
  const heightM = Number(state.height) / 100;
  if (bmi >= 24) return Math.round(22 * heightM * heightM * 10) / 10;
  if (bmi < 18.5) return Math.round(20 * heightM * heightM * 10) / 10;
  return Math.round(Number(state.weight) * 10) / 10;
}

function currentWeightKg() {
  if (state.weightUnknown || !state.weight) return null;
  const kg = Number(state.weight);
  return Number.isFinite(kg) ? kg : null;
}

function goalWeightKg() {
  if (state.goalUnknown || !state.goalWeight) return null;
  const kg = Number(state.goalWeight);
  return Number.isFinite(kg) ? kg : null;
}

function goalProgressPct() {
  const current = currentWeightKg();
  const target = goalWeightKg();
  const start = Number(state.startWeight) || current;
  if (current == null || target == null || start == null) return null;
  if (Math.abs(start - target) < 0.05) return Math.abs(current - target) < 0.05 ? 100 : 0;
  const raw = start > target
    ? (start - current) / (start - target)
    : (current - start) / (target - start);
  return Math.max(0, Math.min(100, Math.round(raw * 100)));
}

function goalRemainText() {
  const current = currentWeightKg();
  const target = goalWeightKg();
  if (current == null || target == null) return "--";
  const diff = Math.abs(current - target);
  if (diff < 0.05) return "已达到";
  return `${diff.toFixed(1)} 公斤`;
}

function goalPanel() {
  const wrap = document.createElement("div");
  wrap.className = "card goal-panel";
  const pct = goalProgressPct();
  const target = goalWeightKg();
  wrap.innerHTML = `
    <div class="section-head"><h3>体重目标</h3><button type="button" class="textbtn" id="editGoal">设置</button></div>
    <div class="goal-row">
      <div class="goal-ring" style="--p:${pct == null ? 0 : pct}"><span>${pct == null ? "--" : pct + "%"}</span></div>
      <div>
        <p>目标体重 ${target == null ? "--" : target.toFixed(1) + " 公斤"}</p>
        <p class="note">目标体脂 --</p>
        <p class="note">还差 ${goalRemainText()}</p>
      </div>
    </div>
  `;
  wrap.querySelector("#editGoal").addEventListener("click", () => {
    state.homeTab = "goalEdit";
    render();
  });
  return wrap;
}

function expLabel() {
  if (state.exp === "long") return "长期训练";
  if (state.exp === "regular") return "规律训练";
  if (state.exp === "novice") return "新手";
  if (state.exp === "unknown") return "不知道";
  return "--";
}

function localToday() {
  const now = new Date();
  return new Date(now.getFullYear(), now.getMonth(), now.getDate());
}

function pad2(n) {
  return String(n).padStart(2, "0");
}

function ymd(date) {
  return `${date.getFullYear()}-${pad2(date.getMonth() + 1)}-${pad2(date.getDate())}`;
}

function parseYmd(key) {
  const [y, m, d] = String(key || "").split("-").map(Number);
  if (!y || !m || !d) return localToday();
  return new Date(y, m - 1, d);
}

function selectedDate() {
  return state.calDay ? parseYmd(state.calDay) : localToday();
}

function sameDay(a, b) {
  return a.getFullYear() === b.getFullYear() && a.getMonth() === b.getMonth() && a.getDate() === b.getDate();
}

function dayStartMs(date) {
  return new Date(date.getFullYear(), date.getMonth(), date.getDate()).getTime();
}

function isOnDay(ts, date) {
  const start = dayStartMs(date);
  return ts >= start && ts < start + 86400000;
}

function weekStartSunday(date) {
  const start = new Date(date.getFullYear(), date.getMonth(), date.getDate());
  start.setDate(start.getDate() - start.getDay());
  return start;
}

function addDays(date, n) {
  const next = new Date(date.getFullYear(), date.getMonth(), date.getDate());
  next.setDate(next.getDate() + n);
  return next;
}

function dayTitleText(date) {
  const week = ["日", "一", "二", "三", "四", "五", "六"][date.getDay()];
  return `${date.getMonth() + 1}月${date.getDate()}日 周${week}`;
}

function selectedLogAt() {
  if (sameDay(selectedDate(), localToday())) return Date.now();
  const date = selectedDate();
  return new Date(date.getFullYear(), date.getMonth(), date.getDate(), 12, 0, 0).getTime();
}

function setSelectedDay(date) {
  state.calDay = ymd(date);
  state.calMonthY = date.getFullYear();
  state.calMonthM = date.getMonth() + 1;
}

function weekSessions() {
  const today = localToday();
  const day = today.getDay();
  const mondayOffset = day === 0 ? 6 : day - 1;
  const start = new Date(today);
  start.setDate(today.getDate() - mondayOffset);
  start.setHours(0, 0, 0, 0);
  const end = start.getTime() + 7 * 86400000;
  return state.sessions.filter((session) => session.endedAt >= start.getTime() && session.endedAt < end);
}

function renderGoalPage() {
  const wrap = document.createElement("div");
  wrap.className = "stack";
  wrap.appendChild(goalPanel());

  const current = currentWeightKg();
  const target = goalWeightKg();
  const start = Number(state.startWeight) || current;
  const bmi = bmiValue();
  const range = bmiWeightRange();
  const logs = state.weightLogs.map((item) => item.kg);
  const detail = document.createElement("div");
  detail.className = "card";
  detail.innerHTML = `
    <h3>体重进度</h3>
    <div class="quiz-summary">
      <div><span>起始体重</span><strong>${start == null ? "--" : `${Number(start).toFixed(1)} 公斤`}</strong></div>
      <div><span>当前体重</span><strong>${weightText()}</strong></div>
      <div><span>目标体重</span><strong>${target == null ? "--" : `${target.toFixed(1)} 公斤`}</strong></div>
      <div><span>还差</span><strong>${goalRemainText()}</strong></div>
      <div><span>当前 BMI</span><strong>${bmi == null ? "--" : bmi.toFixed(1)}</strong></div>
      <div><span>标准体重</span><strong>${range ? `${range.lo.toFixed(1)}–${range.hi.toFixed(1)} 公斤` : "--"}</strong></div>
    </div>
    ${sparkChart("体重记录", logs)}
    <p class="note">体脂还没有采集，目标体脂先空着。进度按起始体重、当前体重和目标体重计算。</p>
  `;
  wrap.appendChild(detail);
  wrap.appendChild(renderWeightControl());

  const budget = currentBudget();
  const plan = waterPlan();
  const week = weekSessions();
  const weekMin = week.reduce((sum, item) => sum + (item.durationMin || 0), 0);
  const daily = document.createElement("div");
  daily.className = "card";
  daily.innerHTML = `
    <h3>今日与本周目标</h3>
    <div class="goal-track-list">
      <button type="button" class="goal-track" id="goalDiet">
        <span>热量预算</span>
        <strong>${budget == null ? "--" : `${budget} 大卡`}</strong>
        <em>今日摄入 ${dayIntake() || "--"}</em>
      </button>
      <button type="button" class="goal-track" id="goalWater">
        <span>喝水</span>
        <strong>${plan.completed} / ${plan.goal} mL</strong>
        <em>${plan.pct}%</em>
      </button>
      <div class="goal-track">
        <span>本周训练</span>
        <strong>${week.length} 次 · ${(weekMin / 60).toFixed(1)} 小时</strong>
        <em>问卷 ${state.freqUnknown || state.freq === "" ? "--" : `${state.freq} 次`} · ${state.hoursUnknown || state.hours === "" ? "--" : `${state.hours} 小时`}</em>
      </div>
    </div>
    <p class="note">饮食具体热量还没有完整记录，摄入先空着。本周按周一到周日统计已完成的运动。</p>
  `;
  daily.querySelector("#goalDiet").addEventListener("click", () => openDietDay());
  daily.querySelector("#goalWater").addEventListener("click", () => openRecord("water"));
  wrap.appendChild(daily);
  return wrap;
}

function bmiLabel(bmi) {
  if (bmi == null) return "待补充";
  if (bmi < 18.5) return "偏瘦";
  if (bmi < 24) return "标准";
  if (bmi < 28) return "超重";
  return "肥胖";
}

function formatSessionTime(ts) {
  if (!ts) return "刚刚";
  const d = new Date(ts);
  const p = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`;
}

let trendChartSeq = 0;

function chartSvg(values, color) {
  return trendChartSvg(values, color);
}

function recentChartRows(rows, limit) {
  return rows.slice(-Math.max(1, limit || 16));
}

function chartNumber(value, digits) {
  if (value == null || !Number.isFinite(value)) return "--";
  return Number(value).toFixed(digits == null ? 0 : digits);
}

function smoothCurve(points) {
  if (!points.length) return "";
  if (points.length === 1) return `M ${points[0].x} ${points[0].y}`;
  if (points.length === 2) return `M ${points[0].x} ${points[0].y} L ${points[1].x} ${points[1].y}`;
  let d = `M ${points[0].x} ${points[0].y}`;
  const firstMidX = (points[0].x + points[1].x) / 2;
  const firstMidY = (points[0].y + points[1].y) / 2;
  d += ` L ${firstMidX} ${firstMidY}`;
  for (let i = 1; i < points.length - 1; i += 1) {
    const mx = (points[i].x + points[i + 1].x) / 2;
    const my = (points[i].y + points[i + 1].y) / 2;
    d += ` Q ${points[i].x} ${points[i].y}, ${mx} ${my}`;
  }
  const last = points[points.length - 1];
  d += ` L ${last.x} ${last.y}`;
  return d;
}

function trendChartSvg(values, color, options) {
  const width = 320;
  const height = (options && options.height) || 148;
  const unit = (options && options.unit) || "";
  const digits = options && options.digits != null ? options.digits : 1;
  const invert = Boolean(options && options.invert);
  const nums = (values || []).filter((value) => value != null && Number.isFinite(Number(value))).map(Number);
  if (!nums.length) {
    return `<svg class="chart trend" viewBox="0 0 ${width} ${height}"><text x="160" y="${height / 2}" text-anchor="middle" fill="#6d7785" font-size="13">还没有场次</text></svg>`;
  }
  const rawMin = Math.min(...nums);
  const rawMax = Math.max(...nums);
  const pad = Math.max((rawMax - rawMin) * 0.18, invert ? 8 : Math.max(rawMax * 0.08, 0.4));
  const min = Math.max(0, rawMin - pad);
  const max = rawMax + pad;
  const span = Math.max(max - min, 1);
  const left = 36;
  const right = 12;
  const top = 16;
  const bottom = 28;
  const plotW = width - left - right;
  const plotH = height - top - bottom;
  const points = nums.map((value, index) => {
    const x = nums.length === 1 ? left + plotW / 2 : left + (index * plotW) / (nums.length - 1);
    const ratio = invert ? (max - value) / span : (value - min) / span;
    const y = top + (1 - ratio) * plotH;
    return { x, y, value };
  });
  const line = smoothCurve(points);
  const area = `${line} L ${points[points.length - 1].x} ${top + plotH} L ${points[0].x} ${top + plotH} Z`;
  const last = points[points.length - 1];
  const yTop = invert ? min : max;
  const yBot = invert ? max : min;
  trendChartSeq += 1;
  const fillId = `trendFill${trendChartSeq}`;
  return `<svg class="chart trend" viewBox="0 0 ${width} ${height}">
    <defs><linearGradient id="${fillId}" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="${color}" stop-opacity="0.28"></stop><stop offset="100%" stop-color="${color}" stop-opacity="0.02"></stop></linearGradient></defs>
    <line x1="${left}" y1="${top}" x2="${left}" y2="${top + plotH}" stroke="#e3e8ef"></line>
    <line x1="${left}" y1="${top + plotH}" x2="${width - right}" y2="${top + plotH}" stroke="#e3e8ef"></line>
    <text x="4" y="${top + 4}" fill="#6d7785" font-size="10">${chartNumber(yTop, digits)}${unit}</text>
    <text x="4" y="${top + plotH}" fill="#6d7785" font-size="10">${chartNumber(yBot, digits)}${unit}</text>
    <path d="${area}" fill="url(#${fillId})"></path>
    <path d="${line}" fill="none" stroke="${color}" stroke-width="2.6" stroke-linecap="round"></path>
    <circle cx="${last.x}" cy="${last.y}" r="4" fill="#fff" stroke="${color}" stroke-width="2.4"></circle>
    <text x="${left}" y="${height - 8}" fill="#6d7785" font-size="10">近 ${nums.length} 场</text>
    <text x="${width - right}" y="${height - 8}" text-anchor="end" fill="#6d7785" font-size="10">最近一场</text>
  </svg>`;
}

function compareChartSvg(groups) {
  const width = 320;
  const height = 176;
  const usable = (groups || []).filter((group) => group.values.some((item) => item.value != null && Number.isFinite(item.value)));
  if (!usable.length) {
    return `<svg class="chart trend" viewBox="0 0 ${width} ${height}"><text x="160" y="90" text-anchor="middle" fill="#6d7785" font-size="13">还没有可对比的成绩</text></svg>`;
  }
  const left = 18;
  const right = 12;
  const top = 18;
  const bottom = 36;
  const plotH = height - top - bottom;
  const groupW = (width - left - right) / usable.length;
  const bars = usable.map((group, groupIndex) => {
    const values = group.values.filter((item) => item.value != null && Number.isFinite(item.value));
    const nums = values.map((item) => item.value);
    const max = Math.max(...nums, 1);
    const min = Math.min(...nums);
    const barW = 16;
    const gap = 6;
    const totalW = values.length * barW + (values.length - 1) * gap;
    const startX = left + groupIndex * groupW + (groupW - totalW) / 2;
    const rects = values.map((item, index) => {
      const ratio = group.invert
        ? (max === min ? 0.72 : 0.38 + 0.62 * ((max - item.value) / (max - min)))
        : item.value / max;
      const h = Math.max(6, ratio * (plotH - 18));
      const x = startX + index * (barW + gap);
      const y = top + plotH - h;
      return `<rect x="${x}" y="${y}" width="${barW}" height="${h}" rx="5" fill="${item.color}"></rect>`;
    }).join("");
    return `${rects}<text x="${left + groupIndex * groupW + groupW / 2}" y="${height - 12}" text-anchor="middle" fill="#6d7785" font-size="11">${group.name}</text>`;
  }).join("");
  return `<svg class="chart trend compare-chart" viewBox="0 0 ${width} ${height}">${bars}</svg>`;
}

function hrZoneBar(sport) {
  const ref = sportReference(sport);
  if (ref.lo == null || ref.hi == null) {
    return `<div class="hr-zone"><p class="note">${ref.zone}。${ref.note}。</p></div>`;
  }
  const floor = Math.max(80, Math.round(ref.lo - 24));
  const ceil = Math.max(ref.hi + 18, Math.round(ref.hrmax || ref.hi + 18));
  const span = Math.max(ceil - floor, 1);
  const left = ((ref.lo - floor) / span) * 100;
  const width = ((ref.hi - ref.lo) / span) * 100;
  return `<div class="hr-zone">
    <div class="hr-zone-head"><span>建议心率区间</span><em>${ref.lo}–${ref.hi} bpm</em></div>
    <div class="hr-zone-track"><i style="left:${left}%;width:${width}%"></i></div>
    <div class="hr-zone-scale"><span>${floor}</span><span>${ref.note}</span><span>${ceil}</span></div>
  </div>`;
}

function dualChartSvg(actual, predicted) {
  const width = 320;
  const height = 140;
  const values = actual.concat(predicted == null ? [] : [predicted]);
  if (!actual.length) {
    return `<svg class="chart" viewBox="0 0 ${width} ${height}"><text x="160" y="74" text-anchor="middle" fill="#6d7785" font-size="13">等待心率数据</text></svg>`;
  }
  const max = Math.max(...values, 1);
  const min = Math.min(...values, 0);
  const span = Math.max(max - min, 8);
  const toPoint = (value, index, total) => {
    const x = total === 1 ? width / 2 : 24 + (index * (width - 48)) / (total - 1);
    const y = height - 24 - ((value - min) / span) * (height - 48);
    return `${x},${y}`;
  };
  const actualPoints = actual.map((value, index) => toPoint(value, index, actual.length)).join(" ");
  let predictedLine = "";
  if (predicted != null) {
    const y = height - 24 - ((predicted - min) / span) * (height - 48);
    predictedLine = `<line x1="24" y1="${y}" x2="${width - 24}" y2="${y}" stroke="#d97706" stroke-width="2" stroke-dasharray="6 5"></line>`;
  }
  return `<svg class="chart" viewBox="0 0 ${width} ${height}">${predictedLine}<polyline fill="none" stroke="#dc2626" stroke-width="3" points="${actualPoints}"></polyline></svg>`;
}

function deltaText(now, prev, digits, unit, invert) {
  if (now == null || prev == null) return "--";
  const diff = now - prev;
  const sign = diff > 0 ? "+" : "";
  return `${sign}${diff.toFixed(digits)}${unit}`;
}

function openRecord(view) {
  state.recordOpen = true;
  state.recordView = view || "menu";
  render();
}

function openDietDay(meal, foodType) {
  state.recordOpen = false;
  state.view = "dietDay";
  state.dietMeal = meal || "";
  state.foodType = foodType || "";
  setSelectedDay(localToday());
  state.calOpen = false;
  render();
}

function openDietLog(meal) {
  state.recordOpen = false;
  state.view = "diet";
  state.dietMeal = meal || state.dietMeal || "";
  state.mealName = state.dietMeal;
  state.foodType = "";
  render();
}

function showSportDay() {
  state.recordOpen = false;
  state.view = "sportDay";
  render();
}

function openSportDay() {
  state.recordOpen = false;
  state.view = "sportDay";
  setSelectedDay(localToday());
  state.calOpen = false;
  render();
}

function openSportPick() {
  state.recordOpen = false;
  state.view = "sport";
  render();
}

function dishUnit(dish) {
  return (dish && dish.unit) || "g";
}

function dishDefaultAmount(dish) {
  if (!dish) return 0;
  return dish.amount != null ? dish.amount : dish.grams;
}

function gramsFromAmount(dish, amount) {
  return gramsForUnit(dish, amount, dishUnit(dish));
}

function unitLabel(unit) {
  if (unit === "g") return "克";
  if (unit === "mL") return "毫升";
  return unit || "克";
}

function dishPickUnits(dish) {
  const unit = dishUnit(dish);
  if (unit === "g") return ["g", "份"];
  if (unit === "mL") return ["mL", "份"];
  if (unit === "份") return ["份", "g"];
  return [unit];
}

function defaultAmountForUnit(dish, unit) {
  if (!dish) return 0;
  if (unit === dishUnit(dish)) return dishDefaultAmount(dish);
  if (unit === "份") return 1;
  if (unit === "g" || unit === "mL") return dish.grams;
  return dishDefaultAmount(dish);
}

function gramsForUnit(dish, amount, unit) {
  const useUnit = unit || dishUnit(dish);
  if (useUnit === "g" || useUnit === "mL") return amount;
  if (useUnit === "个") {
    const base = dishDefaultAmount(dish) || 1;
    return dish.grams * amount / base;
  }
  if (useUnit === "份") {
    if (dishUnit(dish) === "份") {
      const base = dishDefaultAmount(dish) || 1;
      return dish.grams * amount / base;
    }
    return dish.grams * amount;
  }
  return amount;
}

function amountFromGrams(dish, grams, unit) {
  const one = gramsForUnit(dish, 1, unit) || 1;
  return Math.round(grams / one * 100) / 100;
}

function amountRange(unit) {
  if (unit === "个") return { min: 0.5, max: 20, step: 0.5 };
  if (unit === "份") return { min: 0.5, max: 10, step: 0.5 };
  return { min: 1, max: 2000, step: 1 };
}

function mealAmountText(item) {
  const unit = item.unit || "g";
  const amount = item.amount != null ? item.amount : item.grams;
  return `${amount} ${unit}`;
}

function dishNutrient(dish, key, grams) {
  const g = grams == null ? dish.grams : grams;
  return Math.round((dish[key] || 0) * g / 100 * 10) / 10;
}

function dishKcal(dish, grams) {
  const g = grams == null ? dish.grams : grams;
  return Math.round((dish.kcalPer100 || 0) * g / 100);
}

function mealFromDish(dish, meal, amount, at, unit) {
  const useUnit = unit || dishUnit(dish);
  const useAmount = amount == null ? defaultAmountForUnit(dish, useUnit) : amount;
  const grams = gramsForUnit(dish, useAmount, useUnit);
  const sodiumMg = Math.round(dish.sodiumPer100 * grams / 100);
  return {
    id: `meal-${Date.now()}-${Math.random().toString(16).slice(2, 6)}`,
    meal: meal || "一餐",
    dish: dish.name,
    dishId: dish.id,
    unit: useUnit,
    amount: useAmount,
    grams,
    kcal: dishKcal(dish, grams),
    carb: dishNutrient(dish, "carbPer100", grams),
    protein: dishNutrient(dish, "proteinPer100", grams),
    fat: dishNutrient(dish, "fatPer100", grams),
    waterMl: Math.round(dish.waterPer100 * grams / 100),
    sodiumMg,
    sodiumExtra: sodiumMg >= 400 ? sodiumMg - 400 : 0,
    at: at || selectedLogAt(),
  };
}

function mealById(id) {
  return state.mealLogs.find((item) => item.id === id) || null;
}

function snackMealByTime(at) {
  const hour = new Date(at || Date.now()).getHours();
  if (hour < 11) return "早加餐";
  if (hour < 17) return "午加餐";
  return "晚加餐";
}

function ensureMealIds() {
  state.mealLogs.forEach((item, index) => {
    if (!item.id) item.id = `meal-${item.at || 0}-${index}`;
    if (!item.unit) item.unit = "g";
    if (item.amount == null) item.amount = item.grams;
    if (item.meal === "加餐") item.meal = snackMealByTime(item.at);
  });
}

function mealUpdateText(item) {
  return `${item.meal || "一餐"} · ${item.dish} · ${item.kcal} 千卡`;
}

function sportUpdateText(session) {
  return `${session.sport} ${session.distanceKm.toFixed(2)} 公里 · ${session.durationMin.toFixed(1)} 分钟`;
}

function minutesToClock(min) {
  const total = Math.max(0, Math.round(min * 60));
  const h = Math.floor(total / 3600);
  const m = Math.floor((total % 3600) / 60);
  const s = total % 60;
  if (h) return `${h}:${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
  return `${m}:${String(s).padStart(2, "0")}`;
}

function openEditMeal(id) {
  const item = mealById(id);
  state.editMealId = id;
  state.editSessionId = "";
  if (!item) {
    state.recordOpen = false;
    render();
    return;
  }
  const dish = dishById(item.dishId) || DISHES.find((row) => row.name === item.dish);
  state.dietMeal = item.meal || state.dietMeal;
  state.mealName = state.dietMeal;
  if (dish) {
    openFoodSheet(dish, item);
    return;
  }
  state.recordOpen = true;
  state.recordView = "editMeal";
  render();
}

function openEditSport(id) {
  state.editSessionId = id;
  state.editMealId = "";
  state.recordOpen = true;
  state.recordView = "editSport";
  render();
}

function applyMealAmount(item, amount, unit) {
  const dish = dishById(item.dishId) || DISHES.find((row) => row.name === item.dish);
  if (!dish) return false;
  const next = mealFromDish(dish, item.meal, amount, item.at, unit || item.unit);
  next.id = item.id;
  Object.assign(item, next);
  const update = state.updates.find((row) => row.mealId === item.id);
  if (update) update.text = mealUpdateText(item);
  return true;
}

function applySportMinutes(session, minutes) {
  session.durationMin = minutes;
  session.paceSec = session.distanceKm > 0.02 ? minutes * 60 / session.distanceKm : null;
  if (session.clock) session.clock = minutesToClock(minutes);
  const update = state.updates.find((row) => row.sessionId === session.id);
  if (update) update.text = sportUpdateText(session);
  if (state.lastSession && state.lastSession.id === session.id) {
    state.paramAfter = currentParams(session.sport);
  }
  return true;
}

function deleteMealLog(id) {
  if (!window.confirm("删除这条饮食记录？")) return;
  state.mealLogs = state.mealLogs.filter((item) => item.id !== id);
  state.updates = state.updates.filter((item) => item.mealId !== id);
  state.recordOpen = false;
  render();
}

function deleteSportLog(id) {
  if (!window.confirm("删除这条运动记录？")) return;
  const session = sessionById(id);
  state.sessions = state.sessions.filter((item) => item.id !== id);
  state.updates = state.updates.filter((item) => item.sessionId !== id);
  state.sessionCount = sportSessions("跑步").length + sportSessions("公路全马").length + sportSessions("公路半马").length + sportSessions("越野跑").length;
  if (state.lastSession && state.lastSession.id === id) {
    state.lastSession = null;
    if (state.view === "run" || state.view === "race" || state.view === "other") {
      state.view = state.postFrom === "history" ? "history" : "sportDay";
      state.runView = "pre";
      state.raceView = "pre";
      state.otherView = "";
    }
  }
  state.recordOpen = false;
  render();
}

function logActionButtons(kind, id) {
  return `<div class="log-actions">
    <button type="button" class="iconbtn" data-edit="${kind}:${id}" aria-label="编辑"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 16.8V20h3.2L18.1 9.1l-3.2-3.2L4 16.8zm15.7-9.9a1 1 0 0 0 0-1.4L17.5 3.3a1 1 0 0 0-1.4 0l-1.5 1.5 3.2 3.2 1.9-1.1z"/></svg></button>
    <button type="button" class="iconbtn danger" data-del="${kind}:${id}" aria-label="删除"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 3h6l1 2h4v2H4V5h4l1-2zm-2 6h2v9H7V9zm4 0h2v9h-2V9zm4 0h2v9h-2V9zM6 21h12a1 1 0 0 0 1-1V8H5v12a1 1 0 0 0 1 1z"/></svg></button>
  </div>`;
}

function bindLogActions(root) {
  root.querySelectorAll("[data-edit]").forEach((btn) => {
    btn.addEventListener("click", (event) => {
      event.stopPropagation();
      const [kind, id] = btn.getAttribute("data-edit").split(":");
      if (kind === "meal") openEditMeal(id);
      else openEditSport(id);
    });
  });
  root.querySelectorAll("[data-del]").forEach((btn) => {
    btn.addEventListener("click", (event) => {
      event.stopPropagation();
      const [kind, id] = btn.getAttribute("data-del").split(":");
      if (kind === "meal") deleteMealLog(id);
      else deleteSportLog(id);
    });
  });
}

function todayMeals() {
  return state.mealLogs.filter((item) => isToday(item.at));
}

function mealKcal(name) {
  return todayMeals().filter((item) => item.meal === name).reduce((sum, item) => sum + (item.kcal || 0), 0);
}

function dayIntake() {
  return todayMeals().reduce((sum, item) => sum + (item.kcal || 0), 0);
}

function dayMacros() {
  return todayMeals().reduce((sum, item) => ({
    carb: sum.carb + (item.carb || 0),
    protein: sum.protein + (item.protein || 0),
    fat: sum.fat + (item.fat || 0),
  }), { carb: 0, protein: 0, fat: 0 });
}

function sessionKcal(session) {
  if (!session) return null;
  if (session.kcal != null && Number.isFinite(Number(session.kcal))) return Number(session.kcal);
  if (session.distanceKm > 0) {
    const est = estimateKcal(session.distanceKm * 1000);
    return est == null ? null : est;
  }
  return null;
}

function daySportKcal() {
  return todaySessions().reduce((sum, row) => sum + (sessionKcal(row) || 0), 0);
}

function mealsOnDay(date) {
  return state.mealLogs.filter((item) => isOnDay(item.at, date));
}

function sessionsOnDay(date) {
  return state.sessions.filter((session) => isOnDay(session.endedAt, date));
}

function viewMeals() {
  return mealsOnDay(selectedDate());
}

function viewSessions() {
  return sessionsOnDay(selectedDate());
}

function viewIntake() {
  return viewMeals().reduce((sum, item) => sum + (item.kcal || 0), 0);
}

function viewMacros() {
  return viewMeals().reduce((sum, item) => ({
    carb: sum.carb + (item.carb || 0),
    protein: sum.protein + (item.protein || 0),
    fat: sum.fat + (item.fat || 0),
  }), { carb: 0, protein: 0, fat: 0 });
}

function viewMealKcal(name) {
  return viewMeals().filter((item) => item.meal === name).reduce((sum, item) => sum + (item.kcal || 0), 0);
}

function viewSportKcal() {
  return viewSessions().reduce((sum, row) => sum + (sessionKcal(row) || 0), 0);
}

function viewConsume() {
  const bmr = bmrValue();
  if (bmr == null) return viewSportKcal() || null;
  return Math.round(bmr) + Math.round(viewSportKcal());
}

function viewRemain() {
  const budget = currentBudget();
  if (budget == null) return null;
  return budget - viewIntake();
}

function viewAdvice() {
  const budget = currentBudget();
  const intake = viewIntake();
  const today = sameDay(selectedDate(), localToday());
  const dayWord = today ? "今日" : "当日";
  if (!viewMeals().length) {
    return { key: "empty", title: "还没有记录饮食", text: `记下${dayWord}吃了什么后，这里会按预算判断缺口或超标。` };
  }
  if (budget == null) {
    return { key: "unknown", title: "预算未定", text: "热量预算还算不出来，先补身高体重，或自己设置预算。" };
  }
  const delta = intake - budget;
  const abs = Math.abs(delta);
  if (abs <= Math.max(80, budget * 0.05)) {
    return { key: "even", title: "保持一致", text: `${dayWord}摄入和预算接近，体重和训练状态比较容易保持稳定。` };
  }
  if (delta < 0 && abs <= Math.max(400, budget * 0.2)) {
    return { key: "mild-deficit", title: "热量缺口适度", text: `${dayWord}有适度热量缺口，有助于减脂，同时不容易饿过头。` };
  }
  if (delta < 0) {
    return { key: "big-deficit", title: "缺口过大", text: `${dayWord}热量缺口过大，可能影响恢复和训练，建议把正餐吃够。` };
  }
  if (delta <= Math.max(300, budget * 0.15)) {
    return { key: "mild-over", title: "热量适量超标", text: `${dayWord}摄入略高于预算。如果在增肌期，这点超出可以接受；否则下一餐收一点。` };
  }
  return { key: "big-over", title: "过度超标", text: `${dayWord}摄入明显高于预算，后面几餐宜清淡，并留意加餐。` };
}

function macroStatus(actual, target) {
  const goal = Number(target);
  const value = Number(actual) || 0;
  if (!Number.isFinite(goal) || goal <= 0) return "unknown";
  const band = Math.max(8, goal * 0.1);
  if (value > goal + band) return "over";
  if (value < goal - band) return "under";
  return "ok";
}

function macroMeter(actual, target) {
  const status = macroStatus(actual, target);
  const goal = Number(target);
  const value = Number(actual) || 0;
  const pct = Number.isFinite(goal) && goal > 0 ? Math.min(100, Math.round(value / goal * 100)) : 0;
  const color = status === "over" ? "#e05a5a" : status === "under" ? "#e0c07a" : "#3dbe7a";
  return { status, pct, color, actual: Math.round(value), target: Number.isFinite(goal) ? goal : "--" };
}

const MACRO_ADVICE_COPY = {
  "under-ok-ok": "碳水不足。肌糖原补充不够，训练质量和体重计划都会受影响，正餐把主食补到目标。",
  "ok-under-ok": "脂肪不足。必需脂肪酸和饱腹感会下降，长期不利于体重与训练恢复，适量补奶或坚果。",
  "ok-ok-under": "蛋白质不足。肌肉修复和训练适应会变慢，下一餐补足优质蛋白。",
  "over-ok-ok": "碳水偏高。多余能量容易转为脂肪储存，下一餐把主食收到计划量。",
  "ok-over-ok": "脂肪偏高。能量密度上升，体重管理难度加大，后面几餐减少烹调油。",
  "ok-ok-over": "蛋白质偏高。超出恢复所需后收益有限，先停高蛋白加餐。",
  "under-under-ok": "碳水与脂肪都不足。训练供能和饱腹都会下降，正餐补主食并适量补脂。",
  "under-ok-under": "碳水与蛋白质都不足。糖原和修复都不够，训练适应会变慢，主食和优质蛋白一起补。",
  "ok-under-under": "脂肪与蛋白质都不足。恢复和饱腹都会受影响，补优质蛋白并适量补脂。",
  "over-over-ok": "碳水与脂肪都偏高。能量盈余扩大，体重容易上升，后面几餐清淡并减少主食。",
  "over-ok-over": "碳水与蛋白质都偏高。盈余会干扰体重计划，主食和高蛋白加餐都收到目标。",
  "ok-over-over": "脂肪与蛋白质都偏高。总能量容易超计划，少油并停止高蛋白加餐。",
  "under-over-ok": "碳水不足、脂肪偏高。训练供能不够且能量结构失衡，主食补到目标并减少烹调油。",
  "under-ok-over": "碳水不足、蛋白质偏高。糖原不够而蛋白已超计划，先补主食并停高蛋白加餐。",
  "ok-under-over": "脂肪不足、蛋白质偏高。饱腹和能量结构偏离计划，适量补脂并停高蛋白加餐。",
  "over-under-ok": "碳水偏高、脂肪不足。能量来源失衡，主食收到目标并适量补脂。",
  "over-ok-under": "碳水偏高、蛋白质不足。体重计划与训练恢复都会受影响，主食收一点并补优质蛋白。",
  "ok-over-under": "脂肪偏高、蛋白质不足。恢复不足且能量密度偏高，少油并补优质蛋白。",
  "under-under-under": "三项都不足。训练供能、修复和体重计划都会受影响，正餐按目标把饭菜吃够。",
  "over-over-over": "三项都偏高。能量盈余扩大，体重容易上升，后面几餐按计划整体收一点。",
  "under-under-over": "碳水与脂肪不足、蛋白质偏高。先按计划补主食和脂肪，并停高蛋白加餐。",
  "under-over-under": "碳水与蛋白质不足、脂肪偏高。恢复和供能都不够，补主食与优质蛋白并少油。",
  "under-over-over": "碳水不足、脂肪与蛋白质偏高。先补主食保证训练供能，同时把油脂和蛋白收回计划。",
  "over-under-under": "碳水偏高、脂肪与蛋白质不足。主食收到目标，并补优质蛋白和适量脂肪。",
  "over-under-over": "碳水与蛋白质偏高、脂肪不足。主食和加餐收到计划，再适量补脂。",
  "over-over-under": "碳水与脂肪偏高、蛋白质不足。体重容易上升且恢复不够，后面清淡并补优质蛋白。",
};

function macroDayAdvice() {
  const today = sameDay(selectedDate(), localToday());
  const dayWord = today ? "今日" : "当日";
  if (!viewMeals().length) {
    return { key: "empty", tone: "empty", line: `还没有记录饮食。记下${dayWord}摄入后，才能判断三项是否符合体重和训练计划。` };
  }
  const grams = macroGrams(currentBudget());
  if (grams.carb === "--") {
    return { key: "unknown", tone: "empty", line: "预算未定。热量和营养目标还算不出来，先补身高体重。" };
  }
  const macros = viewMacros();
  const carb = macroMeter(macros.carb, grams.carb).status;
  const fat = macroMeter(macros.fat, grams.fat).status;
  const protein = macroMeter(macros.protein, grams.protein).status;
  const key = `${carb}-${fat}-${protein}`;
  if (key === "ok-ok-ok") {
    return { key: "ok", tone: "ok", line: `保持一致。${dayWord}摄入和预算接近，体重和训练状态比较容易保持稳定。` };
  }
  const tone = [carb, fat, protein].includes("over") && [carb, fat, protein].includes("under")
    ? "mix"
    : [carb, fat, protein].includes("over")
      ? "over"
      : "under";
  return { key: tone, tone, line: MACRO_ADVICE_COPY[key] || "三项偏离计划。把不足的补到目标，把偏高的收回来。" };
}

function macroProgressHtml() {
  const grams = macroGrams(currentBudget());
  const macros = viewMacros();
  return [
    ["碳水", macros.carb, grams.carb],
    ["脂肪", macros.fat, grams.fat],
    ["蛋白质", macros.protein, grams.protein],
  ].map(([name, actual, target]) => {
    const meter = macroMeter(actual, target);
    return `<div class="macro-meter ${meter.status}"><span>${name}</span><strong>${meter.actual}/${meter.target} 克</strong><i class="macro-bar"><b style="width:${meter.pct}%;background:${meter.color}"></b></i></div>`;
  }).join("");
}

function dayConsume() {
  const bmr = bmrValue();
  if (bmr == null) return daySportKcal() || null;
  return Math.round(bmr) + Math.round(daySportKcal());
}

function remainBudget() {
  const budget = currentBudget();
  if (budget == null) return null;
  return budget - dayIntake();
}

function calorieAdvice() {
  const budget = currentBudget();
  const intake = dayIntake();
  if (!todayMeals().length) {
    return { key: "empty", title: "还没有记录饮食", text: "记下今天吃了什么后，这里会按预算判断缺口或超标。" };
  }
  if (budget == null) {
    return { key: "unknown", title: "预算未定", text: "热量预算还算不出来，先补身高体重，或自己设置预算。" };
  }
  const delta = intake - budget;
  const abs = Math.abs(delta);
  if (abs <= Math.max(80, budget * 0.05)) {
    return { key: "even", title: "保持一致", text: "今日摄入和预算接近，体重和训练状态比较容易保持稳定。" };
  }
  if (delta < 0 && abs <= Math.max(400, budget * 0.2)) {
    return { key: "mild-deficit", title: "热量缺口适度", text: "今日有适度热量缺口，有助于减脂，同时不容易饿过头。" };
  }
  if (delta < 0) {
    return { key: "big-deficit", title: "缺口过大", text: "今日热量缺口过大，可能影响恢复和训练，建议把正餐吃够。" };
  }
  if (delta <= Math.max(300, budget * 0.15)) {
    return { key: "mild-over", title: "热量适量超标", text: "今日摄入略高于预算。如果在增肌期，这点超出可以接受；否则下一餐收一点。" };
  }
  return { key: "big-over", title: "过度超标", text: "今日摄入明显高于预算，后面几餐宜清淡，并留意加餐。" };
}

function dishesForPick() {
  if (!state.foodType) return DISHES;
  return DISHES.filter((item) => item.type === state.foodType);
}

function closeRecord() {
  state.recordOpen = false;
  state.recordView = "menu";
  render();
}

function startSportFromRecord(sport) {
  state.recordOpen = false;
  state.recordView = "menu";
  if (sport === "公路全马" || sport === "公路半马" || sport === "越野跑") {
    state.view = "race";
    state.raceSport = sport;
    state.raceView = "pre";
    state.raceDetail = "";
  } else if (sport === "跑步") {
    state.view = "run";
    state.runView = "pre";
    state.preDetail = "";
  } else {
    state.view = "other";
    state.trainSport = sport;
    state.otherView = "";
  }
  render();
}

function renderWelcome() {
  const wrap = document.createElement("div");
  wrap.className = "stack welcome";
  const sports = state.primary.length ? state.primary.join("、") : state.sports.length ? state.sports.join("、") : "稍后选择运动";
  wrap.innerHTML = `
    <p class="eyebrow">欢迎</p>
    <h2>问卷已完成</h2>
    <p class="note">主要运动：${sports}。接下来进入首页。点底部加号，再选记录运动和跑步，就会进入这一次跑步的训练前。</p>
  `;
  const go = document.createElement("button");
  go.type = "button";
  go.className = "primary wide";
  go.textContent = "进入主页";
  go.addEventListener("click", () => {
    state.phase = "app";
    state.view = "home";
    render();
  });
  wrap.appendChild(go);
  return wrap;
}

function addUpdate(type, text, extra) {
  state.updates.push({ type, text, at: Date.now(), ...(extra || {}) });
}

function ensureWeightLog() {
  if (state.weightUnknown || !state.weight) return;
  const kg = Number(state.weight);
  if (!Number.isFinite(kg)) return;
  if (!state.weightLogs.length || state.weightLogs[state.weightLogs.length - 1].kg !== kg) {
    state.weightLogs.push({ kg, at: Date.now() });
    addUpdate("体重", `${kg.toFixed(1)} 公斤`);
  }
}

function todaySessions() {
  const start = localToday().getTime();
  const end = start + 86400000;
  return state.sessions.filter((session) => session.endedAt >= start && session.endedAt < end);
}

function isToday(ts) {
  const start = localToday().getTime();
  return ts >= start && ts < start + 86400000;
}

function dishById(id) {
  return DISHES.find((item) => item.id === id) || null;
}

function dishWaterMl(dish, grams) {
  const g = grams == null ? dish.grams : grams;
  return Math.round(dish.waterPer100 * g / 100);
}

function dishSodiumMg(dish, grams) {
  const g = grams == null ? dish.grams : grams;
  return Math.round(dish.sodiumPer100 * g / 100);
}

function dishSodiumExtra(dish) {
  const sodium = dishSodiumMg(dish);
  return sodium >= 400 ? sodium - 400 : 0;
}

function waterCohort() {
  const age = ageFromBirth();
  const male = state.sex === "male";
  const female = state.sex === "female";
  const pick = (m, f) => (male ? m : female ? f : Math.round((m + f) / 2));
  if (age != null && age < 9) return { total: 1600, label: "4–8 岁" };
  if (age != null && age < 14) return { total: pick(2100, 1900), label: "9–13 岁" };
  if (age != null && age < 18) return { total: pick(2500, 2000), label: "14–17 岁" };
  const sexText = male ? "男" : female ? "女" : "性别未知，取男女平均";
  return { total: pick(2500, 2000), label: age == null ? `成年，年龄未知，${sexText}` : `成年${sexText}` };
}

function waterPlan() {
  const cohort = waterCohort();
  const baseDrink = Math.round(cohort.total * 0.8);
  const meals = state.mealLogs.filter((item) => isToday(item.at));
  const foodWater = meals.reduce((sum, item) => sum + item.waterMl, 0);
  const sodiumExtra = meals.reduce((sum, item) => sum + item.sodiumExtra, 0);
  const sportMin = todaySessions().reduce((sum, item) => sum + (item.durationMin || 0), 0);
  const activityExtra = Math.round(sportMin * 8);
  const foodShare = cohort.total - baseDrink;
  const foodSurplus = Math.max(0, foodWater - foodShare);
  const suggestedDrink = Math.max(0, baseDrink + activityExtra + sodiumExtra - foodSurplus);
  const drunk = state.waterLogs.filter((item) => isToday(item.at)).reduce((sum, item) => sum + item.ml, 0);
  const goal = cohort.total + activityExtra + sodiumExtra;
  const completed = drunk + foodWater;
  const pct = goal > 0 ? Math.min(100, Math.round(completed / goal * 100)) : 0;
  return { cohort, baseDrink, foodWater, sodiumExtra, activityExtra, suggestedDrink, drunk, goal, completed, pct, sportMin };
}

function sportToday(sport) {
  return todaySessions().filter((session) => session.sport === sport);
}

function dashCard(title, body, onClick) {
  const btn = document.createElement("button");
  btn.type = "button";
  btn.className = "dash-card";
  btn.innerHTML = `<span>${title}</span>${body}`;
  if (onClick) btn.addEventListener("click", onClick);
  return btn;
}

function createActivityDayChannel() {
  const btn = document.createElement("button");
  btn.type = "button";
  btn.className = "card activity-day-channel";
  btn.innerHTML = `<span class="activity-day-icon" aria-hidden="true">↗</span><span class="activity-day-copy"><strong>连续活动</strong><span>目标、委托与游戏化陪伴</span></span><i>›</i>`;
  btn.setAttribute("aria-label", "打开连续活动游戏页面");
  btn.addEventListener("click", () => { window.location.href = "/activity-day/index.html"; });
  return btn;
}

function renderHome() {
  ensureWeightLog();
  const wrap = document.createElement("div");
  wrap.className = "stack dash";
  const bmi = bmiValue();
  const weight = state.weightUnknown || !state.weight ? "--" : Number(state.weight).toFixed(2);
  const logs = state.weightLogs;
  const change = logs.length >= 2 ? logs[logs.length - 1].kg - logs[logs.length - 2].kg : null;
  const runToday = sportToday("跑步");
  const rideToday = sportToday("骑行");
  const walkToday = sportToday("徒步");
  const runKm = runToday.reduce((sum, row) => sum + row.distanceKm, 0);
  const rideKm = rideToday.reduce((sum, row) => sum + row.distanceKm, 0);
  const walkKm = walkToday.reduce((sum, row) => sum + row.distanceKm, 0);
  const sportKcal = daySportKcal();
  const intake = dayIntake();
  const remain = remainBudget();
  const advice = calorieAdvice();
  const lastAt = state.updates.length ? formatSessionTime(state.updates[state.updates.length - 1].at) : "还没有更新记录";

  wrap.innerHTML = `
    ${state.demoNote ? `<p class="note demo-note">${state.demoNote}</p>` : ""}
    <div class="dash-top">
      <strong>我的档案</strong>
      <button type="button" class="textbtn" id="goHistory">历史记录</button>
    </div>
    <div class="dash-hero">
      <div>
        <p class="note">${lastAt}</p>
        <p class="hero-num">${weight}</p>
        <p class="note">${change == null ? "体重变化 --" : `体重变化 ${change > 0 ? "+" : ""}${change.toFixed(1)} 公斤`}</p>
        <p class="note">体脂率 --</p>
        <button type="button" class="textbtn" id="todayKcal">今日热量 ${remain == null ? "--" : remain >= 0 ? `还可 ${remain}` : `多了 ${Math.abs(remain)}`}</button>
        <p class="note calorie-advice">${advice.title}。${advice.text}</p>
      </div>
      <div class="body-figure">
        ${personFigureSvg()}
        <em>${bmi == null ? "BMI --" : `BMI ${bmi.toFixed(1)}`}</em>
      </div>
    </div>
  `;
  wrap.querySelector("#goHistory").addEventListener("click", () => { state.view = "history"; render(); });
  wrap.querySelector("#todayKcal").addEventListener("click", () => openDietDay());

  const heat = document.createElement("div");
  heat.className = "card";
  heat.innerHTML = `
    <div class="section-head"><h3>热量记录</h3><span class="note">摄入 ${intake || "--"}　消耗 ${dayConsume() == null ? "--" : dayConsume()}</span></div>
    <div class="heat-row">
      <button type="button" class="heat-item" data-meal="早餐"><i>早</i>早餐<br>${mealKcal("早餐") || "--"}</button>
      <button type="button" class="heat-item" data-meal="午餐"><i>午</i>午餐<br>${mealKcal("午餐") || "--"}</button>
      <button type="button" class="heat-item" data-meal="晚餐"><i>晚</i>晚餐<br>${mealKcal("晚餐") || "--"}</button>
      <button type="button" class="heat-item" data-meal="运动"><i>动</i>运动<br>${sportKcal ? Math.round(sportKcal) : "--"}</button>
    </div>
  `;
  heat.querySelectorAll(".heat-item").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (btn.getAttribute("data-meal") === "运动") openSportDay();
      else openDietDay(btn.getAttribute("data-meal"));
    });
  });
  wrap.appendChild(heat);
  wrap.appendChild(createActivityDayChannel());

  const grid = document.createElement("div");
  grid.className = "dash-grid";
  grid.append(
    dashCard("目标", goalWeightKg() == null ? `<strong>暂无数据</strong><p class="note">还没有设置目标</p>` : `<strong>${goalProgressPct() == null ? "--" : goalProgressPct() + "%"}</strong><p class="note">目标 ${goalWeightKg().toFixed(1)} 公斤 · 还差 ${goalRemainText()}</p>`, () => { state.view = "profile"; state.mePage = "archive"; state.homeTab = "goal"; render(); }),
    dashCard("体重趋势", `<strong>${weight}</strong><p class="note">${logs.length ? `${logs.length} 次记录` : "还没有趋势"}</p>`, () => { state.view = "profile"; state.mePage = "archive"; state.homeTab = "status"; state.reportTab = "metrics"; render(); }),
    dashCard("喝水", (() => {
      const plan = waterPlan();
      return `<div class="water-card-row"><div><strong>${plan.drunk} mL</strong><p class="note">建议 ${plan.suggestedDrink} mL</p></div><div class="water-ring" style="--p:${plan.pct}"><span>${plan.pct}%</span></div></div>`;
    })(), () => openRecord("water")),
    dashCard("跳绳", `<strong>0</strong><p class="note">尚未记录</p>`, () => openRecord("later")),
    dashCard("腰围", `<strong>暂无数据</strong><p class="note">围度未采集</p>`, () => { state.view = "profile"; state.mePage = "archive"; state.homeTab = "status"; render(); }),
    dashCard("健走", `<strong>${walkKm.toFixed(2)}</strong><p class="note">公里</p>`, () => startSportFromRecord("徒步")),
    dashCard("跑步", `<strong>${runKm.toFixed(2)}</strong><p class="note">${runToday.length} 次 · 公里</p>`, () => startSportFromRecord("跑步")),
    dashCard("骑行", `<strong>${rideKm.toFixed(2)}</strong><p class="note">${rideToday.length} 次 · 公里</p>`, () => startSportFromRecord("骑行")),
    dashCard("习惯", `<strong>尚未记录</strong><p class="note">先不发展</p>`, () => openRecord("later")),
    dashCard("轻断食", `<strong>尚未开启</strong><p class="note">先不发展</p>`, () => openRecord("later")),
    dashCard("生理期", `<strong>${state.sex === "female" ? "尚未记录" : "未开启"}</strong><p class="note">先不发展</p>`, () => openRecord("later")),
    dashCard("健康测评", `<strong>尚未测评</strong><p class="note">先不发展</p>`, () => openRecord("later")),
  );
  wrap.appendChild(grid);
  return wrap;
}

function refillQuestionnaire() {
  state.phase = "onboarding";
  state.step = 0;
  state.recordOpen = false;
  state.refillFromMe = true;
  render();
}

function accountName() {
  return state.demoNote ? "p002" : "用户";
}

function accountId() {
  return state.demoNote ? "12345678" : "--";
}

function safetyText(value) {
  if (value === "yes") return "是";
  if (value === "no") return "否";
  if (value === "unknown") return "不清楚";
  return "--";
}

function birthText() {
  if (state.birthUnknown) return "未知";
  if (!state.year || !state.month || !state.day) return "--";
  return `${state.year}-${String(state.month).padStart(2, "0")}-${String(state.day).padStart(2, "0")}`;
}

function renderAccountSettings() {
  const wrap = document.createElement("div");
  wrap.className = "stack";
  wrap.innerHTML = `
    <button type="button" class="textbtn" id="backHome">返回个人主页</button>
    <h2>账号设置</h2>
    <div class="profile-card">
      <div class="avatar"></div>
      <div>
        <strong>${accountName()}</strong>
        <p>ID:${accountId()}</p>
      </div>
    </div>
    <div class="card settings-list">
      <button type="button" class="settings-row" id="openProfileEdit"><span>个人资料</span><em>${sexLabel()}　${ageLabel()}</em></button>
      <div class="settings-row"><span>出生日期</span><em>${birthText()}</em></div>
      <div class="settings-row"><span>心血管疾病</span><em>${safetyText(state.cvd)}</em></div>
      <div class="settings-row"><span>影响心率药物</span><em>${safetyText(state.meds)}</em></div>
      <div class="settings-row"><span>身高</span><em>${heightText()}</em></div>
      <div class="settings-row"><span>体重</span><em>${weightText()}</em></div>
    </div>
    <p class="note">出生日期和安全筛查请用我的画像里的重新填问卷修改。</p>
  `;
  wrap.querySelector("#backHome").addEventListener("click", () => { state.homeTab = "status"; render(); });
  wrap.querySelector("#openProfileEdit").addEventListener("click", () => { state.homeTab = "edit"; render(); });
  wrap.appendChild(renderNotificationSettings());
  return wrap;
}

function renderProfileEdit() {
  const wrap = document.createElement("div");
  wrap.className = "stack";
  wrap.innerHTML = `
    <button type="button" class="textbtn" id="backMe">返回账号设置</button>
    <h2>个人资料</h2>
    <p class="note">这里改常用资料。出生日期和安全筛查请用重新填问卷。</p>
  `;
  wrap.querySelector("#backMe").addEventListener("click", () => { state.homeTab = "settings"; render(); });

  const sex = document.createElement("div");
  sex.className = "card";
  sex.innerHTML = "<p>性别</p>";
  const sexChoices = document.createElement("div");
  sexChoices.className = "choices";
  [["female", "女"], ["male", "男"], ["unknown", "不清楚"], ["undisclosed", "不愿透露"]].forEach(([id, label]) => {
    sexChoices.appendChild(chip(label, state.sex === id, () => { state.sex = id; render(); }));
  });
  sex.appendChild(sexChoices);
  wrap.appendChild(sex);

  const body = document.createElement("div");
  body.className = "card";
  body.innerHTML = `
    <label class="field">身高 cm<input id="editHeight" type="number" min="100" max="230" value="${state.heightUnknown ? "" : state.height}" /></label>
    <label class="field">体重 kg<input id="editWeight" type="number" min="30" max="200" step="0.1" value="${state.weightUnknown ? "" : state.weight}" /></label>
    <label class="field">理想体重 kg<input id="editGoal" type="number" min="30" max="200" step="0.1" value="${state.goalUnknown ? "" : state.goalWeight}" /></label>
    <label class="field">静息心率<input id="editRhr" type="number" min="35" max="120" value="${state.rhr || ""}" /></label>
  `;
  wrap.appendChild(body);

  const save = document.createElement("button");
  save.type = "button";
  save.className = "start-session";
  save.textContent = "保存";
  save.addEventListener("click", () => {
    const height = Number(wrap.querySelector("#editHeight").value);
    const weight = Number(wrap.querySelector("#editWeight").value);
    const goal = Number(wrap.querySelector("#editGoal").value);
    const rhr = Number(wrap.querySelector("#editRhr").value);
    if (height >= 100 && height <= 230) {
      state.height = String(height);
      state.heightUnknown = false;
    }
    if (weight >= 30 && weight <= 200) {
      state.weight = String(weight);
      state.weightUnknown = false;
      ensureWeightLog();
    }
    if (goal >= 30 && goal <= 200) {
      state.goalWeight = String(goal);
      state.goalUnknown = false;
      state.goalTouched = true;
    }
    if (rhr >= 35 && rhr <= 120) {
      state.rhr = String(rhr);
      state.rhrMode = "type";
      state.rhrSource = "edit";
    }
    state.homeTab = "settings";
    render();
  });
  wrap.appendChild(save);
  return wrap;
}

function reportBmiLabel(bmi) {
  if (bmi == null) return "待补充";
  if (bmi < 18.5) return "偏瘦";
  if (bmi < 24) return "标准";
  if (bmi < 28) return "偏胖";
  return "太胖";
}

function obesityDegree() {
  const kg = currentWeightKg();
  if (kg == null || state.heightUnknown || !state.height) return null;
  const heightM = Number(state.height) / 100;
  if (!(heightM > 0)) return null;
  const standard = 22 * heightM * heightM;
  return ((kg - standard) / standard) * 100;
}

function obesityLabel(value) {
  if (value == null) return "待补充";
  if (value < -10) return "偏瘦";
  if (value <= 10) return "标准";
  if (value <= 20) return "偏胖";
  return "太胖";
}

function bmiBarPos(bmi) {
  if (bmi == null) return 0;
  if (bmi < 18.5) return Math.max(2, (bmi / 18.5) * 25);
  if (bmi < 24) return 25 + ((bmi - 18.5) / 5.5) * 25;
  if (bmi < 28) return 50 + ((bmi - 24) / 4) * 25;
  return Math.min(98, 75 + ((bmi - 28) / 8) * 25);
}

function statusTone(status) {
  if (!status || status === "未采集" || status === "待补充") return "miss";
  if (["偏高", "偏胖", "太胖", "未达标", "肥胖", "超重"].includes(status)) return "high";
  if (["偏低", "不足", "偏瘦"].includes(status)) return "low";
  return "ok";
}

function metricIcon(name) {
  const icons = {
    BMI: "M4 12h16M8 8v8M16 8v8",
    肥胖度: "M12 4a8 8 0 1 0 0 16 8 8 0 0 0 0-16zm0 4v4l3 2",
    体脂率: "M7 14c0-4 2.5-7 5-7s5 3 5 7-2.5 6-5 6-5-2-5-6z",
    脂肪重量: "M6 16c2-6 10-6 12 0M8 10h8",
    骨骼肌率: "M8 6v12M16 6v12M8 12h8",
    骨骼肌重量: "M7 8h10v8H7z",
    肌肉率: "M6 16c3-8 9-8 12 0",
    肌肉重量: "M5 14h14v4H5z",
    骨量: "M9 5h6v4l-2 2 2 2v6H9v-6l2-2-2-2z",
    基础代谢: "M12 4c3 4 5 6 5 9a5 5 0 1 1-10 0c0-3 2-5 5-9z",
    去脂体重: "M6 18V8l6-4 6 4v10",
    蛋白质: "M8 7h8v10H8z",
    水分率: "M12 4c4 5 6 8 6 11a6 6 0 1 1-12 0c0-3 2-6 6-11z",
    水含量: "M12 5c3.5 4.5 5 7 5 9.5A5 5 0 1 1 7 14.5C7 12 8.5 9.5 12 5z",
    内脏脂肪: "M12 5a7 7 0 1 0 0 14 7 7 0 0 0 0-14z",
    身体年龄: "M12 6v6l4 2M12 4a8 8 0 1 0 0 16 8 8 0 0 0 0-16z",
    身高: "M12 4v16M8 8h8M8 16h8",
    实际年龄: "M8 7h8v10H8zM8 11h8",
  };
  return `<svg class="metric-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="${icons[name] || "M6 12h12"}" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
}

function reportMetric(name, value, unit, status, delta) {
  const miss = value == null || value === "" || value === "--";
  const label = miss ? "未采集" : (status || "");
  const showStatus = name !== "身高" && name !== "实际年龄";
  return `<div class="report-metric">
    <div class="report-metric-head">
      <span>${metricIcon(name)}${name}</span>
      ${showStatus ? `<em class="${statusTone(label)}">${label}</em>` : ""}
    </div>
    <strong>${miss ? "--" : value}${!miss && unit ? `<small>${unit}</small>` : ""}</strong>
    <p class="metric-delta">${delta || "比上次 --"}</p>
  </div>`;
}

function bmiWeightRange() {
  if (state.heightUnknown || !state.height) return null;
  const heightM = Number(state.height) / 100;
  if (!(heightM > 0)) return null;
  return {
    lo: Math.round(18.5 * heightM * heightM * 10) / 10,
    hi: Math.round(23.9 * heightM * heightM * 10) / 10,
  };
}

function weightDeltaText() {
  const logs = state.weightLogs;
  if (logs.length < 2) return "比上次 --";
  const delta = logs[logs.length - 1].kg - logs[logs.length - 2].kg;
  return `比上次 ${delta > 0 ? "+" : ""}${delta.toFixed(1)} 公斤`;
}

function analysisValue(label, value, unit) {
  const miss = value == null || value === "" || value === "--";
  return `<div class="analysis-stat">
    <span>${label}</span>
    <strong>${miss ? "--" : value}${!miss && unit ? `<small>${unit}</small>` : ""}</strong>
    <em class="${miss ? "miss" : ""}">${miss ? "未采集" : "已记录"}</em>
  </div>`;
}

function analysisBar(label, value, unit, pos) {
  const miss = value == null || value === "" || value === "--";
  const left = miss || pos == null ? 50 : pos;
  return `<div class="analysis-bar">
    <div class="analysis-bar-head"><span>${label}</span><strong>${miss ? "--" : `${value}${unit || ""}`}</strong></div>
    <div class="status-scale">
      <i class="${miss ? "off" : ""}" style="left:${left}%"></i>
    </div>
    <div class="status-scale-labels"><span>偏低</span><span>标准</span><span>偏高</span></div>
  </div>`;
}

function emptyTrendChart(title) {
  return `<div class="analysis-chart">
    <p>${title}</p>
    <svg class="chart" viewBox="0 0 320 120" aria-hidden="true">
      <line x1="16" y1="96" x2="304" y2="96" stroke="#e3e8ef" />
      <line x1="16" y1="64" x2="304" y2="64" stroke="#eef1f5" />
      <line x1="16" y1="32" x2="304" y2="32" stroke="#eef1f5" />
      <text x="160" y="70" text-anchor="middle" fill="#6d7785" font-size="13">暂无趋势</text>
    </svg>
  </div>`;
}

function sparkChart(title, values) {
  if (!values.length) return emptyTrendChart(title);
  const width = 320;
  const height = 120;
  const min = Math.min(...values);
  const max = Math.max(...values);
  const span = max - min || 1;
  const points = values.map((value, index) => {
    const x = 16 + (values.length === 1 ? 144 : (index * 288) / (values.length - 1));
    const y = 96 - ((value - min) / span) * 64;
    return `${x},${y}`;
  }).join(" ");
  return `<div class="analysis-chart">
    <p>${title}</p>
    <svg class="chart" viewBox="0 0 ${width} ${height}" aria-hidden="true">
      <line x1="16" y1="96" x2="304" y2="96" stroke="#e3e8ef" />
      <polyline fill="none" stroke="#2f6fed" stroke-width="2.5" points="${points}" />
    </svg>
  </div>`;
}

function personFigureSvg() {
  return `<svg class="person-figure" viewBox="0 0 80 150" aria-hidden="true">
    <circle cx="40" cy="18" r="12" fill="#c5d5ea"/>
    <path d="M24 38c0-6 7-10 16-10s16 4 16 10v28c0 6-4 10-8 12v42c0 6-4 10-8 10s-8-4-8-10V78c-4-2-8-6-8-12z" fill="#d5e2f2"/>
    <path d="M18 46c-6 4-8 16-6 28 1 6 6 8 8 4l4-22z" fill="#e4edf7"/>
    <path d="M62 46c6 4 8 16 6 28-1 6-6 8-8 4l-4-22z" fill="#e4edf7"/>
  </svg>`;
}

function bodyMapSvg(kind) {
  const figure = `
    <circle cx="120" cy="34" r="14" fill="#c5d5ea" />
    <rect x="102" y="52" width="36" height="62" rx="14" fill="#d5e2f2" />
    <rect x="74" y="58" width="24" height="50" rx="11" fill="#e4edf7" />
    <rect x="142" y="58" width="24" height="50" rx="11" fill="#e4edf7" />
    <rect x="104" y="116" width="14" height="64" rx="7" fill="#d5e2f2" />
    <rect x="122" y="116" width="14" height="64" rx="7" fill="#d5e2f2" />
  `;
  if (kind === "shape") {
    return `<svg class="body-map" viewBox="0 0 240 210" aria-hidden="true">
      ${figure}
      <text x="8" y="28">体型 --</text>
      <text x="176" y="28">体重 --</text>
      <text x="8" y="78">体脂率 --</text>
      <text x="168" y="78">脂肪重量 --</text>
      <text x="8" y="128">肌肉重量 --</text>
      <text x="160" y="128">骨骼肌重量 --</text>
      <text x="8" y="188">基础代谢 --</text>
      <text x="168" y="188">身体年龄 --</text>
    </svg>`;
  }
  if (kind === "fat" || kind === "muscle") {
    const word = kind === "fat" ? "脂肪" : "肌肉";
    return `<svg class="body-map" viewBox="0 0 240 210" aria-hidden="true">
      ${figure}
      <text x="8" y="70">左上肢 --</text>
      <text x="168" y="70">右上肢 --</text>
      <text x="96" y="108">躯干 --</text>
      <text x="8" y="168">左下肢 --</text>
      <text x="168" y="168">右下肢 --</text>
      <text x="96" y="200">${word} --</text>
    </svg>`;
  }
  return `<svg class="body-map" viewBox="0 0 240 210" aria-hidden="true">
    ${figure}
    <text x="8" y="70">左上肢 --</text>
    <text x="168" y="70">右上肢 --</text>
    <text x="96" y="108">躯干 --</text>
    <text x="8" y="168">左下肢 --</text>
    <text x="168" y="168">右下肢 --</text>
  </svg>`;
}

function twinCoverage() {
  const items = [
    ["性别", Boolean(state.sex)],
    ["年龄", ageFromBirth() != null || state.birthUnknown],
    ["身高", Boolean(state.height) && !state.heightUnknown],
    ["体重", currentWeightKg() != null],
    ["运动记录", state.sessions.length > 0],
    ["静息心率", rhrNumber() != null],
    ["体脂", false],
    ["睡眠", false],
    ["HRV", false],
  ];
  const known = items.filter((item) => item[1]).length;
  return { items, known, total: items.length, pct: Math.round((known / items.length) * 100) };
}

function renderTwinHomeModules() {
  const wrap = document.createElement("div");
  wrap.className = "stack";
  const runStats = historyStats("跑步");
  const fullStats = historyStats("公路全马");
  const recentRuns = sportSessions("跑步").slice(-12).map((session) => session.distanceKm);
  const runZone = sportReference("跑步");
  const coverage = twinCoverage();
  wrap.innerHTML = `
    <div class="card analysis-card twin-card">
      <h3>个人映射</h3>
      <p class="note">画像看的是这个人已经接入了哪些层。没有采到的层保持空白。</p>
      <div class="twin-map">
        <div>
          <span>已接入</span>
          <strong>${coverage.known}/${coverage.total}</strong>
          <p class="note">完整度 ${coverage.pct}%</p>
        </div>
        <em>映射</em>
        <div>
          <span>还缺</span>
          <strong>${coverage.total - coverage.known} 层</strong>
          <p class="note">体脂、睡眠、HRV 未采集时保持空白</p>
        </div>
      </div>
      <div class="coverage-bar"><i style="width:${coverage.pct}%"></i></div>
      <div class="twin-layers">
        ${coverage.items.map(([name, ok]) => `<span class="${ok ? "on" : ""}">${name}${ok ? " 已接入" : " --"}</span>`).join("")}
      </div>
    </div>
    <div class="card analysis-card twin-card">
      <h3>个体校准</h3>
      <div class="analysis-stats">
        ${analysisValue("跑步场次", runStats.n ? String(runStats.n) : "--", "场")}
        ${analysisValue("平均心率", runStats.hr == null ? "--" : String(Math.round(runStats.hr)), "bpm")}
        ${analysisValue("公路全马", fullStats.n ? String(fullStats.n) : "--", "场")}
        ${analysisValue("初期参考", runZone.zone, "")}
      </div>
      ${sparkChart("近 12 场跑步距离", recentRuns)}
      <p class="analysis-copy">${runStats.n ? `已有 ${runStats.n} 场跑步记录，平均心率 ${runStats.hr == null ? "--" : Math.round(runStats.hr)} bpm。` : "还没有跑步记录，先用问卷给出的初期心率参考。"}公路全马和越野分开统计。没有同距离比赛成绩时，不预估完赛时间。静息心率 ${rhrNumber() || "--"}。</p>
    </div>
  `;
  return wrap;
}

function compositionRow(name, color) {
  return `<div class="comp-row">
    <div class="comp-head"><span><i style="background:${color}"></i>${name}</span><em>未采集</em></div>
    <div class="comp-track"><b>--</b></div>
  </div>`;
}

function controlBarPos(current, ideal) {
  if (current == null || ideal == null || !(ideal > 0)) return null;
  const halfSpan = Math.max(ideal * 0.25, 8);
  return Math.max(4, Math.min(100, 50 + ((current - ideal) / halfSpan) * 50));
}

function controlRow(icon, name, value, note, current, ideal) {
  const pos = controlBarPos(current, ideal);
  return `<div class="control-row">
    <div class="control-icon">${icon}</div>
    <div class="control-main">
      <div class="control-head"><strong>${name} <small>公斤</small></strong><em>${value}</em></div>
      <div class="control-track">${pos == null ? "" : `<b style="width:${pos}%"></b>`}<i style="left:50%"></i></div>
      ${note ? `<p class="ideal-pill">${note}</p>` : ""}
    </div>
  </div>`;
}

function peerPair(label, mine, unit) {
  const miss = mine == null || mine === "" || mine === "--";
  return `<div class="peer-col">
    <div class="peer-bars">
      <div class="peer-bar mine" style="height:${miss ? 28 : 78}%"><span>${miss ? "--" : mine}</span></div>
      <div class="peer-bar avg" style="height:28%"><span>--</span></div>
    </div>
    <strong>${label}</strong>
    <p class="note">${unit}</p>
  </div>`;
}

function riskRow(name) {
  return `<div class="risk-row">
    <div class="risk-head"><span>${name}</span><em>未评估</em></div>
    <div class="risk-track">${"<i></i>".repeat(7)}</div>
  </div>`;
}

function bodyTypeGrid() {
  return `<div class="type-grid-wrap">
    <div class="type-bmi"><span>24.0</span><span>18.5</span><span>BMI</span></div>
    <div>
      <div class="type-grid">
        <div class="type-cell" style="grid-column:1/3;grid-row:1">运动员体型</div>
        <div class="type-cell" style="grid-column:3;grid-row:1">肌肉型肥胖</div>
        <div class="type-cell" style="grid-column:4;grid-row:1">肥胖</div>
        <div class="type-cell" style="grid-column:1/3;grid-row:2">肌肉型</div>
        <div class="type-cell" style="grid-column:3;grid-row:2/4">健康型</div>
        <div class="type-cell" style="grid-column:4;grid-row:2">偏胖</div>
        <div class="type-cell" style="grid-column:1;grid-row:3">苗条肌肉型</div>
        <div class="type-cell" style="grid-column:2;grid-row:3">苗条</div>
        <div class="type-cell" style="grid-column:4;grid-row:3">隐形肥胖</div>
        <div class="type-cell" style="grid-column:1;grid-row:4">消瘦</div>
        <div class="type-cell" style="grid-column:2/5;grid-row:4">偏瘦型</div>
      </div>
      <div class="type-fat"><span>体脂率</span><span>21%</span><span>28%</span></div>
    </div>
  </div>`;
}

function analysisReadText(weight, bmi) {
  const goal = goalWeightKg();
  const parts = [];
  if (weight == null) parts.push("体重还没有采集。");
  else parts.push(`当前体重 ${weight.toFixed(1)} 公斤。`);
  if (bmi == null) parts.push("BMI 还算不出来。");
  else parts.push(`BMI ${bmi.toFixed(1)}，属于${reportBmiLabel(bmi)}。`);
  if (goal != null && weight != null) {
    const delta = goal - weight;
    if (Math.abs(delta) < 0.05) parts.push(`理想体重 ${goal.toFixed(1)} 公斤，当前已经达到。`);
    else parts.push(`理想体重 ${goal.toFixed(1)} 公斤，还差 ${Math.abs(delta).toFixed(1)} 公斤。`);
  }
  parts.push("水分、脂肪、蛋白质、骨量和体脂率还没有采集，体型格子先不落点。");
  parts.push("同龄均值和疾病风险也还没有评估。这些内容只作参考，不作为诊断依据。");
  return parts.join("");
}

function renderWeightControl() {
  const wrap = document.createElement("div");
  wrap.className = "card analysis-card";
  const weight = currentWeightKg();
  const goal = goalWeightKg();
  const weightDelta = weight != null && goal != null ? goal - weight : null;
  const weightDeltaTextValue = weightDelta == null ? "--" : `${weightDelta > 0 ? "+" : ""}${weightDelta.toFixed(1)}`;
  wrap.innerHTML = `
    <h3>体重控制建议</h3>
    ${controlRow("⚖", "体重", weightDeltaTextValue, goal == null ? "理想体重 --" : `理想体重：${goal.toFixed(1)} 公斤`, weight, goal)}
    <p class="analysis-copy">${weight == null || goal == null ? "体重或理想体重还没有确定。" : Math.abs(weightDelta) < 0.05 ? `当前体重已经达到理想体重 ${goal.toFixed(1)} 公斤。` : `达到理想体重还需${weightDelta < 0 ? "减重" : "增重"}${Math.abs(weightDelta).toFixed(1)}公斤。`}建议结合饮食和已有运动记录来调整。肌肉和脂肪还没有采集，这两项目标先空着。</p>
    ${controlRow("💪", "肌肉", "--", "", null, null)}
    ${controlRow("◉", "脂肪", "--", "", null, null)}
  `;
  return wrap;
}

function renderReportAnalysis(weight, bmi, range, age, bar) {
  const wrap = document.createElement("div");
  wrap.className = "stack";
  wrap.innerHTML = `
    <div class="card analysis-card">
      <h3>身体成分分析</h3>
      <div class="comp-layout">
        <div class="comp-figure">${personFigureSvg()}</div>
        <div class="comp-main">
          <p class="comp-weight">${weight == null ? "--" : weight.toFixed(2)}</p>
          <p class="note">体重(公斤)=水分+脂肪+蛋白质+骨量</p>
          ${compositionRow("水分", "#7eb6ea")}
          ${compositionRow("脂肪", "#7aa2e3")}
          ${compositionRow("蛋白质", "#8eb6ea")}
          ${compositionRow("骨量", "#9bb8e0")}
          <div class="comp-legend"><span></span><span>标准区间</span><span></span></div>
        </div>
      </div>
      <p class="analysis-copy">水分、脂肪、蛋白质和骨量还没有采集。现在只能确定整体体重。</p>
    </div>
    <div class="card analysis-card">
      <h3>体型分析</h3>
      ${bodyTypeGrid()}
      <p class="type-result">你的体型：<strong>--</strong></p>
      <p class="analysis-copy">体型格子要同时看 BMI 和体脂率。${bmi == null ? "BMI 还算不出来。" : `当前 BMI ${bmi.toFixed(1)}。`}体脂率还没有采集，所以先不落点，也不判断体型。</p>
    </div>
    <div class="card analysis-card">
      <div class="peer-head">
        <h3>和同龄人对比</h3>
        <p class="peer-legend"><span class="mine"></span>我的<span class="avg"></span>均值</p>
      </div>
      <div class="peer-grid">
        ${peerPair("BMI", bmi == null ? "--" : bmi.toFixed(1), "")}
        ${peerPair("体脂率", "--", "%")}
        ${peerPair("内脏脂肪", "--", "级")}
      </div>
      <p class="note" style="text-align:center">同龄均值还没有接入，均值柱保持空白。</p>
    </div>
    <div class="card analysis-card">
      <h3>疾病风险评估</h3>
      ${riskRow("高血压")}
      ${riskRow("糖尿病")}
      ${riskRow("高血脂")}
      ${riskRow("脂肪肝")}
      <p class="note" style="text-align:center">以上内容仅供参考，不作为诊断依据。血压、血糖、血脂和肝脏相关数据还没有采集。</p>
    </div>
  `;
  return wrap;
}

function renderMeReport() {
  const wrap = document.createElement("div");
  wrap.className = "stack report-page";
  const bmi = bmiValue();
  const weight = currentWeightKg();
  const range = bmiWeightRange();
  const age = ageFromBirth();
  const bar = bmiBarPos(bmi);
  const obesity = obesityDegree();
  wrap.innerHTML = `
    <div class="report-hero">
      <div>
        <p class="report-lead">超过了 -- 的同龄人</p>
        <p class="note">综合得分需要体脂等体测数据。身高、体重和 BMI 可以先看，其余指标未采集时保持空白。</p>
      </div>
      <div class="report-score">
        <div class="score-ring"><span>--</span><small>综合得分</small></div>
      </div>
    </div>
    <div class="seg report-tabs">
      <button type="button" class="${state.reportTab === "metrics" ? "on" : ""}" id="tabMetrics">身体指标</button>
      <button type="button" class="${state.reportTab === "analysis" ? "on" : ""}" id="tabAnalysis">报告分析</button>
    </div>
  `;
  wrap.querySelector("#tabMetrics").addEventListener("click", () => { state.reportTab = "metrics"; render(); });
  wrap.querySelector("#tabAnalysis").addEventListener("click", () => { state.reportTab = "analysis"; render(); });

  if (state.reportTab === "analysis") {
    wrap.appendChild(renderReportAnalysis(weight, bmi, range, age, bar));
    return wrap;
  }

  const summary = document.createElement("div");
  summary.className = "card report-summary";
  const lastLog = state.weightLogs.length ? state.weightLogs[state.weightLogs.length - 1] : null;
  const lastStamp = lastLog && lastLog.at ? formatSessionTime(lastLog.at).slice(5, 16) : "";
  summary.innerHTML = `
    <div class="report-weight-row">
      <div>
        <p class="note">当前体重(公斤)</p>
        <p class="report-weight">${weight == null ? "--" : weight.toFixed(2)}</p>
        <p class="note">${range ? `标准 ${range.lo.toFixed(1)}–${range.hi.toFixed(1)}` : "标准范围 --"}</p>
        <p class="note">${lastStamp ? `记录 ${lastStamp}` : "还没有上次记录"}</p>
        <p class="metric-delta down">${weightDeltaText()}</p>
        <p class="metric-delta up">比去年 --</p>
      </div>
      <button type="button" class="body-figure body-figure-btn" id="openAvatar" aria-label="打开AI虚拟形象">
        ${personFigureSvg()}
        <em class="${statusTone(bmi == null ? "" : reportBmiLabel(bmi))}">${bmi == null ? "BMI --" : reportBmiLabel(bmi)}</em>
        <span class="figure-hint">虚拟形象</span>
      </button>
    </div>
    <div class="bmi-scale-wrap">
      <div class="bmi-ticks"><span>18.5</span><span>24.0</span><span>28.0</span></div>
      <div class="bmi-scale">
        <i style="left:${bar}%"></i>
      </div>
      <div class="bmi-scale-labels"><span>偏瘦</span><span>标准</span><span>偏胖</span><span>太胖</span></div>
    </div>
    <p class="analysis-copy">${bmi == null ? "身高或体重未知，先不判断体型。" : `当前 BMI ${bmi.toFixed(1)}，属于${reportBmiLabel(bmi)}。`}体脂还没有采集，体型判断先空着。建议保持已有运动记录，并在方便时补测体脂和静息心率。</p>
    <button type="button" class="status-add" id="addStatus">点击可添加状态</button>
  `;
  wrap.appendChild(summary);
  summary.querySelector("#addStatus").addEventListener("click", () => openRecord("weight"));
  summary.querySelector("#openAvatar").addEventListener("click", () => {
    state.homeTab = "avatar";
    render();
  });

  const grid = document.createElement("div");
  grid.className = "report-grid";
  grid.innerHTML = [
    reportMetric("BMI", bmi == null ? "--" : bmi.toFixed(1), "", reportBmiLabel(bmi), bmi == null ? "比上次 --" : "比上次 --"),
    reportMetric("肥胖度", obesity == null ? "--" : obesity.toFixed(1), "%", obesityLabel(obesity)),
    reportMetric("体脂率", "--", "%"),
    reportMetric("脂肪重量", "--", "公斤"),
    reportMetric("骨骼肌率", "--", "%"),
    reportMetric("骨骼肌重量", "--", "公斤"),
    reportMetric("肌肉率", "--", "%"),
    reportMetric("肌肉重量", "--", "公斤"),
    reportMetric("骨量", "--", "公斤"),
    reportMetric("基础代谢", "--", "大卡"),
    reportMetric("去脂体重", "--", "公斤"),
    reportMetric("蛋白质", "--", "%"),
    reportMetric("水分率", "--", "%"),
    reportMetric("水含量", "--", "公斤"),
    reportMetric("内脏脂肪", "--", ""),
    reportMetric("身体年龄", "--", "岁"),
    reportMetric("身高", state.heightUnknown || !state.height ? "--" : state.height, "cm"),
    reportMetric("实际年龄", age == null ? "--" : String(age), "岁"),
  ].join("");
  wrap.appendChild(grid);
  return wrap;
}

function avatarParts() {
  return ["头", "左上臂", "左前臂", "左手", "右上臂", "右前臂", "右手", "胸", "腹", "左大腿", "左小腿", "左脚", "右大腿", "右小腿", "右脚"];
}

function avatarGroup(name) {
  if (["左上臂", "左前臂", "左手"].includes(name)) return "左上肢";
  if (["右上臂", "右前臂", "右手"].includes(name)) return "右上肢";
  if (["胸", "腹"].includes(name)) return "躯干";
  if (["左大腿", "左小腿", "左脚"].includes(name)) return "左下肢";
  if (["右大腿", "右小腿", "右脚"].includes(name)) return "右下肢";
  if (name === "头") return "头颈";
  return name;
}

function avatarDimLabel(name) {
  return {
    头: "头围",
    胸: "胸围",
    腹: "腰围",
    左上臂: "上臂围",
    右上臂: "上臂围",
    左前臂: "前臂围",
    右前臂: "前臂围",
    左手: "掌围",
    右手: "掌围",
    左大腿: "大腿围",
    右大腿: "大腿围",
    左小腿: "小腿围",
    右小腿: "小腿围",
    左脚: "足长",
    右脚: "足长",
  }[name] || "围度";
}

function avatarDetailHtml(name) {
  if (name === "底座" || name === "支架") {
    return `
      <h3>${name}</h3>
      <p class="note">这是模型的${name}，没有身体指标。</p>
    `;
  }
  const dim = avatarDimLabel(name);
  return `
    <h3>${name}</h3>
    <p class="note">所属 ${avatarGroup(name)}。点模型上的部位，这里显示该部位的数值。没有扫描时保持空白。</p>
    <div class="segment-detail-grid">
      <div><span>肌肉重量</span><strong>--</strong><em>公斤</em></div>
      <div><span>脂肪重量</span><strong>--</strong><em>公斤</em></div>
      <div><span>肌肉率</span><strong>--</strong><em>%</em></div>
      <div><span>脂肪率</span><strong>--</strong><em>%</em></div>
      <div><span>${dim}</span><strong>--</strong><em>cm</em></div>
      <div><span>采集状态</span><strong>未采集</strong><em></em></div>
    </div>
  `;
}

function selectAvatarSegment(name) {
  state.avatarSegment = name;
  if (window.AvatarScene) window.AvatarScene.highlight(name);
  const detail = document.getElementById("segmentDetail");
  if (detail) detail.innerHTML = avatarDetailHtml(name);
  const current = document.getElementById("avatarCurrent");
  if (current) current.textContent = name;
  document.querySelectorAll("[data-segment]").forEach((el) => {
    el.classList.toggle("on", el.getAttribute("data-segment") === name);
  });
}

function renderAvatarPage() {
  const wrap = document.createElement("div");
  wrap.className = "stack avatar-page";
  const selected = state.avatarSegment || "胸";
  wrap.innerHTML = `
    <button type="button" class="textbtn" id="backMetrics">返回身体指标</button>
    <h2>AI虚拟形象</h2>
    <p class="note">一体机可扫描后写入。当前还没有扫描结果，3D 人体模型可以转动和点选部位，节段数值保持空白。</p>
    <div class="card avatar-card">
      <div class="avatar-stage" id="avatarStage"></div>
      <p class="note avatar-drag-note">拖动模型可以转动。直接点头、手臂、手、胸、腹、腿或脚，下面会显示该部位。</p>
      <div class="quiz-summary">
        <div><span>身高</span><strong>${heightText()}</strong></div>
        <div><span>体重</span><strong>${weightText()}</strong></div>
        <div><span>扫描状态</span><strong>未扫描</strong></div>
        <div><span>当前部位</span><strong id="avatarCurrent">${selected}</strong></div>
      </div>
      <button type="button" class="ghost" id="scanAvatar">一体机扫描</button>
      <p class="note" id="scanNote">一体机尚未接入。接入后，扫描结果会写到这个形象和下面的部位数值。</p>
    </div>
    <div class="card" id="segmentDetail">${avatarDetailHtml(selected)}</div>
    <div class="card">
      <h3>部位列表</h3>
      <p class="note">头、上臂、前臂、手、胸、腹、大腿、小腿、脚分开看。没有扫描数据时，不判断哪一侧偏高或偏低。</p>
      <div class="segment-list">
        ${avatarParts().map((name) => `
          <button type="button" class="segment-row ${selected === name ? "on" : ""}" data-segment="${name}">
            <strong>${name}</strong>
            <span>肌肉 --</span>
            <span>脂肪 --</span>
            <em>未采集</em>
          </button>
        `).join("")}
      </div>
      <div class="segment-compare">
        <div><span>上肢左右差</span><strong>--</strong></div>
        <div><span>下肢左右差</span><strong>--</strong></div>
        <div><span>躯干占比</span><strong>--</strong></div>
      </div>
    </div>
  `;
  wrap.querySelector("#backMetrics").addEventListener("click", () => {
    state.homeTab = "status";
    state.reportTab = "metrics";
    render();
  });
  wrap.querySelector("#scanAvatar").addEventListener("click", () => {
    wrap.querySelector("#scanNote").textContent = "一体机还没有接入，这次不能扫描，也不会写入节段数据。";
  });
  wrap.querySelectorAll("[data-segment]").forEach((el) => {
    el.addEventListener("click", () => selectAvatarSegment(el.getAttribute("data-segment")));
  });
  requestAnimationFrame(() => {
    if (!window.AvatarScene) return;
    window.AvatarScene.mount(wrap.querySelector("#avatarStage"), {
      yaw: state.avatarYaw,
      pitch: state.avatarPitch,
      segment: selected,
      onSelect: selectAvatarSegment,
      onRotate: (yaw, pitch) => {
        state.avatarYaw = yaw;
        state.avatarPitch = pitch;
      },
    });
  });
  return wrap;
}

function renderCircCard() {
  const circ = document.createElement("div");
  circ.className = "card";
  circ.innerHTML = `
    <div class="section-head">
      <h3>身体围度</h3>
      <button type="button" class="plus-mini" id="addCirc">+</button>
    </div>
    <div class="circ-grid">
      <div class="body-card"><span>腰围</span><strong>-- cm</strong><em class="miss">未采集</em></div>
      <div class="body-card"><span>臀围</span><strong>-- cm</strong><em class="miss">未采集</em></div>
    </div>
  `;
  circ.querySelector("#addCirc").addEventListener("click", () => openRecord("later"));
  return circ;
}

function historyDate() {
  return state.historyAnchor ? parseYmd(state.historyAnchor) : localToday();
}

function setHistoryDate(date) {
  state.historyAnchor = ymd(date);
}

function shiftHistory(dir) {
  const date = historyDate();
  const period = state.sumPeriod || "day";
  if (period === "week") setHistoryDate(addDays(date, dir * 7));
  else if (period === "month") setHistoryDate(new Date(date.getFullYear(), date.getMonth() + dir, 1));
  else if (period === "quarter") setHistoryDate(new Date(date.getFullYear(), date.getMonth() + dir * 3, 1));
  else if (period === "year") setHistoryDate(new Date(date.getFullYear() + dir, date.getMonth(), 1));
  else setHistoryDate(addDays(date, dir));
}

function historyPeriodLabel(period, date) {
  if (period === "week") {
    const start = weekStartSunday(date);
    const end = addDays(start, 6);
    return `${start.getMonth() + 1}月${start.getDate()}日–${end.getMonth() + 1}月${end.getDate()}日`;
  }
  if (period === "month") return `${date.getFullYear()}年${date.getMonth() + 1}月`;
  if (period === "quarter") return `${date.getFullYear()}年第${Math.floor(date.getMonth() / 3) + 1}季度`;
  if (period === "year") return `${date.getFullYear()}年`;
  return `${date.getFullYear()}年${dayTitleText(date)}`;
}

function rangeStats(start, end) {
  const meals = state.mealLogs.filter((item) => inRange(item.at, start, end));
  const sessions = state.sessions.filter((session) => inRange(session.endedAt, start, end));
  const intake = meals.reduce((sum, item) => sum + (item.kcal || 0), 0);
  const sport = sessions.reduce((sum, item) => sum + (sessionKcal(item) || 0), 0);
  return { meals, sessions, intake, sport };
}

function metricText(has, value) {
  return has ? Math.round(value) : "--";
}

function hourBand(hour) {
  if (hour >= 5 && hour < 11) return "早";
  if (hour >= 11 && hour < 17) return "中";
  return "晚";
}

function monthWeekRanges(year, month) {
  const monthStart = new Date(year, month - 1, 1);
  const monthEnd = new Date(year, month, 1);
  let cursor = weekStartSunday(monthStart);
  const weeks = [];
  while (cursor < monthEnd) {
    const weekEnd = addDays(cursor, 7);
    const start = cursor < monthStart ? monthStart : new Date(cursor);
    const end = weekEnd > monthEnd ? monthEnd : weekEnd;
    const last = addDays(end, -1);
    weeks.push({
      start,
      end,
      label: `${start.getMonth() + 1}/${start.getDate()}–${last.getMonth() + 1}/${last.getDate()}`,
      drill: ymd(start),
      drillPeriod: "week",
    });
    cursor = weekEnd;
  }
  return weeks;
}

function historyBreakdown(period, date) {
  if (period === "day") {
    const start = new Date(date.getFullYear(), date.getMonth(), date.getDate());
    const groups = { 早: [], 中: [], 晚: [] };
    const hours = [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 0, 1, 2, 3, 4];
    hours.forEach((hour) => {
      const hourStart = new Date(start);
      hourStart.setHours(hour, 0, 0, 0);
      const hourEnd = new Date(hourStart);
      hourEnd.setHours(hour + 1, 0, 0, 0);
      const stats = rangeStats(hourStart, hourEnd);
      groups[hourBand(hour)].push({
        label: `${hour}时`,
        intake: metricText(stats.meals.length, stats.intake),
        sport: metricText(stats.sessions.length, stats.sport),
      });
    });
    return ["早", "中", "晚"].map((name) => ({ title: name === "早" ? "早上" : name === "中" ? "中午" : "晚上", rows: groups[name] }));
  }
  if (period === "week") {
    const start = weekStartSunday(date);
    return [{
      title: "每日",
      rows: Array.from({ length: 7 }, (_, i) => {
        const day = addDays(start, i);
        const stats = rangeStats(day, addDays(day, 1));
        return {
          label: `${["日", "一", "二", "三", "四", "五", "六"][day.getDay()]} ${day.getMonth() + 1}/${day.getDate()}`,
          intake: metricText(stats.meals.length, stats.intake),
          sport: metricText(stats.sessions.length, stats.sport),
          drill: ymd(day),
          drillPeriod: "day",
        };
      }),
    }];
  }
  if (period === "month") {
    return [{
      title: "每周",
      rows: monthWeekRanges(date.getFullYear(), date.getMonth() + 1).map((week) => {
        const stats = rangeStats(week.start, week.end);
        return {
          label: week.label,
          intake: metricText(stats.meals.length, stats.intake),
          sport: metricText(stats.sessions.length, stats.sport),
          drill: week.drill,
          drillPeriod: "week",
        };
      }),
    }];
  }
  if (period === "quarter") {
    const q = Math.floor(date.getMonth() / 3);
    return [{
      title: "每月",
      rows: [0, 1, 2].map((offset) => {
        const month = q * 3 + offset + 1;
        const start = new Date(date.getFullYear(), month - 1, 1);
        const stats = rangeStats(start, new Date(date.getFullYear(), month, 1));
        return {
          label: `${month}月`,
          intake: metricText(stats.meals.length, stats.intake),
          sport: metricText(stats.sessions.length, stats.sport),
          drill: ymd(start),
          drillPeriod: "month",
        };
      }),
    }];
  }
  return [0, 1, 2, 3].map((q) => ({
    title: `第${q + 1}季度`,
    rows: [0, 1, 2].map((offset) => {
      const month = q * 3 + offset + 1;
      const start = new Date(date.getFullYear(), month - 1, 1);
      const stats = rangeStats(start, new Date(date.getFullYear(), month, 1));
      return {
        label: `${month}月`,
        intake: metricText(stats.meals.length, stats.intake),
        sport: metricText(stats.sessions.length, stats.sport),
        drill: ymd(start),
        drillPeriod: "month",
      };
    }),
  }));
}

function signedKcal(value) {
  if (value == null) return "--";
  const n = Math.round(value);
  return `${n > 0 ? "+" : ""}${n}`;
}

function historySlots(period, date) {
  if (period === "day") {
    const start = new Date(date.getFullYear(), date.getMonth(), date.getDate());
    return Array.from({ length: 24 }, (_, hour) => {
      const slotStart = new Date(start);
      slotStart.setHours(hour, 0, 0, 0);
      const slotEnd = new Date(slotStart);
      slotEnd.setHours(hour + 1, 0, 0, 0);
      const band = hourBand(hour);
      return {
        id: `h${hour}`,
        label: `${hour}`,
        start: slotStart,
        end: slotEnd,
        band,
        bandLabel: band === "早" ? "早上" : band === "中" ? "中午" : "晚上",
      };
    });
  }
  if (period === "week") {
    const start = weekStartSunday(date);
    return Array.from({ length: 7 }, (_, i) => {
      const day = addDays(start, i);
      return {
        id: ymd(day),
        label: ["日", "一", "二", "三", "四", "五", "六"][day.getDay()],
        start: day,
        end: addDays(day, 1),
        band: "",
        bandLabel: "",
      };
    });
  }
  if (period === "month") {
    return monthWeekRanges(date.getFullYear(), date.getMonth() + 1).map((week, index) => ({
      id: `w${index}`,
      label: week.label,
      start: week.start,
      end: week.end,
      band: "",
      bandLabel: "",
    }));
  }
  if (period === "quarter") {
    const q = Math.floor(date.getMonth() / 3);
    return [0, 1, 2].map((offset) => {
      const month = q * 3 + offset + 1;
      return {
        id: `m${month}`,
        label: `${month}月`,
        start: new Date(date.getFullYear(), month - 1, 1),
        end: new Date(date.getFullYear(), month, 1),
        band: "",
        bandLabel: "",
      };
    });
  }
  return Array.from({ length: 12 }, (_, i) => {
    const month = i + 1;
    const q = Math.floor(i / 3) + 1;
    return {
      id: `m${month}`,
      label: `${month}`,
      start: new Date(date.getFullYear(), i, 1),
      end: new Date(date.getFullYear(), month, 1),
      band: `q${q}`,
      bandLabel: `第${q}季度`,
    };
  });
}

function slotStats(slot) {
  return rangeStats(slot.start, slot.end);
}

function metricBundle(meals, sessions, intake, sport, divisor) {
  const consume = sessions.length ? sport : 0;
  const net = meals.length ? intake - consume : null;
  const div = divisor || 1;
  return {
    intake: meals.length ? intake / div : null,
    consume: sessions.length ? sport / div : null,
    net: net == null ? null : net / div,
  };
}

function historyChartSvg(slots, selectedId) {
  const rows = slots.map((slot) => {
    const stats = slotStats(slot);
    const consume = stats.sessions.length ? stats.sport : 0;
    const net = stats.meals.length ? stats.intake - consume : null;
    return { slot, stats, consume, net };
  });
  const maxVal = Math.max(1, ...rows.map((row) => Math.max(row.stats.meals.length ? row.stats.intake : 0, row.stats.sessions.length ? row.stats.sport : 0)));
  const width = 340;
  const height = 228;
  const left = 28;
  const right = 8;
  const top = 28;
  const bottom = 36;
  const plotW = width - left - right;
  const plotH = height - top - bottom;
  const groupW = plotW / rows.length;
  const barW = Math.max(3, Math.min(10, groupW * 0.32));
  const bands = [];
  rows.forEach((row, index) => {
    if (!row.slot.band) return;
    const last = bands[bands.length - 1];
    if (last && last.band === row.slot.band) last.end = index;
    else bands.push({ band: row.slot.band, label: row.slot.bandLabel, start: index, end: index });
  });
  const bandColor = { 早: "#fff4e5", 中: "#eef6ff", 晚: "#f3eefc", q1: "#eef6ff", q2: "#eefaf2", q3: "#fff4e5", q4: "#f3eefc" };
  return `
    <svg class="hist-chart" viewBox="0 0 ${width} ${height}" role="img" aria-label="热量柱状图">
      ${bands.map((band) => {
        const x = left + band.start * groupW;
        const w = (band.end - band.start + 1) * groupW;
        return `<rect x="${x}" y="${top}" width="${w}" height="${plotH}" fill="${bandColor[band.band] || "#f7f9fc"}"></rect>
          <text x="${x + w / 2}" y="16" text-anchor="middle" class="hist-band-label">${band.label}</text>`;
      }).join("")}
      <line x1="${left}" y1="${top}" x2="${left}" y2="${top + plotH}" stroke="#d5deea"></line>
      <line x1="${left}" y1="${top + plotH}" x2="${width - right}" y2="${top + plotH}" stroke="#d5deea"></line>
      <text x="4" y="${top + 8}" class="hist-axis">${Math.round(maxVal)}</text>
      <text x="4" y="${top + plotH}" class="hist-axis">0</text>
      ${rows.map((row, index) => {
        const cx = left + index * groupW + groupW / 2;
        const intakeH = row.stats.meals.length ? (row.stats.intake / maxVal) * plotH : 0;
        const consumeH = row.stats.sessions.length ? (row.stats.sport / maxVal) * plotH : 0;
        const selected = selectedId === row.slot.id;
        return `
          <rect class="hist-bar-hit" data-slot="${row.slot.id}" x="${left + index * groupW}" y="${top}" width="${groupW}" height="${plotH + 18}" fill="transparent"></rect>
          <rect data-slot="${row.slot.id}" x="${cx - barW - 1}" y="${top + plotH - intakeH}" width="${barW}" height="${intakeH}" rx="2" fill="#2563eb" opacity="${selected || !selectedId ? 1 : 0.35}"></rect>
          <rect data-slot="${row.slot.id}" x="${cx + 1}" y="${top + plotH - consumeH}" width="${barW}" height="${consumeH}" rx="2" fill="#ea580c" opacity="${selected || !selectedId ? 1 : 0.35}"></rect>
          <text x="${cx}" y="${height - 12}" text-anchor="middle" class="hist-x">${row.slot.label}</text>
        `;
      }).join("")}
    </svg>
  `;
}

function pieSlices(items, colors) {
  const total = items.reduce((sum, item) => sum + item.value, 0);
  if (!total) return [];
  let angle = -Math.PI / 2;
  return items.filter((item) => item.value > 0).map((item, index) => {
    const slice = (item.value / total) * Math.PI * 2;
    const start = angle;
    const end = angle + slice;
    angle = end;
    const large = slice > Math.PI ? 1 : 0;
    const x1 = 60 + Math.cos(start) * 42;
    const y1 = 60 + Math.sin(start) * 42;
    const x2 = 60 + Math.cos(end) * 42;
    const y2 = 60 + Math.sin(end) * 42;
    const mid = (start + end) / 2;
    const full = slice >= Math.PI * 2 - 0.0001;
    return {
      ...item,
      color: colors[index % colors.length],
      full,
      path: full ? "" : `M60 60 L${x1} ${y1} A42 42 0 ${large} 1 ${x2} ${y2} Z`,
      pct: Math.round(item.value / total * 100),
      dx: (Math.cos(mid) * 6).toFixed(2),
      dy: (Math.sin(mid) * 6).toFixed(2),
    };
  });
}

const INTAKE_PIE_COLORS = ["#1d4ed8", "#06b6d4", "#7c3aed", "#0f766e", "#4338ca", "#38bdf8"];
const CONSUME_PIE_COLORS = ["#ea580c", "#dc2626", "#ca8a04", "#db2777", "#9a3412", "#f59e0b"];

function pieCard(title, items, emptyText, colors) {
  const slices = pieSlices(items, colors || INTAKE_PIE_COLORS);
  if (!slices.length) {
    return `<div class="card hist-pie"><strong>${title}</strong><p class="note">${emptyText}</p></div>`;
  }
  return `
    <div class="card hist-pie">
      <strong>${title}</strong>
      <div class="hist-pie-row">
        <div class="hist-pie-chart">
          <svg viewBox="-8 -8 136 136">${slices.map((slice, index) => slice.full
            ? `<circle data-slice="${index}" data-label="${slice.label}" data-value="${Math.round(slice.value)}" data-pct="${slice.pct}" data-dx="${slice.dx}" data-dy="${slice.dy}" cx="60" cy="60" r="42" fill="${slice.color}"></circle>`
            : `<path data-slice="${index}" data-label="${slice.label}" data-value="${Math.round(slice.value)}" data-pct="${slice.pct}" data-dx="${slice.dx}" data-dy="${slice.dy}" d="${slice.path}" fill="${slice.color}"></path>`).join("")}</svg>
          <div class="pie-tip" hidden></div>
        </div>
        <div>${slices.map((slice, index) => `<p data-legend="${index}"><i style="background:${slice.color}"></i>${slice.label}</p>`).join("")}</div>
      </div>
    </div>
  `;
}

function bindSourcePies(root) {
  root.querySelectorAll(".hist-pie").forEach((card) => {
    const tip = card.querySelector(".pie-tip");
    const slices = [...card.querySelectorAll("[data-slice]")];
    if (!tip || !slices.length) return;
    let pinned = null;
    const show = (index) => {
      slices.forEach((el, i) => {
        const on = i === index;
        el.classList.toggle("on", on);
        el.setAttribute("transform", on ? `translate(${el.getAttribute("data-dx")} ${el.getAttribute("data-dy")})` : "translate(0 0)");
      });
      card.querySelectorAll("[data-legend]").forEach((el) => {
        el.classList.toggle("on", Number(el.getAttribute("data-legend")) === index);
      });
      if (index == null) {
        tip.hidden = true;
        tip.textContent = "";
        return;
      }
      const slice = slices[index];
      tip.hidden = false;
      tip.textContent = `${slice.getAttribute("data-label")} ${slice.getAttribute("data-value")} · ${slice.getAttribute("data-pct")}%`;
    };
    const preview = (index) => {
      if (pinned == null) show(index);
    };
    slices.forEach((el, index) => {
      el.addEventListener("pointerenter", () => preview(index));
      el.addEventListener("mouseenter", () => preview(index));
      el.addEventListener("click", (event) => {
        event.stopPropagation();
        pinned = index;
        show(index);
      });
    });
    card.querySelectorAll("[data-legend]").forEach((el) => {
      const index = Number(el.getAttribute("data-legend"));
      el.addEventListener("pointerenter", () => preview(index));
      el.addEventListener("mouseenter", () => preview(index));
      el.addEventListener("click", (event) => {
        event.stopPropagation();
        pinned = index;
        show(index);
      });
    });
    card.addEventListener("pointerleave", () => {
      if (pinned == null) show(null);
    });
    card.addEventListener("mouseleave", () => {
      if (pinned == null) show(null);
    });
  });
}

function sourcePies(meals, sessions) {
  const intakeMap = {};
  meals.forEach((item) => {
    const dish = dishById(item.dishId) || DISHES.find((row) => row.name === item.dish);
    const key = (dish && dish.type) || item.meal || "其他";
    intakeMap[key] = (intakeMap[key] || 0) + (item.kcal || 0);
  });
  const consumeMap = {};
  sessions.forEach((session) => {
    consumeMap[session.sport] = (consumeMap[session.sport] || 0) + (sessionKcal(session) || 0);
  });
  return `
    ${pieCard("摄入来源", Object.keys(intakeMap).map((label) => ({ label, value: intakeMap[label] })), "这段时间还没有饮食记录。", INTAKE_PIE_COLORS)}
    ${pieCard("消耗来源", Object.keys(consumeMap).map((label) => ({ label, value: consumeMap[label] })), "这段时间还没有运动记录。", CONSUME_PIE_COLORS)}
  `;
}

function renderCalorieHistory() {
  const period = state.sumPeriod || "day";
  const date = historyDate();
  const stats = periodStats(period, date);
  const names = { day: "日", week: "周", month: "月", quarter: "季", year: "年" };
  const slots = historySlots(period, date);
  const selected = slots.find((slot) => slot.id === state.historySlot) || null;
  const selectedStats = selected ? slotStats(selected) : null;
  const shown = selected
    ? metricBundle(selectedStats.meals, selectedStats.sessions, selectedStats.intake, selectedStats.sport, 1)
    : metricBundle(stats.meals, stats.sessions, stats.intake, stats.sport, 1);
  const scopeMeals = selected ? selectedStats.meals : stats.meals;
  const scopeSessions = selected ? selectedStats.sessions : stats.sessions;
  const wrap = document.createElement("div");
  wrap.className = "stack hist-page";
  wrap.innerHTML = `
    <div class="sum-tabs hist-periods">
      ${["day", "week", "month", "quarter", "year"].map((key) => `<button type="button" class="${period === key ? "on" : ""}" data-period="${key}">${names[key]}</button>`).join("")}
    </div>
    <div class="hist-nav">
      <button type="button" class="textbtn" id="histPrev">‹</button>
      <strong>${historyPeriodLabel(period, date)}</strong>
      <button type="button" class="textbtn" id="histNext">›</button>
    </div>
    <button type="button" class="ghost wide" id="openMyCal">我的日历</button>
    <div class="hist-metrics">
      <div class="in"><i>入</i><span>摄入</span><strong>${shown.intake == null ? "--" : Math.round(shown.intake)}</strong></div>
      <div class="out"><i>耗</i><span>消耗</span><strong>${shown.consume == null ? "--" : Math.round(shown.consume)}</strong></div>
      <div><i>总</i><span>总计</span><strong>${signedKcal(shown.net)}</strong></div>
    </div>
    <p class="note">${selected ? `正在看 ${selected.bandLabel ? `${selected.bandLabel} ` : ""}${selected.label}${period === "day" ? "时" : ""}。点空白处回到整段时间的总计。` : "当前显示整段时间的总计。点柱子可看该时间点的具体值。"}总计按摄入减消耗计算。</p>
    <div class="card hist-chart-card">
      <div class="hist-legend"><span><i class="in"></i>摄入</span><span><i class="out"></i>消耗</span></div>
      ${historyChartSvg(slots, selected ? selected.id : "")}
    </div>
    ${sourcePies(scopeMeals, scopeSessions)}
  `;
  wrap.querySelectorAll("[data-period]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.sumPeriod = btn.getAttribute("data-period");
      state.historySlot = "";
      render();
    });
  });
  wrap.querySelector("#histPrev").addEventListener("click", () => { shiftHistory(-1); state.historySlot = ""; render(); });
  wrap.querySelector("#histNext").addEventListener("click", () => { shiftHistory(1); state.historySlot = ""; render(); });
  wrap.querySelector("#openMyCal").addEventListener("click", () => {
    const date = historyDate();
    setSelectedDay(date);
    state.calMonthY = date.getFullYear();
    state.calMonthM = date.getMonth() + 1;
    state.homeTab = "myCal";
    render();
  });
  wrap.querySelector(".hist-chart").addEventListener("click", (event) => {
    const hit = event.target.closest("[data-slot]");
    state.historySlot = hit ? hit.getAttribute("data-slot") : "";
    render();
  });
  wrap.addEventListener("click", (event) => {
    if (event.target.closest("[data-slot], [data-period], #histPrev, #histNext, .hist-pie")) return;
    if (!state.historySlot) return;
    state.historySlot = "";
    render();
  });
  bindSourcePies(wrap);
  return wrap;
}

function renderMeArchive() {
  const wrap = document.createElement("div");
  wrap.className = "stack";
  wrap.innerHTML = `
    ${state.demoNote ? `<p class="note demo-note">${state.demoNote}</p>` : ""}
    <div class="archive-head"><h2>个人主页</h2></div>
    <div class="profile-card">
      <div class="avatar"></div>
      <div>
        <strong>${accountName()}</strong>
        <p>ID:${accountId()}</p>
      </div>
      <button type="button" class="profile-go" id="openSettings">编辑</button>
    </div>
    <div class="seg me-tabs">
      <button type="button" class="${state.homeTab === "status" ? "on" : ""}" id="tabStatus">身体状态</button>
      <button type="button" class="${state.homeTab === "goal" || state.homeTab === "goalEdit" ? "on" : ""}" id="tabGoal">目标管理</button>
      <button type="button" class="${state.homeTab === "portrait" ? "on" : ""}" id="tabPortrait">我的画像</button>
      <button type="button" class="${state.homeTab === "calorie" || state.homeTab === "myCal" ? "on" : ""}" id="tabCalorie">热量历史</button>
    </div>
  `;
  wrap.querySelector("#openSettings").addEventListener("click", () => { state.homeTab = "settings"; render(); });
  wrap.querySelector("#tabStatus").addEventListener("click", () => { state.homeTab = "status"; render(); });
  wrap.querySelector("#tabGoal").addEventListener("click", () => { state.homeTab = "goal"; render(); });
  wrap.querySelector("#tabPortrait").addEventListener("click", () => { state.homeTab = "portrait"; render(); });
  wrap.querySelector("#tabCalorie").addEventListener("click", () => { state.homeTab = "calorie"; render(); });

  if (state.homeTab === "settings") {
    wrap.innerHTML = `${state.demoNote ? `<p class="note demo-note">${state.demoNote}</p>` : ""}`;
    wrap.appendChild(renderAccountSettings());
    return wrap;
  }

  if (state.homeTab === "edit") {
    wrap.innerHTML = `${state.demoNote ? `<p class="note demo-note">${state.demoNote}</p>` : ""}`;
    wrap.appendChild(renderProfileEdit());
    return wrap;
  }

  if (state.homeTab === "avatar") {
    wrap.innerHTML = `${state.demoNote ? `<p class="note demo-note">${state.demoNote}</p>` : ""}`;
    wrap.appendChild(renderAvatarPage());
    return wrap;
  }

  if (state.homeTab === "quizResult") {
    wrap.innerHTML = `${state.demoNote ? `<p class="note demo-note">${state.demoNote}</p>` : ""}`;
    const back = document.createElement("button");
    back.type = "button";
    back.className = "textbtn";
    back.textContent = "返回基本信息";
    back.addEventListener("click", () => { state.homeTab = "portrait"; render(); });
    wrap.appendChild(back);
    wrap.appendChild(renderProfile());
    return wrap;
  }

  if (state.homeTab === "goalEdit") {
    const edit = document.createElement("div");
    edit.className = "card";
    const suggestion = suggestedGoalWeight();
    edit.innerHTML = `
      <p>设置目标体重</p>
      <p class="note">${suggestion == null ? "身高或体重未知，无法按 BMI 建议。" : `按 BMI 建议 ${suggestion.toFixed(1)} 公斤，可以改。`}</p>
      <label class="field">目标体重（公斤）<input id="goalInput" type="number" min="30" max="200" step="0.1" value="${state.goalUnknown ? "" : state.goalWeight}" /></label>
      <button type="button" class="start-session" id="saveGoal" style="margin-top:12px">保存</button>
    `;
    edit.querySelector("#saveGoal").addEventListener("click", () => {
      const value = Number(edit.querySelector("#goalInput").value);
      if (value >= 30 && value <= 200) {
        state.goalWeight = String(value);
        state.goalUnknown = false;
        state.goalTouched = true;
        state.homeTab = "goal";
        render();
      }
    });
    wrap.appendChild(edit);
    return wrap;
  }

  if (state.homeTab === "goal") {
    wrap.appendChild(renderGoalPage());
    return wrap;
  }

  if (state.homeTab === "status") {
    wrap.appendChild(renderMeReport());
    return wrap;
  }

  if (state.homeTab === "calorie") {
    wrap.appendChild(renderCalorieHistory());
    return wrap;
  }

  if (state.homeTab === "myCal") {
    wrap.appendChild(renderMyCalendar());
    return wrap;
  }

  const quiz = document.createElement("div");
  quiz.className = "card";
  const sports = state.sports.length ? state.sports.join("、") : "未选运动";
  const primary = state.primary.length ? state.primary.join("、") : "未选主要运动";
  quiz.innerHTML = `
    <div class="section-head">
      <h3>基本信息</h3>
    </div>
    <div class="quiz-summary">
      <div><span>性别</span><strong>${sexLabel()}</strong></div>
      <div><span>年龄</span><strong>${ageLabel()}</strong></div>
      <div><span>身高</span><strong>${heightText()}</strong></div>
      <div><span>静息心率</span><strong>${rhrNumber() || "--"}</strong></div>
      <div><span>训练背景</span><strong>${expLabel()}</strong></div>
      <div><span>每周训练</span><strong>${state.freqUnknown || state.freq === "" ? "--" : `${state.freq} 次`} · ${state.hoursUnknown || state.hours === "" ? "--" : `${state.hours} 小时`}</strong></div>
    </div>
    <p class="note">会做的运动：${sports}</p>
    <p class="note">主要运动：${primary}</p>
    <div class="me-actions">
      <button type="button" class="ghost" id="quizResult">结果详情</button>
      <button type="button" class="ghost" id="refillQuiz">重新填问卷</button>
    </div>
  `;
  quiz.querySelector("#quizResult").addEventListener("click", () => { state.homeTab = "quizResult"; render(); });
  quiz.querySelector("#refillQuiz").addEventListener("click", refillQuestionnaire);
  wrap.appendChild(quiz);
  wrap.appendChild(renderTwinHomeModules());
  return wrap;
}

function preAdviceTitle(kind) {
  return kind === "race" ? "开赛建议" : "开跑建议";
}

function compareTitle() {
  return "近况对照";
}

function officialRaceKm(sport) {
  if (sport === "公路全马") return 42.195;
  if (sport === "公路半马") return 21.0975;
  return null;
}

function expectedThisSession(kind, sport) {
  const rows = sportSessions(sport);
  if (kind === "race") {
    const dist = officialRaceKm(sport);
    if (sport === "越野跑" || !rows.length) {
      return {
        distanceKm: dist,
        durationMin: null,
        paceSec: null,
        hr: null,
        ready: false,
        note: sport === "越野跑" ? "越野距离不固定，这次不预估完赛时间。" : "还没有同距离比赛成绩，这次不预估完赛时间。",
      };
    }
    const stats = historyStatsFrom(rows);
    const pace = stats.pace;
    return {
      distanceKm: dist != null ? dist : stats.distanceKm,
      durationMin: pace && dist != null ? (pace * dist) / 60 : stats.durationMin,
      paceSec: pace,
      hr: stats.hr,
      ready: true,
      note: "按过去同项目比赛的平均表现估算，不保证这次能跑出这个成绩。",
    };
  }
  if (!rows.length) {
    return { distanceKm: null, durationMin: null, paceSec: null, hr: null, ready: false, note: "还没有历史成绩，这次先不预估距离和配速。" };
  }
  const stats = historyStatsFrom(rows.slice(-8));
  return {
    distanceKm: stats.distanceKm,
    durationMin: stats.durationMin,
    paceSec: stats.pace,
    hr: stats.hr,
    ready: true,
    note: "按近 8 场平均表现估算，感觉吃力就放慢。",
  };
}

function paceLabel(paceSec) {
  return paceSec ? formatPace(1000, paceSec * 1000) : "--";
}

function sessionPaceLabel(session) {
  return session && session.paceSec ? formatPace(1000, session.paceSec * 1000) : "--";
}

function compareSeries(last, prev, expected) {
  const pack = (session, color) => ({
    distance: { value: session && session.distanceKm, color, label: session && session.distanceKm != null ? session.distanceKm.toFixed(1) : "" },
    duration: { value: session && session.durationMin, color, label: session && session.durationMin != null ? String(Math.round(session.durationMin)) : "" },
    pace: { value: session && session.paceSec, color, label: session && session.paceSec ? sessionPaceLabel(session) : "" },
  });
  const older = pack(prev, "#94a3b8");
  const newer = pack(last, "#2f6fed");
  const next = {
    distance: { value: expected && expected.distanceKm, color: "#2f9e6b", label: expected && expected.distanceKm != null ? expected.distanceKm.toFixed(1) : "" },
    duration: { value: expected && expected.durationMin, color: "#2f9e6b", label: expected && expected.durationMin != null ? String(Math.round(expected.durationMin)) : "" },
    pace: { value: expected && expected.paceSec, color: "#2f9e6b", label: expected && expected.paceSec ? paceLabel(expected.paceSec) : "" },
  };
  return [
    { name: "距离", values: [older.distance, newer.distance, next.distance] },
    { name: "时长", values: [older.duration, newer.duration, next.duration] },
    { name: "配速", values: [older.pace, newer.pace, next.pace], invert: true },
  ];
}

function compareLegend() {
  return `<div class="compare-legend"><span><i style="background:#94a3b8"></i>上上次</span><span><i style="background:#2f6fed"></i>上一次</span><span><i style="background:#2f9e6b"></i>这次预期</span></div>`;
}

function adviceBoard(kind, sport, stats) {
  const expected = expectedThisSession(kind, sport);
  const ref = sportReference(sport);
  const pace = expected.paceSec ? paceLabel(expected.paceSec) : (stats.pace ? paceLabel(stats.pace) : "--");
  const distance = expected.distanceKm != null ? expected.distanceKm.toFixed(2) : "--";
  const duration = expected.durationMin != null ? expected.durationMin.toFixed(1) : "--";
  const note = expected.note || preAdvice(kind, sport, stats);
  return `
    <div class="advice-board">
      <div><span>建议配速</span><strong>${pace}</strong></div>
      <div><span>${kind === "race" ? "比赛距离" : "建议距离"}</span><strong>${distance}<small> 公里</small></strong></div>
      <div><span>${kind === "race" ? "参考用时" : "建议时长"}</span><strong>${duration}<small> 分钟</small></strong></div>
      <div><span>建议心率</span><strong>${ref.lo != null ? `${ref.lo}–${ref.hi}` : "--"}<small>${ref.lo != null ? " bpm" : ""}</small></strong></div>
    </div>
    ${hrZoneBar(sport)}
    <p class="note">${note}</p>
  `;
}

function preAdvice(kind, sport, stats) {
  const hrNote = maxSafeZone(sport)
    ? "把心率留在建议区间里，偏高时会提醒你减速。"
    : "这次不做心率提醒。";
  if (!stats.n) {
    if (kind === "race") {
      return `还没有同距离比赛成绩，这次不预估完赛时间。先按能稳住的节奏出发。${hrNote}`;
    }
    return `还没有历史成绩。今天先按能说话的强度跑，结束后会记下这次表现。${hrNote}`;
  }
  const pace = stats.pace ? formatPace(1000, stats.pace * 1000) : "";
  if (kind === "race") {
    return `${pace ? `可以参考过去 ${stats.n} 场的平均配速 ${pace} 来安排出发。` : `可以参考过去 ${stats.n} 场的表现来安排出发。`}没有同距离成绩时，不预估完赛时间。${hrNote}`;
  }
  return `${pace ? `可以按过去 ${stats.n} 场的平均配速 ${pace} 来跑，感觉吃力就放慢。` : `可以按过去 ${stats.n} 场的感觉来安排今天，吃力就放慢。`}${hrNote}`;
}

function currentRunPlan(modeId) {
  return window.RunnerModes.createSessionPlan(modeId, {
    plan_version: state.runPlanVersion,
    target_distance_m: Math.round(Number(state.runTargetDistanceKm || 5) * 1000),
    target_finish_elapsed_sec: Math.round(Number(state.runTargetTimeMin || 35) * 60),
    race_id: `unassigned-${state.raceSport || "race"}`,
  });
}

function renderRunModeSelector() {
  const section = document.createElement("section");
  section.className = "run-mode-selector";
  section.setAttribute("aria-label", "选择今天怎么跑");
  section.innerHTML = `<div class="run-mode-heading"><div><p class="eyebrow">今天怎么跑</p><h3>先选择本次训练方式</h3></div></div><div class="run-mode-grid"></div><div class="run-mode-config"></div>`;
  const grid = section.querySelector(".run-mode-grid");
  window.RunnerModes.MODES.forEach((mode) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "run-mode-card" + (state.runMode === mode.id ? " selected" : "");
    btn.setAttribute("aria-pressed", state.runMode === mode.id ? "true" : "false");
    btn.innerHTML = `<strong>${mode.title}</strong><span>${mode.subtitle}</span><small>${mode.description}</small>`;
    btn.addEventListener("click", () => {
      if (state.runMode !== mode.id) state.runPlanVersion += 1;
      state.runMode = mode.id;
      render();
    });
    grid.appendChild(btn);
  });
  const mode = window.RunnerModes.getMode(state.runMode);
  const config = section.querySelector(".run-mode-config");
  if (mode.id === "planned_route") {
    config.innerHTML = `
      <div class="run-plan-fields">
        <label>演示路线距离（公里）<input id="runTargetDistance" type="number" min="1" max="50" step="0.5" value="${state.runTargetDistanceKm}"></label>
        <label>参考时间（分钟）<input id="runTargetTime" type="number" min="5" max="600" step="5" value="${state.runTargetTimeMin}"></label>
      </div>
      <p class="note">本地 5 km 路线结构可调整；不是官方赛道，不作为验证后的路线模型。</p>`;
    const distance = config.querySelector("#runTargetDistance");
    const time = config.querySelector("#runTargetTime");
    const update = () => {
      state.runTargetDistanceKm = Math.min(50, Math.max(1, Number(distance.value) || 5));
      state.runTargetTimeMin = Math.min(600, Math.max(5, Number(time.value) || 35));
      state.runPlanVersion += 1;
      render();
    };
    distance.addEventListener("change", update);
    time.addEventListener("change", update);
  } else if (mode.id === "race") {
    config.innerHTML = `<label class="run-race-select">比赛项目<select id="runRaceSport">${RUNNER_SPORTS.filter((item) => item !== "跑步").map((item) => `<option ${state.raceSport === item ? "selected" : ""}>${item}</option>`).join("")}</select></label><p class="note">开始后将进入现有比赛通道。未选择具体赛事文件时，官方功能保持 S0。</p>`;
    config.querySelector("#runRaceSport").addEventListener("change", (event) => {
      state.raceSport = event.target.value;
      state.runPlanVersion += 1;
      render();
    });
  }
  const note = document.createElement("p");
  note.className = "note run-mode-note";
  note.textContent = mode.preNote;
  config.appendChild(note);
  return section;
}

function runnerModePanelHtml(modeId) {
  const mode = window.RunnerModes.getMode(modeId);
  if (mode.id === "planned_route") {
    const plan = currentRunPlan(mode.id);
    const progress = window.RunnerModes.routeProgress(state.live ? state.live.distanceM : 0, plan.target_distance_m);
    return `<section class="run-live-panel route-dock${state.routeDockCollapsed ? " collapsed" : ""}" id="runnerModePanel" role="button" tabindex="0" aria-label="${state.routeDockCollapsed ? "展开路线进度" : "收起路线进度"}">
      <div class="run-live-panel-head"><strong>路线进度</strong><span>${mode.evidenceLabel}</span><button type="button" id="routeDockToggle" aria-label="${state.routeDockCollapsed ? "展开路线进度" : "收起路线进度"}">${state.routeDockCollapsed ? "展开" : "收起"}</button></div>
      <div class="route-progress-track"><span id="runRouteProgress" style="width:${progress.percent}%"></span></div>
      <div class="route-progress-copy"><strong id="runRouteNext">下一检查点：${progress.next.label}</strong><span id="runRouteRemaining">剩余 ${(progress.remainingM / 1000).toFixed(2)} km</span></div>
      <div class="checkpoint-list">${progress.checkpoints.map((checkpoint) => `<span>${checkpoint.label}<small>${(checkpoint.distanceM / 1000).toFixed(1)} km</small></span>`).join("")}</div>
      <p class="note">F03 REFERENCE_ONLY · F05 COVERAGE_ONLY。参考时间 ${state.runTargetTimeMin} 分钟，不代表预测精度。</p>
    </section>`;
  }
  if (mode.id === "race") {
    const stats = historyStats(state.raceSport);
    return `<section class="run-live-panel" id="runnerModePanel">
      <div class="run-live-panel-head"><strong>赛事数据门控</strong><span>S0 官方规则缺失</span></div>
      <p class="note">当前项目有 ${stats.n} 场历史记录，可作 F01 历史参考；但本次尚未绑定具体 race_id、官方 GPX、检查点与关门规则。</p>
      <p class="note">因此不显示官方 ETA、通过率或关门余量。心率与实际轨迹仍正常记录。</p>
    </section>`;
  }
  return `<section class="run-live-panel" id="runnerModePanel">
    <div class="run-live-panel-head"><strong>今日自由跑</strong><span>${mode.evidenceLabel}</span></div>
    <p class="note">没有固定路线时，不生成检查点 ETA。当前只展示实际距离、时间与心率，历史建议不等于个人预测模型。</p>
  </section>`;
}

function updateRunnerModePanel(modeId) {
  if (modeId !== "planned_route") return;
  const plan = currentRunPlan(modeId);
  const progress = window.RunnerModes.routeProgress(state.live ? state.live.distanceM : 0, plan.target_distance_m);
  const bar = document.getElementById("runRouteProgress");
  const next = document.getElementById("runRouteNext");
  const remaining = document.getElementById("runRouteRemaining");
  if (bar) bar.style.width = `${progress.percent}%`;
  if (next) next.textContent = `下一检查点：${progress.next.label}`;
  if (remaining) remaining.textContent = `剩余 ${(progress.remainingM / 1000).toFixed(2)} km`;
}

function renderPreHome(kind, sport) {
  const wrap = document.createElement("div");
  wrap.className = "stack pre-page";
  const stats = historyStats(sport);
  const rows = sportSessions(sport);
  const last = rows[rows.length - 1];
  const prev = rows[rows.length - 2];
  const expected = expectedThisSession(kind, sport);
  const paceText = stats.pace ? formatPace(1000, stats.pace * 1000) : "--";
  const recent = recentChartRows(rows, 16);
  wrap.innerHTML = `
    <button type="button" class="textbtn" id="backSportHome">返回运动</button>
    <div class="pre-head">
      <p class="eyebrow">${kind === "race" ? "赛前" : "训练前"}</p>
      <h2>${sport}</h2>
      <p class="note">先看近况和这次建议，再开始。</p>
    </div>
  `;
  wrap.querySelector("#backSportHome").addEventListener("click", () => {
    state.preDetail = "";
    state.raceDetail = "";
    showSportDay();
  });

  if (kind === "train") wrap.appendChild(renderRunModeSelector());

  const historyBtn = document.createElement("button");
  historyBtn.type = "button";
  historyBtn.className = "pre-module";
  historyBtn.innerHTML = `<strong>历史记录</strong><span>${stats.n ? `${stats.n} 场，点开看每次成绩` : "还没有记录"}</span>`;
  historyBtn.addEventListener("click", () => {
    if (kind === "race") state.raceDetail = "history";
    else state.preDetail = "history";
    render();
  });

  const avgBtn = document.createElement("button");
  avgBtn.type = "button";
  avgBtn.className = "pre-module";
  avgBtn.innerHTML = `<strong>平均表现成绩</strong><span>平均距离 ${stats.distanceKm != null ? stats.distanceKm.toFixed(2) : "--"} 公里 · 平均配速 ${paceText}</span>${trendChartSvg(recent.map((row) => row.distanceKm), "#2f6fed", { unit: "", digits: 1 })}`;
  avgBtn.addEventListener("click", () => {
    if (kind === "race") state.raceDetail = "avg";
    else state.preDetail = "avg";
    render();
  });

  const compareBtn = document.createElement("button");
  compareBtn.type = "button";
  compareBtn.className = "pre-module";
  if (!last) {
    compareBtn.innerHTML = `<strong>${compareTitle()}</strong><span>还没有可对比的成绩</span>`;
  } else {
    compareBtn.innerHTML = `<strong>${compareTitle()}</strong><span>上次、上上次，以及这次预期</span>${compareLegend()}${compareChartSvg(compareSeries(last, prev, expected))}`;
  }
  compareBtn.addEventListener("click", () => {
    if (kind === "race") state.raceDetail = "compare";
    else state.preDetail = "compare";
    render();
  });

  const adviceBtn = document.createElement("button");
  adviceBtn.type = "button";
  adviceBtn.className = "pre-module";
  adviceBtn.innerHTML = `<strong>${preAdviceTitle(kind)}</strong>${adviceBoard(kind, sport, stats)}`;
  adviceBtn.addEventListener("click", () => {
    if (kind === "race") state.raceDetail = "advice";
    else state.preDetail = "advice";
    render();
  });

  wrap.append(historyBtn, avgBtn, compareBtn, adviceBtn);

  const start = document.createElement("button");
  start.type = "button";
  start.className = "start-session pre-start-session";
  start.textContent = kind === "train" ? `开始${window.RunnerModes.getMode(state.runMode).title}` : "开始这次运动";
  start.addEventListener("click", () => {
    if (kind === "race" || state.runMode === "race") {
      state.view = "race";
      state.raceView = "live";
      startLiveSession("race", state.raceSport || "公路全马");
      return;
    }
    state.runView = "live";
    startLiveSession("train", sport);
  });
  wrap.appendChild(start);
  return wrap;
}

function renderPreDetail(kind, sport, detail) {
  const wrap = document.createElement("div");
  wrap.className = "stack";
  const stats = historyStats(sport);
  const rows = sportSessions(sport);
  wrap.innerHTML = `<button type="button" class="textbtn" id="backPre">返回训练前</button>`;
  wrap.querySelector("#backPre").textContent = kind === "race" ? "返回赛前" : "返回训练前";
  wrap.querySelector("#backPre").addEventListener("click", () => {
    if (kind === "race") state.raceDetail = "";
    else state.preDetail = "";
    render();
  });

  if (detail === "history") {
    const title = document.createElement("h2");
    title.textContent = "历史记录";
    wrap.appendChild(title);
    if (!rows.length) {
      const empty = document.createElement("div");
      empty.className = "card";
      empty.innerHTML = "<p class='note'>还没有完成的记录。</p>";
      wrap.appendChild(empty);
      return wrap;
    }
    rows.slice().reverse().forEach((session, index) => {
      const card = document.createElement("div");
      card.className = "card session-history clickable";
      const title = session.event ? session.event : `第 ${rows.length - index} 场`;
      const clock = session.clock ? ` · ${session.clock}` : "";
      card.innerHTML = `<p>${title} · ${formatSessionTime(session.endedAt)}</p><p class="note">${session.distanceKm.toFixed(2)} 公里 · ${session.durationMin.toFixed(1)} 分钟${clock} · 配速 ${session.paceSec ? formatPace(1000, session.paceSec * 1000) : "--"} · 心率 ${session.avgHr ? Math.round(session.avgHr) : "--"}</p>${logActionButtons("sport", session.id)}`;
      card.addEventListener("click", () => openSessionPost(session, "sportHistory"));
      wrap.appendChild(card);
      bindLogActions(card);
    });
    return wrap;
  }

  if (detail === "avg") {
    const recent = recentChartRows(rows, 24);
    wrap.insertAdjacentHTML("beforeend", `
      <h2>平均表现成绩</h2>
      <div class="metric-grid">
        <div class="card"><span>历史场次</span><strong>${stats.n}</strong></div>
        <div class="card"><span>平均距离</span><strong>${stats.distanceKm != null ? stats.distanceKm.toFixed(2) : "--"} 公里</strong></div>
        <div class="card"><span>平均配速</span><strong>${stats.pace ? formatPace(1000, stats.pace * 1000) : "--"}</strong></div>
        <div class="card"><span>平均心率</span><strong>${stats.hr != null ? Math.round(stats.hr) : "--"}</strong></div>
        <div class="card"><span>平均时长</span><strong>${stats.durationMin != null ? stats.durationMin.toFixed(1) : "--"} 分钟</strong></div>
        <div class="card"><span>每周训练</span><strong>${state.hoursUnknown || state.hours === "" ? "--" : state.hours} 小时</strong></div>
      </div>
      <div class="card"><p>近 ${recent.length} 场距离</p>${trendChartSvg(recent.map((row) => row.distanceKm), "#2f6fed", { digits: 1 })}</div>
      <div class="card"><p>近 ${recent.filter((row) => row.paceSec).length} 场配速</p>${trendChartSvg(recent.filter((row) => row.paceSec).map((row) => row.paceSec), "#d97706", { digits: 0, invert: true, unit: "秒" })}</div>
      <div class="card"><p>近 ${recent.filter((row) => row.avgHr).length} 场心率</p>${trendChartSvg(recent.filter((row) => row.avgHr).map((row) => row.avgHr), "#dc2626", { digits: 0 })}</div>
    `);
    return wrap;
  }

  if (detail === "compare") {
    const title = document.createElement("h2");
    title.textContent = compareTitle();
    wrap.appendChild(title);
    const last = rows[rows.length - 1];
    const prev = rows[rows.length - 2];
    const expected = expectedThisSession(kind, sport);
    const card = document.createElement("div");
    card.className = "card";
    if (!last) {
      card.innerHTML = "<p class='note'>还没有成绩可对比。</p>";
    } else {
      card.innerHTML = `
        ${compareLegend()}
        ${compareChartSvg(compareSeries(last, prev, expected))}
        <table class="compare-table">
          <tr><th></th><th>上上次</th><th>上一次</th><th>这次预期</th></tr>
          <tr><td>距离</td><td>${prev ? prev.distanceKm.toFixed(2) : "--"}</td><td>${last.distanceKm.toFixed(2)}</td><td>${expected.distanceKm != null ? expected.distanceKm.toFixed(2) : "--"}</td></tr>
          <tr><td>时长</td><td>${prev ? prev.durationMin.toFixed(1) : "--"}</td><td>${last.durationMin.toFixed(1)}</td><td>${expected.durationMin != null ? expected.durationMin.toFixed(1) : "--"}</td></tr>
          <tr><td>配速</td><td>${prev ? sessionPaceLabel(prev) : "--"}</td><td>${sessionPaceLabel(last)}</td><td>${paceLabel(expected.paceSec)}</td></tr>
          <tr><td>心率</td><td>${prev && prev.avgHr ? Math.round(prev.avgHr) : "--"}</td><td>${last.avgHr ? Math.round(last.avgHr) : "--"}</td><td>${expected.hr != null ? Math.round(expected.hr) : "--"}</td></tr>
        </table>
        <p class="note">${expected.note}</p>
      `;
    }
    wrap.appendChild(card);
    return wrap;
  }

  const title = document.createElement("h2");
  title.textContent = preAdviceTitle(kind);
  wrap.appendChild(title);
  const card = document.createElement("div");
  card.className = "card";
  card.innerHTML = `
    ${adviceBoard(kind, sport, stats)}
    <p class="note">${stats.n ? `历史平均 ${stats.distanceKm.toFixed(2)} 公里，配速 ${stats.pace ? formatPace(1000, stats.pace * 1000) : "--"}，心率 ${stats.hr != null ? Math.round(stats.hr) : "--"}。` : "完成第一次后，这里会补上平均距离、配速和心率。"}</p>
    <p class="note">这是出发前提醒，不保证这次能跑出某个成绩。</p>
  `;
  wrap.appendChild(card);
  return wrap;
}

function renderPre(kind, sport) {
  const detail = kind === "race" ? state.raceDetail : state.preDetail;
  if (detail) return renderPreDetail(kind, sport, detail);
  return renderPreHome(kind, sport);
}

function fillLiveHrCard(hrCard, sport) {
  const samples = state.live && state.live.hrSamples ? state.live.hrSamples : [];
  const predicted = historyStats(sport).hr;
  hrCard.innerHTML = `
    <div class="section-head">
      <h3>实时心率监测与预测</h3>
      <strong>${state.liveHr == null ? "--" : state.liveHr} bpm</strong>
    </div>
    <p class="note">${state.monitorNote || "正在准备心率监测。"}</p>
    ${dualChartSvg(samples, predicted)}
    <p class="note">红线是实际心率。${predicted == null ? "还没有历史平均心率，暂不画预测曲线。" : `虚线是历史平均心率 ${Math.round(predicted)} bpm，作为这次的预测参考。个人预测模型还没接入。`}</p>
  `;
  if (!state.monitoring) {
    const retry = document.createElement("button");
    retry.type = "button";
    retry.className = "textbtn";
    retry.textContent = "重新连接手表心率";
    retry.addEventListener("click", () => startHrMonitor(sport));
    hrCard.appendChild(retry);
  }
}

function renderNotificationSettings() {
  const section = document.createElement("section");
  section.className = "live-settings";
  section.id = "liveSettingsPanel";
  section.setAttribute("aria-label", "提醒设置");
  section.innerHTML = `<div class="run-live-panel-head"><strong>提醒设置</strong><span>页面内提醒始终保留</span></div>`;
  const options = document.createElement("div");
  options.className = "notification-options";
  [
    ["voiceAlerts", "语音播报", "心率与检查点使用系统语音"],
    ["vibrationAlerts", "震动提醒", "设备支持时震动"],
    ["checkpointAlerts", "检查点提醒", "到达临时或路线检查点时提示"],
  ].forEach(([key, label, description]) => {
    const labelEl = document.createElement("label");
    labelEl.innerHTML = `<input type="checkbox" ${state[key] ? "checked" : ""}><span><strong>${label}</strong><small>${description}</small></span>`;
    labelEl.querySelector("input").addEventListener("change", (event) => {
      state[key] = event.target.checked;
      if (key === "voiceAlerts" && !state.voiceAlerts && window.speechSynthesis) window.speechSynthesis.cancel();
      render();
    });
    options.appendChild(labelEl);
  });
  section.appendChild(options);
  const permission = document.createElement("button");
  permission.type = "button";
  permission.className = "notification-permission";
  const permissionText = state.notificationPermission === "granted" && state.systemNotifications ? "系统通知栏已开启" : "开启系统通知栏";
  permission.textContent = `${permissionText}（${state.notificationPermission}）`;
  permission.addEventListener("click", requestSystemNotifications);
  section.appendChild(permission);
  const checkpoints = document.createElement("div");
  checkpoints.className = "temp-checkpoint-list";
  checkpoints.innerHTML = `<strong>临时检查点</strong><p class="note">只使用有效 GPS 位置创建；无定位时不伪造坐标。</p>`;
  state.tempCheckpoints.forEach((checkpoint) => {
    const row = document.createElement("div");
    row.className = "temp-checkpoint-row";
    row.innerHTML = `<span>${checkpoint.label}<small>${checkpoint.lat.toFixed(4)}, ${checkpoint.lng.toFixed(4)}</small></span><button type="button" aria-label="删除${checkpoint.label}">删除</button>`;
    row.querySelector("button").addEventListener("click", () => removeTemporaryCheckpoint(checkpoint.id));
    checkpoints.appendChild(row);
  });
  section.appendChild(checkpoints);
  return section;
}

function syncLiveMapCheckpoints() {
  if (window.LiveMap && window.LiveMap.setCheckpoints) window.LiveMap.setCheckpoints(state.tempCheckpoints);
}

function addTemporaryCheckpoint() {
  const position = state.live && state.live.lastPos;
  if (!position || !Number.isFinite(position.lat) || !Number.isFinite(position.lng)) {
    showLiveToast("当前没有有效 GPS 位置，无法标记临时检查点。");
    return;
  }
  const checkpoint = {
    id: `checkpoint-${Date.now()}`,
    label: `临时点 ${state.tempCheckpoints.length + 1}`,
    lat: position.lat,
    lng: position.lng,
    temporary: true,
  };
  state.tempCheckpoints.push(checkpoint);
  syncLiveMapCheckpoints();
  showLiveToast(`${checkpoint.label}已标记在地图上。`);
  systemAlert("checkpoint", `${checkpoint.label}已保存。`);
  render();
}

function removeTemporaryCheckpoint(id) {
  state.tempCheckpoints = state.tempCheckpoints.filter((checkpoint) => checkpoint.id !== id);
  syncLiveMapCheckpoints();
  render();
}

function toggleMapExpanded() {
  state.mapExpanded = !state.mapExpanded;
  render();
}

function checkRouteCheckpoint() {
  if (!state.live || state.live.sessionMode !== "planned_route" || state.live.paused) return;
  const plan = state.live.sessionPlan || currentRunPlan("planned_route");
  const distanceM = state.live.distanceM || 0;
  if (distanceM <= 0) return;
  const progress = window.RunnerModes.routeProgress(distanceM, plan.target_distance_m);
  const reached = window.RunnerModes.reachedCheckpoint(distanceM, plan.target_distance_m);
  if (!reached) return;
  const notified = state.live.checkpointNotifiedIds || ["start"];
  if (notified.includes(reached.id)) return;
  notified.push(reached.id);
  state.live.checkpointNotifiedIds = notified;
  const text = `已到达${reached.label}，剩余 ${(progress.remainingM / 1000).toFixed(2)} km。`;
  showLiveToast(text);
  if (state.checkpointAlerts) {
    speakAlert(text);
    buzzAlert("yellow");
    systemAlert("checkpoint", text);
  }
}

function updateLivePage(kind, sport) {
  const page = document.getElementById("livePage");
  if (!page) return false;
  page.classList.toggle("map-expanded", state.mapExpanded);
  const routeDock = document.getElementById("runnerModePanel");
  if (routeDock) {
    routeDock.classList.toggle("collapsed", state.routeDockCollapsed);
    routeDock.setAttribute("aria-label", state.routeDockCollapsed ? "展开路线进度" : "收起路线进度");
    const toggle = routeDock.querySelector("#routeDockToggle");
    if (toggle) {
      toggle.textContent = state.routeDockCollapsed ? "展开" : "收起";
      toggle.setAttribute("aria-label", state.routeDockCollapsed ? "展开路线进度" : "收起路线进度");
    }
  }
  const expandButton = document.getElementById("mapExpandIcon");
  if (expandButton) {
    expandButton.innerHTML = mapIcon(state.mapExpanded ? "close" : "expand");
    expandButton.setAttribute("aria-label", state.mapExpanded ? "收起地图" : "展开地图");
    expandButton.title = state.mapExpanded ? "收起地图" : "展开地图";
  }
  const elapsed = liveElapsed();
  const distanceKm = state.live ? state.live.distanceM / 1000 : 0;
  const kcal = state.live ? estimateKcal(state.live.distanceM) : null;
  const speed = elapsed > 0 ? distanceKm / (elapsed / 3600000) : 0;
  const gpsNote = document.getElementById("liveGpsNote");
  const distance = document.getElementById("liveDistance");
  const speedEl = document.getElementById("liveSpeed");
  const clock = document.getElementById("liveClock");
  const kcalEl = document.getElementById("liveKcal");
  const hrEl = document.getElementById("liveHr");
  if (gpsNote) gpsNote.textContent = state.gpsNote || "定位中";
  if (distance) distance.innerHTML = `${distanceKm.toFixed(2)} <small>公里</small>`;
  if (speedEl) speedEl.textContent = speed.toFixed(2);
  if (clock) clock.textContent = formatClock(elapsed);
  const trip = liveTripContent(kind);
  const tripPrimary = document.getElementById("liveTripPrimary");
  const tripSecondary = document.getElementById("liveTripSecondary");
  if (tripPrimary) tripPrimary.textContent = trip.primary;
  if (tripSecondary) tripSecondary.textContent = trip.secondary;
  if (kcalEl) kcalEl.textContent = kcal == null ? "--" : String(Math.round(kcal));
  if (hrEl) hrEl.textContent = state.liveHr == null ? "--" : String(state.liveHr);
  if (window.LiveMap) window.LiveMap.update(liveMapData());
  updateRunnerModePanel(state.live && state.live.sessionMode ? state.live.sessionMode : kind === "race" ? "race" : "free_run");
  checkRouteCheckpoint();
  updateExpandedDashboard(kind, sport);
  const hrCard = document.getElementById("liveHrCard");
  if (hrCard) fillLiveHrCard(hrCard, sport);
  const oldAlert = document.getElementById("liveAlert");
  if (oldAlert) oldAlert.remove();
  const alert = alertText(sport);
  if (alert) {
    const banner = document.createElement("div");
    banner.id = "liveAlert";
    banner.className = "overspeed " + (state.alertLevel || "");
    banner.textContent = alert;
    const controls = document.getElementById("liveControls");
    if (controls) page.insertBefore(banner, controls);
    else page.appendChild(banner);
  }
  const pause = document.getElementById("livePause");
  if (pause) {
    pause.className = state.live && state.live.paused ? "go" : "pause";
    pause.textContent = state.live && state.live.paused ? "继续" : "暂停";
  }
  const oldPauseLabel = document.getElementById("livePauseLabel");
  if (oldPauseLabel) oldPauseLabel.remove();
  if (state.live && state.live.paused) {
    const paused = document.createElement("p");
    paused.id = "livePauseLabel";
    paused.className = "pause-label";
    paused.textContent = kind === "race" ? "比赛暂停" : "跑步暂停";
    page.appendChild(paused);
  }
  return true;
}

function handleMapAction(action) {
  if (action === "center") {
    if (!window.LiveMap.centerOnUser()) showLiveToast("当前没有可居中显示的有效位置。");
    return;
  }
  if (action === "zoomIn" || action === "zoomOut") {
    const supported = action === "zoomIn" ? window.LiveMap.zoomIn() : window.LiveMap.zoomOut();
    if (!supported) showLiveToast("本地占位地图不支持缩放，接入高德后可用。");
    return;
  }
  if (action === "fit") {
    if (!window.LiveMap.fitView()) showLiveToast("本地占位地图不支持路线全览，接入高德后可用。");
    return;
  }
  if (action === "layer") {
    const type = window.LiveMap.toggleMapType();
    showLiveToast(type ? `已切换为${type === "darkblue" ? "深色" : "标准"}图层。` : "本地占位地图不支持图层切换，接入高德后可用。");
  }
}

function mapIcon(name) {
  if (name === "close") return `<svg viewBox="0 0 24 24" width="19" height="19" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>`;
  return `<svg viewBox="0 0 24 24" width="19" height="19" aria-hidden="true"><path d="M9 4H4v5m11-5h5v5M4 15v5h5m11-5v5h-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
}

function expandedDashboardHtml(sessionMode, sport) {
  return `<section class="map-top-capsule" id="mapExpandedDashboard" aria-label="实时训练胶囊">
    <div class="top-metric-row">
      <div class="top-metric-circle hr"><strong id="mapDashHr">--</strong><span>bpm</span></div>
      <div class="top-metric-value"><strong id="mapDashSpeed">0.00</strong><span>速度 km/h</span></div>
      <div class="top-metric-value"><strong id="mapDashClock">00:00:00</strong><span>已用时</span></div>
      <div class="top-metric-circle kcal"><strong id="mapDashKcal">--</strong><span>大卡</span></div>
    </div>
    <div class="top-route-row" id="mapDashRouteRow"${sessionMode === "planned_route" ? "" : " hidden"}>
      <div class="top-route-labels"><span id="mapDashDistance">0.00 km</span><span id="mapDashRouteText">剩余 5.00 km</span></div>
      <div class="top-route-track"><span id="mapDashRouteBar"></span></div>
    </div>
  </section>`;
}

function updateExpandedDashboard(kind, sport) {
  const elapsed = liveElapsed();
  const distanceKm = state.live ? state.live.distanceM / 1000 : 0;
  const speed = elapsed > 0 ? distanceKm / (elapsed / 3600000) : 0;
  const kcal = state.live ? estimateKcal(state.live.distanceM) : null;
  const set = (id, value) => {
    const element = document.getElementById(id);
    if (element) element.textContent = value;
  };
  set("mapDashDistance", `${distanceKm.toFixed(2)} km`);
  set("mapDashSpeed", speed.toFixed(2));
  set("mapDashClock", formatClock(elapsed));
  set("mapDashKcal", kcal == null ? "--" : String(Math.round(kcal)));
  set("mapDashHr", state.liveHr == null ? "--" : String(state.liveHr));
  const mode = state.live && state.live.sessionMode ? state.live.sessionMode : kind === "race" ? "race" : "free_run";
  if (mode === "planned_route") {
    const plan = state.live.sessionPlan || currentRunPlan(mode);
    const progress = window.RunnerModes.routeProgress(state.live.distanceM, plan.target_distance_m);
    set("mapDashRouteText", `剩余 ${(progress.remainingM / 1000).toFixed(2)} km`);
    const bar = document.getElementById("mapDashRouteBar");
    if (bar) bar.style.width = `${progress.percent}%`;
  }
  const zone = maxSafeZone(sport);
  const percent = zone && state.liveHr != null ? Math.min(100, Math.max(0, state.liveHr / zone.hi * 100)) : 0;
  const hrBar = document.getElementById("mapDashHrBar");
  if (hrBar) hrBar.style.width = `${percent}%`;
  set("mapDashHrText", zone ? state.liveHr == null ? `上限 ${zone.hi} bpm · 等待心率` : `${state.liveHr} / ${zone.hi} bpm` : "未启用");
}

function liveTripContent(kind) {
  const mode = state.live && state.live.sessionMode ? state.live.sessionMode : kind === "race" ? "race" : "free_run";
  if (mode === "planned_route" && state.live) {
    const plan = state.live.sessionPlan || currentRunPlan(mode);
    const progress = window.RunnerModes.routeProgress(state.live.distanceM, plan.target_distance_m);
    const arrival = new Date(state.live.startedAt + plan.target_finish_elapsed_sec * 1000);
    return {
      primary: `${(progress.remainingM / 1000).toFixed(2)} 公里 · ${Math.round(plan.target_finish_elapsed_sec / 60)} 分钟`,
      secondary: `${arrival.toLocaleTimeString("zh-CN", { hour: "2-digit", minute: "2-digit" })} 参考到达`,
    };
  }
  const distanceKm = state.live ? state.live.distanceM / 1000 : 0;
  return { primary: `${distanceKm.toFixed(2)} 公里 · ${formatClock(liveElapsed())}`, secondary: "实际运动记录" };
}

function renderLive(kind, sport) {
  const wrap = document.createElement("div");
  wrap.className = `live-page mode-${state.live && state.live.sessionMode ? state.live.sessionMode.replace("_", "-") : kind === "race" ? "race" : "free-run"}${state.mapExpanded ? " map-expanded" : ""}`;
  wrap.id = "livePage";
  const elapsed = liveElapsed();
  const distanceKm = state.live ? state.live.distanceM / 1000 : 0;
  const kcal = state.live ? estimateKcal(state.live.distanceM) : null;
  const speed = elapsed > 0 ? distanceKm / (elapsed / 3600000) : 0;
  const sessionMode = state.live && state.live.sessionMode ? state.live.sessionMode : kind === "race" ? "race" : "free_run";
  const sessionModeInfo = window.RunnerModes.getMode(sessionMode);
  wrap.innerHTML = `
    <div class="run-live-heading"><strong>${sessionModeInfo.liveTitle}</strong></div>
    <div class="gps-bar">
      <span class="gps-pill">GPS</span>
      <span id="liveGpsNote">${state.gpsNote || "定位中"}</span>
    </div>
    <div class="live-metrics">
      <p class="live-distance" id="liveDistance">${distanceKm.toFixed(2)} <small>公里</small></p>
      <div class="live-sub">
        <div><strong id="liveSpeed">${speed.toFixed(2)}</strong><span>速度</span></div>
        <div><strong id="liveClock">${formatClock(elapsed)}</strong><span>时长</span></div>
        <div><strong id="liveKcal">${kcal == null ? "--" : Math.round(kcal)}</strong><span>消耗</span></div>
        <div><strong id="liveHr">${state.liveHr == null ? "--" : state.liveHr}</strong><span>心率</span></div>
      </div>
    </div>
    ${runnerModePanelHtml(sessionMode)}
    <div class="map-shell">
      <button type="button" class="map-expand-icon" id="mapExpandIcon" aria-label="${state.mapExpanded ? "收起地图" : "展开地图"}" title="${state.mapExpanded ? "收起地图" : "展开地图"}">${mapIcon(state.mapExpanded ? "close" : "expand")}</button>
      <button type="button" class="map-checkpoint-button" id="mapCheckpointBtn">＋ 临时检查点</button>
      <div class="map-tool-rail" aria-label="地图功能栏">
        <button type="button" id="mapCenterBtn" aria-label="定位到当前位置" title="定位">⌖</button>
        <button type="button" id="mapZoomInBtn" aria-label="放大地图" title="放大">＋</button>
        <button type="button" id="mapZoomOutBtn" aria-label="缩小地图" title="缩小">−</button>
        <button type="button" id="mapFitBtn" aria-label="查看完整路线" title="全览">全览</button>
        <button type="button" id="mapLayerBtn" aria-label="切换地图图层" title="图层">图层</button>
      </div>
      ${expandedDashboardHtml(sessionMode, sport)}
      <div class="map-slot tall" id="liveMap"></div>
    </div>
  `;
  wrap.querySelector("#mapExpandIcon").addEventListener("click", toggleMapExpanded);
  wrap.querySelector("#mapCheckpointBtn").addEventListener("click", addTemporaryCheckpoint);
  wrap.querySelector("#mapCenterBtn").addEventListener("click", () => handleMapAction("center"));
  wrap.querySelector("#mapZoomInBtn").addEventListener("click", () => handleMapAction("zoomIn"));
  wrap.querySelector("#mapZoomOutBtn").addEventListener("click", () => handleMapAction("zoomOut"));
  wrap.querySelector("#mapFitBtn").addEventListener("click", () => handleMapAction("fit"));
  wrap.querySelector("#mapLayerBtn").addEventListener("click", () => handleMapAction("layer"));
  const routeToggle = wrap.querySelector("#routeDockToggle");
  if (routeToggle) routeToggle.addEventListener("click", () => {
    state.routeDockCollapsed = !state.routeDockCollapsed;
    render();
  });
  const routePanel = wrap.querySelector("#runnerModePanel");
  if (routePanel) {
    const toggle = () => {
      state.routeDockCollapsed = !state.routeDockCollapsed;
      render();
    };
    routePanel.addEventListener("click", (event) => {
      if (state.routeDockCollapsed || event.target.id === "routeDockToggle") toggle();
    });
    routePanel.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        toggle();
      }
    });
  }
  const hrCard = document.createElement("div");
  hrCard.className = "hr-live-card";
  hrCard.id = "liveHrCard";
  fillLiveHrCard(hrCard, sport);
  wrap.appendChild(hrCard);
  const alert = alertText(sport);
  if (alert) {
    const banner = document.createElement("div");
    banner.id = "liveAlert";
    banner.className = "overspeed " + (state.alertLevel || "");
    banner.textContent = alert;
    wrap.appendChild(banner);
  }
  const controls = document.createElement("div");
  controls.className = "live-controls";
  controls.id = "liveControls";
  const pause = document.createElement("button");
  pause.id = "livePause";
  pause.type = "button";
  pause.className = state.live && state.live.paused ? "go" : "pause";
  pause.textContent = state.live && state.live.paused ? "继续" : "暂停";
  pause.addEventListener("click", () => {
    if (state.live && state.live.paused) resumeLiveSession();
    else pauseLiveSession();
  });
  const trip = liveTripContent(kind);
  const center = document.createElement("div");
  center.className = "live-trip-center";
  center.innerHTML = `<strong id="liveTripPrimary">${trip.primary}</strong><span id="liveTripSecondary">${trip.secondary}</span>`;
  const stop = document.createElement("button");
  stop.type = "button";
  stop.className = "stop";
  stop.textContent = "结束";
  stop.addEventListener("click", finishLiveSession);
  controls.append(pause, center, stop);
  wrap.appendChild(controls);
  if (state.live && state.live.paused) {
    const paused = document.createElement("p");
    paused.id = "livePauseLabel";
    paused.className = "pause-label";
    paused.textContent = kind === "race" ? "比赛暂停" : "跑步暂停";
    wrap.appendChild(paused);
  }
  requestAnimationFrame(() => {
    const slot = document.getElementById("liveMap");
    if (slot && window.LiveMap) window.LiveMap.mount(slot, liveMapData());
  });
  return wrap;
}

function animateValue(el, from, to, digits) {
  if (from == null || to == null || from === to) {
    el.textContent = to == null ? "--" : Number(to).toFixed(digits);
    return;
  }
  const start = performance.now();
  const step = (now) => {
    const t = Math.min(1, (now - start) / 900);
    const value = from + (to - from) * t;
    el.textContent = value.toFixed(digits);
    if (t < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}

function renderPost(kind, sport) {
  const wrap = document.createElement("div");
  wrap.className = "stack";
  wrap.innerHTML = `
    <button type="button" class="textbtn" id="backHub">返回运动</button>
    <h2>恭喜完成运动！</h2>
  `;
  wrap.querySelector("#backHub").addEventListener("click", () => {
    if (state.postFrom === "history") {
      state.view = "history";
      state.postFrom = "";
      render();
      return;
    }
    state.postFrom = "";
    state.runView = "pre";
    state.raceView = "pre";
    state.preDetail = "";
    state.raceDetail = "";
    state.otherView = "";
    showSportDay();
  });
  const session = state.lastSession && state.lastSession.sport === sport ? state.lastSession : sportSessions(sport).slice(-1)[0];
  if (!session) {
    const empty = document.createElement("div");
    empty.className = "card";
    empty.innerHTML = "<p>还没有这一次的记录</p><p class='note'>结束后会显示本次成绩，以及历史参数如何被这次运动改写。</p>";
    wrap.appendChild(empty);
    return wrap;
  }
  const now = document.createElement("div");
  now.className = "metric-grid";
  now.innerHTML = `
    <div class="card"><span>本次距离</span><strong>${session.distanceKm.toFixed(2)} 公里</strong></div>
    <div class="card"><span>本次时长</span><strong>${session.durationMin.toFixed(1)} 分钟</strong></div>
    <div class="card"><span>本次配速</span><strong>${session.paceSec ? formatPace(1000, session.paceSec * 1000) : "--"}</strong></div>
    <div class="card"><span>平均心率</span><strong>${session.avgHr ? Math.round(session.avgHr) : "--"}</strong></div>
    <div class="card"><span>最高心率</span><strong>${session.maxHr || "--"}</strong></div>
    <div class="card"><span>超限次数</span><strong>${session.overCount == null ? "--" : session.overCount}</strong></div>
  `;
  wrap.appendChild(now);
  const postActions = document.createElement("div");
  postActions.className = "card post-record";
  postActions.innerHTML = `
    <div>
      <strong>${session.event || session.sport}</strong>
      <p class="note">${session.distanceKm.toFixed(2)} 公里 · ${session.durationMin.toFixed(1)} 分钟 · 配速 ${sessionPaceLabel(session)}${session.assumed ? " · 演示假设" : ""}</p>
    </div>
    ${logActionButtons("sport", session.id)}
  `;
  wrap.appendChild(postActions);
  bindLogActions(postActions);

  const update = document.createElement("div");
  update.className = "card";
  update.innerHTML = "<p>历史参数更新</p>";
  const before = state.paramBefore || currentParams(sport);
  const after = state.paramAfter || currentParams(sport);
  [
    ["sessions", "历史场次", 0],
    ["avgDistance", "平均距离", 2],
    ["avgHr", "平均心率", 0],
    ["safeHi", "安全上限", 0],
  ].forEach(([key, label, digits]) => {
    const row = document.createElement("div");
    row.className = "param-row" + (before[key] !== after[key] ? " updated" : "");
    row.innerHTML = `<span>${label}</span><strong></strong>`;
    update.appendChild(row);
    animateValue(row.querySelector("strong"), before[key], after[key], digits);
  });
  wrap.appendChild(update);

  const recover = document.createElement("div");
  recover.className = "card";
  const recoverNote = session.durationMin >= 60
    ? "这次超过 60 分钟。建议先慢走放松，今天其余时间降低强度。恢复天数仍要等睡眠和 HRV 记录。"
    : "这次时长较短。建议补水并观察身体感觉。恢复天数仍要等睡眠和 HRV 记录。";
  recover.innerHTML = `<p>恢复与建议</p><p class="note">${recoverNote}</p>`;
  wrap.appendChild(recover);
  return wrap;
}

function renderHistory() {
  const wrap = document.createElement("div");
  wrap.className = "stack";
  wrap.innerHTML = `<button type="button" class="textbtn" id="backHome">返回主页</button><h2>历史记录</h2>`;
  wrap.querySelector("#backHome").addEventListener("click", () => { state.view = "home"; render(); });
  if (!state.updates.length) {
    const empty = document.createElement("div");
    empty.className = "card";
    empty.innerHTML = "<p class='note'>还没有更新记录。</p>";
    wrap.appendChild(empty);
    return wrap;
  }
  linkSportUpdates();
  ensureMealIds();
  state.updates.slice().reverse().forEach((item) => {
    const session = sessionForUpdate(item);
    const meal = item.mealId ? mealById(item.mealId) : null;
    const card = document.createElement("div");
    card.className = "card history-item" + (session ? " clickable" : "");
    card.innerHTML = `<div class="history-head"><span class="history-tag">${item.type}</span><span class="note">${formatSessionTime(item.at)}</span></div><p>${item.text}</p>${session ? logActionButtons("sport", session.id) : meal ? logActionButtons("meal", meal.id) : ""}`;
    if (session) card.addEventListener("click", () => openSessionPost(session, "history"));
    wrap.appendChild(card);
    bindLogActions(card);
  });
  return wrap;
}

function renderBody() {
  const wrap = document.createElement("div");
  wrap.className = "stack";
  wrap.innerHTML = `<button type="button" class="textbtn" id="backHome">返回主页</button><h2>身体指标</h2>`;
  wrap.querySelector("#backHome").addEventListener("click", () => { state.view = "home"; render(); });
  const grid = document.createElement("div");
  grid.className = "metric-grid";
  const height = state.heightUnknown || !state.height ? "--" : state.height;
  const weight = state.weightUnknown || !state.weight ? "--" : state.weight;
  let bmi = "--";
  if (height !== "--" && weight !== "--") bmi = (Number(weight) / ((Number(height) / 100) ** 2)).toFixed(1);
  grid.innerHTML = `
    <div class="card"><span>身高</span><strong>${height} cm</strong></div>
    <div class="card"><span>体重</span><strong>${weight} 公斤</strong></div>
    <div class="card"><span>BMI</span><strong>${bmi}</strong></div>
    <div class="card"><span>静息心率</span><strong>${rhrNumber() || "--"}</strong></div>
  `;
  wrap.appendChild(grid);
  return wrap;
}

function renderOther() {
  const wrap = document.createElement("div");
  wrap.className = "stack";
  wrap.innerHTML = `<button type="button" class="textbtn" id="backHome">返回主页</button><h2>其他运动</h2><p class="note">这些模块保留。当前先打磨跑步的前中后。</p>`;
  wrap.querySelector("#backHome").addEventListener("click", () => { state.view = "home"; render(); });
  wrap.appendChild(sportPicker(state.trainSport, (sport) => {
    state.trainSport = sport;
    render();
  }));
  const ref = sportReference(state.trainSport);
  const card = document.createElement("div");
  card.className = "card";
  card.innerHTML = `<p>${state.trainSport}</p><p class="note">${ref.zone}。该项目的前中后入口保留。</p>`;
  wrap.appendChild(card);
  return wrap;
}

function renderRaceHub() {
  const wrap = document.createElement("div");
  wrap.className = "stack";
  wrap.innerHTML = `
    <button type="button" class="textbtn" id="backHome">返回主页</button>
    <h2>比赛</h2>
    <p class="note">先看赛前历史和建议，再开始这一场。</p>
  `;
  wrap.querySelector("#backHome").addEventListener("click", () => { state.view = "home"; render(); });
  const actions = document.createElement("div");
  actions.className = "choices";
  actions.append(
    chip("赛前", false, () => { state.raceView = "pre"; render(); }),
    chip("赛后", false, () => { state.raceView = "post"; render(); }),
  );
  wrap.appendChild(actions);
  const start = document.createElement("button");
  start.type = "button";
  start.className = "primary wide";
  start.textContent = "开始比赛";
  start.addEventListener("click", () => {
    state.raceView = "live";
    startLiveSession("race", state.raceSport || "公路全马");
  });
  wrap.appendChild(start);
  return wrap;
}

function renderRecordSheet() {
  const sheet = document.getElementById("recordSheet");
  if (!state.recordOpen || state.phase !== "app") {
    sheet.hidden = true;
    sheet.innerHTML = "";
    return;
  }
  sheet.hidden = false;
  const panel = document.createElement("div");
  panel.className = "record-panel";
  if (state.recordView === "menu") {
    panel.innerHTML = `
      <div class="section-head"><h3>记录</h3><button type="button" class="textbtn" id="closeRecord">关闭</button></div>
      <div class="record-grid">
        <button type="button" class="record-item" data-act="weight"><i>KG</i>添加体重</button>
        <button type="button" class="record-item" data-act="diet"><i>食</i>记饮食</button>
        <button type="button" class="record-item" data-act="sport"><i>跑</i>记运动</button>
        <button type="button" class="record-item" data-act="later"><i>水</i>去喝水</button>
      </div>
    `;
    panel.querySelector("#closeRecord").addEventListener("click", closeRecord);
    panel.querySelectorAll(".record-item").forEach((btn) => {
      btn.addEventListener("click", () => {
        const act = btn.getAttribute("data-act");
        if (act === "sport") openSportPick();
        else if (act === "weight") openRecord("weight");
        else if (act === "diet") {
          setSelectedDay(localToday());
          openDietLog();
        }
        else if (act === "later" && btn.textContent.includes("喝水")) openRecord("water");
        else openRecord("later");
      });
    });
  } else if (state.recordView === "sport") {
    panel.innerHTML = `<div class="section-head"><h3>记录运动</h3><button type="button" class="textbtn" id="backMenu">返回</button></div><p class="note">选择项目后进入这一次的训练前。</p>`;
    panel.querySelector("#backMenu").addEventListener("click", () => openRecord("menu"));
    const list = document.createElement("div");
    list.className = "sport-list";
    const sports = ["跑步", "公路全马", "公路半马", "越野跑"].concat(state.sports.filter((sport) => sport !== "跑步"));
    [...new Set(sports)].forEach((sport) => {
      list.appendChild(chip(sport, sport === "跑步", () => startSportFromRecord(sport)));
    });
    panel.appendChild(list);
  } else if (state.recordView === "weight") {
    panel.innerHTML = `
      <div class="section-head"><h3>添加体重</h3><button type="button" class="textbtn" id="backMenu">返回</button></div>
      <label class="field">体重（公斤）<input id="weightInput" type="number" min="30" max="200" step="0.1" value="${state.weightUnknown ? "" : state.weight}" /></label>
      <button type="button" class="start-session" id="saveWeight" style="margin-top:12px">保存</button>
    `;
    panel.querySelector("#backMenu").addEventListener("click", () => openRecord("menu"));
    panel.querySelector("#saveWeight").addEventListener("click", () => {
      const value = Number(panel.querySelector("#weightInput").value);
      if (value >= 30 && value <= 200) {
        state.weight = String(value);
        state.weightUnknown = false;
        ensureWeightLog();
        closeRecord();
      }
    });
  } else if (state.recordView === "diet") {
    panel.innerHTML = `
      <div class="section-head"><h3>记饮食</h3><button type="button" class="textbtn" id="backMenu">返回</button></div>
      <p class="note">先留出餐次入口，具体记录稍后发展。</p>
      <div class="record-grid">
        <button type="button" class="record-item" data-meal="早餐"><i>早</i>早餐</button>
        <button type="button" class="record-item" data-meal="早加餐"><i>早加</i>早加餐</button>
        <button type="button" class="record-item" data-meal="午餐"><i>午</i>午餐</button>
        <button type="button" class="record-item" data-meal="午加餐"><i>午加</i>午加餐</button>
        <button type="button" class="record-item" data-meal="晚餐"><i>晚</i>晚餐</button>
        <button type="button" class="record-item" data-meal="晚加餐"><i>晚加</i>晚加餐</button>
      </div>
    `;
    panel.querySelector("#backMenu").addEventListener("click", () => openRecord("menu"));
    panel.querySelectorAll(".record-item").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.recordView = "meal";
        state.mealName = btn.getAttribute("data-meal");
        render();
      });
    });
  } else if (state.recordView === "meal") {
    const dish = dishById(state.mealDish);
    panel.innerHTML = `
      <div class="section-head"><h3>${state.mealName || "饮食"}</h3><button type="button" class="textbtn" id="backDiet">返回</button></div>
      <p class="note">先选一道菜。食物里的水会计入今日完成量；单份钠达到 400 mg 时，会建议多喝一些水。</p>
      <div class="choices" id="dishChoices"></div>
      <p class="note" id="dishNote">${dish ? `${dish.name} ${dishDefaultAmount(dish)} ${dishUnit(dish)}，含水约 ${dishWaterMl(dish)} mL，钠约 ${dishSodiumMg(dish)} mg。${dishSodiumExtra(dish) ? `钠偏高，建议多喝 ${dishSodiumExtra(dish)} mL。` : ""}` : "还没有选菜。"}</p>
      <button type="button" class="start-session" id="saveMeal" style="margin-top:12px">记下这一餐</button>
    `;
    const choices = panel.querySelector("#dishChoices");
    dishesForPick().forEach((item) => {
      choices.appendChild(chip(item.name, state.mealDish === item.id, () => {
        state.mealDish = item.id;
        render();
      }));
    });
    panel.querySelector("#backDiet").addEventListener("click", () => {
      state.recordOpen = false;
      state.view = "diet";
      render();
    });
    panel.querySelector("#saveMeal").addEventListener("click", () => {
      const picked = dishById(state.mealDish);
      if (!picked) return;
      const logged = mealFromDish(picked, state.mealName || "一餐");
      state.mealLogs.push(logged);
      addUpdate("饮食", mealUpdateText(logged), { mealId: logged.id });
      state.mealDish = "";
      state.recordOpen = false;
      state.view = "dietDay";
      render();
    });
  } else if (state.recordView === "foodAmount") {
    const dish = foodSheetDish();
    if (!dish) {
      closeFoodSheet();
      return;
    }
    const grams = foodSheetGrams();
    const nutri = foodNutrients(dish, grams || 0);
    const units = dishPickUnits(dish);
    const amountText = state.foodSheetAmount === "" ? "0" : state.foodSheetAmount;
    panel.className = "record-panel food-amount-panel";
    panel.innerHTML = `
      <div class="food-sheet-head">
        <button type="button" class="food-sheet-title" id="toggleMeal">${foodDateMealTitle()} ▾</button>
        <button type="button" class="textbtn" id="closeFoodSheet">关闭</button>
      </div>
      ${state.foodSheetMealOpen ? `<div class="food-meal-pick">${DIET_MEALS.map((meal) => `<button type="button" class="chip${(state.dietMeal || state.mealName) === meal ? " on" : ""}" data-meal="${meal}">${meal}</button>`).join("")}</div>` : ""}
      <button type="button" class="food-sheet-dish" id="openFoodDetail">
        <i>${dish.name.slice(0, 1)}</i>
        <div>
          <strong>${dish.name}</strong>
          <span>${nutri.kcal} 千卡 / ${amountText}${unitLabel(state.foodSheetUnit)}</span>
        </div>
        <em>›</em>
      </button>
      <div class="food-sheet-macros">
        <div><span>热量(千卡)</span><strong>${grams ? nutri.kcal : "--"}</strong></div>
        <div><span>碳水(克)</span><strong>${grams ? nutri.carb : "--"}</strong></div>
        <div><span>脂肪(克)</span><strong>${grams ? nutri.fat : "--"}</strong></div>
        <div><span>蛋白质(克)</span><strong>${grams ? nutri.protein : "--"}</strong></div>
      </div>
      <div class="food-sheet-micros">
        <div><span>含水</span><strong>${grams ? `${nutri.water} mL` : "--"}</strong></div>
        <div><span>钠</span><strong>${grams ? `${nutri.sodium} mg` : "--"}</strong></div>
        <div><span>膳食纤维</span><strong>--</strong></div>
        <div><span>钙</span><strong>--</strong></div>
      </div>
      <p class="food-sheet-amount">${amountText} <small>${unitLabel(state.foodSheetUnit)}</small></p>
      <div class="food-unit-tabs">
        ${units.map((unit) => `<button type="button" class="${state.foodSheetUnit === unit ? "on" : ""}" data-unit="${unit}">${unitLabel(unit)}</button>`).join("")}
      </div>
      <div class="food-keypad">
        ${["1", "2", "3", "del", "4", "5", "6", "7", "8", "9", ".", "0"].map((key) => {
          if (key === "del") return `<button type="button" data-key="del">⌫</button>`;
          return `<button type="button" data-key="${key}">${key}</button>`;
        }).join("")}
        <button type="button" class="food-ok" data-key="ok">✓</button>
      </div>
    `;
    panel.querySelector("#closeFoodSheet").addEventListener("click", closeFoodSheet);
    panel.querySelector("#toggleMeal").addEventListener("click", () => {
      state.foodSheetMealOpen = !state.foodSheetMealOpen;
      render();
    });
    panel.querySelectorAll("[data-meal]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.dietMeal = btn.getAttribute("data-meal");
        state.mealName = state.dietMeal;
        state.foodSheetMealOpen = false;
        render();
      });
    });
    panel.querySelector("#openFoodDetail").addEventListener("click", () => {
      state.recordOpen = false;
      state.view = "foodDetail";
      state.foodDetailUnit = "serving";
      render();
    });
    panel.querySelectorAll("[data-unit]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const nextUnit = btn.getAttribute("data-unit");
        const currentGrams = foodSheetGrams() || dish.grams;
        state.foodSheetUnit = nextUnit;
        state.foodSheetAmount = String(amountFromGrams(dish, currentGrams, nextUnit) || defaultAmountForUnit(dish, nextUnit));
        render();
      });
    });
    panel.querySelectorAll("[data-key]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const key = btn.getAttribute("data-key");
        if (key === "ok") saveFoodSheet();
        else applyFoodKey(key);
      });
    });
  } else if (state.recordView === "foodQuick") {
    panel.innerHTML = `
      <div class="section-head"><h3>快记</h3><button type="button" class="textbtn" id="closeQuick">关闭</button></div>
      <label class="field">名称<input id="quickName" type="text" placeholder="例如 家里的汤" /></label>
      <label class="field">热量（千卡）<input id="quickKcal" type="number" min="1" max="3000" step="1" /></label>
      <p class="note">快记只记下名称和热量。三大营养素和微量元素没有称量时保持空白。</p>
      <button type="button" class="start-session" id="saveQuick" style="margin-top:12px">记下</button>
    `;
    panel.querySelector("#closeQuick").addEventListener("click", closeFoodSheet);
    panel.querySelector("#saveQuick").addEventListener("click", () => {
      const name = panel.querySelector("#quickName").value.trim();
      const kcal = Number(panel.querySelector("#quickKcal").value);
      if (!name || !(kcal > 0)) return;
      const meal = state.dietMeal || state.mealName || "一餐";
      const logged = {
        id: `meal-${Date.now()}-${Math.random().toString(16).slice(2, 6)}`,
        meal,
        dish: name,
        dishId: "",
        unit: "份",
        amount: 1,
        grams: 0,
        kcal: Math.round(kcal),
        carb: null,
        protein: null,
        fat: null,
        waterMl: 0,
        sodiumMg: 0,
        sodiumExtra: 0,
        at: selectedLogAt(),
      };
      state.mealLogs.push(logged);
      addUpdate("饮食", mealUpdateText(logged), { mealId: logged.id });
      state.recordOpen = false;
      state.view = "dietDay";
      render();
    });
  } else if (state.recordView === "editMeal") {
    const item = mealById(state.editMealId);
    if (!item) {
      state.recordOpen = false;
      render();
      return;
    }
    const range = amountRange(item.unit || "g");
    panel.innerHTML = `
      <div class="section-head"><h3>编辑饮食</h3><button type="button" class="textbtn" id="closeEdit">关闭</button></div>
      <p>${item.meal} · ${item.dish}</p>
      <label class="field">数量（${item.unit || "g"}）<input id="mealAmount" type="number" min="${range.min}" max="${range.max}" step="${range.step}" value="${item.amount != null ? item.amount : item.grams}" /></label>
      <p class="note">改完后会按新的数量重算热量、营养素和食物水分。</p>
      <button type="button" class="start-session" id="saveMealEdit" style="margin-top:12px">保存</button>
      <button type="button" class="ghost" id="deleteMealEdit" style="margin-top:8px;width:100%">删除这条记录</button>
    `;
    panel.querySelector("#closeEdit").addEventListener("click", closeRecord);
    panel.querySelector("#saveMealEdit").addEventListener("click", () => {
      const amount = Number(panel.querySelector("#mealAmount").value);
      if (!(amount >= range.min && amount <= range.max)) return;
      applyMealAmount(item, amount);
      closeRecord();
    });
    panel.querySelector("#deleteMealEdit").addEventListener("click", () => deleteMealLog(item.id));
  } else if (state.recordView === "editSport") {
    const session = sessionById(state.editSessionId);
    if (!session) {
      state.recordOpen = false;
      render();
      return;
    }
    panel.innerHTML = `
      <div class="section-head"><h3>编辑运动</h3><button type="button" class="textbtn" id="closeEdit">关闭</button></div>
      <p>${session.sport} · ${session.distanceKm.toFixed(2)} 公里</p>
      <label class="field">时长（min）<input id="sportMin" type="number" min="0.1" max="600" step="0.1" value="${session.durationMin.toFixed(1)}" /></label>
      <p class="note">改完后会按新的时长重算配速。距离保持原记录。</p>
      <button type="button" class="start-session" id="saveSportEdit" style="margin-top:12px">保存</button>
      <button type="button" class="ghost" id="deleteSportEdit" style="margin-top:8px;width:100%">删除这条记录</button>
    `;
    panel.querySelector("#closeEdit").addEventListener("click", closeRecord);
    panel.querySelector("#saveSportEdit").addEventListener("click", () => {
      const minutes = Number(panel.querySelector("#sportMin").value);
      if (!(minutes >= 0.1 && minutes <= 600)) return;
      applySportMinutes(session, minutes);
      closeRecord();
    });
    panel.querySelector("#deleteSportEdit").addEventListener("click", () => deleteSportLog(session.id));
  } else if (state.recordView === "water") {
    const plan = waterPlan();
    panel.innerHTML = `
      <div class="section-head"><h3>喝水</h3><button type="button" class="textbtn" id="backMenu">返回</button></div>
      <p class="hero-num water-num">${plan.suggestedDrink} <small>mL</small></p>
      <div class="water-sheet-row">
        <div class="water-ring" style="--p:${plan.pct}"><span>${plan.pct}%</span></div>
        <p class="note">今日建议喝水量。已喝 ${plan.drunk} mL，加上食物含水 ${plan.foodWater} mL，完成 ${plan.completed} / ${plan.goal} mL。</p>
      </div>
      <p class="note">基础总量 ${plan.cohort.total} mL，按${plan.cohort.label}。世卫组织引用的适宜摄入量含水和食物水分，其中约 80% 来自饮水，所以基础建议先喝 ${plan.baseDrink} mL。</p>
      <p class="note">今天运动 ${plan.sportMin.toFixed(1)} 分钟，按每分钟 8 mL 估算补 ${plan.activityExtra} mL。高钠菜加 ${plan.sodiumExtra} mL。</p>
      <div class="water-presets">
        <button type="button" class="chip" data-ml="150">150 mL</button>
        <button type="button" class="chip" data-ml="250">250 mL</button>
        <button type="button" class="chip" data-ml="350">350 mL</button>
        <button type="button" class="chip" data-ml="500">500 mL</button>
      </div>
      <label class="field">自定义 mL<input id="waterMl" type="number" min="50" max="2000" step="10" placeholder="例如 200" /></label>
      <button type="button" class="start-session" id="saveWater" style="margin-top:12px">记下这次喝水</button>
    `;
    panel.querySelector("#backMenu").addEventListener("click", () => openRecord("menu"));
    const saveMl = (ml) => {
      if (!(ml >= 50 && ml <= 2000)) return;
      state.waterLogs.push({ ml, at: Date.now() });
      addUpdate("喝水", `${ml} mL`);
      closeRecord();
    };
    panel.querySelectorAll("[data-ml]").forEach((btn) => {
      btn.addEventListener("click", () => saveMl(Number(btn.getAttribute("data-ml"))));
    });
    panel.querySelector("#saveWater").addEventListener("click", () => saveMl(Number(panel.querySelector("#waterMl").value)));
  } else {
    panel.innerHTML = `
      <div class="section-head"><h3>这项记录稍后接入</h3><button type="button" class="textbtn" id="backMenu">返回</button></div>
      <p class="note">喝水和围度还没有数据入口。现在可以先记体重、饮食或运动。</p>
    `;
    panel.querySelector("#backMenu").addEventListener("click", () => openRecord("menu"));
  }
  sheet.innerHTML = "";
  sheet.appendChild(panel);
  sheet.onclick = (event) => {
    if (event.target === sheet) closeRecord();
  };
}

function suggestedMacros() {
  return { carb: 55, protein: 25, fat: 20 };
}

function ensureMacros() {
  if (state.macroTouched && state.macroCarb != null) return;
  const next = suggestedMacros();
  state.macroCarb = next.carb;
  state.macroProtein = next.protein;
  state.macroFat = next.fat;
}

function setMacro(key, value) {
  const next = Math.max(5, Math.min(80, Math.round(Number(value))));
  const keys = ["macroCarb", "macroProtein", "macroFat"];
  const others = keys.filter((item) => item !== key);
  const remain = 100 - next;
  const oldRemain = state[others[0]] + state[others[1]];
  state[key] = next;
  if (oldRemain <= 0) {
    state[others[0]] = Math.round(remain / 2);
    state[others[1]] = remain - state[others[0]];
  } else {
    state[others[0]] = Math.round(remain * (state[others[0]] / oldRemain));
    state[others[1]] = remain - state[others[0]];
  }
  state.macroTouched = true;
}

function renderSportPick() {
  const wrap = document.createElement("div");
  wrap.className = "stack";
  wrap.innerHTML = `<button type="button" class="textbtn" id="backSportDay">返回运动</button><h2>记运动</h2><p class="note">点一个项目，进入这一次的训练前。</p>`;
  wrap.querySelector("#backSportDay").addEventListener("click", showSportDay);
  const grid = document.createElement("div");
  grid.className = "sport-grid";
  SPORTS.forEach((sport) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "sport-tile";
    btn.innerHTML = `<strong>${sport}</strong><span>${isRunnerSport(sport) ? "先打磨跑者前中后" : "模块保留"}</span>`;
    btn.addEventListener("click", () => startSportFromRecord(sport));
    grid.appendChild(btn);
  });
  wrap.appendChild(grid);
  wrap.appendChild(createActivityDayChannel());
  return wrap;
}

function userAgeForBudget() {
  if (state.birthUnknown) return FALLBACK_AGE;
  return ageFromBirth() ?? FALLBACK_AGE;
}

function bmrValue() {
  const kg = currentWeightKg();
  if (kg == null || state.heightUnknown || !state.height) return null;
  const cm = Number(state.height);
  const age = userAgeForBudget();
  const male = 10 * kg + 6.25 * cm - 5 * age + 5;
  const female = 10 * kg + 6.25 * cm - 5 * age - 161;
  if (state.sex === "male") return male;
  if (state.sex === "female") return female;
  return (male + female) / 2;
}

function budgetDate() {
  if (["dietDay", "diet", "dietReport", "foodList", "foodDetail", "foodAll", "sportDay", "sportReport"].includes(state.view)) {
    return selectedDate();
  }
  return localToday();
}

function sportKcalOn(date) {
  return sessionsOnDay(date).reduce((sum, row) => sum + (sessionKcal(row) || 0), 0);
}

function baseSuggestedBudget() {
  const bmr = bmrValue();
  if (bmr == null) return null;
  const factor = state.exp === "long" ? 1.725 : state.exp === "regular" ? 1.55 : 1.375;
  return Math.round(bmr * factor);
}

function suggestedBudget(date) {
  const base = baseSuggestedBudget();
  if (base == null) return null;
  return base + Math.round(sportKcalOn(date || budgetDate()));
}

function currentBudget() {
  const extra = Math.round(sportKcalOn(budgetDate()));
  if (state.budgetTouched && state.kcalBudget != null) return state.kcalBudget + extra;
  return suggestedBudget();
}

function dayHasSnackSplit(date) {
  return mealsOnDay(date || selectedDate()).some((item) => SNACK_MEALS.includes(item.meal));
}

function mealShare(meal, split) {
  const table = split
    ? { 早餐: 0.25, 早加餐: 0.05, 午餐: 0.32, 午加餐: 0.08, 晚餐: 0.25, 晚加餐: 0.05 }
    : { 早餐: 0.30, 午餐: 0.40, 晚餐: 0.30, 早加餐: 0, 午加餐: 0, 晚加餐: 0 };
  return table[meal] || 0;
}

function mealSuggestRange(meal, date) {
  const budget = currentBudget();
  if (budget == null) return null;
  const share = mealShare(meal, dayHasSnackSplit(date));
  if (!share) return null;
  const mid = Math.round(budget * share);
  const pad = Math.max(20, Math.round(mid * 0.1));
  return { low: Math.max(0, mid - pad), high: mid + pad, mid };
}

function mealSuggestText(meal, date) {
  const range = mealSuggestRange(meal, date);
  if (!range) return "建议热量 --";
  return `建议摄入${range.low}~${range.high} 千卡`;
}

function budgetWarning(value) {
  if (value == null) return "";
  const bmr = bmrValue();
  const suggested = suggestedBudget();
  const floor = state.sex === "male" ? 1500 : 1200;
  if (value < floor || (bmr != null && value < Math.round(bmr))) return "这个热量预算偏低，请确认是否合适。";
  if (value > 4000 || (suggested != null && value > Math.round((baseSuggestedBudget() || suggested) * 1.5 + sportKcalOn(budgetDate())))) return "这个热量预算偏高，请确认是否合适。";
  return "";
}

function macroGrams(budget) {
  if (budget == null) return { carb: "--", protein: "--", fat: "--" };
  return {
    carb: Math.round((budget * state.macroCarb) / 100 / 4),
    protein: Math.round((budget * state.macroProtein) / 100 / 4),
    fat: Math.round((budget * state.macroFat) / 100 / 9),
  };
}

function periodRange(period, date) {
  const day = new Date(date.getFullYear(), date.getMonth(), date.getDate());
  if (period === "week") {
    const start = weekStartSunday(day);
    return { start, end: addDays(start, 7), label: "本周" };
  }
  if (period === "month") {
    const start = new Date(day.getFullYear(), day.getMonth(), 1);
    return { start, end: new Date(day.getFullYear(), day.getMonth() + 1, 1), label: `${day.getMonth() + 1}月` };
  }
  if (period === "quarter") {
    const q = Math.floor(day.getMonth() / 3);
    const start = new Date(day.getFullYear(), q * 3, 1);
    return { start, end: new Date(day.getFullYear(), q * 3 + 3, 1), label: `${day.getFullYear()}年第${q + 1}季度` };
  }
  if (period === "year") {
    const start = new Date(day.getFullYear(), 0, 1);
    return { start, end: new Date(day.getFullYear() + 1, 0, 1), label: `${day.getFullYear()}年` };
  }
  return { start: day, end: addDays(day, 1), label: dayTitleText(day) };
}

function inRange(ts, start, end) {
  return ts >= start.getTime() && ts < end.getTime();
}

function periodStats(period, date) {
  const range = periodRange(period, date);
  const meals = state.mealLogs.filter((item) => inRange(item.at, range.start, range.end));
  const sessions = state.sessions.filter((session) => inRange(session.endedAt, range.start, range.end));
  const intake = meals.reduce((sum, item) => sum + (item.kcal || 0), 0);
  const sport = sessions.reduce((sum, item) => sum + (sessionKcal(item) || 0), 0);
  const km = sessions.reduce((sum, item) => sum + (item.distanceKm || 0), 0);
  const minutes = sessions.reduce((sum, item) => sum + (item.durationMin || 0), 0);
  const mealDays = new Set(meals.map((item) => ymd(new Date(item.at)))).size;
  const sportDays = new Set(sessions.map((item) => ymd(new Date(item.endedAt)))).size;
  const days = Math.max(1, Math.round((range.end.getTime() - range.start.getTime()) / 86400000));
  return { range, meals, sessions, intake, sport, km, minutes, mealDays, sportDays, days };
}

function dayMarkMode() {
  if (state.homeTab === "myCal") return "both";
  if (state.view === "sportDay") return "sport";
  return "diet";
}

function dayMarkClass(date, mode) {
  const marks = [];
  if ((mode === "diet" || mode === "both") && mealsOnDay(date).length) marks.push("diet");
  if ((mode === "sport" || mode === "both") && sessionsOnDay(date).length) marks.push("sport");
  return marks.join(" ");
}

function dayDotsHtml(date, mode) {
  const marks = dayMarkClass(date, mode).split(" ").filter(Boolean);
  if (!marks.length) return "";
  return `<span class="day-dots">${marks.map((kind) => `<i class="${kind}-mark"></i>`).join("")}</span>`;
}

function shiftSelectedDay(dir) {
  setSelectedDay(addDays(selectedDate(), dir));
  state.calOpen = false;
  render();
}

function bindMonthCalendar(root, closeOnPick) {
  const monthY = state.calMonthY || selectedDate().getFullYear();
  const monthM = state.calMonthM || selectedDate().getMonth() + 1;
  const prev = root.querySelector("#calPrev");
  const next = root.querySelector("#calNext");
  if (prev) {
    prev.addEventListener("click", () => {
      const date = new Date(monthY, monthM - 2, 1);
      state.calMonthY = date.getFullYear();
      state.calMonthM = date.getMonth() + 1;
      render();
    });
  }
  if (next) {
    next.addEventListener("click", () => {
      const date = new Date(monthY, monthM, 1);
      state.calMonthY = date.getFullYear();
      state.calMonthM = date.getMonth() + 1;
      render();
    });
  }
  root.querySelectorAll("[data-month-day]").forEach((btn) => {
    btn.addEventListener("click", () => {
      setSelectedDay(parseYmd(btn.getAttribute("data-month-day")));
      if (closeOnPick) state.calOpen = false;
      render();
    });
  });
}

function renderCalNav() {
  const selected = selectedDate();
  const wrap = document.createElement("div");
  wrap.className = "cal-nav";
  const weekStart = weekStartSunday(selected);
  const weekDays = Array.from({ length: 7 }, (_, i) => addDays(weekStart, i));
  const mode = dayMarkMode();
  wrap.innerHTML = `
    <div class="cal-head">
      <button type="button" class="textbtn" id="calDayPrev">‹</button>
      <button type="button" class="cal-title" id="calToggle">${dayTitleText(selected)} <i>▾</i></button>
      <button type="button" class="textbtn" id="calDayNext">›</button>
    </div>
    <div class="week-strip">
      ${weekDays.map((date) => {
        const on = sameDay(date, selected);
        return `<button type="button" class="week-day ${on ? "on" : ""}" data-day="${ymd(date)}"><span>${["日", "一", "二", "三", "四", "五", "六"][date.getDay()]}</span>${dayDotsHtml(date, mode)}</button>`;
      }).join("")}
    </div>
  `;
  wrap.querySelector("#calDayPrev").addEventListener("click", () => shiftSelectedDay(-1));
  wrap.querySelector("#calDayNext").addEventListener("click", () => shiftSelectedDay(1));
  wrap.querySelector("#calToggle").addEventListener("click", () => {
    state.calOpen = !state.calOpen;
    if (state.calOpen) {
      state.calMonthY = selected.getFullYear();
      state.calMonthM = selected.getMonth() + 1;
    }
    render();
  });
  wrap.querySelectorAll("[data-day]").forEach((btn) => {
    btn.addEventListener("click", () => {
      setSelectedDay(parseYmd(btn.getAttribute("data-day")));
      render();
    });
  });
  return wrap;
}

function monthCalendarHtml(year, month, selected, mode) {
  const first = new Date(year, month - 1, 1);
  const start = weekStartSunday(first);
  const cells = Array.from({ length: 42 }, (_, i) => addDays(start, i));
  const markMode = mode || dayMarkMode();
  return `
    <div class="month-cal">
      <div class="month-cal-head">
        <button type="button" class="textbtn cal-month-btn" id="calPrev" aria-label="上一月">‹</button>
        <strong>${year}年${month}月</strong>
        <button type="button" class="textbtn cal-month-btn" id="calNext" aria-label="下一月">›</button>
      </div>
      <div class="month-weekdays">${["日", "一", "二", "三", "四", "五", "六"].map((name) => `<span>${name}</span>`).join("")}</div>
      <div class="month-grid">
        ${cells.map((date) => {
          const inMonth = date.getMonth() === month - 1;
          const on = sameDay(date, selected);
          return `<button type="button" class="month-day ${inMonth ? "" : "out"} ${on ? "on" : ""}" data-month-day="${ymd(date)}"><span class="day-num">${date.getDate()}</span>${dayDotsHtml(date, markMode)}</button>`;
        }).join("")}
      </div>
    </div>
  `;
}

function renderCalSheet() {
  const sheet = document.getElementById("calSheet");
  const onDayPage = state.view === "sportDay" || state.view === "dietDay";
  if (!sheet || !state.calOpen || !onDayPage || state.phase !== "app") {
    if (sheet) {
      sheet.hidden = true;
      sheet.innerHTML = "";
    }
    return;
  }
  const selected = selectedDate();
  const monthY = state.calMonthY || selected.getFullYear();
  const monthM = state.calMonthM || selected.getMonth() + 1;
  sheet.hidden = false;
  sheet.innerHTML = `<div class="cal-panel">${monthCalendarHtml(monthY, monthM, selected, "both")}</div>`;
  bindMonthCalendar(sheet, true);
  sheet.onclick = (event) => {
    if (event.target === sheet) {
      state.calOpen = false;
      render();
    }
  };
}

function renderMyCalendar() {
  const selected = selectedDate();
  const monthY = state.calMonthY || selected.getFullYear();
  const monthM = state.calMonthM || selected.getMonth() + 1;
  const meals = mealsOnDay(selected);
  const sessions = sessionsOnDay(selected);
  const intake = meals.reduce((sum, item) => sum + (item.kcal || 0), 0);
  const sport = sessions.reduce((sum, item) => sum + (sessionKcal(item) || 0), 0);
  const wrap = document.createElement("div");
  wrap.className = "stack";
  wrap.innerHTML = `
    <button type="button" class="textbtn" id="backCalorie">返回热量历史</button>
    <h2>我的日历</h2>
    <p class="note">蓝点是饮食，橙点是运动。同一天可以同时出现。</p>
    ${monthCalendarHtml(monthY, monthM, selected, "both")}
    <div class="card">
      <div class="section-head"><strong>${dayTitleText(selected)}</strong></div>
      <div class="hist-metrics">
        <div class="in"><i>入</i><span>摄入</span><strong>${meals.length ? Math.round(intake) : "--"}</strong></div>
        <div class="out"><i>耗</i><span>消耗</span><strong>${sessions.length ? Math.round(sport) : "--"}</strong></div>
        <div><i>总</i><span>总计</span><strong>${meals.length ? signedKcal(intake - (sessions.length ? sport : 0)) : "--"}</strong></div>
      </div>
    </div>
    <div class="cal-report-actions">
      <button type="button" class="ghost" id="openSportReportFromCal">运动报告</button>
      <button type="button" class="primary" id="openDietReportFromCal">饮食报告</button>
    </div>
  `;
  wrap.querySelector("#backCalorie").addEventListener("click", () => {
    state.homeTab = "calorie";
    render();
  });
  wrap.querySelector("#openSportReportFromCal").addEventListener("click", () => {
    state.reportFrom = "myCal";
    state.view = "sportReport";
    render();
  });
  wrap.querySelector("#openDietReportFromCal").addEventListener("click", () => {
    state.reportFrom = "myCal";
    state.view = "dietReport";
    render();
  });
  bindMonthCalendar(wrap, false);
  return wrap;
}

function backFromDayReport(kind) {
  if (state.reportFrom === "myCal") {
    state.reportFrom = "";
    state.view = "profile";
    state.homeTab = "myCal";
    render();
    return;
  }
  state.reportFrom = "";
  if (kind === "diet") {
    state.view = "dietDay";
    render();
    return;
  }
  showSportDay();
}

function dietDayHead() {
  const budget = currentBudget();
  const remain = viewRemain();
  const over = remain != null && remain < 0;
  return `
    <div class="day-budget">
      <div>
        <p class="hero-num">${remain == null ? "--" : Math.abs(remain)} <small>千卡</small></p>
        <p class="note">${remain == null ? "预算未定" : over ? "多吃了" : "还可以吃"}</p>
      </div>
      <div class="day-budget-side">
        <strong>${budget == null ? "--" : budget}</strong>
        <p class="note">${sportKcalOn(selectedDate()) ? "建议预算 · 含运动" : "建议预算"}</p>
      </div>
    </div>
  `;
}

function sportDayHead() {
  const sport = Math.round(viewSportKcal());
  const bmr = bmrValue();
  return `
    <div class="day-budget">
      <div>
        <p class="hero-num">${sport} <small>千卡</small></p>
        <p class="note">已消耗</p>
      </div>
      <div class="day-budget-side">
        <strong>${bmr == null ? "--" : Math.round(bmr)}</strong>
        <p class="note">基础代谢</p>
      </div>
    </div>
  `;
}

function dietMealTabs(active) {
  return `
    <div class="day-meal-bar meals-only">
      ${DIET_MEALS.map((meal) => `<button type="button" class="day-meal ${active === meal ? "on" : ""}" data-meal="${meal}">${meal}</button>`).join("")}
    </div>
  `;
}

function bindDietDayNav(wrap) {
  wrap.querySelectorAll("[data-meal]").forEach((btn) => {
    btn.addEventListener("click", () => openDietLog(btn.getAttribute("data-meal")));
  });
}

function renderDietDay() {
  ensureMacros();
  ensureMealIds();
  const wrap = document.createElement("div");
  wrap.className = "stack day-page";
  const budget = currentBudget();
  const grams = macroGrams(budget);
  const intake = viewIntake();
  const consume = viewConsume();
  const meals = viewMeals();
  const advice = macroDayAdvice();
  wrap.innerHTML = `
    <button type="button" class="textbtn" id="backHome">返回</button>
    ${dietDayHead()}
    <div class="card">
      <div class="day-tabs"><strong>摄入 ${intake}</strong><span>消耗 ${consume == null ? "--" : consume}</span></div>
      <div class="macro-progress">
        ${macroProgressHtml()}
      </div>
    </div>
    <p class="note calorie-advice ${advice.tone}">${advice.line}</p>
    ${dietMealTabs(state.dietMeal)}
  `;
  wrap.querySelector("#backHome").insertAdjacentElement("afterend", renderCalNav());
  wrap.querySelector("#backHome").addEventListener("click", () => {
    state.view = "home";
    state.foodType = "";
    render();
  });
  bindDietDayNav(wrap);
  if (!meals.length) {
    const empty = document.createElement("div");
    empty.className = "card empty-log";
    empty.innerHTML = `<p>还没有记录饮食</p><p class="note">点上面的餐次，进入饮食页添加。加餐分成早加餐、午加餐和晚加餐。</p>`;
    wrap.appendChild(empty);
  }
  DIET_MEALS.forEach((meal) => {
    const rows = meals.filter((item) => item.meal === meal);
    if (SNACK_MEALS.includes(meal) && !rows.length) return;
    const card = document.createElement("div");
    card.className = "card";
    const total = rows.reduce((sum, item) => sum + (item.kcal || 0), 0);
    const range = mealSuggestRange(meal);
    const over = range && total > range.high ? total - range.high : 0;
    card.innerHTML = `<div class="section-head"><strong>${meal}</strong><span class="${over ? "meal-over" : ""}">${over ? `多吃了${over} 千卡` : `${total} 千卡`}</span></div>` + (rows.length ? rows.map((item) => `
      <div class="meal-log-row">
        <div><strong>${item.dish}</strong><p class="note">${mealAmountText(item)}</p></div>
        <div class="meal-log-side">
          <span>${item.kcal} 千卡</span>
          ${logActionButtons("meal", item.id)}
        </div>
      </div>
    `).join("") : `<p class="note">这一餐还没有记录。</p>`) + `<p class="meal-suggest">${mealSuggestText(meal)}</p>`;
    wrap.appendChild(card);
    if (rows.length) bindLogActions(card);
  });
  return wrap;
}

function renderDayDock() {
  const dock = document.getElementById("dayDock");
  if (!dock) return;
  if (state.phase !== "app" || (state.view !== "dietDay" && state.view !== "sportDay")) {
    dock.hidden = true;
    dock.innerHTML = "";
    return;
  }
  dock.hidden = false;
  if (state.view === "dietDay") {
    dock.innerHTML = `<button type="button" class="primary" id="openReport">饮食报告</button>`;
    dock.querySelector("#openReport").addEventListener("click", () => { state.reportFrom = ""; state.view = "dietReport"; render(); });
    return;
  }
  dock.innerHTML = `<button type="button" class="primary" id="openSportReport">运动报告</button>`;
  dock.querySelector("#openSportReport").addEventListener("click", () => { state.reportFrom = ""; state.view = "sportReport"; render(); });
}

function escapeHtml(text) {
  return String(text || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

function reportDateLabel(date) {
  return `${date.getMonth() + 1}/${date.getDate()}`;
}

function reportMark(status) {
  if (status === "over") return `<i class="day-report-mark over" aria-label="偏高">↑</i>`;
  if (status === "under") return `<i class="day-report-mark under" aria-label="偏低">↓</i>`;
  return `<i class="day-report-mark ok" aria-hidden="true"></i>`;
}

function reportStatus(actual, target) {
  const goal = Number(target);
  const value = Number(actual) || 0;
  if (!Number.isFinite(goal) || goal <= 0) return "unknown";
  const band = Math.max(20, goal * 0.1);
  if (value > goal + band) return "over";
  if (value < goal - band) return "under";
  return "ok";
}

function reportDonut(slices, title, value, unit) {
  const total = slices.reduce((sum, item) => sum + (Number(item.value) || 0), 0);
  const radius = 62;
  const circ = 2 * Math.PI * radius;
  let offset = 0;
  const rings = total
    ? slices.filter((item) => item.value > 0).map((item) => {
      const len = (item.value / total) * circ;
      const dash = `${len} ${circ - len}`;
      const node = `<circle cx="90" cy="90" r="${radius}" fill="none" stroke="${item.color}" stroke-width="22" stroke-dasharray="${dash}" stroke-dashoffset="${-offset}" transform="rotate(-90 90 90)"></circle>`;
      offset += len;
      return node;
    }).join("")
    : `<circle cx="90" cy="90" r="${radius}" fill="none" stroke="#efe4d6" stroke-width="22"></circle>`;
  return `
    <div class="day-report-donut">
      <svg viewBox="0 0 180 180" aria-hidden="true">${rings}</svg>
      <div class="day-report-donut-center">
        <span>${title}</span>
        <strong>${value}</strong>
        <em>${unit}</em>
      </div>
    </div>
  `;
}

function reportLine(color, label, value, status) {
  return `
    <div class="day-report-line">
      <i style="background:${color}"></i>
      <span>${label}</span>
      <b></b>
      <strong>${value}</strong>
      ${reportMark(status)}
    </div>
  `;
}

function mealGroupKcal(group) {
  const names = group === "breakfast" ? ["早餐", "早加餐"] : group === "lunch" ? ["午餐", "午加餐"] : ["晚餐", "晚加餐"];
  return names.reduce((sum, meal) => sum + (viewMealKcal(meal) || 0), 0);
}

function mealGroupTarget(group) {
  const budget = currentBudget();
  if (budget == null) return null;
  const split = dayHasSnackSplit(selectedDate());
  const share = group === "breakfast"
    ? mealShare("早餐", split) + mealShare("早加餐", split)
    : group === "lunch"
      ? mealShare("午餐", split) + mealShare("午加餐", split)
      : mealShare("晚餐", split) + mealShare("晚加餐", split);
  return Math.round(budget * share);
}

function mealGroupAdvice() {
  if (!viewMeals().length) return "记下饮食后，这里会按早餐、午餐、晚餐看热量分配。";
  const rows = [
    ["早餐", mealGroupKcal("breakfast"), mealGroupTarget("breakfast")],
    ["午餐", mealGroupKcal("lunch"), mealGroupTarget("lunch")],
    ["晚餐", mealGroupKcal("dinner"), mealGroupTarget("dinner")],
  ].map(([name, actual, target]) => ({ name, status: reportStatus(actual, target) }));
  const over = rows.filter((item) => item.status === "over").map((item) => item.name);
  const under = rows.filter((item) => item.status === "under").map((item) => item.name);
  if (!over.length && !under.length) return "三餐热量都贴近建议分配。早餐大约三成，午餐四成，晚餐三成，这样比较容易稳住全天摄入。";
  const bits = [];
  if (over.length) bits.push(`${over.join("、")}摄入偏多，下一餐可以清淡一点，少油并控制主食。`);
  if (under.length) bits.push(`${under.join("、")}摄入不足，可以按建议热量把正餐吃够。`);
  bits.push("午餐热量补充占全天所需热量的40%左右比较合适。");
  return bits.join("");
}

function consumeAdvice() {
  const sport = Math.round(viewSportKcal());
  if (!sport) return "今天还没有运动消耗。可以安排一次轻松有氧或力量训练，帮助维持肌肉和基础代谢。";
  return `今天运动消耗 ${sport} 千卡。训练后把正餐和蛋白质吃够，恢复会更稳。`;
}

function macroEnergyShare() {
  const macros = viewMacros();
  const carb = (Number(macros.carb) || 0) * 4;
  const protein = (Number(macros.protein) || 0) * 4;
  const fat = (Number(macros.fat) || 0) * 9;
  const total = carb + protein + fat;
  const pct = (value) => (total ? Math.round((value / total) * 1000) / 10 : 0);
  return { carb, protein, fat, total, carbPct: pct(carb), proteinPct: pct(protein), fatPct: pct(fat) };
}

function foodAmountText(item) {
  if (item.sameUnit && item.amount) return `${item.amount}${unitLabel(item.unit)}`;
  if (item.grams) return `${Math.round(item.grams)}克`;
  return "1份";
}

function foodMacroRanks(key) {
  const map = new Map();
  viewMeals().forEach((item) => {
    const value = item[key];
    if (value == null || !Number.isFinite(Number(value))) return;
    const name = item.dish || "未命名";
    const prev = map.get(name) || { name, amount: 0, grams: 0, unit: item.unit || "g", value: 0, sameUnit: true };
    prev.value += Number(value);
    prev.grams += Number(item.grams) || 0;
    if (prev.unit === (item.unit || "g")) prev.amount += Number(item.amount) || 0;
    else prev.sameUnit = false;
    map.set(name, prev);
  });
  return [...map.values()].sort((a, b) => b.value - a.value).slice(0, 3);
}

function reportRankList(title, rows, unit) {
  if (!rows.length) return `<div class="day-report-ranks"><p>${title}</p><p class="note">还没有可排名的记录。</p></div>`;
  return `
    <div class="day-report-ranks">
      <p>${title}</p>
      ${rows.map((item, index) => `
        <div class="day-report-rank">
          <i class="rank-${index + 1}">${index + 1}</i>
          <span>${escapeHtml(item.name)}</span>
          <strong>${item.value}${unit}</strong>
        </div>
      `).join("")}
    </div>
  `;
}

function sportGroups() {
  const map = new Map();
  viewSessions().forEach((session) => {
    const prev = map.get(session.sport) || { name: session.sport, kcal: 0, minutes: 0, km: 0, n: 0 };
    prev.kcal += sessionKcal(session) || 0;
    prev.minutes += session.durationMin || 0;
    prev.km += session.distanceKm || 0;
    prev.n += 1;
    map.set(session.sport, prev);
  });
  return [...map.values()];
}

function renderDietReport() {
  ensureMacros();
  ensureMealIds();
  const wrap = document.createElement("div");
  wrap.className = "day-report";
  const intake = viewIntake();
  const consume = viewConsume();
  const macros = viewMacros();
  const grams = macroGrams(currentBudget());
  const energy = macroEnergyShare();
  const advice = viewAdvice();
  const bmr = bmrValue();
  const sport = Math.round(viewSportKcal());
  const mealRows = [
    { key: "breakfast", label: "早餐(含早加餐)", color: "#f3d27a", kcal: mealGroupKcal("breakfast") },
    { key: "lunch", label: "午餐(含午加餐)", color: "#f0a35a", kcal: mealGroupKcal("lunch") },
    { key: "dinner", label: "晚餐(含晚加餐)", color: "#e07a62", kcal: mealGroupKcal("dinner") },
  ];
  const consumeSlices = [
    { value: bmr == null ? 0 : Math.round(bmr), color: "#f3c7a4" },
    { value: sport, color: "#e08a4a" },
  ];
  const carbStatus = grams.carb === "--" ? "unknown" : macroStatus(macros.carb, grams.carb);
  const fatStatus = grams.fat === "--" ? "unknown" : macroStatus(macros.fat, grams.fat);
  const proteinStatus = grams.protein === "--" ? "unknown" : macroStatus(macros.protein, grams.protein);
  wrap.innerHTML = `
    <div class="day-report-hero">
      <button type="button" class="day-report-back" id="backDay" aria-label="返回饮食">‹</button>
      <h2>${reportDateLabel(selectedDate())}·饮食报告</h2>
      <p>${viewMeals().length
        ? `当日饮食总摄入${intake}千卡，总消耗${consume == null ? "--" : consume}千卡。${advice.text}`
        : `当日还没有饮食记录。总消耗${consume == null ? "--" : consume}千卡。记下吃了什么后，这里会给出餐次和营养分析。`}</p>
    </div>
    <div class="day-report-card">
      <h3>卡路里分析 <i class="day-report-info">i</i></h3>
      ${reportDonut(mealRows.map((item) => ({ value: item.kcal, color: item.color })), "饮食摄入", intake, "千卡")}
      ${mealRows.map((item) => reportLine(item.color, item.label, `${item.kcal}千卡`, reportStatus(item.kcal, mealGroupTarget(item.key)))).join("")}
      <p class="day-report-advice">${mealGroupAdvice()}</p>
      ${reportDonut(consumeSlices, "总消耗", consume == null ? "--" : consume, "千卡")}
      ${reportLine("#f3c7a4", "基础代谢", `${bmr == null ? "--" : Math.round(bmr)}千卡`, "ok")}
      ${sport ? reportLine("#e08a4a", "运动消耗", `${sport}千卡`, "ok") : ""}
      <p class="day-report-advice">${consumeAdvice()}</p>
    </div>
    <div class="day-report-card">
      <h3>营养素分析 <i class="day-report-info">i</i></h3>
      ${reportDonut([
        { value: energy.carb, color: "#e8b56a" },
        { value: energy.fat, color: "#e38a96" },
        { value: energy.protein, color: "#5b8def" },
      ], "三大营养<br>素供能比", energy.total ? " " : "--", energy.total ? "" : "未称量")}
      ${reportLine("#e8b56a", `碳水化合物(${energy.carbPct}%)`, `${(Number(macros.carb) || 0).toFixed(1)}克`, carbStatus)}
      ${reportLine("#e38a96", `脂肪(${energy.fatPct}%)`, `${(Number(macros.fat) || 0).toFixed(1)}克`, fatStatus)}
      ${reportLine("#5b8def", `蛋白质(${energy.proteinPct}%)`, `${(Number(macros.protein) || 0).toFixed(1)}克`, proteinStatus)}
      <p class="day-report-advice">${macroDayAdvice().line}</p>
      ${reportRankList("碳水化合物摄入在食物中的含量排名", foodMacroRanks("carb").map((item) => ({ name: `${item.name},${foodAmountText(item)}`, value: item.value.toFixed(1) })), "克")}
      ${reportRankList("脂肪摄入在食物中的含量排名", foodMacroRanks("fat").map((item) => ({ name: `${item.name},${foodAmountText(item)}`, value: item.value.toFixed(1) })), "克")}
      ${reportRankList("蛋白质摄入在食物中的含量排名", foodMacroRanks("protein").map((item) => ({ name: `${item.name},${foodAmountText(item)}`, value: item.value.toFixed(1) })), "克")}
    </div>
  `;
  wrap.querySelector("#backDay").addEventListener("click", () => backFromDayReport("diet"));
  return wrap;
}

function sportDayStat(sport) {
  const rows = viewSessions().filter((session) => session.sport === sport);
  const km = rows.reduce((sum, row) => sum + (row.distanceKm || 0), 0);
  const kcal = rows.reduce((sum, row) => sum + (sessionKcal(row) || 0), 0);
  return { n: rows.length, km, kcal };
}

function renderSportDay() {
  const wrap = document.createElement("div");
  wrap.className = "stack day-page";
  const bmr = bmrValue();
  const sport = Math.round(viewSportKcal());
  const run = sportDayStat("跑步");
  const ride = sportDayStat("骑行");
  const walk = sportDayStat("徒步");
  wrap.innerHTML = `
    <button type="button" class="textbtn" id="backHome">返回</button>
    ${sportDayHead()}
    <div class="card">
      <div class="day-tabs"><span>摄入 ${viewIntake()}</span><strong>已消耗 ${sport}</strong></div>
      <div class="consume-split">
        <div><span>运动消耗(千卡)</span><strong>${sport}</strong></div>
        <div><span>基础代谢(千卡)</span><strong>${bmr == null ? "--" : Math.round(bmr)}</strong></div>
      </div>
    </div>
    <div class="sport-day-grid">
      <button type="button" class="dash-card" data-sport="跳绳"><span>跳绳</span><strong>0</strong><p class="note">尚未记录</p></button>
      <button type="button" class="dash-card" data-sport="徒步"><span>健走</span><strong>${walk.km.toFixed(2)}</strong><p class="note">公里 · ${Math.round(walk.kcal)} 千卡</p></button>
      <button type="button" class="dash-card" data-sport="跑步"><span>跑步</span><strong>${run.km.toFixed(2)}</strong><p class="note">公里 · ${Math.round(run.kcal)} 千卡</p></button>
      <button type="button" class="dash-card" data-sport="骑行"><span>骑行</span><strong>${ride.km.toFixed(2)}</strong><p class="note">公里 · ${Math.round(ride.kcal)} 千卡</p></button>
      <button type="button" class="dash-card sport-more" data-sport="自由训练">
        <div>
          <span>更多项目</span>
          <strong>其他运动</strong>
          <p class="note">力量、游泳、球类等，点进去选择</p>
        </div>
        <i>›</i>
      </button>
    </div>
  `;
  wrap.querySelector("#backHome").insertAdjacentElement("afterend", renderCalNav());
  wrap.querySelector("#backHome").addEventListener("click", () => { state.view = "home"; render(); });
  wrap.querySelectorAll("[data-sport]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const sportName = btn.getAttribute("data-sport");
      if (sportName === "跳绳") openRecord("later");
      else if (sportName === "自由训练") {
        state.view = "sport";
        render();
      } else startSportFromRecord(sportName);
    });
  });
  wrap.appendChild(createActivityDayChannel());
  const todayRows = viewSessions();
  const list = document.createElement("div");
  list.className = "card";
  if (!todayRows.length) {
    list.innerHTML = `<p>还没有记录运动</p><p class="note">完成一次运动后，可以在这里改时长或删除。</p>`;
  } else {
    list.innerHTML = `<div class="section-head"><strong>当日运动</strong><span>${todayRows.length} 条</span></div>` + todayRows.map((session) => `
      <div class="meal-log-row">
        <div><strong>${session.sport}</strong><p class="note">${session.distanceKm.toFixed(2)} 公里 · ${session.durationMin.toFixed(1)} min${session.assumed ? " · 演示假设" : ""}</p></div>
        <div class="meal-log-side">
          <span>${sessionKcal(session) == null ? "--" : Math.round(sessionKcal(session))} 千卡</span>
          ${logActionButtons("sport", session.id)}
        </div>
      </div>
    `).join("");
    bindLogActions(list);
  }
  wrap.appendChild(list);
  return wrap;
}

function foodNutrients(dish, grams) {
  const kcal = dishKcal(dish, grams);
  const carb = dishNutrient(dish, "carbPer100", grams);
  const protein = dishNutrient(dish, "proteinPer100", grams);
  const fat = dishNutrient(dish, "fatPer100", grams);
  const carbKcal = carb * 4;
  const proteinKcal = protein * 4;
  const fatKcal = fat * 9;
  const macroKcal = carbKcal + proteinKcal + fatKcal;
  return {
    kcal,
    kj: Math.round(kcal * 4.184 * 10) / 10,
    carb,
    protein,
    fat,
    water: dishWaterMl(dish, grams),
    sodium: dishSodiumMg(dish, grams),
    carbPct: macroKcal ? Math.round(carbKcal / macroKcal * 100) : 0,
    proteinPct: macroKcal ? Math.round(proteinKcal / macroKcal * 100) : 0,
    fatPct: macroKcal ? Math.round(fatKcal / macroKcal * 100) : 0,
  };
}

function foodSheetDish() {
  return dishById(state.foodSheetDish);
}

function foodSheetGrams() {
  const dish = foodSheetDish();
  const amount = Number(state.foodSheetAmount);
  if (!dish || !Number.isFinite(amount) || amount <= 0) return 0;
  return gramsForUnit(dish, amount, state.foodSheetUnit || dishUnit(dish));
}

function servingCaption(dish) {
  const amount = dishDefaultAmount(dish);
  const unit = dishUnit(dish);
  const kcal = dishKcal(dish, dish.grams);
  return `${amount}${unitLabel(unit)} / ${kcal} 千卡`;
}

function openFoodList(type) {
  const meal = state.dietMeal || state.mealName;
  if (!meal) return false;
  state.mealName = meal;
  state.dietMeal = meal;
  state.foodType = type || "";
  state.foodTab = type || "常用";
  state.foodQuery = "";
  state.foodComboOpen = "";
  state.view = "foodList";
  state.recordOpen = false;
  render();
  return true;
}

function openFoodSheet(dish, editItem) {
  if (!dish) return;
  state.recordOpen = true;
  state.recordView = "foodAmount";
  state.foodSheetDish = dish.id;
  state.foodSheetEditId = editItem ? editItem.id : "";
  state.foodSheetUnit = editItem ? (editItem.unit || dishUnit(dish)) : dishUnit(dish);
  const amount = editItem
    ? (editItem.amount != null ? editItem.amount : defaultAmountForUnit(dish, state.foodSheetUnit))
    : defaultAmountForUnit(dish, state.foodSheetUnit);
  state.foodSheetAmount = String(amount);
  state.foodSheetMealOpen = false;
  if (editItem && editItem.meal) {
    state.dietMeal = editItem.meal;
    state.mealName = editItem.meal;
  }
  render();
}

function closeFoodSheet() {
  state.recordOpen = false;
  state.recordView = "menu";
  state.foodSheetDish = "";
  state.foodSheetEditId = "";
  state.foodSheetMealOpen = false;
  render();
}

function applyFoodKey(key) {
  let text = String(state.foodSheetAmount || "");
  if (key === "del") text = text.slice(0, -1);
  else if (key === ".") {
    if (!text.includes(".")) text = `${text || "0"}.`;
  } else if (/^\d$/.test(key)) {
    if (text === "0") text = key;
    else if (text.length < 6) text += key;
  }
  state.foodSheetAmount = text;
  render();
}

function saveFoodSheet() {
  const dish = foodSheetDish();
  const amount = Number(state.foodSheetAmount);
  const unit = state.foodSheetUnit || (dish && dishUnit(dish));
  if (!dish || !Number.isFinite(amount) || amount <= 0) return;
  const meal = state.dietMeal || state.mealName || "一餐";
  if (state.foodSheetEditId) {
    const item = mealById(state.foodSheetEditId);
    if (!item) return;
    item.meal = meal;
    applyMealAmount(item, amount, unit);
  } else {
    const logged = mealFromDish(dish, meal, amount, selectedLogAt(), unit);
    state.mealLogs.push(logged);
    addUpdate("饮食", mealUpdateText(logged), { mealId: logged.id });
  }
  state.recordOpen = false;
  state.foodSheetDish = "";
  state.foodSheetEditId = "";
  state.view = "dietDay";
  render();
}

function foodsForTab() {
  const query = (state.foodQuery || "").trim();
  let rows = DISHES;
  if (state.foodTab === "收藏") rows = DISHES.filter((item) => state.foodFavs.includes(item.id));
  else if (state.foodTab === "蔬果" || state.foodTab === "肉蛋奶" || state.foodTab === "主食") {
    rows = DISHES.filter((item) => item.type === state.foodTab);
  } else if (state.foodTab === "常用") {
    const recent = [];
    [...state.mealLogs].reverse().forEach((item) => {
      if (item.dishId && !recent.includes(item.dishId)) recent.push(item.dishId);
    });
    const recentDishes = recent.map((id) => dishById(id)).filter(Boolean);
    const rest = DISHES.filter((item) => !recent.includes(item.id));
    rows = recentDishes.concat(rest);
  }
  if (!query) return rows;
  return rows.filter((item) => item.name.includes(query));
}

function toggleFoodFav(id) {
  state.foodFavs = state.foodFavs.includes(id)
    ? state.foodFavs.filter((item) => item !== id)
    : state.foodFavs.concat(id);
}

function activityMinutes(kcal, met) {
  const weight = Number(state.weight);
  if (!Number.isFinite(weight) || weight < 30 || !kcal) return null;
  const perMin = met * 3.5 * weight / 200;
  if (!(perMin > 0)) return null;
  return Math.max(1, Math.round(kcal / perMin));
}

function foodDateMealTitle() {
  const date = selectedDate();
  const meal = state.dietMeal || state.mealName || "一餐";
  return `${date.getFullYear()}年${pad2(date.getMonth() + 1)}月${pad2(date.getDate())}日 ${meal}`;
}

function ensureFoodCombos() {
  if (state.foodCombosReady) return;
  state.foodCombos = FOOD_COMBOS.map((combo) => ({
    id: combo.id,
    name: combo.name,
    items: combo.items.map((item) => ({ dishId: item.dishId, amount: item.amount })),
  }));
  state.foodCombosReady = true;
}

function comboById(id) {
  ensureFoodCombos();
  return state.foodCombos.find((combo) => combo.id === id) || null;
}

function comboKcal(combo) {
  return combo.items.reduce((sum, item) => {
    const dish = dishById(item.dishId);
    return sum + (dish ? dishKcal(dish, gramsForUnit(dish, item.amount, dishUnit(dish))) : 0);
  }, 0);
}

function escapeAttr(text) {
  return String(text || "").replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;");
}

function starIcon(on) {
  return `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${on ? "M12 3.4 14.7 9l6.1.6-4.6 4.1 1.4 6-5.6-3.3-5.6 3.3 1.4-6L3.2 9.6 9.3 9 12 3.4z" : "M12 5.2 13.9 9.4l4.5.4-3.4 3 1 4.4L12 15.2 8 17.2l1-4.4-3.4-3 4.5-.4L12 5.2zm0-1.8L9.3 9 3.2 9.6l4.6 4.1-1.4 6 5.6-3.3 5.6 3.3-1.4-6 4.6-4.1L14.7 9 12 3.4z"}"/></svg>`;
}

function menuIcon() {
  return `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6h2.2v2.2H4V6zm4 0h12v2.2H8V6zM4 10.9h2.2v2.2H4v-2.2zm4 0h12v2.2H8v-2.2zM4 15.8h2.2V18H4v-2.2zm4 0h12V18H8v-2.2z"/></svg>`;
}

function pencilIcon() {
  return `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 16.8V20h3.2L18.1 9.1l-3.2-3.2L4 16.8zm15.7-9.9a1 1 0 0 0 0-1.4L17.5 3.3a1 1 0 0 0-1.4 0l-1.5 1.5 3.2 3.2 1.9-1.1z"/></svg>`;
}

function trashIcon() {
  return `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 3h6l1 2h4v2H4V5h4l1-2zm-2 6h2v9H7V9zm4 0h2v9h-2V9zm4 0h2v9h-2V9zM6 21h12a1 1 0 0 0 1-1V8H5v12a1 1 0 0 0 1 1z"/></svg>`;
}

function closeFoodFloatPops() {
  state.convertOpen = false;
  state.comboPickDish = "";
  state.comboEditId = "";
  state.comboNewName = "";
}

function renderFoodList() {
  ensureFoodCombos();
  const wrap = document.createElement("div");
  wrap.className = "stack food-list-page";
  wrap.innerHTML = `
    <div class="food-list-head">
      <button type="button" class="textbtn" id="backDietLog">返回</button>
      <label class="food-search"><input id="foodQuery" type="search" placeholder="搜索" value="${state.foodQuery || ""}" /></label>
      <button type="button" class="ghost food-quick" id="foodQuick">快记</button>
    </div>
    <div class="food-tabs" id="foodTabs"></div>
    <div class="food-rows" id="foodRows"></div>
  `;
  wrap.querySelector("#backDietLog").addEventListener("click", () => {
    closeFoodFloatPops();
    state.view = "diet";
    render();
  });
  wrap.querySelector("#foodQuery").addEventListener("input", (event) => {
    state.foodQuery = event.target.value;
    render();
    const input = document.getElementById("foodQuery");
    if (input) {
      input.focus();
      input.setSelectionRange(input.value.length, input.value.length);
    }
  });
  wrap.querySelector("#foodQuick").addEventListener("click", () => {
    state.recordOpen = true;
    state.recordView = "foodQuick";
    render();
  });
  const tabs = wrap.querySelector("#foodTabs");
  FOOD_TABS.forEach((tab) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "food-tab" + (state.foodTab === tab ? " on" : "");
    btn.textContent = tab;
    btn.addEventListener("click", () => {
      state.foodTab = tab;
      state.foodType = ["蔬果", "肉蛋奶", "主食"].includes(tab) ? tab : "";
      state.foodComboOpen = "";
      render();
    });
    tabs.appendChild(btn);
  });
  const rows = wrap.querySelector("#foodRows");
  const query = (state.foodQuery || "").trim();
  if (state.foodTab === "套餐") {
    const combos = state.foodCombos.filter((combo) => !query || combo.name.includes(query));
    if (!combos.length) {
      rows.innerHTML = `<p class="note">${query ? "没有找到这种套餐。" : "还没有套餐。点食物右边的菜单图标，可以加入现有套餐或新建套餐。"}</p>`;
      return wrap;
    }
    combos.forEach((combo) => {
      const card = document.createElement("div");
      card.className = "food-combo";
      card.innerHTML = `
        <div class="food-item">
          <button type="button" class="food-row" data-combo="${combo.id}">
            <i>${combo.name.slice(0, 1)}</i>
            <div><strong>${combo.name}</strong><span>${combo.items.length} 样 / ${comboKcal(combo)} 千卡</span></div>
          </button>
          <button type="button" class="iconbtn" data-combo-edit="${combo.id}" aria-label="编辑">${pencilIcon()}</button>
          <button type="button" class="iconbtn danger" data-combo-del="${combo.id}" aria-label="删除">${trashIcon()}</button>
        </div>
      `;
      if (state.foodComboOpen === combo.id) {
        combo.items.forEach((item) => {
          const dish = dishById(item.dishId);
          if (!dish) return;
          const row = document.createElement("button");
          row.type = "button";
          row.className = "food-row nested";
          row.innerHTML = `<i>${dish.name.slice(0, 1)}</i><div><strong>${dish.name}</strong><span>${item.amount}${unitLabel(dishUnit(dish))} / ${dishKcal(dish, gramsForUnit(dish, item.amount, dishUnit(dish)))} 千卡</span></div>`;
          row.addEventListener("click", () => openFoodSheet(dish));
          card.appendChild(row);
        });
      }
      card.querySelector("[data-combo]").addEventListener("click", () => {
        state.foodComboOpen = state.foodComboOpen === combo.id ? "" : combo.id;
        render();
      });
      card.querySelector("[data-combo-edit]").addEventListener("click", (event) => {
        event.stopPropagation();
        state.comboEditId = combo.id;
        state.comboPickDish = "";
        state.convertOpen = false;
        state.comboNewName = combo.name;
        render();
      });
      card.querySelector("[data-combo-del]").addEventListener("click", (event) => {
        event.stopPropagation();
        if (!window.confirm(`删除套餐「${combo.name}」？`)) return;
        state.foodCombos = state.foodCombos.filter((item) => item.id !== combo.id);
        if (state.foodComboOpen === combo.id) state.foodComboOpen = "";
        if (state.comboEditId === combo.id) state.comboEditId = "";
        render();
      });
      rows.appendChild(card);
    });
    return wrap;
  }
  const foods = foodsForTab();
  if (!foods.length) {
    rows.innerHTML = `<p class="note">${state.foodTab === "收藏" ? "还没有收藏食物。点食物右边的星星可以收藏。" : "没有找到这种食物。"}</p>`;
    return wrap;
  }
  foods.forEach((dish) => {
    const fav = state.foodFavs.includes(dish.id);
    const item = document.createElement("div");
    item.className = "food-item";
    item.innerHTML = `
      <button type="button" class="food-row">
        <i>${dish.name.slice(0, 1)}</i>
        <div><strong>${dish.name}</strong><span>${servingCaption(dish)}</span></div>
      </button>
      <button type="button" class="iconbtn food-star${fav ? " on" : ""}" data-fav="${dish.id}" aria-label="${fav ? "取消收藏" : "收藏"}">${starIcon(fav)}</button>
      <button type="button" class="iconbtn" data-combo-add="${dish.id}" aria-label="加入套餐">${menuIcon()}</button>
    `;
    item.querySelector(".food-row").addEventListener("click", () => openFoodSheet(dish));
    item.querySelector("[data-fav]").addEventListener("click", (event) => {
      event.stopPropagation();
      toggleFoodFav(dish.id);
      render();
    });
    item.querySelector("[data-combo-add]").addEventListener("click", (event) => {
      event.stopPropagation();
      state.comboPickDish = dish.id;
      state.comboEditId = "";
      state.convertOpen = false;
      state.comboNewName = `${dish.name}套餐`;
      render();
    });
    rows.appendChild(item);
  });
  return wrap;
}

function bindConvertInputs(root) {
  const kcalInput = root.querySelector("#kcalInput");
  const kjInput = root.querySelector("#kjInput");
  if (!kcalInput || !kjInput) return;
  kcalInput.addEventListener("input", () => {
    const kcal = Number(kcalInput.value);
    kjInput.value = Number.isFinite(kcal) && kcalInput.value !== "" ? String(Math.round(kcal * 4.184)) : "";
  });
  kjInput.addEventListener("input", () => {
    const kj = Number(kjInput.value);
    kcalInput.value = Number.isFinite(kj) && kjInput.value !== "" ? String(Math.round((kj / 4.184) * 10) / 10) : "";
  });
}

function placeConvertFab(fab, layer) {
  const box = layer.getBoundingClientRect();
  const size = 48;
  const maxY = Math.max(8, box.height - size - 8);
  const y = Math.min(maxY, Math.max(8, (state.convertY || 0.62) * box.height - size / 2));
  fab.style.top = `${y}px`;
  fab.style.left = state.convertSide === "left" ? "8px" : "auto";
  fab.style.right = state.convertSide === "left" ? "auto" : "8px";
}

let convertDrag = null;

function bindConvertFab(fab, layer) {
  fab.addEventListener("pointerdown", (event) => startConvertDrag(event, fab, layer));
  fab.addEventListener("mousedown", (event) => startConvertDrag(event, fab, layer));
}

function startConvertDrag(event, fab, layer) {
  if (convertDrag) return;
  event.preventDefault();
  const box = layer.getBoundingClientRect();
  const fabBox = fab.getBoundingClientRect();
  convertDrag = {
    fab,
    layer,
    startX: event.clientX,
    startY: event.clientY,
    originX: fabBox.left - box.left,
    originY: fabBox.top - box.top,
    moved: false,
  };
}

function moveConvertDrag(event) {
  if (!convertDrag) return;
  const dx = event.clientX - convertDrag.startX;
  const dy = event.clientY - convertDrag.startY;
  if (Math.abs(dx) + Math.abs(dy) > 6) convertDrag.moved = true;
  if (!convertDrag.moved) return;
  const box = convertDrag.layer.getBoundingClientRect();
  const size = 48;
  const x = Math.min(box.width - size - 8, Math.max(8, convertDrag.originX + dx));
  const y = Math.min(box.height - size - 8, Math.max(8, convertDrag.originY + dy));
  convertDrag.fab.style.left = `${x}px`;
  convertDrag.fab.style.right = "auto";
  convertDrag.fab.style.top = `${y}px`;
}

function endConvertDrag() {
  if (!convertDrag) return;
  const { fab, layer, moved } = convertDrag;
  convertDrag = null;
  const box = layer.getBoundingClientRect();
  const fabBox = fab.getBoundingClientRect();
  const y = fabBox.top - box.top;
  state.convertY = box.height ? (y + 24) / box.height : 0.62;
  state.convertSide = fabBox.left + 24 < box.left + box.width / 2 ? "left" : "right";
  placeConvertFab(fab, layer);
  if (!moved) {
    state.convertOpen = true;
    state.comboPickDish = "";
    state.comboEditId = "";
    render();
  }
}

window.addEventListener("pointermove", moveConvertDrag);
window.addEventListener("pointerup", endConvertDrag);
window.addEventListener("mousemove", moveConvertDrag);
window.addEventListener("mouseup", endConvertDrag);

function renderFoodFloat() {
  const layer = document.getElementById("foodFloat");
  if (!layer) return;
  if (state.phase !== "app" || state.view !== "foodList") {
    layer.hidden = true;
    layer.innerHTML = "";
    return;
  }
  const foodTabs = document.querySelector(".food-tabs");
  const bottomTabs = document.getElementById("tabs");
  const phone = document.querySelector(".phone");
  if (!foodTabs || !bottomTabs || !phone) {
    layer.hidden = true;
    return;
  }
  const phoneBox = phone.getBoundingClientRect();
  const tabBox = foodTabs.getBoundingClientRect();
  const bottomBox = bottomTabs.getBoundingClientRect();
  layer.hidden = false;
  layer.style.top = `${Math.max(0, tabBox.bottom - phoneBox.top)}px`;
  layer.style.bottom = `${Math.max(0, phoneBox.bottom - bottomBox.top)}px`;
  const dish = dishById(state.comboPickDish);
  const editing = comboById(state.comboEditId);
  layer.innerHTML = `
    <button type="button" class="convert-fab" id="convertFab" aria-label="热量换算">换</button>
    ${state.convertOpen ? `
      <div class="food-float-mask" id="convertMask">
        <div class="food-float-pop" id="convertPop">
          <p>kJ / 大卡换算</p>
          <div class="convert-row">
            <label class="field">大卡<input id="kcalInput" type="number" min="0" step="1" placeholder="0" /></label>
            <label class="field">kJ<input id="kjInput" type="number" min="0" step="1" placeholder="0" /></label>
          </div>
          <p class="note">1 大卡 = 4.184 kJ。</p>
        </div>
      </div>
    ` : ""}
    ${dish ? `
      <div class="food-float-mask" id="comboPickMask">
        <div class="food-float-pop" id="comboPickPop">
          <p>把${dish.name}加入套餐</p>
          <div class="combo-pick-list">
            ${state.foodCombos.map((combo) => `<button type="button" class="combo-pick-item" data-pick-combo="${combo.id}">${combo.name}<span>${combo.items.length} 样</span></button>`).join("")}
          </div>
          <label class="field">新套餐名称<input id="comboNewName" type="text" maxlength="16" value="${escapeAttr(state.comboNewName || `${dish.name}套餐`)}" /></label>
          <button type="button" class="primary" id="comboCreate">从这个新建套餐</button>
        </div>
      </div>
    ` : ""}
    ${editing ? `
      <div class="food-float-mask" id="comboEditMask">
        <div class="food-float-pop" id="comboEditPop">
          <p>编辑套餐</p>
          <label class="field">名称<input id="comboEditName" type="text" maxlength="16" value="${escapeAttr(editing.name)}" /></label>
          <div class="combo-edit-list">
            ${editing.items.map((item, index) => {
              const food = dishById(item.dishId);
              if (!food) return "";
              return `<div class="combo-edit-row"><span>${food.name}</span><input data-combo-amount="${index}" type="number" min="0.1" step="0.1" value="${item.amount}" /><em>${unitLabel(dishUnit(food))}</em><button type="button" class="iconbtn danger" data-combo-remove="${index}" aria-label="移出">${trashIcon()}</button></div>`;
            }).join("")}
          </div>
          <button type="button" class="primary" id="comboEditSave">保存</button>
        </div>
      </div>
    ` : ""}
  `;
  const fab = layer.querySelector("#convertFab");
  placeConvertFab(fab, layer);
  bindConvertFab(fab, layer);
  const convertMask = layer.querySelector("#convertMask");
  if (convertMask) {
    convertMask.addEventListener("click", (event) => {
      if (event.target === convertMask) {
        state.convertOpen = false;
        render();
      }
    });
    bindConvertInputs(layer);
  }
  const pickMask = layer.querySelector("#comboPickMask");
  if (pickMask && dish) {
    pickMask.addEventListener("click", (event) => {
      if (event.target === pickMask) {
        state.comboPickDish = "";
        render();
      }
    });
    pickMask.querySelectorAll("[data-pick-combo]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const combo = comboById(btn.getAttribute("data-pick-combo"));
        if (!combo) return;
        if (!combo.items.some((item) => item.dishId === dish.id)) {
          combo.items.push({ dishId: dish.id, amount: dishDefaultAmount(dish) });
        }
        state.comboPickDish = "";
        state.foodTab = "套餐";
        state.foodComboOpen = combo.id;
        render();
      });
    });
    const nameInput = pickMask.querySelector("#comboNewName");
    nameInput.addEventListener("input", () => { state.comboNewName = nameInput.value; });
    pickMask.querySelector("#comboCreate").addEventListener("click", () => {
      const name = (nameInput.value || "").trim() || `${dish.name}套餐`;
      const combo = {
        id: `combo-${Date.now()}`,
        name,
        items: [{ dishId: dish.id, amount: dishDefaultAmount(dish) }],
      };
      state.foodCombos.push(combo);
      state.comboPickDish = "";
      state.foodTab = "套餐";
      state.foodComboOpen = combo.id;
      render();
    });
  }
  const editMask = layer.querySelector("#comboEditMask");
  if (editMask && editing) {
    editMask.addEventListener("click", (event) => {
      if (event.target === editMask) {
        state.comboEditId = "";
        render();
      }
    });
    editMask.querySelectorAll("[data-combo-remove]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const index = Number(btn.getAttribute("data-combo-remove"));
        editing.items.splice(index, 1);
        render();
      });
    });
    editMask.querySelector("#comboEditSave").addEventListener("click", () => {
      const name = (editMask.querySelector("#comboEditName").value || "").trim();
      if (name) editing.name = name;
      editMask.querySelectorAll("[data-combo-amount]").forEach((input) => {
        const index = Number(input.getAttribute("data-combo-amount"));
        const amount = Number(input.value);
        if (editing.items[index] && Number.isFinite(amount) && amount > 0) editing.items[index].amount = amount;
      });
      if (!editing.items.length) {
        state.foodCombos = state.foodCombos.filter((combo) => combo.id !== editing.id);
      }
      state.comboEditId = "";
      render();
    });
  }
}

function renderFoodDetail() {
  const dish = foodSheetDish() || dishById(state.foodSheetDish);
  const wrap = document.createElement("div");
  wrap.className = "stack food-detail-page";
  if (!dish) {
    wrap.innerHTML = `<button type="button" class="textbtn" id="backFoodList">返回</button><p>没有这道食物。</p>`;
    wrap.querySelector("#backFoodList").addEventListener("click", () => { state.view = "foodList"; render(); });
    return wrap;
  }
  const serving = state.foodDetailUnit !== "hundred";
  const grams = serving ? dish.grams : 100;
  const nutri = foodNutrients(dish, grams);
  const unitText = serving ? `${dishDefaultAmount(dish)}${unitLabel(dishUnit(dish))}` : `100${dishUnit(dish) === "mL" ? "毫升" : "克"}`;
  const fav = state.foodFavs.includes(dish.id);
  wrap.innerHTML = `
    <div class="food-detail-head">
      <button type="button" class="textbtn" id="backFoodSheet">返回</button>
      <h2>食物详情</h2>
      <button type="button" class="textbtn" id="favFood">${fav ? "已收藏" : "收藏"}</button>
    </div>
    <div class="food-detail-hero">
      <i>${dish.name.slice(0, 1)}</i>
      <div>
        <strong>${dish.name}</strong>
        <p class="note">${serving ? `1${dishUnit(dish) === "个" || dishUnit(dish) === "份" ? dishUnit(dish) : "份"}约 ${dish.grams} 克` : `按每 100 ${dishUnit(dish) === "mL" ? "毫升" : "克"}`}</p>
      </div>
    </div>
    <div class="card">
      <div class="section-head"><h3>热量和营养</h3></div>
      <div class="food-unit-tabs">
        <button type="button" class="${serving ? "on" : ""}" data-unit="serving">${unitText}</button>
        <button type="button" class="${serving ? "" : "on"}" data-unit="hundred">100${dishUnit(dish) === "mL" ? "毫升" : "克"}</button>
      </div>
      <div class="food-macro-ring" style="--carb:${nutri.carbPct}; --protein:${nutri.proteinPct}; --fat:${nutri.fatPct}">
        <strong>${nutri.kcal}</strong>
        <span>千卡</span>
      </div>
      <p class="food-macro-legend"><i class="carb"></i>碳水化合物 ${nutri.carbPct}%　<i class="protein"></i>蛋白质 ${nutri.proteinPct}%　<i class="fat"></i>脂肪 ${nutri.fatPct}%</p>
      <div class="nutri-table">
        <div><span>热量</span><strong>${nutri.kcal} 千卡</strong></div>
        <div><span>热量</span><strong>${nutri.kj} 千焦</strong></div>
        <div><span>蛋白质</span><strong>${nutri.protein} 克</strong></div>
        <div><span>脂肪</span><strong>${nutri.fat} 克</strong></div>
        <div><span>碳水</span><strong>${nutri.carb} 克</strong></div>
        <div><span>含水</span><strong>${nutri.water} mL</strong></div>
        <div><span>钠</span><strong>${nutri.sodium} mg</strong></div>
        <div><span>膳食纤维</span><strong>--</strong></div>
      </div>
      <button type="button" class="textbtn" id="openFoodAll">查看全部</button>
      <p class="note">${dish.source}。没有采集到的微量元素保持空白。</p>
    </div>
    <div class="card">
      <h3>每食用这份相当于</h3>
      <div class="food-activity">
        <div><span>健走</span><strong>${activityMinutes(nutri.kcal, 3.5) == null ? "--" : `${activityMinutes(nutri.kcal, 3.5)} 分钟`}</strong></div>
        <div><span>骑行</span><strong>${activityMinutes(nutri.kcal, 6) == null ? "--" : `${activityMinutes(nutri.kcal, 6)} 分钟`}</strong></div>
        <div><span>跑步</span><strong>${activityMinutes(nutri.kcal, 8) == null ? "--" : `${activityMinutes(nutri.kcal, 8)} 分钟`}</strong></div>
        <div><span>游泳</span><strong>${activityMinutes(nutri.kcal, 6) == null ? "--" : `${activityMinutes(nutri.kcal, 6)} 分钟`}</strong></div>
      </div>
      <p class="note">按当前体重和常见运动强度估算，只作对照。</p>
    </div>
  `;
  wrap.querySelector("#backFoodSheet").addEventListener("click", () => {
    state.view = "foodList";
    openFoodSheet(dish, state.foodSheetEditId ? mealById(state.foodSheetEditId) : null);
  });
  wrap.querySelector("#favFood").addEventListener("click", () => {
    toggleFoodFav(dish.id);
    render();
  });
  wrap.querySelectorAll("[data-unit]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.foodDetailUnit = btn.getAttribute("data-unit");
      render();
    });
  });
  wrap.querySelector("#openFoodAll").addEventListener("click", () => {
    state.view = "foodAll";
    render();
  });
  return wrap;
}

function renderFoodAll() {
  const dish = dishById(state.foodSheetDish);
  const wrap = document.createElement("div");
  wrap.className = "stack food-detail-page";
  if (!dish) {
    wrap.innerHTML = `<button type="button" class="textbtn" id="backFoodDetail">返回</button><p>没有这道食物。</p>`;
    wrap.querySelector("#backFoodDetail").addEventListener("click", () => { state.view = "foodDetail"; render(); });
    return wrap;
  }
  const nutri = foodNutrients(dish, 100);
  const per = dishUnit(dish) === "mL" ? "100毫升" : "100克";
  wrap.innerHTML = `
    <button type="button" class="textbtn" id="backFoodDetail">返回</button>
    <h2>热量和营养</h2>
    <p class="note">${dish.name}　每${per}可食部分</p>
    <div class="card nutri-table full">
      <div><span>热量</span><strong>${nutri.kcal} 千卡</strong></div>
      <div><span>热量</span><strong>${nutri.kj} 千焦</strong></div>
      <div><span>蛋白质</span><strong>${nutri.protein} 克</strong></div>
      <div><span>脂肪</span><strong>${nutri.fat} 克</strong></div>
      <div><span>碳水</span><strong>${nutri.carb} 克</strong></div>
      <div><span>含水</span><strong>${nutri.water} mL</strong></div>
      ${MICRO_ROWS.map(([label]) => `<div><span>${label}</span><strong>--</strong></div>`).join("")}
      <div><span>钠</span><strong>${nutri.sodium} mg</strong></div>
    </div>
    <p class="note">${dish.source}。膳食纤维、维生素和矿物质目前没有入库，显示为 --。</p>
  `;
  wrap.querySelector("#backFoodDetail").addEventListener("click", () => {
    state.view = "foodDetail";
    render();
  });
  return wrap;
}

function renderDietPage() {
  ensureMacros();
  const wrap = document.createElement("div");
  wrap.className = "stack";
  const bmi = bmiValue();
  const budget = currentBudget();
  const grams = macroGrams(budget);
  const warn = budgetWarning(budget);
  wrap.innerHTML = `
    <button type="button" class="textbtn" id="backDietDay">返回饮食</button>
    <div class="budget-head">
      <h2>记饮食</h2>
      ${state.budgetEditing
        ? `<input id="budgetInput" class="budget-input" type="number" min="800" max="6000" value="${budget == null ? "" : budget}" />`
        : `<button type="button" class="budget-num" id="budgetBtn">${budget == null ? "--" : budget}</button>`}
    </div>
    ${warn ? `<p class="budget-warn">${warn}</p>` : `<p class="note">${suggestedBudget() == null ? "身高或体重未知，请点右侧数字自己设置。" : "根据身体情况建议摄入量，点右侧数字可以改。当日运动消耗会加进建议预算。"}</p>`}
  `;
  const budgetBtn = wrap.querySelector("#budgetBtn");
  if (budgetBtn) {
    budgetBtn.addEventListener("click", () => {
      state.budgetEditing = true;
      render();
    });
  }
  const budgetInput = wrap.querySelector("#budgetInput");
  if (budgetInput) {
    budgetInput.focus();
    const saveBudget = () => {
      const value = Number(budgetInput.value);
      if (Number.isFinite(value) && value >= 800 && value <= 6000) {
        const next = Math.round(value);
        const extra = Math.round(sportKcalOn(budgetDate()));
        const base = Math.max(800, next - extra);
        if (state.kcalBudget !== base) addUpdate("饮食", `热量预算 ${next}`);
        state.kcalBudget = base;
        state.budgetTouched = true;
      }
      state.budgetEditing = false;
      render();
    };
    budgetInput.addEventListener("keydown", (event) => {
      if (event.key === "Enter") saveBudget();
    });
    budgetInput.addEventListener("blur", saveBudget);
  }
  wrap.querySelector("#backDietDay").addEventListener("click", () => openDietDay(state.dietMeal));
  const mealPick = document.createElement("div");
  mealPick.className = "card";
  mealPick.innerHTML = `
    <p>先选餐次</p>
    ${dietMealTabs(state.dietMeal || state.mealName)}
    <p class="note" id="mealNeed">${state.dietMeal || state.mealName ? `当前记入${state.dietMeal || state.mealName}。` : "点早餐、午餐、晚餐或早午晚加餐后，再选下面的食物。"}</p>
  `;
  mealPick.querySelectorAll("[data-meal]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.dietMeal = btn.getAttribute("data-meal");
      state.mealName = state.dietMeal;
      render();
    });
  });
  wrap.appendChild(mealPick);
  const foods = document.createElement("div");
  foods.className = "food-grid";
  [["蔬果", "蔬菜和水果"], ["肉蛋奶", "肉类、蛋和奶"], ["主食", "米饭面点和薯类"]].forEach(([title, note]) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "food-tile";
    btn.innerHTML = `<strong>${title}</strong><span>${note}</span>`;
    btn.addEventListener("click", () => {
      const meal = state.dietMeal || state.mealName;
      if (!meal) {
        mealPick.querySelector("#mealNeed").textContent = "先选早餐、午餐、晚餐或早午晚加餐。";
        return;
      }
      openFoodList(title);
    });
    foods.appendChild(btn);
  });
  wrap.appendChild(foods);
  const tools = document.createElement("div");
  tools.className = "stack";
  tools.innerHTML = `
    <p class="note">注：三大营养素的重量，根据你的热量预算${budget == null ? "" : `（${budget} 千卡）`}和你设置的比例计算得出。</p>
    <div class="card">
      <div class="section-head">
        <p>三大营养素比例</p>
        <button type="button" class="textbtn" id="resetMacro">重置</button>
      </div>
      <p class="note">建议摄入比例为碳水 55%、蛋白质 25%、脂肪 20%。可以自己调。</p>
      <div class="macro-row">
        <div class="macro-ring-slot"><div class="macro-ring" id="macroRing"><span class="macro-legend"><i class="dot carb"></i>碳水<i class="dot protein"></i>蛋白质<i class="dot fat"></i>脂肪</span></div></div>
        <div class="macro-sliders">
          <label class="macro-carb">碳水 ${grams.carb}g　${state.macroCarb}%<input id="carbRange" type="range" min="5" max="80" value="${state.macroCarb}" style="--fill:${((state.macroCarb - 5) / 75) * 100}%; --bar:#e8a15a" /></label>
          <label class="macro-protein">蛋白质 ${grams.protein}g　${state.macroProtein}%<input id="proteinRange" type="range" min="5" max="80" value="${state.macroProtein}" style="--fill:${((state.macroProtein - 5) / 75) * 100}%; --bar:#5b8def" /></label>
          <label class="macro-fat">脂肪 ${grams.fat}g　${state.macroFat}%<input id="fatRange" type="range" min="5" max="80" value="${state.macroFat}" style="--fill:${((state.macroFat - 5) / 75) * 100}%; --bar:#e07a7a" /></label>
        </div>
      </div>
    </div>
  `;
  wrap.appendChild(tools);
  const ring = tools.querySelector("#macroRing");
  ring.style.background = `conic-gradient(#e8a15a 0 ${state.macroCarb}%, #5b8def ${state.macroCarb}% ${state.macroCarb + state.macroProtein}%, #e07a7a ${state.macroCarb + state.macroProtein}% 100%)`;
  tools.querySelector("#resetMacro").addEventListener("click", () => {
    state.macroTouched = false;
    ensureMacros();
    render();
  });
  [["carbRange", "macroCarb"], ["proteinRange", "macroProtein"], ["fatRange", "macroFat"]].forEach(([id, key]) => {
    tools.querySelector("#" + id).addEventListener("input", (event) => {
      setMacro(key, event.target.value);
      render();
    });
  });
  return wrap;
}

function renderSportReport() {
  const wrap = document.createElement("div");
  wrap.className = "day-report";
  const sport = Math.round(viewSportKcal());
  const bmr = bmrValue();
  const consume = viewConsume();
  const rows = viewSessions();
  const minutes = rows.reduce((sum, row) => sum + (row.durationMin || 0), 0);
  const groups = sportGroups();
  const sportColors = ["#e08a4a", "#d4654a", "#c9a227", "#c45c8a", "#b86a32", "#e0a15a"];
  const consumeSlices = [
    { value: bmr == null ? 0 : Math.round(bmr), color: "#f3c7a4" },
    ...groups.map((item, index) => ({ value: item.kcal, color: sportColors[index % sportColors.length] })),
  ];
  const kcalRanks = rows
    .map((session) => ({
      name: `${session.sport}${session.assumed ? " · 演示假设" : ""},${session.distanceKm.toFixed(2)}公里`,
      value: sessionKcal(session) == null ? 0 : Math.round(sessionKcal(session)),
    }))
    .sort((a, b) => b.value - a.value)
    .slice(0, 3);
  const timeRanks = rows
    .map((session) => ({
      name: `${session.sport}${session.assumed ? " · 演示假设" : ""}`,
      value: Number((session.durationMin || 0).toFixed(1)),
    }))
    .sort((a, b) => b.value - a.value)
    .slice(0, 3);
  const distRanks = rows
    .filter((session) => session.distanceKm > 0)
    .map((session) => ({
      name: `${session.sport}${session.assumed ? " · 演示假设" : ""}`,
      value: session.distanceKm.toFixed(2),
    }))
    .sort((a, b) => b.value - a.value)
    .slice(0, 3);
  wrap.innerHTML = `
    <div class="day-report-hero">
      <button type="button" class="day-report-back" id="backSportDay" aria-label="返回运动">‹</button>
      <h2>${reportDateLabel(selectedDate())}·运动报告</h2>
      <p>${rows.length
        ? `当日运动消耗${sport}千卡，总消耗${consume == null ? "--" : consume}千卡。共 ${rows.length} 次，合计 ${minutes.toFixed(1)} 分钟。`
        : `当日还没有运动记录。总消耗${consume == null ? "--" : consume}千卡。记下运动后，这里会给出消耗和项目分析。`}</p>
    </div>
    <div class="day-report-card">
      <h3>卡路里分析 <i class="day-report-info">i</i></h3>
      ${reportDonut(consumeSlices, "总消耗", consume == null ? "--" : consume, "千卡")}
      ${reportLine("#f3c7a4", "基础代谢", `${bmr == null ? "--" : Math.round(bmr)}千卡`, "ok")}
      ${groups.map((item, index) => reportLine(sportColors[index % sportColors.length], item.name, `${Math.round(item.kcal)}千卡`, "ok")).join("")}
      <p class="day-report-advice">${consumeAdvice()}</p>
      ${reportDonut(
        groups.length ? groups.map((item, index) => ({ value: item.kcal, color: sportColors[index % sportColors.length] })) : [],
        "运动消耗",
        sport,
        "千卡",
      )}
      ${groups.length
        ? groups.map((item, index) => reportLine(sportColors[index % sportColors.length], `${item.name} · ${item.n}次`, `${Math.round(item.kcal)}千卡`, "ok")).join("")
        : `<p class="note">这一天还没有运动记录。</p>`}
      <p class="day-report-advice">${rows.length ? "把当日运动消耗和基础代谢放在一起看，更容易判断恢复和饮食预算要不要跟着调。" : "有运动记录后，这里会按项目拆开消耗。"}</p>
    </div>
    <div class="day-report-card">
      <h3>运动分析 <i class="day-report-info">i</i></h3>
      ${reportDonut(
        groups.length ? groups.map((item, index) => ({ value: item.minutes, color: sportColors[index % sportColors.length] })) : [],
        "运动时长",
        minutes ? minutes.toFixed(1) : "--",
        "分钟",
      )}
      ${groups.map((item, index) => reportLine(sportColors[index % sportColors.length], item.name, `${item.minutes.toFixed(1)}分钟`, "ok")).join("")}
      ${reportRankList("热量消耗排名", kcalRanks, "千卡")}
      ${reportRankList("运动时长排名", timeRanks, "分钟")}
      ${reportRankList("运动距离排名", distRanks, "公里")}
    </div>
  `;
  wrap.querySelector("#backSportDay").addEventListener("click", () => backFromDayReport("sport"));
  return wrap;
}

function tabButton(id, label) {
  const btn = document.createElement("button");
  btn.type = "button";
  const on = state.view === id
    || (id === "sport" && ["sportDay", "sportReport", "sport", "run", "race", "other"].includes(state.view) && state.reportFrom !== "myCal")
    || (id === "diet" && ["dietDay", "dietReport", "diet", "foodList", "foodDetail", "foodAll"].includes(state.view) && state.reportFrom !== "myCal")
    || (id === "profile" && state.reportFrom === "myCal" && ["dietReport", "sportReport"].includes(state.view));
  btn.className = "tab" + (on ? " on" : "");
  btn.textContent = label;
  btn.addEventListener("click", () => {
    if (state.live) return;
    state.recordOpen = false;
    state.calOpen = false;
    if (id === "sport") {
      openSportDay();
      return;
    }
    if (id === "diet") {
      openDietDay();
      return;
    }
    state.view = id;
    if (id !== "diet") state.foodType = "";
    if (id === "profile") {
      state.mePage = "archive";
      state.homeTab = "status";
      state.reportTab = "metrics";
    }
    render();
  });
  return btn;
}

function renderAppTabs() {
  const tabs = document.getElementById("tabs");
  tabs.innerHTML = "";
  const plus = document.createElement("button");
  plus.type = "button";
  plus.className = "plus-tab";
  plus.textContent = "+";
  plus.setAttribute("aria-label", "记录");
  plus.addEventListener("click", () => {
    if (state.live) return;
    state.calOpen = false;
    openRecord("menu");
  });
  tabs.append(
    tabButton("home", "首页"),
    tabButton("sport", "运动"),
    plus,
    tabButton("diet", "饮食"),
    tabButton("profile", "我的"),
  );
}

function enterApp() {
  if (state.refillFromMe) {
    state.refillFromMe = false;
    state.phase = "app";
    state.view = "profile";
    state.mePage = "archive";
    state.homeTab = "portrait";
    render();
    return;
  }
  state.phase = "welcome";
  render();
}

function render() {
  if (window.AvatarScene) window.AvatarScene.dispose();
  const topEyebrow = document.getElementById("eyebrow");
  const topTitle = document.getElementById("title");
  const topSub = document.getElementById("sub");
  const tabs = document.getElementById("tabs");
  const inApp = state.phase === "app" || state.phase === "welcome";
  const liveNow = state.runView === "live" || state.raceView === "live";

  progress.style.display = inApp ? "none" : "";
  tabs.style.display = state.phase === "app" && !liveNow ? "grid" : "none";
  backBtn.style.display = inApp ? "none" : "";
  nextBtn.style.display = "";
  document.querySelector(".bottom").style.display = inApp ? "none" : "flex";
  document.querySelector(".top").style.display = liveNow ? "none" : "";
  document.querySelector(".phone").classList.toggle("live-mode", liveNow);
  document.querySelector(".phone").classList.toggle("report-mode", state.view === "dietReport" || state.view === "sportReport");
  screen.classList.toggle("report-screen", state.view === "dietReport" || state.view === "sportReport");
  if (!liveNow && window.LiveMap) window.LiveMap.destroy();

  if (state.phase === "welcome") {
    topEyebrow.textContent = "欢迎";
    topTitle.textContent = "准备进入主页";
    topSub.textContent = "问卷已经完成。";
    screen.innerHTML = "";
    screen.appendChild(renderWelcome());
    nextBtn.style.display = "none";
    renderRecordSheet();
    return;
  }

  if (state.phase === "app") {
    const homeNow = state.view === "home";
    const meNow = state.view === "profile";
    topEyebrow.textContent = homeNow ? "今日" : "我的运动";
    topTitle.textContent = homeNow ? "首页" : meNow ? "我的" : state.view === "sport" ? "运动" : state.view === "diet" ? "饮食" : state.view === "race" ? "比赛" : state.view === "run" ? "跑步" : "训练与比赛";
    topSub.textContent = homeNow ? "体重、饮食和运动记录。" : state.view === "sport" ? "选择不同的运动。" : state.view === "diet" ? "热量预算和营养比例。" : "先看训练前，再开始这一次。";
    document.querySelector(".top").style.display = liveNow || homeNow || meNow || state.view === "sport" || state.view === "diet" || state.view === "dietDay" || state.view === "dietReport" || state.view === "sportDay" || state.view === "sportReport" || state.view === "history" || state.view === "foodList" || state.view === "foodDetail" || state.view === "foodAll" || state.view === "run" || state.view === "race" || state.view === "other" ? "none" : "";
    renderAppTabs();
    renderDayDock();
    renderFoodFloat();
    renderRecordSheet();
    renderCalSheet();
    if (state.view === "run" && state.runView === "live" && updateLivePage("train", "跑步")) {
      nextBtn.style.display = "none";
      return;
    }
    if (state.view === "race" && state.raceView === "live" && updateLivePage("race", state.raceSport || "公路全马")) {
      nextBtn.style.display = "none";
      return;
    }
    screen.innerHTML = "";
    if (state.view === "home") screen.appendChild(renderHome());
    if (state.view === "sport") screen.appendChild(renderSportPick());
    if (state.view === "diet") screen.appendChild(renderDietPage());
    if (state.view === "dietDay") screen.appendChild(renderDietDay());
    if (state.view === "dietReport") screen.appendChild(renderDietReport());
    if (state.view === "foodList") {
      screen.appendChild(renderFoodList());
      renderFoodFloat();
    }
    if (state.view === "foodDetail") screen.appendChild(renderFoodDetail());
    if (state.view === "foodAll") screen.appendChild(renderFoodAll());
    if (state.view === "sportDay") screen.appendChild(renderSportDay());
    if (state.view === "sportReport") screen.appendChild(renderSportReport());
    if (state.view === "run" && (state.runView === "hub" || state.runView === "pre")) screen.appendChild(renderPre("train", "跑步"));
    if (state.view === "run" && state.runView === "live") screen.appendChild(renderLive("train", "跑步"));
    if (state.view === "run" && state.runView === "post") screen.appendChild(renderPost("train", "跑步"));
    if (state.view === "race" && (state.raceView === "hub" || state.raceView === "pre")) screen.appendChild(renderPre("race", state.raceSport || "公路全马"));
    if (state.view === "race" && state.raceView === "live") screen.appendChild(renderLive("race", state.raceSport || "公路全马"));
    if (state.view === "race" && state.raceView === "post") screen.appendChild(renderPost("race", state.raceSport || "公路全马"));
    if (state.view === "profile") screen.appendChild(renderMeArchive());
    if (state.view === "history") screen.appendChild(renderHistory());
    if (state.view === "body") screen.appendChild(renderBody());
    if (state.view === "other" && state.otherView === "post") screen.appendChild(renderPost("train", state.trainSport));
    if (state.view === "other" && state.otherView !== "post") screen.appendChild(renderOther());
    nextBtn.style.display = "none";
    return;
  }
  renderRecordSheet();
  renderCalSheet();

  topEyebrow.textContent = "刚加入";
  topTitle.textContent = "先完成这份问卷";
  topSub.textContent = "填完后，APP 会给各项运动一个初期心率参考区间。";
  renderProgress();
  screen.innerHTML = "";
  backBtn.disabled = state.step === 0;
  nextBtn.textContent = state.step === 8 ? "生成初期区间" : state.step === 9 ? "完成问卷" : "下一步";
  if (state.step === 7 && !state.goalTouched && !state.goalUnknown && !state.goalWeight) {
    const suggestion = suggestedGoalWeight();
    if (suggestion != null) state.goalWeight = String(suggestion);
  }
  nextBtn.disabled = state.step < 9 && !canNext();
  nextBtn.style.display = "";

  if (state.step === 0) {
    const wrap = document.createElement("div");
    wrap.className = "stack";
    wrap.innerHTML = "<h2>安全筛查</h2>";
    const cvd = document.createElement("div");
    cvd.innerHTML = "<p class='hint'>已知心血管疾病</p>";
    const cvdChoices = document.createElement("div");
    cvdChoices.className = "choices";
    [["no", "否"], ["yes", "是"], ["unknown", "不清楚"]].forEach(([id, label]) => {
      cvdChoices.appendChild(chip(label, state.cvd === id, () => { state.cvd = id; render(); }));
    });
    cvd.appendChild(cvdChoices);
    const meds = document.createElement("div");
    meds.innerHTML = "<p class='hint'>是否服用影响心率的药物</p>";
    const medChoices = document.createElement("div");
    medChoices.className = "choices";
    [["no", "否"], ["yes", "是"], ["unknown", "不清楚"]].forEach(([id, label]) => {
      medChoices.appendChild(chip(label, state.meds === id, () => { state.meds = id; render(); }));
    });
    meds.appendChild(medChoices);
    wrap.append(cvd, meds);
    const demoBtn = document.createElement("button");
    demoBtn.type = "button";
    demoBtn.className = "ghost wide";
    demoBtn.textContent = "查看 P002 演示数据";
    demoBtn.addEventListener("click", () => { loadP002Demo(); });
    wrap.appendChild(demoBtn);
    if (state.cvd === "unknown" || state.meds === "unknown" || state.cvd === "yes" || state.meds === "yes") {
      const warn = document.createElement("div");
      warn.className = "warn";
      warn.textContent = "这项不是默认不清楚。你点了是或不清楚后，APP 才拦截心率区间。";
      wrap.appendChild(warn);
    }
    screen.appendChild(wrap);
  }

  if (state.step === 1) screen.appendChild(renderBirth());

  if (state.step === 2) {
    const wrap = document.createElement("div");
    wrap.className = "stack";
    wrap.innerHTML = "<h2>性别</h2><p class='hint'>请选择一项。不清楚或不愿透露需要你自己点。</p>";
    const choices = document.createElement("div");
    choices.className = "choices";
    [["male", "男"], ["female", "女"], ["unknown", "不清楚"], ["undisclosed", "不愿透露"]].forEach(([id, label]) => {
      choices.appendChild(chip(label, state.sex === id, () => { state.sex = id; render(); }));
    });
    wrap.appendChild(choices);
    screen.appendChild(wrap);
  }

  if (state.step === 3) {
    const wrap = document.createElement("div");
    wrap.className = "stack";
    wrap.innerHTML = "<h2>会做哪些运动</h2><p class='hint'>可多选，也可以一项都不选。跑步含户外和室内，骑行含户外骑行和室内单车。</p>";
    const grid = document.createElement("div");
    grid.className = "grid";
    SPORTS.forEach((sport) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "sport" + (state.sports.includes(sport) ? " on" : "");
      btn.textContent = sport;
      btn.addEventListener("click", () => {
        state.sports = state.sports.includes(sport)
          ? state.sports.filter((s) => s !== sport)
          : [...state.sports, sport];
        state.primary = state.primary.filter((s) => state.sports.includes(s));
        render();
      });
      grid.appendChild(btn);
    });
    wrap.appendChild(grid);
    screen.appendChild(wrap);
  }

  if (state.step === 4) {
    const wrap = document.createElement("div");
    wrap.className = "stack";
    wrap.innerHTML = "<h2>主要运动</h2><p class='hint'>只能从上一问已选项目里多选。跑步和骑行不再分户外、室内。</p>";
    if (state.sports.length === 0) {
      const note = document.createElement("p");
      note.className = "note";
      note.textContent = "还没有勾选会做的运动，所以主要运动保持为空。";
      wrap.appendChild(note);
    } else {
      const grid = document.createElement("div");
      grid.className = "grid";
      state.sports.forEach((sport) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "sport" + (state.primary.includes(sport) ? " on" : "");
        btn.textContent = sport;
        btn.addEventListener("click", () => {
          state.primary = state.primary.includes(sport)
            ? state.primary.filter((s) => s !== sport)
            : [...state.primary, sport];
          render();
        });
        grid.appendChild(btn);
      });
      wrap.appendChild(grid);
    }
    screen.appendChild(wrap);
  }

  if (state.step === 5) screen.appendChild(renderRhr());

  if (state.step === 6) {
    const wrap = document.createElement("div");
    wrap.className = "stack";
    wrap.innerHTML = "<h2>身高、体重</h2><p class='hint'>最好填写。不知道需要你自己点。</p>";
    if (!state.heightUnknown) {
      const label = document.createElement("label");
      label.className = "field";
      label.innerHTML = "身高 cm";
      const input = document.createElement("input");
      input.type = "number";
      input.value = state.height;
      input.addEventListener("input", () => {
        state.height = input.value;
        nextBtn.disabled = !canNext();
      });
      label.appendChild(input);
      wrap.appendChild(label);
    }
    wrap.appendChild(chip(state.heightUnknown ? "改为填写身高" : "不知道身高", state.heightUnknown, () => {
      state.heightUnknown = !state.heightUnknown;
      if (state.heightUnknown) state.height = "";
      render();
    }));
    if (!state.weightUnknown) {
      const label = document.createElement("label");
      label.className = "field";
      label.innerHTML = "体重 kg";
      const input = document.createElement("input");
      input.type = "number";
      input.value = state.weight;
      input.addEventListener("input", () => {
        state.weight = input.value;
        nextBtn.disabled = !canNext();
      });
      label.appendChild(input);
      wrap.appendChild(label);
    }
    wrap.appendChild(chip(state.weightUnknown ? "改为填写体重" : "不知道体重", state.weightUnknown, () => {
      state.weightUnknown = !state.weightUnknown;
      if (state.weightUnknown) state.weight = "";
      render();
    }));
    screen.appendChild(wrap);
  }

  if (state.step === 7) {
    const suggestion = suggestedGoalWeight();
    if (!state.goalTouched && !state.goalUnknown && !state.goalWeight && suggestion != null) {
      state.goalWeight = String(suggestion);
    }
    const wrap = document.createElement("div");
    wrap.className = "stack";
    wrap.innerHTML = `<h2>理想体重</h2><p class='hint'>${suggestion == null ? "身高或体重未知，无法按 BMI 建议。可以自己填写，或先不设目标。" : `按你的 BMI 建议 ${suggestion.toFixed(1)} 公斤，可以改。`}</p>`;
    if (!state.goalUnknown) {
      const label = document.createElement("label");
      label.className = "field";
      label.innerHTML = "理想体重 kg";
      const input = document.createElement("input");
      input.type = "number";
      input.min = "30";
      input.max = "200";
      input.step = "0.1";
      input.value = state.goalWeight;
      input.addEventListener("input", () => {
        state.goalWeight = input.value;
        state.goalTouched = true;
        nextBtn.disabled = !canNext();
      });
      label.appendChild(input);
      wrap.appendChild(label);
    }
    wrap.appendChild(chip(state.goalUnknown ? "改为填写理想体重" : "先不设目标", state.goalUnknown, () => {
      state.goalUnknown = !state.goalUnknown;
      if (state.goalUnknown) state.goalWeight = "";
      else if (suggestion != null) state.goalWeight = String(suggestion);
      state.goalTouched = true;
      render();
    }));
    screen.appendChild(wrap);
  }

  if (state.step === 8) {
    const wrap = document.createElement("div");
    wrap.className = "stack";
    wrap.innerHTML = "<h2>训练背景</h2><p class='hint'>请选择训练经验。不知道需要你自己点。</p>";
    const choices = document.createElement("div");
    choices.className = "choices";
    [["novice", "新手"], ["regular", "规律训练"], ["long", "长期训练"], ["unknown", "不知道"]].forEach(([id, label]) => {
      choices.appendChild(chip(label, state.exp === id, () => { state.exp = id; render(); }));
    });
    wrap.appendChild(choices);
    if (!state.freqUnknown) {
      const label = document.createElement("label");
      label.className = "field";
      label.innerHTML = "每周训练次数";
      const input = document.createElement("input");
      input.type = "number";
      input.value = state.freq;
      input.addEventListener("input", () => {
        state.freq = input.value;
        nextBtn.disabled = !canNext();
      });
      label.appendChild(input);
      wrap.appendChild(label);
    }
    wrap.appendChild(chip(state.freqUnknown ? "改为填写每周次数" : "不知道每周次数", state.freqUnknown, () => {
      state.freqUnknown = !state.freqUnknown;
      if (state.freqUnknown) state.freq = "";
      render();
    }));
    if (!state.hoursUnknown) {
      const label = document.createElement("label");
      label.className = "field";
      label.innerHTML = "每周训练小时";
      const input = document.createElement("input");
      input.type = "number";
      input.value = state.hours;
      input.addEventListener("input", () => {
        state.hours = input.value;
        nextBtn.disabled = !canNext();
      });
      label.appendChild(input);
      wrap.appendChild(label);
    }
    wrap.appendChild(chip(state.hoursUnknown ? "改为填写每周时长" : "不知道每周时长", state.hoursUnknown, () => {
      state.hoursUnknown = !state.hoursUnknown;
      if (state.hoursUnknown) state.hours = "";
      render();
    }));
    screen.appendChild(wrap);
  }

  if (state.step === 9) screen.appendChild(renderResult());
}

backBtn.addEventListener("click", () => {
  if (state.step > 0) {
    state.step -= 1;
    render();
  }
});

nextBtn.addEventListener("click", () => {
  if (state.phase === "app") return;
  if (state.step === 9) {
    if (!state.startWeight && currentWeightKg() != null) state.startWeight = String(currentWeightKg());
    enterApp();
    return;
  }
  if (!canNext() || state.step >= 9) return;
  state.step += 1;
  render();
});

function demoMealAt(day, hour, minute) {
  return new Date(day.getFullYear(), day.getMonth(), day.getDate(), hour, minute, 0).getTime();
}

function pushDemoMeal(logs, day, meal, dishId, amount, hour, minute) {
  const dish = dishById(dishId);
  if (!dish) return;
  const logged = mealFromDish(dish, meal, amount, demoMealAt(day, hour, minute));
  logged.id = `demo-${ymd(day)}-${meal}-${dishId}`;
  logs.push(logged);
}

function demoBalancedDay(day) {
  const today = localToday();
  const diff = Math.round((dayStartMs(today) - dayStartMs(day)) / 86400000);
  return (diff >= 0 && diff <= 3) || day.getDay() === 3;
}

function seedBalancedDemoMeals(logs, day) {
  pushDemoMeal(logs, day, "早餐", "milk", 250, 7, 20);
  pushDemoMeal(logs, day, "早餐", "egg", 3, 7, 25);
  pushDemoMeal(logs, day, "早餐", "mantou", 180, 7, 30);
  pushDemoMeal(logs, day, "午餐", "rice", 400, 12, 10);
  pushDemoMeal(logs, day, "午餐", "chicken", 220, 12, 15);
  pushDemoMeal(logs, day, "午餐", "greens", 180, 12, 20);
  pushDemoMeal(logs, day, "午加餐", "soy", 250, 15, 20);
  pushDemoMeal(logs, day, "午加餐", "banana", 120, 15, 30);
  pushDemoMeal(logs, day, "午加餐", "apple", 150, 15, 35);
  pushDemoMeal(logs, day, "晚餐", "rice", 360, 18, 40);
  pushDemoMeal(logs, day, "晚餐", "chicken", 200, 18, 45);
  pushDemoMeal(logs, day, "晚餐", "pork", 0.5, 18, 48);
  pushDemoMeal(logs, day, "晚餐", "cucumber", 150, 18, 50);
}

function seedDemoMeals() {
  if (state.mealLogs.length) return;
  const start = new Date(2024, 10, 7);
  const end = localToday();
  const logs = [];
  for (let day = new Date(start); day.getTime() <= end.getTime(); day = addDays(day, 1)) {
    if (demoBalancedDay(day)) {
      seedBalancedDemoMeals(logs, day);
      continue;
    }
    const n = Math.round((day.getTime() - start.getTime()) / 86400000);
    const weekend = day.getDay() === 0 || day.getDay() === 6;
    pushDemoMeal(logs, day, "早餐", "milk", 250, 7, 20);
    pushDemoMeal(logs, day, "早餐", "egg", 2, 7, 25);
    pushDemoMeal(logs, day, "早餐", "mantou", 160 + (n % 3) * 20, 7, 30);
    pushDemoMeal(logs, day, "午餐", "rice", 400 + (n % 5) * 20, 12, 10);
    pushDemoMeal(logs, day, "午餐", "tomatoegg", 1, 12, 15);
    pushDemoMeal(logs, day, "午餐", "greens", 180, 12, 20);
    pushDemoMeal(logs, day, "午加餐", "banana", weekend ? 120 : 120, 15, 30);
    pushDemoMeal(logs, day, "午加餐", "apple", 150, 15, 35);
    pushDemoMeal(logs, day, "晚餐", "rice", 360 + (n % 4) * 20 + (weekend ? 40 : 0), 18, 40);
    pushDemoMeal(logs, day, "晚餐", "pork", weekend ? 1.5 : 1, 18, 45);
    pushDemoMeal(logs, day, "晚餐", "cucumber", 150, 18, 50);
  }
  state.mealLogs = logs;
  tuneBalancedDemoMeals();
}

function raceDays() {
  return state.sessions
    .filter((session) => session.kind === "race" || isRaceSport(session.sport))
    .map((session) => {
      const date = new Date(session.endedAt);
      return new Date(date.getFullYear(), date.getMonth(), date.getDate());
    });
}

function daysUntilNextRace(day) {
  const start = dayStartMs(day);
  const next = raceDays()
    .map((race) => Math.round((dayStartMs(race) - start) / 86400000))
    .filter((diff) => diff > 0)
    .sort((a, b) => a - b)[0];
  return next == null ? null : next;
}

function seedDemoSessions() {
  if (!state.demoNote && state.phase !== "app") return;
  const start = new Date(2024, 10, 7);
  const end = localToday();
  const extra = [];
  for (let day = new Date(start); day.getTime() <= end.getTime(); day = addDays(day, 1)) {
    if (sessionsOnDay(day).length) continue;
    const untilRace = daysUntilNextRace(day);
    const restDay = day.getDay() === 0 && !(untilRace != null && untilRace <= 3);
    if (restDay) continue;
    let distanceKm = 7;
    if (untilRace === 1) distanceKm = 4;
    else if (untilRace != null && untilRace <= 14) distanceKm = untilRace <= 7 ? 12 : 10;
    else if (day.getDay() === 6) distanceKm = 12;
    const durationMin = Math.round(distanceKm * 6.1 * 10) / 10;
    extra.push({
      kind: "train",
      sport: "跑步",
      distanceKm,
      durationMin,
      paceSec: Math.round((durationMin * 60) / distanceKm),
      avgHr: null,
      maxHr: null,
      kcal: null,
      overCount: 0,
      endedAt: new Date(day.getFullYear(), day.getMonth(), day.getDate(), 18, 20, 0).getTime(),
      source: "demo-assumed",
      assumed: true,
    });
  }
  state.sessions = state.sessions.concat(extra);
}

function dayMealTotals(day) {
  return mealsOnDay(day).reduce((sum, item) => ({
    kcal: sum.kcal + (item.kcal || 0),
    carb: sum.carb + (item.carb || 0),
    protein: sum.protein + (item.protein || 0),
    fat: sum.fat + (item.fat || 0),
  }), { kcal: 0, carb: 0, protein: 0, fat: 0 });
}

function rewriteDemoMeal(item, amount) {
  const dish = dishById(item.dishId);
  if (!dish) return;
  const logged = mealFromDish(dish, item.meal, amount, item.at, item.unit);
  Object.assign(item, logged, { id: item.id, at: item.at });
}

function mergeDayMeals(day) {
  const rows = mealsOnDay(day);
  const kept = [];
  const seen = new Map();
  rows.forEach((item) => {
    const key = `${item.meal}|${item.dishId || item.dish}`;
    if (!seen.has(key)) {
      seen.set(key, item);
      kept.push(item);
      return;
    }
    const base = seen.get(key);
    rewriteDemoMeal(base, (base.amount || 0) + (item.amount || 0));
  });
  const ids = new Set(rows.map((item) => item.id));
  state.mealLogs = state.mealLogs.filter((item) => !ids.has(item.id)).concat(kept);
}

function bumpDemoMeal(day, meal, dishId, delta, hour, minute) {
  const item = mealsOnDay(day).find((row) => row.meal === meal && row.dishId === dishId);
  if (!item) {
    pushDemoMeal(state.mealLogs, day, meal, dishId, Math.max(delta, dishId === "egg" ? 1 : 10), hour, minute);
    return;
  }
  rewriteDemoMeal(item, Math.max(0, (item.amount || 0) + delta));
}

function tuneBalancedDemoMeals() {
  const start = new Date(2024, 10, 7);
  const end = localToday();
  for (let day = new Date(start); day.getTime() <= end.getTime(); day = addDays(day, 1)) {
    if (!demoBalancedDay(day)) continue;
    const base = baseSuggestedBudget();
    if (base == null) continue;
    const budget = base + Math.round(sportKcalOn(day));
    ensureMacros();
    const target = macroGrams(budget);
    mergeDayMeals(day);
    for (let step = 0; step < 40; step += 1) {
      const totals = dayMealTotals(day);
      if (totals.protein < target.protein - 4) {
        bumpDemoMeal(day, "午餐", "chicken", 10, 12, 18);
        continue;
      }
      if (totals.fat < target.fat - 3) {
        bumpDemoMeal(day, "早餐", "egg", 1, 7, 28);
        continue;
      }
      if (totals.carb < target.carb - 8 || totals.kcal < budget - 40) {
        bumpDemoMeal(day, "午餐", "rice", 10, 12, 12);
        continue;
      }
      break;
    }
    mergeDayMeals(day);
  }
}

async function loadP002Demo() {
  const res = await fetch("./p002_demo.json");
  if (!res.ok) {
    window.alert("演示数据没有读到。");
    render();
    return;
  }
  const data = await res.json();
  Object.assign(state, data.profile);
  state.sessions = data.sessions || [];
  state.weightLogs = data.weightLogs || [];
  state.updates = data.updates || [];
  state.mealLogs = data.mealLogs || [];
  ensureSessionIds();
  state.demoNote = data.note || "demo";
  seedDemoSessions();
  ensureSessionIds();
  seedDemoMeals();
  ensureMealIds();
  linkSportUpdates();
  state.demoNote = `${data.note || ""} 饮食没有原始记录，演示里按日常三餐和加餐补了一套假设摄入，方便看热量图。没有原始记录的日子，演示里按规律训练补了假设跑步，赛前会加长。喝水仍保持空白。`;
  state.sessionCount = sportSessions("跑步").length + sportSessions("公路全马").length + sportSessions("公路半马").length + sportSessions("越野跑").length;
  state.phase = "app";
  state.view = "home";
  state.mePage = "archive";
  state.homeTab = "status";
  state.reportTab = "metrics";
  state.runView = "pre";
  state.raceView = "pre";
  state.preDetail = "";
  state.raceDetail = "";
  render();
}

const demoParam = new URLSearchParams(location.search).get("demo");
if (demoParam === "p002") loadP002Demo();
else render();
