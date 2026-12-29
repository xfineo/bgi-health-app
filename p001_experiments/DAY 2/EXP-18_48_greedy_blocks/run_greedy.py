"""EXP-18_48: greedy combinations only after EXP-17 identifies passing blocks."""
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
FIG.mkdir(parents=True, exist_ok=True)
samples_mod, engine = load_modules()
GREEN, ORANGE, INK, BG = '#1F5A4C', '#C76435', '#202622', '#F7F5F0'


def skip_no_candidates(reason):
    status = {'experiment': 'EXP-18_48', 'status': 'completed', 'trains_models': False, 'reason': reason}
    (OUT / 'stage_status.json').write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding='utf-8')
    pd.DataFrame([{'task': 0, 'step': 0, 'blocks': 'locked', 'decision': 'no_greedy_candidates'}]).to_csv(
        OUT / 'greedy_path.csv', index=False, encoding='utf-8-sig')
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.text(.5, .5, '没有单块过线，贪心组合不启动', ha='center', va='center', fontsize=16)
    ax.axis('off')
    fig.tight_layout()
    fig.savefig(FIG / 'no_greedy_candidates.png', dpi=160, facecolor=BG)
    plt.close(fig)
    print('EXP-18_48 completed: no eligible blocks, greedy skipped.', flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--train', action='store_true')
    args = parser.parse_args()
    require_contract()
    apply_fonts(engine)
    candidate_path = OUT.parent / 'EXP-17_48_single_block_ablation' / 'candidate_blocks.csv'
    if not candidate_path.is_file():
        write_pending(OUT / 'stage_status.json', 'EXP-18_48', '等待 EXP-17 候选表。')
        print('EXP-18_48 pending: EXP-17 candidates missing.', flush=True)
        return
    candidates = pd.read_csv(candidate_path)
    candidates = candidates[candidates.eligible_for_greedy.eq(True) & ~candidates.task.eq(3)]
    if candidates.empty:
        skip_no_candidates('EXP-17_48 没有单块通过验证、种子极差、滚动一致性和任务 1 历史曲线门槛，因此不进入组合。')
        return
    if not args.train:
        write_pending(OUT / 'stage_status.json', 'EXP-18_48', '已有过线块。默认流程不训练；需要贪心组合时再加 --train。')
        print('EXP-18_48 pending: eligible blocks exist, training not started.', flush=True)
        return

    minute, daily = load_raw_tables(samples_mod)
    rows = []
    with threadpool_limits(limits=1):
        for task in sorted(candidates.task.unique()):
            ordered = candidates[candidates.task.eq(task)].sort_values('validation_delta').block.tolist()
            variants = [('locked', ())] + [('+'.join(ordered[:step]), tuple(ordered[:step])) for step in range(1, min(3, len(ordered)) + 1)]
            for fold, dates in FOLDS:
                samples, f, y, x, block_groups, locked = task_samples(samples_mod, int(task), dates)
                new_features, _, minute, daily = load_fold_features(samples_mod, int(task), f, minute, daily)
                train, val, refit, test = masks(int(task), f)
                for split, fit_mask, target_mask in (('validation', train, val), ('historical_development', refit, test)):
                    for name, blocks in variants:
                        columns, _ = select_training_columns(new_features, fit_mask, blocks) if blocks else ([], [])
                        frame = variant_frame(x, locked, new_features, columns)
                        for seed in SEEDS:
                            point, stats, pred, baseline, base_rows, named = evaluate_with_baseline(
                                samples, engine, f, frame, y, frame.columns.tolist(), int(task), seed, fit_mask, target_mask,
                                tree_count=TREE_COUNT[int(task)],
                            )
                            rows.append(summary(int(task), seed, fold, split, name, stats, baseline, float('nan'), named, len(frame.columns), TREE_COUNT[int(task)]))
                            print(f'EXP-18_48 task={task} blocks={name} {fold} {split} seed={seed}: {stats["mae"]:.3f}', flush=True)
                            del point, pred
                            gc.collect()
    table = pd.DataFrame(rows)
    table.to_csv(OUT / 'greedy_path.csv', index=False, encoding='utf-8-sig')
    summary_table = seed_summary(rows)
    summary_table.to_csv(OUT / 'greedy_summary.csv', index=False, encoding='utf-8-sig')
    decisions = []
    for task in sorted(candidates.task.unique()):
        z = summary_table[summary_table.task.eq(task)]
        best = z[z.fold.eq('F0_original') & z.split.eq('validation')].sort_values('seed_mean_mae').iloc[0]
        rolling = z[z.split.eq('historical_development') & z.variant.eq(best.variant)]
        locked_roll = z[z.split.eq('historical_development') & z.variant.eq('locked')]
        deltas = [
            float(rolling[rolling.fold.eq(fold)].seed_mean_mae.iloc[0] - locked_roll[locked_roll.fold.eq(fold)].seed_mean_mae.iloc[0])
            for fold, _ in FOLDS
        ]
        curve_ok = True
        if int(task) == 1:
            curve_ok = all(float(rolling[rolling.fold.eq(fold)].seed_mean_delta_vs_historical_curve.iloc[0]) < 0 for fold, _ in FOLDS)
        decisions.append({
            'task': int(task), 'blocks': best.variant, 'validation_mae': best.seed_mean_mae,
            'rolling_deltas': '|'.join(f'{v:+.4f}' for v in deltas),
            'all_rolling_improve': all(delta < 0 for delta in deltas),
            'beats_historical_curve_all_folds': curve_ok,
            'adopt': bool(all(delta < -0.1 for delta in deltas) and curve_ok and best.variant != 'locked'),
        })
    decision = pd.DataFrame(decisions)
    decision.to_csv(OUT / 'greedy_decision.csv', index=False, encoding='utf-8-sig')
    for task in sorted(candidates.task.unique()):
        z = summary_table[summary_table.task.eq(task) & summary_table.fold.eq('F0_original') & summary_table.split.eq('validation')]
        order = z.sort_values('seed_mean_mae').variant.tolist()
        values = [float(z[z.variant.eq(variant)].seed_mean_mae.iloc[0]) for variant in order]
        fig, ax = plt.subplots(figsize=(8.5, 4.5))
        ax.plot(order, values, marker='o', color=GREEN)
        ax.axhline(float(z[z.variant.eq('locked')].seed_mean_mae.iloc[0]), color=ORANGE, linestyle='--', label='locked')
        ax.set(title=f'EXP-18_48 任务 {task} 贪心组合验证 MAE', ylabel='会话等权 MAE（bpm）')
        ax.legend(frameon=False)
        ax.grid(alpha=.25)
        fig.tight_layout()
        fig.savefig(FIG / f'task_{int(task)}_greedy_path.png', dpi=160, facecolor=BG)
        plt.close(fig)
    (OUT / 'stage_status.json').write_text(json.dumps({
        'experiment': 'EXP-18_48', 'status': 'completed', 'trains_models': True,
        'n_fits': len(rows), 'tree_count': TREE_COUNT, 'decision': decisions,
    }, ensure_ascii=False, indent=2), encoding='utf-8')
    print('EXP-18_48 done: greedy combinations completed.', flush=True)


if __name__ == '__main__':
    main()
