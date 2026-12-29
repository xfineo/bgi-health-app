"""Validate EXP-21A adapter and six result rows without retraining."""
from pathlib import Path
import json
import pandas as pd

OUT = Path(__file__).resolve().parent
audit = json.loads((OUT / 'neural_adapter_audit.json').read_text(encoding='utf-8'))
assert audit['development_windows_match'] and audit['development_windows'] == 614
assert audit['sequence_shape'] == [5364, 30, 6]
assert audit['baseline']['n_estimators'] == 256
assert audit['mlp']['early_stopping'] is False
assert audit['label_rule'] == 'one MLP per horizon; missing labels are not imputed'
table = pd.read_csv(OUT / 'mlp_comparison.csv')
assert len(table) == 6
assert set(table.variant) == {'ExtraTrees', 'MLP_tabular', 'MLP_sequence'}
assert set(table.split) == {'validation', 'historical_development'}
assert table.mae.notna().all()
for name in ('validation_mlp_comparison.png', 'historical_development_mlp_comparison.png'):
    assert (OUT / 'figures' / name).is_file()
print('EXP-21A validation passed: adapter, 614 development windows, 6 metrics, 2 figures.')
