"""EXP-12: task-1 historical curve baselines versus locked ExtraTrees."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
from threadpoolctl import threadpool_limits

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE / "code"))
from bootstrap import load_modules
from exp_lib import (
    ORIGINAL_DATES, apply_fonts, baseline_suite, masks, plot_metric_curves,
    point_metrics, session_win_rate, set_dates,
)

OUT = Path(__file__).resolve().parent
samples_mod, engine = load_modules()
apply_fonts(engine)
set_dates(samples_mod, ORIGINAL_DATES)


def assert_upstream() -> None:
    metrics_path = PACKAGE / "EXP-03_eval_baselines" / "metrics_comparison.csv"
    points_path = PACKAGE / "EXP-02_v1_reproduce" / "task_1" / "test_points.csv"
    assert metrics_path.exists(), f"missing upstream file: {metrics_path}"
    assert points_path.exists(), f"missing upstream file: {points_path}"
    metrics = pd.read_csv(metrics_path)
    v1 = metrics[
        metrics.task.eq(1)
        & metrics.split.eq("historical_development")
        & metrics.method.eq("v1_extratrees")
    ]
    assert len(v1) == 1, "EXP-03 metrics_comparison.csv missing task-1 v1 practical MAE"
    assert abs(float(v1.mae.iloc[0]) - 9.570608179506301) < 1e-9


def main() -> None:
    assert_upstream()
    samples = samples_mod.Samples()
    f, y, raw = samples.extract(1)
    samples_mod.audit_samples(samples, 1, f, y, raw)
    x, _ = samples.features(1, f)
    train, val, refit, test = masks(1, f)
    rows = []
    curves = {}
    with threadpool_limits(limits=1):
        v1 = pd.read_csv(PACKAGE / "EXP-02_v1_reproduce" / "task_1" / "test_points.csv")
        v1_stats = point_metrics(v1)
        rows.append({"method": "v1_extratrees", "mae": v1_stats["mae"], "bias": v1_stats["bias"], "p90_ae": v1_stats["p90_ae"]})
        curves["v1 ExtraTrees"] = v1_stats["by_step"].set_index("step").mae
        suite = baseline_suite(f, y, x, refit, test)
        points = {}
        for name in ("historical_curve", "recent5_median", "historical_median", "persistence"):
            point = engine.points(samples, f[test], y[test], suite[name])
            stats = point_metrics(point)
            rows.append({"method": name, "mae": stats["mae"], "bias": stats["bias"], "p90_ae": stats["p90_ae"]})
            curves[name] = stats["by_step"].set_index("step").mae
            points[name] = point
        win = session_win_rate(v1, points["historical_curve"])
    table = pd.DataFrame(rows)
    table.to_csv(OUT / "task1_curve_baselines.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame([win]).to_csv(OUT / "v1_vs_historical_curve.csv", index=False, encoding="utf-8-sig")
    plot_metric_curves(
        OUT / "figures" / "mae_by_step.png", curves, "会话等权 MAE（bpm）",
        "P001 任务 1 | 历史开练曲线与 v1",
        "历史曲线只用拟合集里已经发生的开练后心率，不含本场未来配速。",
    )
    print(table.to_string(index=False))
    print("EXP-12 done")


if __name__ == "__main__":
    main()
