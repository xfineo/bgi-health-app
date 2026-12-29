from pathlib import Path
import hashlib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DAY1 = ROOT / 'DAY 1'
MAPPINGS = {
    'EXP-00_env_manifest': 'EXP-00_env_manifest',
    'EXP-01_sample_audit': 'EXP-01_sample_audit',
    'EXP-02_v1_reproduce': 'EXP-02_v1_reproduce',
    'EXP-03_06_stability': 'EXP-03_06_stability',
    'EXP-03_eval_baselines': 'EXP-03_eval_baselines',
    'EXP-04_seed_stability': 'EXP-04_seed_stability',
    'EXP-05_tree_count': 'EXP-05_tree_count',
    'EXP-06_rolling_splits': 'EXP-06_rolling_splits',
    'EXP-09_feature_contract': 'EXP-09_feature_contract',
    'EXP-10_task2_causal_load': 'EXP-10_task2_causal_load',
    'EXP-11_hrr_audit': 'EXP-11_hrr_audit',
    'EXP-12_task1_curves': 'EXP-12_task1_curves',
    'EXP-13_recovery_baselines': 'EXP-13_recovery_baselines',
    'EXP-14_pca_ablation': 'EXP-14_pca_ablation',
    'EXP-15_classical_models': 'EXP-15_classical_models',
    'SYNTHESIS': 'SYNTHESIS',
    'code': 'code', 'data': 'data', 'archive': 'archive', 'manifests': 'manifests',
    'requirements.txt': 'requirements.txt', 'run_all.py': 'run_all.py',
    'write_readmes.py': 'write_readmes.py',
    'write_followup_readmes.py': 'write_followup_readmes.py',
    'README.md': 'README_original.md',
    'P001_实验闭环与稳健性评估.pptx': 'REPORT/P001_实验闭环与稳健性评估.pptx',
    'P001_简易汇报.pptx': 'REPORT/P001_简易汇报.pptx',
}
SKIP_PARTS = {'.DS_Store', '__pycache__'}

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

rows = []
for outer_rel, inner_rel in MAPPINGS.items():
    outer = ROOT / outer_rel
    inner = DAY1 / inner_rel
    outer_files = [outer] if outer.is_file() else sorted(p for p in outer.rglob('*') if p.is_file())
    for before in outer_files:
        if any(part in SKIP_PARTS for part in before.parts):
            continue
        rel = before.relative_to(outer) if outer.is_dir() else Path()
        after = inner / rel
        row = {
            'outer': str(before.relative_to(ROOT)),
            'inner': str(after.relative_to(ROOT)),
            'outer_bytes': before.stat().st_size,
            'inner_exists': after.exists(),
        }
        if after.exists():
            row['inner_bytes'] = after.stat().st_size
            row['same_sha256'] = digest(before) == digest(after)
        rows.append(row)

report = pd.DataFrame(rows)
out = ROOT / 'analysis/dedup_day1_precheck.csv'
report.to_csv(out, index=False, encoding='utf-8-sig')
print('Compared files:', len(report))
print('Identical:', int(report.same_sha256.eq(True).sum()))
print('Different:', int(report.same_sha256.eq(False).sum()))
print('Missing in DAY 1:', int((~report.inner_exists).sum()))
print('\nDifferent or missing:')
print(report[report.same_sha256.ne(True)][['outer', 'inner', 'outer_bytes', 'inner_bytes', 'inner_exists']].to_string(index=False))
