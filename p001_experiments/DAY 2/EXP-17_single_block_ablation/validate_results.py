"""Validate the completed official-tree-count EXP-17 matrix without retraining."""
from pathlib import Path
import json
import pandas as pd

OUT = Path(__file__).resolve().parent
stage = pd.read_csv(OUT / 'stage1_ablation.csv')
assert len(stage) == 324, len(stage)
assert stage.seed.nunique() == 3
assert stage.groupby(['task', 'fold', 'split', 'variant']).size().eq(3).all()
for task, trees in {1: 256, 2: 256, 3: 48}.items():
    assert stage.loc[stage.task.eq(task), 'tree_count'].eq(trees).all()
summary = pd.read_csv(OUT / 'seed_summary.csv')
assert len(summary) == 108
assert summary.n_seeds.eq(3).all()
candidates = pd.read_csv(OUT / 'candidate_blocks.csv')
assert len(candidates) == 15
assert not candidates.eligible_for_greedy.any()
for name in ('sport_slice.csv', 'step_slice.csv', 'dropped_columns.csv', 'baseline_comparison.csv'):
    assert (OUT / name).is_file(), name
for task in (1, 2, 3):
    for stem in ('single_block_delta', 'h1'):
        assert (OUT / 'figures' / f'task_{task}_{stem}.png').is_file()
status = json.loads((OUT / 'stage_status.json').read_text(encoding='utf-8'))
assert status['status'] == 'completed' and status['n_fits'] == 324
print('EXP-17 validation passed: 324 fits, 108 seed summaries, 15 decisions, no eligible blocks.')
