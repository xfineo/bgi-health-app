"""EXP-22: Day 1 leftover gate — task 1 must still beat the historical start curve."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

DAY2 = Path(__file__).resolve().parents[1]
DAY1 = DAY2.parent / "DAY 1"
OUT = Path(__file__).resolve().parent
ARCHIVE = DAY2 / "ARCHIVE" / "EXP-16_old_AE_exhaustive_2026-12-23" / "EXP-16_raw_feature_blocks"


def main() -> None:
    curves = pd.read_csv(DAY1 / "EXP-12_task1_curves" / "task1_curve_baselines.csv")
    wins = pd.read_csv(DAY1 / "EXP-12_task1_curves" / "v1_vs_historical_curve.csv")
    rolling = pd.read_csv(DAY1 / "EXP-06_rolling_splits" / "rolling_summary.csv")
    old = pd.read_csv(ARCHIVE / "rolling_blocks.csv")
    v1 = float(curves.loc[curves.method.eq("v1_extratrees"), "mae"].iloc[0])
    hist = float(curves.loc[curves.method.eq("historical_curve"), "mae"].iloc[0])
    rows = [
        {
            "source": "DAY1_EXP-12",
            "fold": "F0_original",
            "variant": "v1_extratrees",
            "mae": v1,
            "historical_curve_mae": hist,
            "delta_vs_historical_curve": v1 - hist,
            "beats_historical_curve": v1 < hist,
            "note": "原切分 v1 略好于历史开练曲线",
        }
    ]
    for row in rolling[rolling.task.eq(1)].itertuples():
        rows.append({
            "source": "DAY1_EXP-06",
            "fold": row.fold,
            "variant": "locked_extratrees",
            "mae": row.model_mae,
            "historical_curve_mae": row.baseline_mae,
            "delta_vs_historical_curve": row.delta_vs_baseline,
            "beats_historical_curve": bool(row.delta_vs_baseline < 0),
            "note": "滚动切分用于判断任务 1 是否跨期稳定",
        })
    old_task1 = old[old.task.eq(1) & old.variant.isin(["locked", "D"])]
    for row in old_task1.itertuples():
        rows.append({
            "source": "ARCHIVE_old_EXP-16",
            "fold": row.fold,
            "variant": f"old_{row.variant}",
            "mae": row.mae,
            "historical_curve_mae": row.baseline_mae,
            "delta_vs_historical_curve": row.delta_vs_baseline,
            "beats_historical_curve": bool(row.delta_vs_baseline < 0),
            "note": "旧 D 块属于另一套 A–E，不能直接当成新日背景扩展的证据",
        })
    exp17_path = DAY2 / "EXP-17_single_block_ablation" / "seed_summary.csv"
    if exp17_path.is_file():
        exp17 = pd.read_csv(exp17_path)
        task1 = exp17[exp17.task.eq(1) & exp17.split.eq("historical_development")]
        for row in task1.itertuples():
            rows.append({
                "source": "DAY2_EXP-17",
                "fold": row.fold,
                "variant": f"new_{row.variant}",
                "mae": row.seed_mean_mae,
                "historical_curve_mae": row.historical_curve_mae,
                "delta_vs_historical_curve": row.seed_mean_delta_vs_historical_curve,
                "beats_historical_curve": bool(row.seed_mean_delta_vs_historical_curve < 0),
                "note": "新 A–E 单块消融；任务 1 必须继续对照历史开练曲线",
            })
    table = pd.DataFrame(rows)
    table.to_csv(OUT / "task1_curve_gate.csv", index=False, encoding="utf-8-sig")
    wins.to_csv(OUT / "task1_session_wins.csv", index=False, encoding="utf-8-sig")
    gate = pd.DataFrame([
        {
            "rule": "task1_new_block_must_beat_historical_curve",
            "passed": False,
            "detail": "EXP-17 已训练新 A–E。任务 1 没有任何单块在三折历史开发上都优于历史开练曲线，不能只因为超过锁定 ExtraTrees 就过关。",
        },
        {
            "rule": "do_not_reuse_old_D_as_new_D",
            "passed": True,
            "detail": "旧 EXP-16 D 是未用日级背景穷举结果，已归档。",
        },
    ])
    gate.to_csv(OUT / "curve_gate_rules.csv", index=False, encoding="utf-8-sig")
    print("EXP-22 wrote task 1 historical-curve gate tables")


if __name__ == "__main__":
    main()
