"""EXP-11: audit whether HRR / personal-state features can be built legally."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE / "code"))
from bootstrap import DAILY, MINUTE

OUT = Path(__file__).resolve().parent
HRMAX_TOKENS = ("hrmax", "hr_max", "max_hr", "maxhr", "peak_hr", "hr_peak")


def candidate_columns(columns) -> list[str]:
    hits = []
    for name in columns:
        key = str(name).lower()
        if any(token in key for token in HRMAX_TOKENS):
            hits.append(str(name))
    return hits


def main() -> None:
    daily = pd.read_csv(DAILY)
    minute = pd.read_csv(MINUTE)
    daily_hits = candidate_columns(daily.columns)
    minute_hits = candidate_columns(minute.columns)
    scan_rows = []
    for source, frame, hits in (
        (DAILY.name, daily, daily_hits),
        (MINUTE.name, minute, minute_hits),
    ):
        if not hits:
            scan_rows.append({
                "source_file": source,
                "searched_columns": ",".join(map(str, frame.columns)),
                "matched_column": "",
                "non_null": 0,
                "n": int(len(frame)),
                "reliable_hrmax": False,
                "note": "当前文件列名中没有 HRmax 候选。",
            })
            continue
        for col in hits:
            series = frame[col]
            reliable = col.lower() not in {"rhr_max"}
            scan_rows.append({
                "source_file": source,
                "searched_columns": ",".join(map(str, frame.columns)),
                "matched_column": col,
                "non_null": int(series.notna().sum()),
                "n": int(len(frame)),
                "reliable_hrmax": reliable,
                "note": (
                    "rhr_max 是日静息心率窗口内的最大值，不是运动最大心率。"
                    if col == "rhr_max"
                    else "列名像 HRmax，但仍需独立确认定义、日期和个人标定。"
                ),
            })
    reliable_found = any(row["reliable_hrmax"] and row["non_null"] > 0 for row in scan_rows)
    rows = [
        {"item": "daily.rhr_median", "non_null": int(daily.rhr_median.notna().sum()), "n": int(len(daily)),
         "usable": True, "note": "日表覆盖高，可作为个人状态候选；v1 锁定列因缺少已验证 as-of 可用性而恒缺失，本轮不回填。"},
        {"item": "minute.rest_bpm", "non_null": int(minute.rest_bpm.notna().sum()), "n": int(len(minute)),
         "usable": False, "note": "分母是 P001 分钟表 865,130 行口径，不能和 W001 覆盖横比。覆盖不足，不能直接当每分钟 HRR 分母。"},
        {"item": "HRmax", "non_null": 0, "n": 0, "usable": False,
         "note": "截至当前提供的数据与协议，未获得可靠 HRmax。扫描结果见 hrmax_column_scan.csv。未找到列不等于现实中不存在 HRmax。协议禁止默认 220-年龄。"},
        {"item": "daily.night_rmssd_median", "non_null": int(daily.night_rmssd_median.notna().sum()), "n": int(len(daily)),
         "usable": False, "note": "覆盖过低，不进入模型。"},
        {"item": "daily.rhr_max", "non_null": int(daily.rhr_max.notna().sum()) if "rhr_max" in daily else 0,
         "n": int(len(daily)), "usable": False,
         "note": "扫描命中的是静息心率日最大值，不能当作 HRmax。"},
    ]
    pd.DataFrame(rows).to_csv(OUT / "hrr_feature_report.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(scan_rows).to_csv(OUT / "hrmax_column_scan.csv", index=False, encoding="utf-8-sig")
    (OUT / "rhr_source_audit.md").write_text(
        "# EXP-11 个人状态审计\n\n"
        "静息心率日表覆盖高，但 HRR 需要可靠且带日期的最大心率。\n\n"
        f"- 扫描文件：`{DAILY.name}`、`{MINUTE.name}`。\n"
        f"- 日表命中列：{', '.join(daily_hits) if daily_hits else '无'}。\n"
        f"- 分钟表命中列：{', '.join(minute_hits) if minute_hits else '无'}。\n"
        f"- 可靠 HRmax：{'找到' if reliable_found else '未获得'}。\n\n"
        "截至当前提供的数据与协议，未获得可靠 HRmax。`rhr_max` 是静息心率窗口最大值，不是运动最大心率。"
        "协议禁止默认 220-年龄，所以本实验停在审计，不训练新模型。未找到列不能扩大解释为现实中不存在 HRmax。\n",
        encoding="utf-8",
    )
    if reliable_found:
        raise SystemExit("EXP-11 found a candidate HRmax column; stop and review before modeling")
    print("EXP-11 audit done; HRR modeling skipped")


if __name__ == "__main__":
    main()
