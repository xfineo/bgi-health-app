"""EXP-23: Day 1 leftover — audit the task 3 recovery queue and end semantics."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

DAY2 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DAY2 / "code"))
from day2_paths import load_modules
from exp_lib import ORIGINAL_DATES, masks, set_dates

OUT = Path(__file__).resolve().parent
samples_mod, _ = load_modules()
set_dates(samples_mod, ORIGINAL_DATES)


def main() -> None:
    samples = samples_mod.Samples()
    f, y, raw = samples.extract(3)
    samples_mod.audit_samples(samples, 3, f, y, raw)
    train, val, refit, test = masks(3, f)
    cohort = pd.DataFrame([
        {"queue": "train_main", "sessions": int(f[train].sid.nunique()), "windows": int(train.sum())},
        {"queue": "validation_main", "sessions": int(f[val].sid.nunique()), "windows": int(val.sum())},
        {"queue": "development_main", "sessions": int(f[test].sid.nunique()), "windows": int(test.sum())},
        {"queue": "development_base", "sessions": int(f[f.split.eq(2)].sid.nunique()), "windows": int(f.split.eq(2).sum())},
        {"queue": "all_kept", "sessions": int(f.sid.nunique()), "windows": int(len(f))},
    ])
    minutes = samples.m
    detail = []
    y_arr = np.asarray(y)
    for i, record in enumerate(f.itertuples(index=False)):
        end = int(record.end)
        after = (minutes > end) & (minutes <= end + 15)
        codes_after = samples.code[after]
        hr_after = samples.hr[after]
        next_exercise = np.isfinite(codes_after) & ~np.isin(codes_after, (5.0, 13.0))
        detail.append({
            "sid": int(record.sid),
            "split": int(record.split),
            "train_ok": bool(record.train_ok),
            "test_ok": bool(record.test_ok),
            "end_min": end,
            "cutoff_c": int(record.c),
            "anchor": float(record.anchor),
            "valid_label_steps": int(np.isfinite(y_arr[i]).sum()),
            "next_exercise_within_15m": bool(next_exercise.any()),
            "minutes_to_next_exercise": int(np.argmax(next_exercise) + 1) if next_exercise.any() else np.nan,
            "hr_mean_next_5m": float(np.nanmean(hr_after[:5])) if np.isfinite(hr_after[:5]).any() else np.nan,
            "device_end_is_cutoff": bool(end == record.c),
        })
    detail = pd.DataFrame(detail)
    semantics = pd.DataFrame([
        {
            "item": "device_record_end",
            "definition": "最后一次记录到目标运动编码的分钟，是设备推断边界，不是生理恢复完成时刻。",
        },
        {
            "item": "prediction_cutoff",
            "definition": "任务 3 在记录结束后开始预测；特征只能用结束及以前已观测信息。",
        },
        {
            "item": "main_analysis_queue",
            "definition": "test_ok/train_ok 主分析队列；历史开发主分析目前只有 4 场。",
        },
        {
            "item": "quiet_15m_subgroup",
            "definition": "结束后 15 分钟未再检出锻炼是回测亚组，不是主分析入选门槛。",
        },
    ])
    cohort.to_csv(OUT / "recovery_cohort_counts.csv", index=False, encoding="utf-8-sig")
    detail.to_csv(OUT / "recovery_end_semantics.csv", index=False, encoding="utf-8-sig")
    semantics.to_csv(OUT / "end_semantics_definitions.csv", index=False, encoding="utf-8-sig")
    print("EXP-23 wrote recovery queue and end-semantics audit")


if __name__ == "__main__":
    main()
