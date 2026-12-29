"""EXP-09: write the hand-crafted feature dictionary and as-of contract."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE / "code"))
from bootstrap import DAILY, MINUTE, load_modules
from exp_lib import ORIGINAL_DATES, locked_features, masks, set_dates

OUT = Path(__file__).resolve().parent
samples_mod, _ = load_modules()
set_dates(samples_mod, ORIGINAL_DATES)

GROUPS = {
    "context": "预测时刻的心率锚点、时刻和近 3/5/10/15 分钟心率统计。全部只用 c 及以前的分钟记录。",
    "activity": "预测时刻的步数、运动分钟、同编码心率和已运动时长。任务 1 不含本场未来负荷。",
    "daily": "预测日前 1/3/7 天的日级背景。不含预测当日尚未结束的日汇总。",
    "sleep": "起床时刻不晚于预测时刻的日表睡眠。共享 sleep_events.csv 不属于 P001，未使用。",
}
EXPECTED_LOCKED = {1: 107, 2: 53, 3: 30}
EXPECTED_WINDOWS = {1: 239, 2: 5364, 3: 204}
CONSTANT_MISSING = (
    "intensity_midhigh_min_prev1d",
    "intensity_midhigh_min_prev3d",
    "intensity_midhigh_min_prev7d",
    "rhr_median_prev1d",
    "rhr_median_prev3d",
    "rhr_median_prev7d",
)


def group_of(name, blocks):
    for group, cols in zip(("context", "activity", "daily", "sleep"), blocks):
        if name in cols:
            return group
    return "other"


def assert_contract(task, f, x, locked) -> dict:
    assert len(locked) == EXPECTED_LOCKED[task], f"task {task} locked columns {len(locked)}"
    assert len(f) == EXPECTED_WINDOWS[task], f"task {task} windows {len(f)}"
    hours = x["sleep_hours_since_wake"]
    finite = hours[hours.notna()]
    assert (finite >= 0).all(), f"task {task} sleep as-of failed: wake after cutoff"
    missing = []
    if task == 1:
        for col in CONSTANT_MISSING:
            assert col in locked, col
            assert float(x[col].isna().mean()) == 1.0, f"{col} is not constantly missing"
            missing.append(col)
        assert len(missing) == 6
    return {
        "task": task,
        "locked_features": len(locked),
        "n_windows": int(len(f)),
        "sleep_as_of_ok": True,
        "sleep_hours_since_wake_min": float(finite.min()) if len(finite) else None,
        "constant_missing_locked": ",".join(missing),
        "n_constant_missing_locked": len(missing),
        "passed": True,
    }


def main() -> None:
    samples = samples_mod.Samples()
    dict_rows, avail_rows, cover_rows, check_rows = [], [], [], []
    minute = pd.read_csv(MINUTE, usecols=["distance_m", "altitude_m", "hr_bpm", "steps"])
    daily = pd.read_csv(DAILY)
    for task in (1, 2, 3):
        f, y, raw = samples.extract(task)
        samples_mod.audit_samples(samples, task, f, y, raw)
        x, blocks = samples.features(task, f)
        locked = locked_features(blocks, task)
        train, val, refit, test = masks(task, f)
        check_rows.append(assert_contract(task, f, x, locked))
        for col in x.columns:
            group = group_of(col, blocks)
            dict_rows.append({
                "task": task, "feature": col, "group": group,
                "in_locked_v1": col in locked,
                "as_of_rule": GROUPS.get(group, ""),
                "missing_rate_all": float(x[col].isna().mean()) if col != "sport_code" else 0.0,
                "missing_rate_train": float(x.loc[train, col].isna().mean()) if col != "sport_code" else 0.0,
                "constant_missing_by_contract": col in CONSTANT_MISSING,
            })
        avail_rows.append({
            "task": task,
            "locked_features": len(locked),
            "locked_groups": "+".join(("context", "activity", "daily", "sleep")[: {1: 4, 2: 2, 3: 1}[task]]),
            "n_windows": int(len(f)),
            "plan_load_used": False,
            "constant_missing_locked": 6 if task == 1 else 0,
        })
    cover_rows.extend([
        {"field": "minute.hr_bpm", "source": str(MINUTE.name), "non_null": int(minute.hr_bpm.notna().sum()), "n": int(len(minute)),
         "as_of": "该分钟结束后可得", "used_in_v1": True},
        {"field": "minute.steps", "source": str(MINUTE.name), "non_null": int(minute.steps.notna().sum()), "n": int(len(minute)),
         "as_of": "该分钟结束后可得", "used_in_v1": True},
        {"field": "minute.distance_m", "source": str(MINUTE.name), "non_null": int(minute.distance_m.notna().sum()), "n": int(len(minute)),
         "as_of": "该分钟结束后可得；v1 未用，EXP-10 只累计到预测截点", "used_in_v1": False},
        {"field": "minute.altitude_m", "source": str(MINUTE.name), "non_null": int(minute.altitude_m.notna().sum()), "n": int(len(minute)),
         "as_of": "该分钟结束后可得；v1 未用", "used_in_v1": False},
        {"field": "daily.rhr_median", "source": str(DAILY.name), "non_null": int(daily.rhr_median.notna().sum()), "n": int(len(daily)),
         "as_of": "日表字段覆盖高；v1 因缺少已验证 as-of 可用性，锁定列 rhr_median_prev* 按契约恒缺失", "used_in_v1": True},
        {"field": "daily.sleep_duration_min", "source": str(DAILY.name), "non_null": int(daily.sleep_duration_min.notna().sum()), "n": int(len(daily)),
         "as_of": "起床时刻之后才可用", "used_in_v1": True},
        {"field": "daily.night_rmssd_median", "source": str(DAILY.name), "non_null": int(daily.night_rmssd_median.notna().sum()), "n": int(len(daily)),
         "as_of": "覆盖过低，不进入本轮模型", "used_in_v1": False},
        {"field": "HRmax", "source": "截至当前提供的数据与协议，未获得可靠 HRmax", "non_null": 0, "n": 0,
         "as_of": "禁止默认 220-年龄；EXP-11 扫描当前输入列后仍无可靠来源", "used_in_v1": False},
    ])
    pd.DataFrame(dict_rows).to_csv(OUT / "feature_dictionary.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(avail_rows).to_csv(OUT / "locked_feature_sets.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(cover_rows).to_csv(OUT / "feature_availability_matrix.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(check_rows).to_csv(OUT / "contract_checks.csv", index=False, encoding="utf-8-sig")
    print("EXP-09 passed")


if __name__ == "__main__":
    main()
