"""EXP-20_48: actual 32-combination exploratory search, never used alone to replace X."""
from __future__ import annotations

import argparse
import gc
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from threadpoolctl import threadpool_limits

DAY2 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DAY2 / 'code'))
from day2_paths import load_modules

SEEDS = (0, 1, 42)
TREE_COUNT = {1: 48, 2: 48, 3: 48}
from ablation_runner import (
    FOLDS, evaluate_with_baseline, load_fold_features, seed_summary, select_training_columns,
    summary, task_samples, variant_frame,
)
from eval_ablation import require_contract, write_pending
from exp_lib import apply_fonts, masks
from feature_blocks import load_raw_tables

OUT = Path(__file__).resolve().parent
FIG = OUT / 'figures'
CHECKPOINT = OUT / 'checkpoints'
FIG.mkdir(parents=True, exist_ok=True)
CHECKPOINT.mkdir(parents=True, exist_ok=True)
samples_mod, engine = load_modules()
BLOCKS = ('A', 'B', 'C', 'D', 'E')
VARIANTS = [tuple(group for i, group in enumerate(BLOCKS) if mask & (1 << i)) for mask in range(32)]
GREEN, ORANGE, BLUE, BG = '#1F5A4C', '#C76435', '#1872B6', '#F7F5F0'


