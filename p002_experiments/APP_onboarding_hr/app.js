const TODAY = { y: 2026, m: 12, d: 25 };
const FALLBACK_AGE = 40.6;
const SPORTS = [
  "跑步", "公路全马", "公路半马", "越野跑",
  "骑行", "游泳", "登山", "徒步", "户外探险",
  "椭圆机", "划船机", "爬楼", "力量训练", "自由训练", "乒乓球", "球类",
  "自由潜水", "水肺潜水",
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
  exp: "",
  freqUnknown: false,
  hoursUnknown: false,
  freq: "",
  hours: "",
  bleStatus: "",
  liveHr: null,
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
  for (let i = 0; i < 8; i += 1) {
    const span = document.createElement("span");
    if (i <= Math.min(state.step, 7)) span.className = "on";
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

function render() {
  renderProgress();
  screen.innerHTML = "";
  backBtn.disabled = state.step === 0;
  nextBtn.textContent = state.step === 7 ? "生成初期区间" : state.step === 8 ? "完成" : "下一步";
  nextBtn.disabled = state.step < 8 && !canNext();
  nextBtn.style.display = state.step === 8 ? "none" : "";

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

  if (state.step === 8) screen.appendChild(renderResult());
}

backBtn.addEventListener("click", () => {
  if (state.step > 0) {
    state.step -= 1;
    render();
  }
});

nextBtn.addEventListener("click", () => {
  if (!canNext() || state.step >= 8) return;
  state.step += 1;
  render();
});

render();
