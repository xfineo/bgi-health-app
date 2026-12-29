"""EXP-05: check whether 256 ExtraTrees reduce seed variance."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
from threadpoolctl import threadpool_limits

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE / "code"))
from bootstrap import load_modules
from exp_lib import (
    ORIGINAL_DATES, apply_fonts, fit_residual, locked_features, make_extratrees,
    masks, plot_metric_curves, point_metrics, predict_residual, set_dates,
)

OUT = Path(__file__).resolve().parent
SEEDS = (0, 1, 42)
samples_mod, engine = load_modules()
apply_fonts(engine)
set_dates(samples_mod, ORIGINAL_DATES)


def main() -> None:
    seed48 = pd.read_csv(PACKAGE / "EXP-04_seed_stability" / "seed_metrics.csv")
    rows = []
    samples = samples_mod.Samples()
    with threadpool_limits(limits=1):
        for task in (1, 2, 3):
            f, y, raw = samples.extract(task)
            samples_mod.audit_samples(samples, task, f, y, raw)
            x, blocks = samples.features(task, f)
            features = locked_features(blocks, task)
            train, val, refit, test = masks(task, f)
            curves = {}
            for seed in SEEDS:
                for split_name, fit_mask, target_mask in (("validation", train, val), ("historical_development", refit, test)):
                    bundle = fit_residual(engine, f[fit_mask], x[fit_mask], y[fit_mask], features, make_extratrees(256, seed))
                    pred = predict_residual(engine, bundle, x[target_mask])
                    stats = point_metrics(engine.points(samples, f[target_mask], y[target_mask], pred))
                    rows.append({
                        "task": task, "seed": seed, "trees": 256, "split": split_name,
                        "mae": stats["mae"], "bias": stats["bias"], "p90_ae": stats["p90_ae"],
                    })
                    if split_name == "validation":
                        curves[f"256 / seed {seed}"] = stats["by_step"].set_index("step").mae
                    print(f"EXP-05 task {task} seed {seed} {split_name}: {stats['mae']:.3f}")
            plot_metric_curves(
                OUT / f"task_{task}" / "figures" / "val_mae_256.png", curves, "验证集会话等权 MAE（bpm）",
                f"P001 任务 {task} | ExtraTrees 256 棵",
                "与 EXP-04 的 48 棵对照。只有方差下降且 MAE 不退步才改用 256 棵。",
            )
    table = pd.DataFrame(rows)
    table.to_csv(OUT / "tree256_metrics.csv", index=False, encoding="utf-8-sig")
    summary = []
    for task in (1, 2, 3):
        a = seed48[(seed48.task == task) & (seed48.split == "validation")]
        b = table[(table.task == task) & (table.split == "validation")]
        summary.append({
            "task": task,
            "range_48": float(a.mae.max() - a.mae.min()),
            "range_256": float(b.mae.max() - b.mae.min()),
            "mean_48": float(a.mae.mean()),
            "mean_256": float(b.mae.mean()),
            "adopt_256": bool((b.mae.max() - b.mae.min()) < (a.mae.max() - a.mae.min()) and (b.mae.mean() - a.mae.mean()) <= 0.1),
        })
    pd.DataFrame(summary).to_csv(OUT / "tree_count_comparison.csv", index=False, encoding="utf-8-sig")
    print("EXP-05 done")


if __name__ == "__main__":
    main()