def name_of(groups):
    return 'locked' if not groups else '+'.join(groups)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--train', action='store_true', help='Run the exploratory 32-combination search.')
    args = parser.parse_args()
    require_contract()
    if not args.train:
        write_pending(OUT / 'stage_status.json', 'EXP-20_48', '探索性穷举默认不跑。需要时再加 --train。结果不能单独替换 X。')
        print('EXP-20_48 pending: exploratory search not started.', flush=True)
        return

    apply_fonts(engine)
    minute, daily = load_raw_tables(samples_mod)
    rows = []
    with threadpool_limits(limits=1):
        for task in (1, 2, 3):
            fold, dates = FOLDS[0]
            samples, f, y, x, block_groups, locked = task_samples(samples_mod, task, dates)
            new_features, _, minute, daily = load_fold_features(samples_mod, task, f, minute, daily)
            train, val, refit, test = masks(task, f)
            for groups in VARIANTS:
                name = name_of(groups)
                checkpoint = CHECKPOINT / f'validation_task_{task}_{name.replace("+", "_")}.csv'
                if checkpoint.is_file():
                    rows.extend(pd.read_csv(checkpoint).to_dict('records'))
                    print(f'EXP-20_48 resume task={task} {name}', flush=True)
                    continue
                variant_rows = []
                columns, _ = select_training_columns(new_features, train, groups) if groups else ([], [])
                frame = variant_frame(x, locked, new_features, columns)
                for seed in SEEDS:
                    point, stats, pred, baseline, base_rows, named = evaluate_with_baseline(
                        samples, engine, f, frame, y, frame.columns.tolist(), task, seed, train, val,
                        tree_count=TREE_COUNT[task],
                    )
                    variant_rows.append(summary(task, seed, fold, 'validation', name, stats, baseline, float('nan'), named, len(frame.columns), TREE_COUNT[task]))
                    print(f'EXP-20_48 task={task} {name} seed={seed}: {stats["mae"]:.3f} trees={TREE_COUNT[task]}', flush=True)
                    del point, pred
                    gc.collect()
                pd.DataFrame(variant_rows).to_csv(checkpoint, index=False, encoding='utf-8-sig')
                rows.extend(variant_rows)
    validation = seed_summary(rows)
    validation.to_csv(OUT / 'exhaustive_validation.csv', index=False, encoding='utf-8-sig')

    best_rows = []
    rolling_rows = []
    for task in (1, 2, 3):
        z = validation[validation.task.eq(task)].sort_values('seed_mean_mae')
        best_mae = float(z.seed_mean_mae.min())
        pool = z[z.seed_mean_mae <= best_mae + 0.1]
        chosen = min(pool.variant.tolist(), key=lambda name: (0 if name == 'locked' else name.count('+') + 1, name))
        groups = () if chosen == 'locked' else tuple(chosen.split('+'))
        for fold, dates in FOLDS:
            samples, f, y, x, block_groups, locked = task_samples(samples_mod, task, dates)
            new_features, _, minute, daily = load_fold_features(samples_mod, task, f, minute, daily)
            train, val, refit, test = masks(task, f)
            rolling_variants = [('locked', ())]
            if chosen != 'locked':
                rolling_variants.append((chosen, groups))
            for variant, use_groups in rolling_variants:
                checkpoint = CHECKPOINT / f'rolling_task_{task}_{fold}_{variant.replace("+", "_")}.csv'
                if checkpoint.is_file():
                    rolling_rows.extend(pd.read_csv(checkpoint).to_dict('records'))
                    print(f'EXP-20_48 resume rolling task={task} {variant} {fold}', flush=True)
                    continue
                variant_rows = []
                columns, _ = select_training_columns(new_features, refit, use_groups) if use_groups else ([], [])
                frame = variant_frame(x, locked, new_features, columns)
                for seed in SEEDS:
                    point, stats, pred, baseline, base_rows, named = evaluate_with_baseline(
                        samples, engine, f, frame, y, frame.columns.tolist(), task, seed, refit, test,
                        tree_count=TREE_COUNT[task],
                    )
                    variant_rows.append(summary(task, seed, fold, 'historical_development', variant, stats, baseline, float('nan'), named, len(frame.columns), TREE_COUNT[task]))
                    print(f'EXP-20_48 rolling task={task} {variant} {fold} seed={seed}: {stats["mae"]:.3f} trees={TREE_COUNT[task]}', flush=True)
                    del point, pred
                    gc.collect()
                pd.DataFrame(variant_rows).to_csv(checkpoint, index=False, encoding='utf-8-sig')
                rolling_rows.extend(variant_rows)
        best_rows.append({
            'task': task, 'selected_variant': chosen, 'validation_best_mae': best_mae,
            'selection_rule': 'validation MAE; within 0.1 choose fewer blocks',
        })
    rolling = seed_summary(rolling_rows)
    rolling.to_csv(OUT / 'exhaustive_rolling.csv', index=False, encoding='utf-8-sig')
    pd.DataFrame(best_rows).to_csv(OUT / 'exhaustive_development.csv', index=False, encoding='utf-8-sig')

    decisions = []
    for row in best_rows:
        task = row['task']
        chosen = row['selected_variant']
        z = rolling[rolling.task.eq(task)]
        deltas = [
            float(z[z.fold.eq(fold) & z.variant.eq(chosen)].seed_mean_mae.iloc[0] - z[z.fold.eq(fold) & z.variant.eq('locked')].seed_mean_mae.iloc[0])
            for fold, _ in FOLDS
        ]
        curve_ok = True
        if task == 1:
            curve_ok = all(float(z[z.fold.eq(fold) & z.variant.eq(chosen)].seed_mean_delta_vs_historical_curve.iloc[0]) < 0 for fold, _ in FOLDS)
        decisions.append({
            'task': task, 'selected_variant': chosen,
            'rolling_deltas': '|'.join(f'{v:+.4f}' for v in deltas),
            'all_rolling_improve': all(delta < 0 for delta in deltas),
            'beats_historical_curve_all_folds': curve_ok,
            'exploratory': True, 'adopt_for_production': False,
            'report_only': task == 3,
        })
    decision = pd.DataFrame(decisions)
    decision.to_csv(OUT / 'exhaustive_decision.csv', index=False, encoding='utf-8-sig')

    for task in (1, 2, 3):
        z = validation[validation.task.eq(task)].sort_values('seed_mean_mae', ascending=True)
        fig, ax = plt.subplots(figsize=(11, 5))
        colors = [GREEN if v == z.variant.iloc[0] else BLUE for v in z.variant]
        ax.bar(z.variant, z.seed_mean_mae, color=colors)
        ax.axhline(float(z[z.variant.eq('locked')].seed_mean_mae.iloc[0]), color=ORANGE, linestyle='--', label='locked')
        ax.set(title=f'EXP-20_48 任务 {task} 32 组合探索性验证 MAE', ylabel='会话等权 MAE（bpm）')
        ax.tick_params(axis='x', rotation=75, labelsize=7)
        ax.legend(frameon=False)
        ax.grid(axis='y', alpha=.25)
        fig.tight_layout()
        fig.savefig(FIG / f'task_{task}_exhaustive_validation.png', dpi=160, facecolor=BG)
        plt.close(fig)
    (OUT / 'stage_status.json').write_text(json.dumps({
        'experiment': 'EXP-20_48', 'status': 'completed', 'trains_models': True,
        'n_validation_fits': len(rows), 'n_rolling_fits': len(rolling_rows),
        'tree_count': TREE_COUNT, 'exploratory': True, 'production_replacement': False,
        'decision': decisions,
    }, ensure_ascii=False, indent=2), encoding='utf-8')
    print('EXP-20_48 done: all 32 combinations evaluated; exploratory only.', flush=True)


if __name__ == '__main__':
    main()
