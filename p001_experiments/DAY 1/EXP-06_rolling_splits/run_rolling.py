"""EXP-06: rolling forward splits for locked ExtraTrees and the strongest simple baseline."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
from threadpoolctl import threadpool_limits

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE / "code"))
from bootstrap import load_modules
import matplotlib.pyplot as plt
from exp_lib import (
    ORIGINAL_DATES, apply_fonts, baseline_suite, fit_residual, locked_features,
    make_extratrees, masks, point_metrics, predict_residual, set_dates,
)

OUT = Path(__file__).resolve().parent
FOLDS = (
    ("F0_original", ORIGINAL_DATES),
    ("F1_back_6m", ("2022-11-14", "2025-03-03", "2025-10-10", "2026-11-16")),
    ("F2_back_12m", ("2022-11-14", "2024-09-03", "2025-04-10", "2026-11-16")),
)
samples_mod, engine = load_modules()
apply_fonts(engine)


def main() -> None:
    rows, manifest = [], []
    with threadpool_limits(limits=1):
        for fold, dates in FOLDS:
            set_dates(samples_mod, dates)
            samples = samples_mod.Samples()
            print(f"EXP-06 {fold} {dates}", flush=True)
            for task in (1, 2, 3):
                f, y, raw = samples.extract(task)
                x, blocks = samples.features(task, f)
                features = locked_features(blocks, task)
                train, val, refit, test = masks(task, f)
                manifest.append({
                    "fold": fold, "task": task, "dates": "|".join(dates),
                    "train_sessions": int(f[train].sid.nunique()),
                    "val_sessions": int(f[val].sid.nunique()),
                    "dev_sessions": int(f[test].sid.nunique()),
                    "dev_windows": int(test.sum()),
                })
                bundle = fit_residual(engine, f[refit], x[refit], y[refit], features, make_extratrees(48, 42))
                pred = predict_residual(engine, bundle, x[test])
                stats = point_metrics(engine.points(samples, f[test], y[test], pred))
                suite = baseline_suite(f, y, x, refit, test)
                base_mae = {}
                for name, bpred in suite.items():
                    base_mae[name] = point_metrics(engine.points(samples, f[test], y[test], bpred))["mae"]
                strongest = min(base_mae, key=base_mae.get)
                rows.append({
                    "fold": fold, "task": task, "model_mae": stats["mae"], "model_bias": stats["bias"],
                    "model_p90": stats["p90_ae"], "strongest_baseline": strongest,
                    "baseline_mae": base_mae[strongest], "delta_vs_baseline": stats["mae"] - base_mae[strongest],
                    "sessions": stats["sessions"], "beats_baseline": stats["mae"] + 0.1 < base_mae[strongest],
                })
                print(f"  task {task}: model {stats['mae']:.3f} vs {strongest} {base_mae[strongest]:.3f}")
    table = pd.DataFrame(rows)
    table.to_csv(OUT / "rolling_summary.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(manifest).to_csv(OUT / "fold_manifest.csv", index=False, encoding="utf-8-sig")
    for task in (1, 2, 3):
        z = table[table.task == task]
        fig, ax = plt.subplots(figsize=(7.6, 4.6))
        idx = range(len(z))
        ax.bar([i - 0.18 for i in idx], z.model_mae, width=0.36, label="ExtraTrees", color="#1872b6")
        ax.bar([i + 0.18 for i in idx], z.baseline_mae, width=0.36, label="最强简单基线", color="#c76920")
        ax.set_xticks(list(idx), z.fold.tolist())
        ax.set(title=f"P001 任务 {task} | 三个时间切分的 MAE", ylabel="历史开发段 MAE（bpm）")
        ax.grid(axis="y", alpha=0.25)
        ax.legend(frameon=False)
        fig.tight_layout()
        fig_dir = OUT / f"task_{task}" / "figures"
        fig_dir.mkdir(parents=True, exist_ok=True)
        fig.savefig(fig_dir / "rolling_mae.png", dpi=160)
        plt.close(fig)
    set_dates(samples_mod, ORIGINAL_DATES)
    print("EXP-06 done")


if __name__ == "__main__":
    main()
