"""EXP-10: task-2 causal load features available at the prediction cutoff."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE / "code"))
from bootstrap import MINUTE, load_modules
from exp_lib import (
    ORIGINAL_DATES, apply_fonts, fit_residual, locked_features, make_extratrees,
    masks, plot_metric_curves, point_metrics, predict_residual, set_dates,
)

OUT = Path(__file__).resolve().parent
samples_mod, engine = load_modules()
apply_fonts(engine)
set_dates(samples_mod, ORIGINAL_DATES)


def causal_load_features(samples, f):
    raw = pd.read_csv(MINUTE, usecols=["minute_start_ms", "distance_m", "altitude_m", "steps", "hr_bpm"])
    raw["m"] = raw.minute_start_ms.to_numpy(np.int64) // 60000
    raw = raw.sort_values("m")
    minutes = raw.m.to_numpy()
    dist = raw.distance_m.to_numpy(float)
    alt = raw.altitude_m.to_numpy(float)
    steps = raw.steps.to_numpy(float)
    rows = []
    for r in f.itertuples():
        lo = np.searchsorted(minutes, r.start)
        hi = np.searchsorted(minutes, r.c, side="right")
        d = dist[lo:hi]
        a = alt[lo:hi]
        s = steps[lo:hi]
        t = minutes[lo:hi]
        climb = np.nansum(np.clip(np.diff(a), 0, None)) if np.isfinite(a).sum() >= 2 else np.nan
        recent = t >= r.c - 4
        dist_5 = np.nansum(d[recent]) if recent.any() else np.nan
        rows.append({
            "load_elapsed_min": r.c - r.start + 1,
            "load_distance_m": np.nansum(d) if np.isfinite(d).any() else np.nan,
            "load_distance_coverage": float(np.isfinite(d).mean()) if len(d) else np.nan,
            "load_climb_m": climb,
            "load_steps": np.nansum(s) if np.isfinite(s).any() else np.nan,
            "load_distance_5m": dist_5,
            "load_speed_m_per_min": (np.nansum(d) / max(r.c - r.start + 1, 1)) if np.isfinite(d).any() else np.nan,
        })
    return pd.DataFrame(rows)


def main() -> None:
    samples = samples_mod.Samples()
    f, y, raw = samples.extract(2)
    samples_mod.audit_samples(samples, 2, f, y, raw)
    x, blocks = samples.features(2, f)
    locked = locked_features(blocks, 2)
    load = causal_load_features(samples, f)
    x_load = pd.concat([x.reset_index(drop=True), load], axis=1)
    train, val, refit, test = masks(2, f)
    rows = []
    curves = {}
    with threadpool_limits(limits=1):
        for name, frame, features in (
            ("locked", x, locked),
            ("locked_plus_causal_load", x_load, locked + list(load.columns)),
        ):
            for split_name, fit_mask, target_mask in (("validation", train, val), ("historical_development", refit, test)):
                bundle = fit_residual(engine, f[fit_mask], frame[fit_mask], y[fit_mask], features, make_extratrees())
                pred = predict_residual(engine, bundle, frame[target_mask])
                stats = point_metrics(engine.points(samples, f[target_mask], y[target_mask], pred))
                rows.append({
                    "variant": name, "split": split_name, "mae": stats["mae"], "bias": stats["bias"],
                    "p90_ae": stats["p90_ae"], "n_features": len(features),
                })
                if split_name == "historical_development":
                    curves[name] = stats["by_step"].set_index("step").mae
                    stats["by_step"].to_csv(OUT / f"{name}_by_step.csv", index=False, encoding="utf-8-sig")
                print(f"EXP-10 {name} {split_name}: {stats['mae']:.3f}")
    table = pd.DataFrame(rows)
    table.to_csv(OUT / "task2_load_ablation.csv", index=False, encoding="utf-8-sig")
    load.to_csv(OUT / "causal_load_features.csv", index=False, encoding="utf-8-sig")
    plot_metric_curves(
        OUT / "figures" / "mae_by_step.png", curves, "会话等权 MAE（bpm）",
        "P001 任务 2 | 锁定特征与截至当前负荷",
        "负荷只用预测截点及以前的距离、爬升和步数，不用整场 plan_*。",
    )
    print("EXP-10 done")


if __name__ == "__main__":
    main()
