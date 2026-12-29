"""EXP-21A: task-2 MLP baselines with identical splits, labels and session weights.

No deep framework is required. Each horizon is fitted separately so missing labels
remain missing. The sequence variant uses only minutes <= prediction cutoff.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

DAY1 = Path(__file__).resolve().parents[2] / 'DAY 1'
sys.path.insert(0, str(DAY1 / 'code'))
from bootstrap import load_modules
from exp_lib import (
    ORIGINAL_DATES, apply_fonts, baseline_suite, fit_residual, locked_features,
    make_extratrees, masks, point_metrics, predict_residual, set_dates,
)

OUT = Path(__file__).resolve().parent
FIG = OUT / 'figures'
FIG.mkdir(parents=True, exist_ok=True)
SEED = 42
H = 30
MAX_ITER = 80
BG, INK, GREEN, ORANGE, MUTED, LINE = '#F7F5F0', '#202622', '#1F5A4C', '#C76435', '#737970', '#D5D8D0'
samples_mod, engine = load_modules()
apply_fonts(engine)


def session_weights(f, y):
    windows = f.groupby('sid').sid.transform('size').to_numpy()
    return 1 / (windows * np.isfinite(y).sum(1))


def sequence_features(samples, f):
    """Return 30×6 cutoff-safe channels: HR delta, steps, target-code, three masks."""
    output = np.zeros((len(f), H, 6), dtype=float)
    minutes = samples.m
    for row_index, row in enumerate(f.itertuples()):
        grid = np.arange(row.c - (H - 1), row.c + 1)
        indices = np.searchsorted(minutes, grid)
        indices = np.clip(indices, 0, len(minutes) - 1)
        present = (minutes[indices] == grid) & (grid >= row.start) & (grid <= row.c)
        hr = samples.hr[indices]
        steps = samples.steps[indices]
        code = samples.code[indices]
        valid_hr = present & np.isfinite(hr)
        valid_steps = present & np.isfinite(steps)
        valid_code = present & np.isfinite(code)
        output[row_index, :, 0] = np.where(valid_hr, hr - row.anchor, 0.0)
        output[row_index, :, 1] = np.where(valid_steps, np.log1p(np.maximum(steps, 0)), 0.0)
        output[row_index, :, 2] = np.where(valid_code, (code == row.code).astype(float), 0.0)
        output[row_index, :, 3] = (~valid_hr).astype(float)
        output[row_index, :, 4] = (~valid_steps).astype(float)
        output[row_index, :, 5] = (~present).astype(float)
    return output.reshape(len(f), -1)


def fit_mlp(train_x, train_y, train_anchor, train_f, target_x, target_anchor, variant):
    """Fit one MLP per horizon and return target windows × 30 predictions."""
    weights = session_weights(train_f, train_y)
    predictions = np.empty((len(target_x), H), dtype=float)
    if variant == 'sequence':
        scaler = StandardScaler()
        train_x = scaler.fit_transform(train_x)
        target_x = scaler.transform(target_x)
    for horizon in range(H):
        target = train_y[:, horizon] - train_anchor[:, 0]
        valid = np.isfinite(target)
        if not valid.any():
            predictions[:, horizon] = target_anchor[:, 0]
            continue
        model = MLPRegressor(
            hidden_layer_sizes=(32, 16), activation='relu', solver='adam', alpha=0.001,
            batch_size=256, learning_rate_init=0.001, max_iter=MAX_ITER,
            early_stopping=False, random_state=SEED,
        )
        model.fit(train_x[valid], target[valid], sample_weight=weights[valid])
        predictions[:, horizon] = target_anchor[:, 0] + model.predict(target_x)
    return np.clip(predictions, 30, 220)


def tabular_design(samples, f_train, x_train, f_target, x_target, features, horizon):
    transform = engine.fit_transform_spec(x_train, features)
    bundle = {'family': 'Ridge', 'transform': transform}
    train_rows = np.arange(len(x_train))
    target_rows = np.arange(len(x_target))
    return (
        engine.design(bundle, x_train, train_rows, np.full(len(x_train), horizon)),
        engine.design(bundle, x_target, target_rows, np.full(len(x_target), horizon)),
    )


def main():
    set_dates(samples_mod, ORIGINAL_DATES)
    samples = samples_mod.Samples()
    f, y, raw = samples.extract(2)
    samples_mod.audit_samples(samples, 2, f, y, raw)
    x, blocks = samples.features(2, f)
    features = locked_features(blocks, 2)
    train, val, refit, test = masks(2, f)
    audit = {
        'task': 2, 'seed': SEED, 'windows_total': int(len(f)),
        'validation_windows': int(val.sum()), 'development_windows': int(test.sum()),
        'development_sessions': int(f[test].sid.nunique()),
        'expected_development_windows': 614,
        'development_windows_match': bool(test.sum() == 614),
        'sequence_shape': [len(f), H, 6],
        'sequence_rule': 'grid c-29..c; only current-session minutes <= c; missing minutes have explicit masks',
        'label_rule': 'one MLP per horizon; missing labels are not imputed',
        'weight_rule': 'same session/window and valid-label-count normalization as ExtraTrees',
        'mlp': {'hidden_layer_sizes': [32, 16], 'alpha': 0.001, 'max_iter': MAX_ITER,
                'early_stopping': False, 'framework': 'sklearn MLPRegressor'},
        'baseline': {'family': 'ExtraTrees', 'n_estimators': 256, 'max_depth': 13,
                     'min_samples_leaf': 12, 'max_features': 0.8, 'seed': SEED},
    }
    (OUT / 'neural_adapter_audit.json').write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding='utf-8')
    assert audit['development_windows_match']

    sequence = sequence_features(samples, f)
    rows = []
    for split_name, fit_mask, target_mask in (('validation', train, val), ('historical_development', refit, test)):
        f_fit, y_fit, x_fit = f[fit_mask], y[fit_mask], x[fit_mask]
        f_target, y_target, x_target = f[target_mask], y[target_mask], x[target_mask]
        anchor_fit = f_fit.anchor.to_numpy()[:, None]
        anchor_target = f_target.anchor.to_numpy()[:, None]
        for variant in ('ExtraTrees', 'MLP_tabular', 'MLP_sequence'):
            started = time.time()
            if variant == 'ExtraTrees':
                estimator = make_extratrees(256, SEED)
                bundle = fit_residual(engine, f_fit, x_fit, y_fit, features, estimator)
                pred = predict_residual(engine, bundle, x_target)
            elif variant == 'MLP_sequence':
                pred = fit_mlp(
                    sequence[fit_mask], y_fit, anchor_fit, f_fit,
                    sequence[target_mask], anchor_target, variant,
                )
            else:
                pred = np.empty((len(f_target), H))
                for horizon in range(H):
                    design_fit, design_target = tabular_design(
                        samples, f_fit, x_fit, f_target, x_target, features, horizon,
                    )
                    target = y_fit[:, horizon] - anchor_fit[:, 0]
                    valid = np.isfinite(target)
                    model = MLPRegressor(
                        hidden_layer_sizes=(32, 16), activation='relu', solver='adam', alpha=0.001,
                        batch_size=256, learning_rate_init=0.001, max_iter=MAX_ITER,
                        early_stopping=False, random_state=SEED,
                    )
                    weights = session_weights(f_fit, y_fit)
                    model.fit(design_fit[valid], target[valid], sample_weight=weights[valid])
                    pred[:, horizon] = anchor_target[:, 0] + model.predict(design_target)
                pred = np.clip(pred, 30, 220)
            point = engine.points(samples, f_target, y_target, pred)
            stats = point_metrics(point)
            rows.append({
                'variant': variant, 'split': split_name, 'mae': stats['mae'],
                'bias': stats['bias'], 'p90_ae': stats['p90_ae'],
                'sessions': stats['sessions'], 'seconds': round(time.time() - started, 2),
            })
            print(f'EXP-21A {split_name} {variant}: MAE={stats["mae"]:.3f}', flush=True)

    table = pd.DataFrame(rows)
    table.to_csv(OUT / 'mlp_comparison.csv', index=False, encoding='utf-8-sig')
    for split_name in ('validation', 'historical_development'):
        z = table[table.split.eq(split_name)].set_index('variant').loc[['ExtraTrees', 'MLP_tabular', 'MLP_sequence']]
        fig, ax = plt.subplots(figsize=(8.2, 4.8))
        ax.bar(z.index, z.mae, color=[GREEN, ORANGE, '#1872B6'])
        ax.set(title=f'EXP-21A｜任务 2 {split_name} MLP 对照', ylabel='会话等权 MAE（bpm）')
        ax.grid(axis='y', alpha=.25)
        for i, value in enumerate(z.mae):
            ax.text(i, value + .02, f'{value:.3f}', ha='center', fontsize=10)
        fig.tight_layout()
        fig.savefig(FIG / f'{split_name}_mlp_comparison.png', dpi=160)
        plt.close(fig)
    print('EXP-21A done', flush=True)


if __name__ == '__main__':
    with threadpool_limits(limits=1):
        main()
