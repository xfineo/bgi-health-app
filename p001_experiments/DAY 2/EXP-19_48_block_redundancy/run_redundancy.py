"""EXP-19_48: targeted redundancy diagnostics for blocks that pass EXP-17."""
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
    summary, task_samples,
)
from eval_ablation import require_contract, write_pending
from exp_lib import apply_fonts, masks
from feature_blocks import load_raw_tables

OUT = Path(__file__).resolve().parent
FIG = OUT / 'figures'
FIG.mkdir(parents=True, exist_ok=True)
samples_mod, engine = load_modules()
GREEN, ORANGE, BG = '#1F5A4C', '#C76435', '#F7F5F0'
RELATED = {'A': ('activity',), 'B': ('activity',), 'C': ('daily', 'sleep'), 'D': ('daily',), 'E': ('activity',)}


def frame_for(x, new_features, locked, columns, removed_groups, all_blocks):
    keep = [c for c in locked if not any(c in all_blocks[g] for g in removed_groups)]
    extra = new_features[columns] if columns else new_features.iloc[:, 0:0]
    return pd.concat([x[keep], extra], axis=1)


def skip_no_candidates():
    (OUT / 'stage_status.json').write_text(json.dumps({
        'experiment': 'EXP-19_48', 'status': 'completed', 'trains_models': False,
        'reason': '没有过线块可做冗余诊断；任务 3 按协议不做组合诊断。',
    }, ensure_ascii=False, indent=2), encoding='utf-8')
    pd.DataFrame([{'task': 0, 'block': '', 'removed_groups': '', 'decision': 'no_candidates'}]).to_csv(
        OUT / 'redundancy_diagnostics.csv', index=False, encoding='utf-8-sig')
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.text(.5, .5, '没有过线块，冗余诊断不启动', ha='center', va='center', fontsize=16)
    ax.axis('off')
    fig.tight_layout()
    fig.savefig(FIG / 'no_redundancy_candidates.png', dpi=160, facecolor=BG)
    plt.close(fig)
    print('EXP-19_48 completed: no eligible blocks.', flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--train', action='store_true')
    args = parser.parse_args()
    require_contract()
    apply_fonts(engine)
    candidate_path = OUT.parent / 'EXP-17_48_single_block_ablation' / 'candidate_blocks.csv'
    if not candidate_path.is_file():
        write_pending(OUT / 'stage_status.json', 'EXP-19_48', '等待 EXP-17 候选表。')
        print('EXP-19_48 pending: EXP-17 candidates missing.', flush=True)
        return
    candidates = pd.read_csv(candidate_path)
    candidates = candidates[candidates.eligible_for_greedy.eq(True) & ~candidates.task.eq(3)]
    if candidates.empty:
        skip_no_candidates()
        return
    if not args.train:
        write_pending(OUT / 'stage_status.json', 'EXP-19_48', '已有过线块。默认流程不训练；需要冗余诊断时再加 --train。')
        print('EXP-19_48 pending: eligible blocks exist, training not started.', flush=True)
        return

    minute, daily = load_raw_tables(samples_mod)
    rows = []
    with threadpool_limits(limits=1):
        for row in candidates.itertuples():
            task, block = int(row.task), row.block
            removed_groups = RELATED[block]
            for fold, dates in FOLDS:
                samples, f, y, x, all_blocks, locked = task_samples(samples_mod, task, dates)
                new_features, _, minute, daily = load_fold_features(samples_mod, task, f, minute, daily)
                train, val, refit, test = masks(task, f)
                for split, fit_mask, target_mask in (('validation', train, val), ('historical_development', refit, test)):
                    columns, _ = select_training_columns(new_features, fit_mask, (block,))
                    full = pd.concat([x[locked], new_features[columns]], axis=1)
                    reduced = frame_for(x, new_features, locked, columns, removed_groups, all_blocks)
                    for variant, frame in ((block, full), (f'{block}_minus_{"+".join(removed_groups)}', reduced)):
                        for seed in SEEDS:
                            point, stats, pred, baseline, base_rows, named = evaluate_with_baseline(
                                samples, engine, f, frame, y, frame.columns.tolist(), task, seed, fit_mask, target_mask,
                                tree_count=TREE_COUNT[task],
                            )
                            rows.append(summary(task, seed, fold, split, variant, stats, baseline, float('nan'), named, len(frame.columns), TREE_COUNT[task]))
                            print(f'EXP-19_48 task={task} {variant} {fold} {split} seed={seed}: {stats["mae"]:.3f}', flush=True)
                            del point, pred
                            gc.collect()
    table = pd.DataFrame(rows)
    table.to_csv(OUT / 'redundancy_diagnostics.csv', index=False, encoding='utf-8-sig')
    summary_table = seed_summary(rows)
    summary_table.to_csv(OUT / 'redundancy_summary.csv', index=False, encoding='utf-8-sig')
    decisions = []
    for row in candidates.itertuples():
        task, block = int(row.task), row.block
        z = summary_table[summary_table.task.eq(task) & summary_table.fold.eq('F0_original') & summary_table.split.eq('historical_development')]
        full = float(z[z.variant.eq(block)].seed_mean_mae.iloc[0])
        reduced = float(z[z.variant.str.startswith(f'{block}_minus_')].seed_mean_mae.iloc[0])
        decisions.append({
            'task': task, 'block': block, 'removed_groups': '+'.join(RELATED[block]),
            'full_block_mae': full, 'reduced_mae': reduced,
            'delta_reduced_minus_full': reduced - full,
            'redundancy': bool(reduced - full <= 0.1),
            'interpretation': '增量主要来自被移除旧组' if reduced - full <= 0.1 else '仍有独立增量',
        })
    decision = pd.DataFrame(decisions)
    decision.to_csv(OUT / 'redundancy_decision.csv', index=False, encoding='utf-8-sig')
    fig, ax = plt.subplots(figsize=(9, 4.6))
    labels = [f't{row.task} {row.block}' for row in decision.itertuples()]
    values = decision.delta_reduced_minus_full.to_numpy()
    colors = [ORANGE if value <= .1 else GREEN for value in values]
    ax.bar(labels, values, color=colors)
    ax.axhline(.1, color=ORANGE, linestyle='--')
    ax.axhline(0, color='#202622', linewidth=.8)
    ax.set(title='EXP-19_48 移除疑似冗余旧组后的 MAE 变化', ylabel='减量模型−完整新块（bpm）')
    ax.grid(axis='y', alpha=.25)
    fig.tight_layout()
    fig.savefig(FIG / 'redundancy_delta.png', dpi=160, facecolor=BG)
    plt.close(fig)
    (OUT / 'stage_status.json').write_text(json.dumps({
        'experiment': 'EXP-19_48', 'status': 'completed', 'trains_models': True,
        'n_fits': len(rows), 'tree_count': TREE_COUNT, 'decision': decisions,
    }, ensure_ascii=False, indent=2), encoding='utf-8')
    print('EXP-19_48 done: targeted redundancy diagnostics completed.', flush=True)


if __name__ == '__main__':
    main()
