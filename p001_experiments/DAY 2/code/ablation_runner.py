"""Shared controlled ExtraTrees evaluation for DAY 2 block experiments."""
from __future__ import annotations

import numpy as np
import pandas as pd

from day2_paths import MIN_TRAIN_COVERAGE, NEAR_ZERO_SHARE, TREE_COUNT
from exp_lib import (
    ORIGINAL_DATES, baseline_suite, fit_residual, locked_features, make_extratrees, masks,
    point_metrics, predict_residual, set_dates,
)
from feature_blocks import build_feature_blocks, load_raw_tables

FOLDS = (
    ('F0_original', ('2022-11-14', '2025-09-03', '2026-04-10', '2026-11-16')),
    ('F1_back_6m', ('2022-11-14', '2025-03-03', '2025-10-10', '2026-11-16')),
    ('F2_back_12m', ('2022-11-14', '2024-09-03', '2025-04-10', '2026-11-16')),
)


def task_samples(samples_mod, task, dates):
    set_dates(samples_mod, dates)
    samples = samples_mod.Samples()
    f, y, raw = samples.extract(task)
    if tuple(dates) == tuple(ORIGINAL_DATES):
        samples_mod.audit_samples(samples, task, f, y, raw)
    else:
        # The static coverage report only belongs to ORIGINAL_DATES. Rolling folds
        # are checked by their own fold manifests rather than that frozen report.
        assert len(f) and f.split.isin([0, 1, 2]).all()
    x, blocks = samples.features(task, f)
    return samples, f, y, x, blocks, locked_features(blocks, task)


def load_fold_features(samples_mod, task, f, minute=None, daily=None):
    if minute is None or daily is None:
        minute, daily = load_raw_tables(samples_mod)
    features, diagnostic = build_feature_blocks(samples_mod, task, f, minute, daily)
    if not features.index.equals(f.index):
        raise AssertionError('new A–E features are not aligned to the current fold windows')
    return features, diagnostic, minute, daily


def select_training_columns(features, fit_mask, blocks):
    """Drop empty, constant, and near-zero columns using only the fit split."""
    keep = []
    dropped = []
    subset = features.loc[fit_mask]
    for block in blocks:
        cols = [c for c in features.columns if c.startswith(f'{block}_')]
        for col in cols:
            series = pd.to_numeric(subset[col], errors='coerce')
            coverage = float(series.notna().mean()) if len(series) else 0.0
            finite = series.dropna()
            nunique = int(finite.nunique()) if len(finite) else 0
            nonzero = float((finite != 0).mean()) if len(finite) else 0.0
            reason = None
            if coverage < MIN_TRAIN_COVERAGE:
                reason = 'low_coverage'
            elif nunique <= 1:
                reason = 'constant_on_fit'
            elif block == 'E' and nonzero < NEAR_ZERO_SHARE:
                reason = 'near_zero_flag'
            if reason:
                dropped.append({
                    'block': block, 'feature': col, 'reason': reason,
                    'fit_coverage': coverage, 'fit_nonzero_share': nonzero, 'fit_nunique': nunique,
                })
            else:
                keep.append(col)
    return keep, dropped


def variant_frame(x, locked, new_features, columns):
    if not columns:
        return x[locked].copy()
    return pd.concat([x[locked], new_features[columns]], axis=1)


def evaluate(samples, engine, f, x, y, features, task, seed, fit_mask, target_mask, tree_count=None):
    trees = TREE_COUNT[task] if tree_count is None else int(tree_count)
    estimator = make_extratrees(trees, seed)
    bundle = fit_residual(engine, f[fit_mask], x[fit_mask], y[fit_mask], features, estimator)
    pred = predict_residual(engine, bundle, x[target_mask])
    point = engine.points(samples, f[target_mask], y[target_mask], pred)
    return point, point_metrics(point), pred


def evaluate_with_baseline(samples, engine, f, x, y, features, task, seed, fit_mask, target_mask, tree_count=None):
    point, stats, pred = evaluate(samples, engine, f, x, y, features, task, seed, fit_mask, target_mask, tree_count)
    suite = baseline_suite(f, y, x, fit_mask, target_mask)
    baseline_rows = []
    for name, bpred in suite.items():
        bpoint = engine.points(samples, f[target_mask], y[target_mask], bpred)
        bstats = point_metrics(bpoint)
        baseline_rows.append({
            'baseline': name, 'mae': bstats['mae'], 'bias': bstats['bias'], 'p90_ae': bstats['p90_ae'],
            'h1_mae': float(bstats['by_step'].set_index('step').mae.loc[1]),
        })
    strongest = min(baseline_rows, key=lambda row: row['mae'])
    named = {row['baseline']: row for row in baseline_rows}
    return point, stats, pred, strongest, baseline_rows, named


