"""EXP-17_48: resumable 48-tree single-block ablation with three seeds and rolling folds."""
from __future__ import annotations

import argparse
import gc
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

DAY2 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DAY2 / 'code'))
from day2_paths import load_modules
from ablation_runner import (
    FOLDS, evaluate_with_baseline, load_fold_features, seed_summary, select_training_columns,
    sport_rows, step_rows, summary, task_samples,
)
from exp_lib import apply_fonts, masks
from feature_blocks import load_raw_tables

OUT = Path(__file__).resolve().parent
FIG = OUT / 'figures'
# Versioned checkpoints: the earlier draft reused F0 features on rolling folds.
# Those files are retained for diagnosis but are never consumed by this runner.
CHECKPOINT = OUT / 'checkpoints_asof_v2'
FIG.mkdir(parents=True, exist_ok=True)
CHECKPOINT.mkdir(parents=True, exist_ok=True)
SEEDS = (0, 1, 42)
TREE_COUNT = 48
VARIANTS = ('locked', 'A', 'B', 'C', 'D', 'E')
BG, INK, GREEN, ORANGE = '#F7F5F0', '#202622', '#1F5A4C', '#C76435'
samples_mod, engine = load_modules()


def run_split(task, fold, split, fit_mask, target_mask, samples, f, y, x, locked, new_features):
    tag = f'task_{task}_{fold}_{split}'
    paths = {kind: CHECKPOINT / f'{tag}_{kind}.csv' for kind in ('metrics', 'sports', 'steps', 'baselines')}
    if all(path.is_file() for path in paths.values()):
        return tuple(pd.read_csv(path) for path in paths.values())
    rows, sports, steps, baselines, dropped_rows = [], [], [], [], []
    for variant in VARIANTS:
        if variant == 'locked':
            columns, dropped = [], []
        else:
            columns, dropped = select_training_columns(new_features, fit_mask, (variant,))
        for item in dropped:
            dropped_rows.append({'task': task, 'fold': fold, 'split': split, 'variant': variant, **item})
        frame = x[locked].copy() if not columns else pd.concat([x[locked], new_features[columns]], axis=1)
        for seed in SEEDS:
            point, stats, pred, baseline, base_rows, named_baselines = evaluate_with_baseline(
                samples, engine, f, frame, y, frame.columns.tolist(), task, seed, fit_mask, target_mask,
                tree_count=TREE_COUNT,
            )
            rows.append(summary(task, seed, fold, split, variant, stats, baseline,
                                float(np.isfinite(y[target_mask]).mean()), named_baselines,
                                len(frame.columns), TREE_COUNT))
            sports.extend(sport_rows(task, point, seed, fold, split, variant))
            steps.extend(step_rows(task, point, seed, fold, split, variant))
            for base in base_rows:
                baselines.append({'task': task, 'seed': seed, 'fold': fold, 'split': split, 'variant': variant, **base})
            print(f'EXP-17_48 task={task} {fold} {split} {variant} seed={seed}: {stats["mae"]:.3f}', flush=True)
    pd.DataFrame(dropped_rows).to_csv(CHECKPOINT / f'{tag}_dropped.csv', index=False, encoding='utf-8-sig')
    outputs = (pd.DataFrame(rows), pd.DataFrame(sports), pd.DataFrame(steps), pd.DataFrame(baselines))
    for path, frame in zip(paths.values(), outputs):
        frame.to_csv(path, index=False, encoding='utf-8-sig')
    return outputs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--train', action='store_true', help='Run or resume all 324 fits (108 per task).')
    args = parser.parse_args()
    if not args.train:
        raise SystemExit('EXP-17_48 requires --train for actual results; checkpoints support resume.')
    apply_fonts(engine)
    minute, daily = load_raw_tables(samples_mod)
    rows, sports, steps, baselines = [], [], [], []
    with threadpool_limits(limits=1):
        for task in (1, 2, 3):
            for fold, dates in FOLDS:
                samples, f, y, x, blocks, locked = task_samples(samples_mod, task, dates)
                # Rebuild from raw for every fold: rolling cutoffs change both the
                # available history and the earliest legal minute (split_lo).
                new_features, _, minute, daily = load_fold_features(samples_mod, task, f, minute, daily)
                train, val, refit, test = masks(task, f)
                for split, fit_mask, target_mask in (('validation', train, val), ('historical_development', refit, test)):
                    result = run_split(task, fold, split, fit_mask, target_mask, samples, f, y, x, locked, new_features)
                    rows.append(result[0])
                    sports.append(result[1])
                    steps.append(result[2])
                    baselines.append(result[3])
                    gc.collect()

    table = pd.concat(rows, ignore_index=True)
    sports = pd.concat(sports, ignore_index=True)
    steps = pd.concat(steps, ignore_index=True)
    baselines = pd.concat(baselines, ignore_index=True)
    table.to_csv(OUT / 'stage1_ablation.csv', index=False, encoding='utf-8-sig')
    summary_table = seed_summary(table.to_dict('records'))
    summary_table.to_csv(OUT / 'seed_summary.csv', index=False, encoding='utf-8-sig')
    baselines.drop_duplicates(['task', 'fold', 'split', 'variant', 'baseline']).to_csv(
        OUT / 'baseline_comparison.csv', index=False, encoding='utf-8-sig')
    sports.to_csv(OUT / 'sport_slice.csv', index=False, encoding='utf-8-sig')
    steps.to_csv(OUT / 'step_slice.csv', index=False, encoding='utf-8-sig')
    dropped_files = sorted(CHECKPOINT.glob('*_dropped.csv'))
    dropped = pd.concat([pd.read_csv(path) for path in dropped_files], ignore_index=True) if dropped_files else pd.DataFrame()
    dropped.drop_duplicates().to_csv(OUT / 'dropped_columns.csv', index=False, encoding='utf-8-sig')

    decisions = []
    for task in (1, 2, 3):
        z = summary_table[summary_table.task.eq(task)]
        val = z[z.fold.eq('F0_original') & z.split.eq('validation')].set_index('variant')
        locked_mae = float(val.loc['locked', 'seed_mean_mae'])
        locked_range = float(val.loc['locked', 'seed_range_mae'])
        locked_h1 = float(val.loc['locked', 'h1_mae'])
        for variant in VARIANTS[1:]:
            delta_val = float(val.loc[variant, 'seed_mean_mae'] - locked_mae)
            delta_h1 = float(val.loc[variant, 'h1_mae'] - locked_h1)
            rolling = z[z.split.eq('historical_development')].set_index(['fold', 'variant'])
            deltas = [float(rolling.loc[(fold, variant), 'seed_mean_mae'] - rolling.loc[(fold, 'locked'), 'seed_mean_mae']) for fold, _ in FOLDS]
            curve_deltas = [float(rolling.loc[(fold, variant), 'seed_mean_delta_vs_historical_curve']) for fold, _ in FOLDS]
            sport_deltas = []
            for code in sorted(sports[sports.task.eq(task)].code.unique()):
                candidate = sports[(sports.task == task) & sports.split.eq('historical_development') & (sports.variant == variant) & (sports.code == code)].mae.mean()
                baseline = sports[(sports.task == task) & sports.split.eq('historical_development') & (sports.variant == 'locked') & (sports.code == code)].mae.mean()
                if np.isfinite(candidate) and np.isfinite(baseline):
                    sport_deltas.append(float(candidate - baseline))
            step_deltas = []
            for horizon in (1, 5, 15, 30):
                candidate = steps[(steps.task == task) & steps.split.eq('historical_development') & (steps.variant == variant) & (steps.step == horizon)].mae.mean()
                baseline = steps[(steps.task == task) & steps.split.eq('historical_development') & (steps.variant == 'locked') & (steps.step == horizon)].mae.mean()
                if np.isfinite(candidate) and np.isfinite(baseline):
                    step_deltas.append(float(candidate - baseline))
            max_sport_delta = max(sport_deltas) if sport_deltas else np.nan
            max_step_delta = max(step_deltas) if step_deltas else np.nan
            eligible = bool(
                task != 3 and delta_val <= -0.1 and abs(delta_val) > locked_range
                and delta_h1 <= 0.1 and all(delta < 0 for delta in deltas)
                and (not sport_deltas or max_sport_delta <= 0.1)
                and (not step_deltas or max_step_delta <= 0.1)
                and (task != 1 or all(delta < 0 for delta in curve_deltas))
            )
            decisions.append({
                'task': task, 'block': variant, 'validation_delta': delta_val,
                'validation_h1_delta': delta_h1,
                'locked_seed_range': locked_range, 'rolling_deltas': '|'.join(f'{v:+.4f}' for v in deltas),
                'all_rolling_improve': all(delta < 0 for delta in deltas),
                'historical_curve_deltas': '|'.join(f'{v:+.4f}' for v in curve_deltas),
                'beats_historical_curve_all_folds': all(delta < 0 for delta in curve_deltas),
                'report_only': task == 3,
                'max_sport_delta': max_sport_delta, 'max_step_delta': max_step_delta,
                'eligible_for_greedy': eligible,
            })
    decision_table = pd.DataFrame(decisions)
    decision_table.to_csv(OUT / 'candidate_blocks.csv', index=False, encoding='utf-8-sig')
    for task in (1, 2, 3):
        z = summary_table[summary_table.task.eq(task)]
        fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
        for ax, split, title in zip(axes, ('validation', 'historical_development'), ('验证集', '滚动历史开发')):
            values = [z[(z.split.eq(split)) & (z.variant.eq(variant))].seed_mean_mae.mean() - z[(z.split.eq(split)) & (z.variant.eq('locked'))].seed_mean_mae.mean() for variant in VARIANTS]
            ax.bar(VARIANTS, values, color=[GREEN if value < 0 else ORANGE for value in values])
            ax.axhline(0, color=INK, linewidth=.8)
            ax.axhline(-.1, color=GREEN, linestyle='--', linewidth=1)
            ax.set(title=f'任务 {task}｜{title}', ylabel='候选−locked ΔMAE（bpm）')
            ax.grid(axis='y', alpha=.25)
        fig.suptitle('EXP-17_48 单块增量：负值更好')
        fig.tight_layout()
        fig.savefig(FIG / f'task_{task}_single_block_delta.png', dpi=160)
        plt.close(fig)
    status = {
        'experiment': 'EXP-17_48', 'status': 'completed', 'trains_models': True,
        'n_fits': len(table), 'n_seeds': len(SEEDS), 'tree_count': TREE_COUNT,
        'n_jobs': 1, 'checkpoints': len(list(CHECKPOINT.glob('*.csv'))),
        'candidate_blocks': decision_table[decision_table.eligible_for_greedy][['task', 'block']].to_dict('records'),
        'feature_protocol': 'per-fold raw as-of construction; fit-split coverage and constant filtering',
        'superseded_checkpoints': 'checkpoints/ reused F0 features on rolling folds and is not used',
    }
    (OUT / 'stage_status.json').write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'EXP-17_48 done: {len(table)} fits and candidate decisions saved.', flush=True)


if __name__ == '__main__':
    main()
