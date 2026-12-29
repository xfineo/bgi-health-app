"""Validate the completed 48-tree EXP-17 result matrix without retraining."""
from pathlib import Path
import json
import pandas as pd

OUT = Path(__file__).resolve().parent
stage = pd.read_csv(OUT / 'stage1_ablation.csv')
assert len(stage) == 324, len(stage)
assert stage.tree_count.eq(48).all()
assert stage.seed.nunique() == 3
assert stage.groupby(['task', 'fold', 'split', 'variant']).size().eq(3).all()
summary = pd.read_csv(OUT / 'seed_summary.csv')
assert len(summary) == 108, len(summary)
assert summary.n_seeds.eq(3).all()
candidates = pd.read_csv(OUT / 'candidate_blocks.csv')
assert len(candidates) == 15
assert (OUT / 'sport_slice.csv').is_file()
assert (OUT / 'step_slice.csv').is_file()
assert (OUT / 'dropped_columns.csv').is_file()
assert len(list((OUT / 'checkpoints_asof_v2').glob('*_metrics.csv'))) == 18
for task in (1, 2, 3):
    assert (OUT / 'figures' / f'task_{task}_single_block_delta.png').is_file()
status = json.loads((OUT / 'stage_status.json').read_text(encoding='utf-8'))
assert status['status'] == 'completed' and status['tree_count'] == 48 and status['n_jobs'] == 1
assert status['n_fits'] == 324
print('EXP-17_48 validation passed: 324 fits, 108 seed summaries, 15 candidate decisions, 48 trees.')