def horizon_values(stats):
    by_step = stats['by_step'].set_index('step').mae
    return {
        'h1_mae': float(by_step.loc[1]),
        'h1_5_mae': float(by_step.loc[1:5].mean()),
        'h6_15_mae': float(by_step.loc[6:15].mean()),
        'h16_30_mae': float(by_step.loc[16:30].mean()),
    }


def sport_rows(task, point, seed, fold, split, variant):
    z = point[point.practical_mask & point.group.eq('running')].copy()
    z['ae'] = (z.model - z.actual).abs()
    z['signed'] = z.model - z.actual
    rows = []
    for code, group in z.groupby('code'):
        per_step = group.groupby(['sid', 'step'])[['ae', 'signed']].mean()
        by_step = per_step.groupby('step').mean()
        rows.append({
            'task': task, 'seed': seed, 'fold': fold, 'split': split, 'variant': variant,
            'code': int(code), 'mae': float(by_step.ae.mean()),
            'bias': float(by_step.signed.mean()), 'sessions': int(group.sid.nunique()),
        })
    return rows


def step_rows(task, point, seed, fold, split, variant):
    z = point[point.practical_mask & point.group.eq('running')].copy()
    z['ae'] = (z.model - z.actual).abs()
    z['signed'] = z.model - z.actual
    per_step = z.groupby(['sid', 'step'])[['ae', 'signed']].mean().groupby('step').mean()
    return [{
        'task': task, 'seed': seed, 'fold': fold, 'split': split, 'variant': variant,
        'step': int(step), 'mae': float(row.ae), 'bias': float(row.signed),
        'sessions': int(z[z.step.eq(step)].sid.nunique()),
    } for step, row in per_step.iterrows()]


def summary(task, seed, fold, split, variant, stats, baseline, coverage, named_baselines, n_features, tree_count):
    hist = named_baselines.get('historical_curve', {})
    persist = named_baselines.get('persistence', {})
    horizons = horizon_values(stats)
    return {
        'task': task, 'seed': seed, 'fold': fold, 'split': split, 'variant': variant,
        'mae': stats['mae'], 'bias': stats['bias'], 'p50_ae': stats['p50_ae'], 'p90_ae': stats['p90_ae'],
        'sessions': stats['sessions'], 'coverage': coverage, 'n_features': n_features, 'tree_count': tree_count,
        'baseline': baseline['baseline'], 'baseline_mae': baseline['mae'],
        'delta_vs_baseline': stats['mae'] - baseline['mae'],
        'historical_curve_mae': hist.get('mae', np.nan),
        'delta_vs_historical_curve': stats['mae'] - hist.get('mae', np.nan),
        'historical_curve_h1_mae': hist.get('h1_mae', np.nan),
        'persistence_mae': persist.get('mae', np.nan),
        'persistence_h1_mae': persist.get('h1_mae', np.nan),
        'delta_h1_vs_historical_curve': horizons['h1_mae'] - hist.get('h1_mae', np.nan),
        **horizons,
    }


def seed_summary(rows):
    table = pd.DataFrame(rows)
    group = table.groupby(['task', 'variant', 'fold', 'split'], sort=True)
    out = group.agg(
        seed_mean_mae=('mae', 'mean'), seed_std_mae=('mae', 'std'), seed_range_mae=('mae', lambda s: float(s.max() - s.min())),
        seed_mean_bias=('bias', 'mean'), seed_mean_p50=('p50_ae', 'mean'), seed_mean_p90=('p90_ae', 'mean'),
        seed_mean_delta_vs_baseline=('delta_vs_baseline', 'mean'),
        seed_mean_delta_vs_historical_curve=('delta_vs_historical_curve', 'mean'),
        sessions=('sessions', 'max'), coverage=('coverage', 'mean'), n_features=('n_features', 'max'),
        tree_count=('tree_count', 'max'),
        h1_mae=('h1_mae', 'mean'), h1_5_mae=('h1_5_mae', 'mean'),
        h6_15_mae=('h6_15_mae', 'mean'), h16_30_mae=('h16_30_mae', 'mean'),
        historical_curve_mae=('historical_curve_mae', 'mean'),
        historical_curve_h1_mae=('historical_curve_h1_mae', 'mean'),
        persistence_mae=('persistence_mae', 'mean'), persistence_h1_mae=('persistence_h1_mae', 'mean'),
        seed_mean_delta_h1_vs_historical_curve=('delta_h1_vs_historical_curve', 'mean'),
        baseline=('baseline', 'first'), baseline_mae=('baseline_mae', 'mean'), n_seeds=('seed', 'nunique'),
    ).reset_index()
    return out
