"""Build the P002 demo archive from raw TCX summaries and certificate race labels."""

import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path("/Users/gracelin/BGI copy")
APP = ROOT / "p002_experiments/APP_p002"
TCX_PATH = ROOT / "p002_experiments/analysis/tcx_activity_summary.csv"
RACE_PATH = ROOT / "p002_experiments/EXP-01_raw_only/raw_race_labels.csv"
MATCH_PATH = ROOT / "p002_experiments/analysis/race_tcx_candidate_matches.csv"


def parse_utc(value):
    if pd.isna(value):
        return None
    text = str(value).replace("+00:00", "+0000")
    try:
        return datetime.strptime(text, "%Y-%m-%d %H:%M:%S%z")
    except ValueError:
        return None


def date_ms(value):
    text = str(value)[:10]
    try:
        dt = datetime.strptime(text, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError:
        return None
    return int(dt.timestamp() * 1000)


def session_end_ms(row):
    start = parse_utc(row.start_utc)
    duration = float(row.duration_sec or 0)
    if start is not None and duration > 0:
        return int((start.timestamp() + duration) * 1000)
    return date_ms(row.local_date)


def longest_candidate(candidates):
    best = None
    best_km = -1
    if pd.isna(candidates):
        return None
    for part in str(candidates).split(";"):
        bits = part.strip().split("|")
        if len(bits) < 2:
            continue
        km = float(bits[1].replace("km", ""))
        if km > best_km:
            best_km = km
            best = bits[0]
    if best and best_km >= 20:
        return best
    return None


def main():
    tcx = pd.read_csv(TCX_PATH)
    races = pd.read_csv(RACE_PATH)
    matches = pd.read_csv(MATCH_PATH)

    race_files = set()
    for name in races.date_tcx_file.dropna():
        race_files.add(name)
    for candidates in matches.candidates.dropna():
        chosen = longest_candidate(candidates)
        if chosen:
            race_files.add(chosen)

    sessions = []
    skipped = 0
    for _, row in tcx[tcx.sport == "Running"].iterrows():
        if row.file in race_files:
            skipped += 1
            continue
        dist = float(row.distance_m or 0)
        dur = float(row.duration_sec or 0)
        pace = float(row.pace_sec_per_km) if pd.notna(row.pace_sec_per_km) else None
        if dist < 1000 or dur < 180 or dur > 8 * 3600 or pace is None or pace < 180 or pace > 900:
            skipped += 1
            continue
        sessions.append({
            "kind": "train",
            "sport": "跑步",
            "distanceKm": round(dist / 1000, 3),
            "durationMin": round(dur / 60, 2),
            "paceSec": round(pace, 1),
            "avgHr": None if pd.isna(row.hr_mean) else round(float(row.hr_mean), 1),
            "maxHr": None if pd.isna(row.hr_max) else int(row.hr_max),
            "overCount": 0,
            "kcal": None,
            "endedAt": session_end_ms(row),
            "source": row.file,
        })

    for _, row in tcx[tcx.sport == "Biking"].iterrows():
        dist = float(row.distance_m or 0)
        dur = float(row.duration_sec or 0)
        if dist < 1000 or dur < 180 or dur > 8 * 3600:
            continue
        sessions.append({
            "kind": "train",
            "sport": "骑行",
            "distanceKm": round(dist / 1000, 3),
            "durationMin": round(dur / 60, 2),
            "paceSec": round(dur / (dist / 1000), 1),
            "avgHr": None if pd.isna(row.hr_mean) else round(float(row.hr_mean), 1),
            "maxHr": None if pd.isna(row.hr_max) else int(row.hr_max),
            "overCount": 0,
            "kcal": None,
            "endedAt": session_end_ms(row),
            "source": row.file,
        })

    sport_map = {"全程": "公路全马", "半程": "公路半马", "越野": "越野跑"}
    match_by_event = {row.event: row for _, row in matches.iterrows()}
    for _, race in races.iterrows():
        src = race.date_tcx_file if pd.notna(race.date_tcx_file) else None
        if not src:
            match = match_by_event.get(race.event)
            if match is not None:
                src = longest_candidate(match.candidates)
        hr_mean = None
        hr_max = None
        if src:
            hit = tcx[tcx.file == src]
            if len(hit):
                hr_mean = None if pd.isna(hit.iloc[0].hr_mean) else round(float(hit.iloc[0].hr_mean), 1)
                hr_max = None if pd.isna(hit.iloc[0].hr_max) else int(hit.iloc[0].hr_max)
        dist = float(race.distance_km)
        dur_sec = float(race.actual_sec)
        sessions.append({
            "kind": "race",
            "sport": sport_map[race.event_type],
            "event": race.event,
            "distanceKm": dist,
            "durationMin": round(dur_sec / 60, 2),
            "paceSec": round(float(race.actual_pace_sec_km), 1),
            "avgHr": hr_mean,
            "maxHr": hr_max,
            "overCount": 0,
            "kcal": None,
            "endedAt": date_ms(race.date),
            "clock": race.actual_clock,
            "dateStatus": race.date_status,
            "source": src or race.source_image,
        })

    sessions = [item for item in sessions if item["endedAt"]]
    sessions.sort(key=lambda item: item["endedAt"])
    run_sessions = [item for item in sessions if item["sport"] == "跑步"]
    span_days = max(1, (run_sessions[-1]["endedAt"] - run_sessions[0]["endedAt"]) / 86400000)
    weeks = max(1, span_days / 7)
    freq = round(len(run_sessions) / weeks, 1)
    hours = round(sum(item["durationMin"] for item in run_sessions) / 60 / weeks, 1)

    weight = 65.2
    updates = [{"type": "体重", "text": f"{weight:.1f} 公斤", "at": sessions[0]["endedAt"]}]
    for item in sessions:
        label = item.get("event") or item["sport"]
        updates.append({
            "type": "运动",
            "text": f"{label} {item['distanceKm']:.2f} 公里 · {item['durationMin']:.1f} 分钟",
            "at": item["endedAt"],
        })

    demo = {
        "note": "这是 P002 演示档案。跑步和比赛成绩来自原始 TCX 与证书转录。性别按你的说明设为男，年龄按 35 岁，身高 173 cm。体重 65.2 kg 取自身高约 173 cm 的男性马拉松跑者样本均值（Tanda, 2008）。静息心率原始数据为空，未填写。安全筛查暂按否，便于查看心率区间。饮食和喝水没有原始记录。",
        "profile": {
            "cvd": "no",
            "meds": "no",
            "birthUnknown": False,
            "birthTouched": True,
            "year": 1991,
            "month": 12,
            "day": 25,
            "sex": "male",
            "sports": ["跑步", "公路全马", "公路半马", "越野跑", "骑行"],
            "primary": ["跑步", "公路全马"],
            "rhrMode": "later",
            "rhr": "",
            "rhrSource": "",
            "heightUnknown": False,
            "weightUnknown": False,
            "height": "173",
            "weight": "65.2",
            "goalWeight": "65.2",
            "goalUnknown": False,
            "goalTouched": True,
            "startWeight": "65.2",
            "exp": "long",
            "freqUnknown": False,
            "hoursUnknown": False,
            "freq": str(int(round(freq))),
            "hours": str(int(round(hours))),
        },
        "weightLogs": [{"kg": weight, "at": updates[0]["at"]}],
        "sessions": sessions,
        "updates": updates,
        "counts": {
            "sessions": len(sessions),
            "runs": len(run_sessions),
            "races": sum(1 for item in sessions if item["kind"] == "race"),
            "rides": sum(1 for item in sessions if item["sport"] == "骑行"),
            "skippedRuns": skipped,
            "freq": freq,
            "hours": hours,
        },
    }
    out = APP / "p002_demo.json"
    out.write_text(json.dumps(demo, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(demo["counts"], ensure_ascii=False))
    print("last", datetime.fromtimestamp(sessions[-1]["endedAt"] / 1000, timezone.utc), sessions[-1].get("event") or sessions[-1]["sport"])


if __name__ == "__main__":
    main()
