"""EXP-13: recovery-task simple baselines; sample size is too small for a claim."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
from threadpoolctl import threadpool_limits

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE / "code"))
from bootstrap import load_modules
from exp_lib import ORIGINAL_DATES, apply_fonts, baseline_suite, masks, plot_metric_curves, point_metrics, set_dates

OUT = Path(__file__).resolve().parent
samples_mod, engine = load_modules()
apply_fonts(engine)
set_dates(samples_mod, ORIGINAL_DATES)


def main() -> None:
    samples = samples_mod.Samples()
    f, y, raw = samples.extract(3)
    samples_mod.audit_samples(samples, 3, f, y, raw)
    x, _ = samples.features(3, f)
    train, val, refit, test = masks(3, f)
    cohort = pd.DataFrame([
        {"split": "train_main", "sessions": int(f[train].sid.nunique())},
        {"split": "validation_main", "sessions": int(f[val].sid.nunique())},
        {"split": "development_main", "sessions": int(f[test].sid.nunique())},
        {"split": "development_base", "sessions": int(f[f.split.eq(2)].sid.nunique())},
    ])
    rows = []
    curves = {}
    v1 = pd.read_csv(PACKAGE / "EXP-02_v1_reproduce" / "task_3" / "test_points.csv")
    stats = point_metrics(v1)
    rows.append({"method": "v1_extratrees", "mae": stats["mae"], "bias": stats["bias"], "p90_ae": stats["p90_ae"], "sessions": stats["sessions"]})
    curves["v1 ExtraTrees"] = stats["by_step"].set_index("step").mae
    with threadpool_limits(limits=1):
        suite = baseline_suite(f, y, x, refit, test)
        for name in ("persistence", "historical_curve", "historical_median", "recent5_median"):
            point = engine.points(samples, f[test], y[test], suite[name])
            st = point_metrics(point)
            rows.append({"method": name, "mae": st["mae"], "bias": st["bias"], "p90_ae": st["p90_ae"], "sessions": st["sessions"]})
            curves[name] = st["by_step"].set_index("step").mae
    pd.DataFrame(rows).to_csv(OUT / "recovery_baseline_report.csv", index=False, encoding="utf-8-sig")
    cohort.to_csv(OUT / "recovery_cohort_manifest.csv", index=False, encoding="utf-8-sig")
    plot_metric_curves(
        OUT / "figures" / "mae_by_step.png", curves, "会话等权 MAE（bpm）",
        "P001 任务 3 | 恢复基线对照",
        "历史开发主分析只有 4 场。本图只作观察，不支持模型替换。",
    )
    print("EXP-13 done")


if __name__ == "__main__":
    main()
