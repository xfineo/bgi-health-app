"""EXP-14: grouped ablation plus PCA/PLS compression of locked numeric features."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cross_decomposition import PLSRegression
from sklearn.decomposition import PCA
from threadpoolctl import threadpool_limits

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE / "code"))
from bootstrap import load_modules
from exp_lib import (
    ORIGINAL_DATES, apply_fonts, fit_residual, locked_features, make_extratrees,
    masks, plot_metric_curves, point_metrics, predict_residual, set_dates,
)

OUT = Path(__file__).resolve().parent
samples_mod, engine = load_modules()
apply_fonts(engine)
set_dates(samples_mod, ORIGINAL_DATES)
KEEP = {"anchor", "sport_code"}


def numeric_cols(features):
    return [c for c in features if c not in KEEP]


def impute_scale(train, target, cols):
    med = train[cols].median().fillna(0.0)
    filled_tr = train[cols].fillna(med).fillna(0.0)
    filled_tg = target[cols].fillna(med).fillna(0.0)
    mu, sd = filled_tr.mean(), filled_tr.std().replace(0, 1)
    return (filled_tr - mu) / sd, (filled_tg - mu) / sd, med, mu, sd


def compress(train_x, target_x, features, y_train, method, k):
    cols = numeric_cols(features)
    z_tr, z_tg, *_ = impute_scale(train_x, target_x, cols)
    k = min(k, z_tr.shape[1], max(1, len(train_x) - 1))
    if method == "PCA":
        model = PCA(n_components=k, random_state=42)
        tr = model.fit_transform(z_tr)
        tg = model.transform(z_tg)
    else:
        residual = np.nanmean(y_train - train_x.anchor.to_numpy()[:, None], axis=1)
        ok = np.isfinite(residual)
        model = PLSRegression(n_components=k)
        model.fit(z_tr[ok], residual[ok])
        tr = model.transform(z_tr)
        tg = model.transform(z_tg)
    names = [f"{method.lower()}_{i+1}" for i in range(tr.shape[1])]
    out_tr = pd.DataFrame(tr, columns=names, index=train_x.index)
    out_tg = pd.DataFrame(tg, columns=names, index=target_x.index)
    for col in KEEP:
        if col in train_x:
            out_tr[col] = train_x[col].to_numpy()
            out_tg[col] = target_x[col].to_numpy()
    return out_tr, out_tg, list(out_tr.columns)


def ablation_sets(blocks, task):
    names = ("context", "activity", "daily", "sleep")
    locked_n = {1: 4, 2: 2, 3: 1}[task]
    variants = {"locked": sum(blocks[:locked_n], [])}
    for i in range(locked_n):
        kept = [blocks[j] for j in range(locked_n) if j != i]
        variants[f"drop_{names[i]}"] = sum(kept, []) if kept else blocks[0]
    if locked_n > 1:
        variants["context_only"] = list(blocks[0])
    return variants


def main() -> None:
    rows = []
    samples = samples_mod.Samples()
    with threadpool_limits(limits=1):
        for task in (1, 2, 3):
            f, y, raw = samples.extract(task)
            samples_mod.audit_samples(samples, task, f, y, raw)
            x, blocks = samples.features(task, f)
            train, val, refit, test = masks(task, f)
            curves = {}
            for name, features in ablation_sets(blocks, task).items():
                bundle = fit_residual(engine, f[train], x[train], y[train], features, make_extratrees())
                pred = predict_residual(engine, bundle, x[val])
                stats = point_metrics(engine.points(samples, f[val], y[val], pred))
                rows.append({"task": task, "variant": name, "split": "validation", "mae": stats["mae"],
                             "bias": stats["bias"], "p90_ae": stats["p90_ae"], "n_features": len(features)})
                print(f"EXP-14 task {task} {name} val {stats['mae']:.3f}")
            (OUT / f"task_{task}").mkdir(parents=True, exist_ok=True)
            locked = locked_features(blocks, task)
            for method in ("PCA", "PLS"):
                for k in (2, 4, 8):
                    tr, va, feats = compress(x[train], x[val], locked, y[train], method, k)
                    bundle = fit_residual(engine, f[train], tr, y[train], feats, make_extratrees())
                    pred = predict_residual(engine, bundle, va)
                    stats = point_metrics(engine.points(samples, f[val], y[val], pred))
                    variant = f"{method}_{k}"
                    rows.append({"task": task, "variant": variant, "split": "validation", "mae": stats["mae"],
                                 "bias": stats["bias"], "p90_ae": stats["p90_ae"], "n_features": len(feats)})
                    print(f"EXP-14 task {task} {variant} val {stats['mae']:.3f}")
            val_table = pd.DataFrame([r for r in rows if r["task"] == task])
            best = val_table.loc[val_table.mae.idxmin(), "variant"]
            # Refit locked and the validation winner on train+val, report development metrics.
            for name in dict.fromkeys(["locked", best]):
                if name.startswith(("PCA_", "PLS_")):
                    method, k = name.split("_")
                    tr, te, feats = compress(x[refit], x[test], locked, y[refit], method, int(k))
                    frame_fit, frame_te = tr, te
                else:
                    feats = ablation_sets(blocks, task)[name]
                    frame_fit, frame_te = x[refit], x[test]
                bundle = fit_residual(engine, f[refit], frame_fit, y[refit], feats, make_extratrees())
                pred = predict_residual(engine, bundle, frame_te)
                stats = point_metrics(engine.points(samples, f[test], y[test], pred))
                rows.append({"task": task, "variant": name, "split": "historical_development", "mae": stats["mae"],
                             "bias": stats["bias"], "p90_ae": stats["p90_ae"], "n_features": len(feats)})
                by_step = stats["by_step"].copy()
                by_step.insert(0, "variant", name)
                by_step.insert(0, "task", task)
                by_step.to_csv(
                    OUT / f"task_{task}" / f"{name}_development_mae_by_step.csv",
                    index=False, encoding="utf-8-sig",
                )
                curves[name] = stats["by_step"].set_index("step").mae
            step_frames = []
            for name in dict.fromkeys(["locked", best]):
                path = OUT / f"task_{task}" / f"{name}_development_mae_by_step.csv"
                step_frames.append(pd.read_csv(path))
            pd.concat(step_frames, ignore_index=True).to_csv(
                OUT / f"task_{task}" / "development_mae_by_step.csv",
                index=False, encoding="utf-8-sig",
            )
            plot_metric_curves(
                OUT / f"task_{task}" / "figures" / "mae_by_step.png", curves, "会话等权 MAE（bpm）",
                f"P001 任务 {task} | 锁定特征与验证集最优变体",
                "PCA/PLS 只压缩已构造的数值特征，不能替代 as-of 手工特征定义。",
            )
    pd.DataFrame(rows).to_csv(OUT / "feature_selection_comparison.csv", index=False, encoding="utf-8-sig")
    print("EXP-14 done")


if __name__ == "__main__":
    main()
