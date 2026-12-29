"""EXP-17: actual single-block ExtraTrees ablation with three seeds and rolling folds."""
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
from day2_paths import SEEDS, TREE_COUNT, load_modules
from ablation_runner import (
    FOLDS, evaluate_with_baseline, load_fold_features, seed_summary, select_training_columns,
    sport_rows, step_rows, summary, task_samples, variant_frame,
)
from eval_ablation import require_contract, write_pending
from exp_lib import apply_fonts, masks
from feature_blocks import BLOCK_NAMES, load_raw_tables

OUT = Path(__file__).resolve().parent
FIG = OUT / 'figures'
FIG.mkdir(parents=True, exist_ok=True)
BG, INK, GREEN, ORANGE, MUTED, LINE = '#F7F5F0', '#202622', '#1F5A4C', '#C76435', '#737970', '#D5D8D0'
samples_mod, engine = load_modules()
BLOCK_VARIANTS = ('locked', 'A', 'B', 'C', 'D', 'E')


def setup_fonts():
    apply_fonts(engine)
    plt.rcParams.update({
        'figure.facecolor': BG, 'axes.facecolor': BG, 'text.color': INK,
        'axes.labelcolor': INK, 'xtick.color': MUTED, 'ytick.color': MUTED,
        'axes.edgecolor': LINE, 'font.size': 10,
    })


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--train', action='store_true', help='Run the locked 256/256/48 single-block ablation.')
    args = parser.parse_args()
    require_contract()
    if not args.train:
        write_pending(OUT / 'stage_status.json', 'EXP-17', '契约已通过。默认流程不训练；需要单块消融时再加 --train。')
        print('EXP-17 pending: contract passed, training not started.', flush=True)
        return

    setup_fonts()
    minute, daily = load_raw_tables(samples_mod)
    rows, baselines, sports, steps, dropped_rows = [], [], [], [], []
    with threadpool_limits(limits=1):
        for task in (1, 2, 3):
            for fold, dates in FOLDS:
                samples, f, y, x, blocks, locked = task_samples(samples_mod, task, dates)
                new_features, _, minute, daily = load_fold_features(samples_mod, task, f, minute, daily)
                train, val, refit, test = masks(task, f)
                for split, fit_mask, target_mask in (('validation', train, val), ('historical_development', refit, test)):
                    for variant in BLOCK_VARIANTS:
                        if variant == 'locked':
                            columns, dropped = [], []
                        else:
                            columns, dropped = select_training_columns(new_features, fit_mask, (variant,))
                        for item in dropped:
                            dropped_rows.append({'task': task, 'fold': fold, 'split': split, 'variant': variant, **item})
                        frame = variant_frame(x, locked, new_features, columns)
                        for seed in SEEDS:
                            point, stats, pred, baseline, base_rows, named = evaluate_with_baseline(
                                samples, engine, f, frame, y, frame.columns.tolist(), task, seed, fit_mask, target_mask,
                                tree_count=TREE_COUNT[task],
                            )
                            coverage = float(np.isfinite(y[target_mask]).mean())
                            row = summary(
                                task, seed, fold, split, variant, stats, baseline, coverage, named,
                                len(frame.columns), TREE_COUNT[task],
                            )
                            rows.append(row)
                            sports.extend(sport_rows(task, point, seed, fold, split, variant))
                            steps.extend(step_rows(task, point, seed, fold, split, variant))
                            for base in base_rows:
                                baselines.append({'task': task, 'seed': seed, 'fold': fold, 'split': split, 'variant': variant, **base})
                            print(
                                f'EXP-17 task={task} {fold} {split} {variant} seed={seed}: '
                                f'{row["mae"]:.3f} h1={row["h1_mae"]:.3f} trees={TREE_COUNT[task]} cols={len(frame.columns)}',
                                flush=True,
                            )
                            pd.DataFrame(rows).to_csv(OUT / 'stage1_ablation.partial.csv', index=False, encoding='utf-8-sig')
                            del point, pred, stats
                            gc.collect()

    table = pd.DataFrame(rows)
    table.to_csv(OUT / 'stage1_ablation.csv', index=False, encoding='utf-8-sig')
    summary_table = seed_summary(rows)
    summary_table.to_csv(OUT / 'seed_summary.csv', index=False, encoding='utf-8-sig')
    pd.DataFrame(baselines).drop_duplicates(['task', 'fold', 'split', 'baseline']).to_csv(
        OUT / 'baseline_comparison.csv', index=False, encoding='utf-8-sig')
    pd.DataFrame(sports).to_csv(OUT / 'sport_slice.csv', index=False, encoding='utf-8-sig')
    pd.DataFrame(steps).to_csv(OUT / 'step_slice.csv', index=False, encoding='utf-8-sig')
    pd.DataFrame(dropped_rows).drop_duplicates().to_csv(OUT / 'dropped_columns.csv', index=False, encoding='utf-8-sig')

    decisions = []
    for task in (1, 2, 3):
        z = summary_table[summary_table.task.eq(task)]
        val = z[z.fold.eq('F0_original') & z.split.eq('validation')].set_index('variant')
        locked_mae = float(val.loc['locked', 'seed_mean_mae'])
        locked_range = float(val.loc['locked', 'seed_range_mae'])
        locked_h1 = float(val.loc['locked', 'h1_mae'])
        for variant in BLOCK_VARIANTS[1:]:
            delta_val = float(val.loc[variant, 'seed_mean_mae'] - locked_mae)
            delta_h1 = float(val.loc[variant, 'h1_mae'] - locked_h1)
            rolling = z[z.split.eq('historical_development')].set_index(['fold', 'variant'])
            deltas = [float(rolling.loc[(fold, variant), 'seed_mean_mae'] - rolling.loc[(fold, 'locked'), 'seed_mean_mae']) for fold, _ in FOLDS]
            curve_deltas = [float(rolling.loc[(fold, variant), 'seed_mean_delta_vs_historical_curve']) for fold, _ in FOLDS]
            curve_h1 = [float(rolling.loc[(fold, variant), 'seed_mean_delta_h1_vs_historical_curve']) for fold, _ in FOLDS]
            sport_decision = evaluate_sport_steps(sports, steps, task, variant)
            report_only = task == 3
            eligible = bool(
                (not report_only)
                and delta_val <= -0.1
                and abs(delta_val) > locked_range
                and delta_h1 <= 0.1
                and all(delta < 0 for delta in deltas)
                and sport_decision['max_sport_delta'] <= 0.1
                and sport_decision['max_step_delta'] <= 0.1
                and (task != 1 or all(delta < 0 for delta in curve_deltas))
            )
            decisions.append({
                'task': task, 'block': variant, 'block_name': BLOCK_NAMES[variant],
                'validation_delta': delta_val, 'validation_h1_delta': delta_h1,
                'locked_seed_range': locked_range, 'rolling_deltas': '|'.join(f'{v:+.4f}' for v in deltas),
                'all_rolling_improve': all(delta < 0 for delta in deltas),
                'historical_curve_deltas': '|'.join(f'{v:+.4f}' for v in curve_deltas),
                'historical_curve_h1_deltas': '|'.join(f'{v:+.4f}' for v in curve_h1),
                'beats_historical_curve_all_folds': all(delta < 0 for delta in curve_deltas),
                'report_only': report_only,
                **sport_decision, 'eligible_for_greedy': eligible,
            })
    decision_table = pd.DataFrame(decisions)
    decision_table.to_csv(OUT / 'candidate_blocks.csv', index=False, encoding='utf-8-sig')
    for task in (1, 2, 3):
        z = summary_table[summary_table.task.eq(task)]
        fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
        panels = (
            (z[z.fold.eq('F0_original') & z.split.eq('validation')], '原切分验证集'),
            (z[z.split.eq('historical_development')], '三折历史开发平均'),
        )
        for ax, (subset, title) in zip(axes, panels):
            values = []
            for variant in BLOCK_VARIANTS:
                delta = subset[subset.variant.eq(variant)].seed_mean_mae.mean() - subset[subset.variant.eq('locked')].seed_mean_mae.mean()
                values.append(delta)
            colors = [GREEN if value < 0 else ORANGE for value in values]
            ax.bar(BLOCK_VARIANTS, values, color=colors)
            ax.axhline(0, color=INK, linewidth=.8)
            ax.axhline(-.1, color=GREEN, linestyle='--', linewidth=1)
            ax.set(title=f'任务 {task}｜{title}', ylabel='候选−locked ΔMAE（bpm）')
            ax.grid(axis='y', alpha=.25)
        fig.suptitle('EXP-17 单块增量：负值更好')
        fig.tight_layout()
        fig.savefig(FIG / f'task_{task}_single_block_delta.png', dpi=160, facecolor=BG)
        plt.close(fig)

        fig, ax = plt.subplots(figsize=(8.6, 4.4))
        f0 = z[z.fold.eq('F0_original') & z.split.eq('historical_development')]
        ax.plot(BLOCK_VARIANTS, [float(f0[f0.variant.eq(v)].h1_mae.iloc[0]) for v in BLOCK_VARIANTS], marker='o', color=GREEN, label='模型 h=1')
        ax.axhline(float(f0[f0.variant.eq('locked')].persistence_h1_mae.iloc[0]), color=ORANGE, linestyle='--', label='persistence h=1')
        if task == 1:
            ax.axhline(float(f0[f0.variant.eq('locked')].historical_curve_h1_mae.iloc[0]), color='#1872B6', linestyle=':', label='历史开练曲线 h=1')
        ax.set(title=f'EXP-17 任务 {task} 原切分历史开发 h=1', ylabel='会话等权 MAE（bpm）')
        ax.legend(frameon=False)
        ax.grid(alpha=.25)
        fig.tight_layout()
        fig.savefig(FIG / f'task_{task}_h1.png', dpi=160, facecolor=BG)
        plt.close(fig)

    status = {
        'experiment': 'EXP-17', 'status': 'completed', 'trains_models': True,
        'n_fits': len(rows), 'n_seeds': len(SEEDS), 'tree_count': TREE_COUNT,
        'candidate_blocks': decision_table[decision_table.eligible_for_greedy][['task', 'block']].to_dict('records'),
        'task3_report_only': True,
    }
    (OUT / 'stage_status.json').write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding='utf-8')
    partial = OUT / 'stage1_ablation.partial.csv'
    if partial.exists():
        partial.unlink()
    print('EXP-17 done: single-block ablation and candidate decisions saved.', flush=True)


def evaluate_sport_steps(sports, steps, task, variant):
    sport = pd.DataFrame(sports)
    step = pd.DataFrame(steps)
    sport_deltas = []
    for code in sorted(sport.code.unique()):
        candidate = sport[(sport.task == task) & (sport.variant == variant) & (sport.code == code)].mae.mean()
        baseline = sport[(sport.task == task) & (sport.variant == 'locked') & (sport.code == code)].mae.mean()
        if np.isfinite(candidate) and np.isfinite(baseline):
            sport_deltas.append(float(candidate - baseline))
    step_deltas = []
    for horizon in (1, 5, 15, 30):
        candidate = step[(step.task == task) & (step.variant == variant) & (step.step == horizon)].mae.mean()
        baseline = step[(step.task == task) & (step.variant == 'locked') & (step.step == horizon)].mae.mean()
        if np.isfinite(candidate) and np.isfinite(baseline):
            step_deltas.append(float(candidate - baseline))
    return {'max_sport_delta': max(sport_deltas) if sport_deltas else np.nan,
            'max_step_delta': max(step_deltas) if step_deltas else np.nan}


if __name__ == '__main__':
    main()
