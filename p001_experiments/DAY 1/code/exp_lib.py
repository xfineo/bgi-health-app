"""Shared helpers for P001 follow-up experiments."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor
from sklearn.linear_model import Ridge

LOCKED_LEVEL = {1: 3, 2: 1, 3: 0}
ORIGINAL_DATES = ("2022-11-14", "2025-09-03", "2026-04-10", "2026-11-16")
SEED = 42
SEGMENTS = ((1, 5), (6, 10), (11, 15), (16, 20), (21, 30))


def set_dates(samples_mod, dates):
    samples_mod.DATES = tuple(dates)
    samples_mod.EDGES = np.array(
        [int(pd.Timestamp(d, tz="Asia/Shanghai").timestamp()) // 60 for d in dates]
    )


def masks(task, f):
    train = f.split.eq(0)
    val = f.split.eq(1)
    refit = f.split.lt(2)
    test = f.split.eq(2)
    if task == 3:
        train &= f.train_ok
        refit &= f.train_ok
        val &= f.test_ok
        test &= f.test_ok
    return train, val, refit, test


def locked_features(blocks, task):
    return sum(blocks[: LOCKED_LEVEL[task] + 1], [])


def make_extratrees(n_estimators=48, seed=SEED):
    return ExtraTreesRegressor(
        n_estimators=n_estimators, max_depth=13, min_samples_leaf=12, max_features=0.8,
        n_jobs=2, random_state=seed,
    )


def fit_residual(engine, f, x, y, features, estimator, family="ExtraTrees"):
    rows, steps = np.where(np.isfinite(y))
    windows = f.groupby("sid").sid.transform("size").to_numpy()
    weights = 1 / (windows[rows] * np.isfinite(y).sum(1)[rows])
    bundle = {
        "family": "Ridge" if family == "Ridge" else "ExtraTrees",
        "model_name": family,
        "features": features,
        "transform": engine.fit_transform_spec(x, features),
        "estimator": estimator,
        "fit_sessions": int(f.sid.nunique()),
        "fit_windows": int(len(f)),
        "fit_labeled_points": int(len(rows)),
    }
    estimator.fit(
        engine.design(bundle, x, rows, steps),
        y[rows, steps] - f.anchor.to_numpy()[rows],
        sample_weight=weights,
    )
    if family == "ExtraTrees":
        estimator.set_params(n_jobs=1)
    return bundle


def predict_residual(engine, bundle, x):
    rows = np.repeat(np.arange(len(x)), 30)
    steps = np.tile(engine.H, len(x))
    residual = bundle["estimator"].predict(engine.design(bundle, x, rows, steps)).reshape(-1, 30)
    return residual + x.anchor.to_numpy()[:, None]


def practical_mae(engine, f, y, pred):
    return float(engine.score(f, y, pred).model.mean())


def point_metrics(point, pred_col="model"):
    z = point[point.practical_mask & point.group.eq("running")].copy()
    z["signed"] = z[pred_col] - z.actual
    z["ae"] = z.signed.abs()
    session_step = z.groupby(["sid", "step"])[["signed", "ae"]].mean()
    by_step = session_step.groupby("step").agg(
        mae=("ae", "mean"),
        bias=("signed", "mean"),
        p50_ae=("ae", "median"),
        p90_ae=("ae", lambda s: float(s.quantile(0.9))),
        sessions=("ae", "size"),
    )
    session = session_step.groupby("sid").mean()
    return {
        "mae": float(by_step.mae.mean()),
        "bias": float(by_step.bias.mean()),
        "p50_ae": float(by_step.p50_ae.mean()),
        "p90_ae": float(by_step.p90_ae.mean()),
        "session_mae_p90": float(session.ae.quantile(0.9)),
        "sessions": int(session.shape[0]),
        "by_step": by_step.reset_index(),
        "by_session": session.reset_index(),
    }


def horizon_median(values):
    out = np.full(30, np.nan)
    for h in range(30):
        v = values[:, h]
        v = v[np.isfinite(v)]
        if len(v):
            out[h] = np.median(v)
    return out


def fill_horizon(curve):
    curve = np.asarray(curve, dtype=float).copy()
    if np.isfinite(curve).any():
        idx = np.arange(30)
        good = np.isfinite(curve)
        curve[~good] = np.interp(idx[~good], idx[good], curve[good])
    return curve


def baseline_suite(f, y, x, fit_mask, target_mask):
    fit_f = f.loc[fit_mask].reset_index(drop=True)
    fit_y = y[np.asarray(fit_mask)]
    tgt_f = f.loc[target_mask].reset_index(drop=True)
    tgt_x = x.loc[target_mask].reset_index(drop=True)
    anchor = tgt_f.anchor.to_numpy()[:, None]
    fit_anchor = fit_f.anchor.to_numpy()[:, None]
    residual = fit_y - fit_anchor
    global_resid = fill_horizon(horizon_median(residual))
    global_curve = fill_horizon(horizon_median(fit_y))
    preds = {
        "persistence": np.repeat(anchor, 30, axis=1),
        "historical_median": anchor + global_resid[None, :],
        "historical_curve": np.repeat(global_curve[None, :], len(tgt_f), axis=0),
    }
    recent = np.empty((len(tgt_f), 30), dtype=float)
    fit_start = fit_f.groupby("sid").start.min()
    for i, row in tgt_f.iterrows():
        prev = fit_start[fit_start < row.start].sort_values()
        use = list(prev.index[-5:]) if len(prev) >= 3 else list(fit_start.index)
        parts_r, parts_y = [], []
        for sid in use:
            m = fit_f.sid.eq(sid).to_numpy()
            parts_r.append(residual[m])
            parts_y.append(fit_y[m])
        if parts_r:
            recent[i] = anchor[i] + fill_horizon(horizon_median(np.concatenate(parts_r, axis=0)))
        else:
            recent[i] = anchor[i] + global_resid
    preds["recent5_median"] = recent
    slope = tgt_x["hr_slope_15m"].to_numpy(float) if "hr_slope_15m" in tgt_x else np.zeros(len(tgt_x))
    slope = np.clip(np.nan_to_num(slope, nan=0.0), -3, 3)
    h = np.arange(1, 31)[None, :]
    trend = anchor + slope[:, None] * h * np.exp(-h / 15.0)
    preds["damped_trend"] = np.clip(trend, 30, 220)
    return preds


def session_win_rate(point_a, point_b):
    a = point_metrics(point_a)["by_session"].set_index("sid").ae
    b = point_metrics(point_b)["by_session"].set_index("sid").ae
    both = a.index.intersection(b.index)
    delta = a.loc[both] - b.loc[both]
    return {
        "sessions": int(len(both)),
        "wins": int((delta < 0).sum()),
        "losses": int((delta > 0).sum()),
        "ties": int((delta == 0).sum()),
        "median_delta": float(delta.median()) if len(delta) else np.nan,
    }


def bootstrap_delta(point_a, point_b, n_boot=2000, seed=42):
    a = point_metrics(point_a)["by_session"].set_index("sid").ae
    b = point_metrics(point_b)["by_session"].set_index("sid").ae
    both = np.array(sorted(a.index.intersection(b.index)))
    if len(both) < 5:
        return [np.nan, np.nan, np.nan]
    delta = (a.loc[both] - b.loc[both]).to_numpy()
    rng = np.random.default_rng(seed)
    boots = [float(delta[rng.integers(0, len(delta), len(delta))].mean()) for _ in range(n_boot)]
    return [float(x) for x in np.quantile(boots, [0.025, 0.5, 0.975])]


def write_json(path: Path, obj) -> None:
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def apply_fonts(engine) -> None:
    plt.rcParams["font.sans-serif"] = engine.plt.rcParams["font.sans-serif"]
    plt.rcParams["axes.unicode_minus"] = False


def plot_metric_curves(path: Path, curves: dict, ylabel: str, title: str, note: str) -> None:
    fig, ax = plt.subplots(figsize=(8.2, 5.0))
    for name, series in curves.items():
        ax.plot(series.index, series.values, label=name, linewidth=1.8)
    ax.set(title=title, xlabel="预测步长（分钟）", ylabel=ylabel, xlim=(1, 30),
           xticks=[1, 5, 10, 15, 20, 25, 30])
    ax.grid(alpha=0.25)
    ax.legend(frameon=False, ncol=2, fontsize=9)
    fig.text(0.5, 0.02, note, ha="center", fontsize=9)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def plot_session_mae(path: Path, session_mae: pd.Series, title: str) -> None:
    fig, ax = plt.subplots(figsize=(7.4, 4.6))
    ax.hist(session_mae.to_numpy(), bins=min(12, max(5, len(session_mae) // 2)), color="#1872b6", alpha=0.85)
    ax.axvline(float(session_mae.mean()), color="#c76920", linewidth=1.8, label="会话均值")
    ax.set(title=title, xlabel="单场会话 MAE（bpm）", ylabel="场次数")
    ax.grid(alpha=0.25)
    ax.legend(frameon=False)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160)
    plt.close(fig)
