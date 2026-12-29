"""Validate EXP-20 exploratory search outputs without retraining."""
from pathlib import Path
import json
import pandas as pd

OUT = Path(__file__).resolve().parent
status = json.loads((OUT / 'stage_status.json').read_text(encoding='utf-8'))
assert status['status'] == 'completed' and status['exploratory'] is True
assert status['production_replacement'] is False
assert status['n_validation_fits'] == 288
validation = pd.read_csv(OUT / 'exhaustive_validation.csv')
assert len(validation) == 96
assert validation.n_seeds.eq(3).all()
assert validation.groupby('task').variant.nunique().eq(32).all()
for task, trees in {1: 256, 2: 256, 3: 48}.items():
    assert validation.loc[validation.task.eq(task), 'tree_count'].eq(trees).all()
rolling = pd.read_csv(OUT / 'exhaustive_rolling.csv')
assert rolling.n_seeds.eq(3).all()
development = pd.read_csv(OUT / 'exhaustive_development.csv')
decision = pd.read_csv(OUT / 'exhaustive_decision.csv')
assert len(development) == len(decision) == 3
assert decision.exploratory.all()
assert not decision.adopt_for_production.any()
assert len(list((OUT / 'checkpoints').glob('validation_*.csv'))) == 96
assert len(list((OUT / 'checkpoints').glob('rolling_*.csv'))) * 3 == status['n_rolling_fits']
for task in (1, 2, 3):
    assert (OUT / 'figures' / f'task_{task}_exhaustive_validation.png').is_file()
print(f"EXP-20 validation passed: 288 validation fits, {status['n_rolling_fits']} rolling fits; exploratory only.")
