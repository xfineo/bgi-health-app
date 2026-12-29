from pathlib import Path
import json
import pandas as pd
import py_compile

ROOT = Path(__file__).resolve().parents[1]
required = [
    'README.md', 'README_original.md', '../GLOSSARY.md', 'log_v1.md', 'log_v1_raw.txt',
    '../analysis/readme_validation.json',
    'requirements.txt', 'run_all.py',
    'EXP-00_env_manifest/check_env.py', 'EXP-00_env_manifest/plot_input_fingerprint.py',
    'EXP-01_sample_audit/run_audit.py', 'EXP-01_sample_audit/plot_sample_audit.py',
    'EXP-02_v1_reproduce/plot_archive_reload.py',
    'EXP-03_eval_baselines/plot_baseline_summary.py',
    'EXP-04_seed_stability/plot_seed_stability.py',
    'EXP-05_tree_count/plot_tree_count.py',
    'EXP-06_rolling_splits/plot_rolling_delta.py',
    'EXP-07_strong_baselines/plot_strong_baseline_decision.py',
    'EXP-08_light_tuning/plot_tuning_decision.py',
    'EXP-09_feature_contract/plot_feature_contract.py',
    'EXP-10_task2_causal_load/plot_causal_load.py',
    'EXP-11_hrr_audit/plot_hrr_audit.py',
    'EXP-12_task1_curves/plot_task1_curve_summary.py',
    'EXP-13_recovery_baselines/plot_recovery_summary.py',
    'EXP-14_pca_ablation/plot_pca_ablation.py',
    'EXP-15_classical_models/plot_classical_selection.py',
    'code/report_style.py',
    'EXP-02_v1_reproduce/run_reproduce.py', 'EXP-03_eval_baselines/run_eval.py',
    'EXP-04_seed_stability/run_seeds.py', 'EXP-05_tree_count/run_trees.py',
    'EXP-06_rolling_splits/run_rolling.py', 'EXP-07_strong_baselines/README.md',
    'EXP-08_light_tuning/run_tuning.py', 'EXP-08_light_tuning/write_readme.py',
    'EXP-09_feature_contract/run_contract.py', 'EXP-09_feature_contract/contract_checks.csv',
    'EXP-11_hrr_audit/hrmax_column_scan.csv',
    'EXP-14_pca_ablation/task_1/development_mae_by_step.csv',
    'EXP-14_pca_ablation/task_2/development_mae_by_step.csv',
    'EXP-14_pca_ablation/task_3/development_mae_by_step.csv',
    'EXP-15_classical_models/huber_convergence.csv',
    'EXP-15_classical_models/convergence_diagnostics.csv',
    'EXP-10_task2_causal_load/run_load.py', 'EXP-11_hrr_audit/run_audit.py',
    'EXP-12_task1_curves/run_curves.py', 'EXP-13_recovery_baselines/run_recovery.py',
    'EXP-14_pca_ablation/run_pca.py', 'EXP-15_classical_models/run_classical_compare.py',
    'EXP-15_classical_models/export_figures.py', 'SYNTHESIS/make_figures.py',
    'PROVENANCE/figure_provenance.csv', 'PROVENANCE/regeneration_comparison.csv',
    'PROVENANCE/pixel_comparison.csv', 'PROVENANCE/result_table_comparison.csv',
    'PROVENANCE/new_plot_hash_comparison.csv', 'PROVENANCE/new_plot_pixel_comparison.csv',
    'REPORT/P001_简易汇报.pptx', 'REPORT/P001_简易汇报_v2.pptx',
    'REPORT/P001_实验闭环与稳健性评估.pptx', 'REPORT/P001_实验闭环与稳健性评估_v2.pptx',
    'REPORT/P001_EXP00-15_SYNTHESIS_图集.pptx',
]
missing = [rel for rel in required if not (ROOT / rel).exists()]
if missing:
    raise SystemExit('Missing: ' + ', '.join(missing))
for rel in [
    'run_all.py', 'SYNTHESIS/make_figures.py', 'EXP-15_classical_models/export_figures.py',
    'EXP-00_env_manifest/plot_input_fingerprint.py', 'EXP-01_sample_audit/plot_sample_audit.py',
    'EXP-02_v1_reproduce/plot_archive_reload.py', 'EXP-03_eval_baselines/plot_baseline_summary.py',
    'EXP-04_seed_stability/plot_seed_stability.py', 'EXP-05_tree_count/plot_tree_count.py',
    'EXP-06_rolling_splits/plot_rolling_delta.py', 'EXP-07_strong_baselines/plot_strong_baseline_decision.py',
    'EXP-08_light_tuning/plot_tuning_decision.py', 'EXP-09_feature_contract/plot_feature_contract.py',
    'EXP-10_task2_causal_load/plot_causal_load.py', 'EXP-11_hrr_audit/plot_hrr_audit.py',
    'EXP-12_task1_curves/plot_task1_curve_summary.py', 'EXP-13_recovery_baselines/plot_recovery_summary.py',
    'EXP-14_pca_ablation/plot_pca_ablation.py', 'EXP-15_classical_models/plot_classical_selection.py',
]:
    py_compile.compile(str(ROOT / rel), doraise=True)
prov = pd.read_csv(ROOT / 'PROVENANCE/figure_provenance.csv')
regeneration = pd.read_csv(ROOT / 'PROVENANCE/regeneration_comparison.csv')
pixels = pd.read_csv(ROOT / 'PROVENANCE/pixel_comparison.csv')
result_tables = pd.read_csv(ROOT / 'PROVENANCE/result_table_comparison.csv')
figures = list(ROOT.glob('EXP-*/**/*.png')) + list((ROOT / 'SYNTHESIS').glob('**/*.png'))
summary = {
    'required_files_present': len(required),
    'figure_count': len(figures),
    'script_output_rows': int(prov.status.eq('script_output').sum()),
    'needs_review_rows': int(prov.status.eq('needs_review').sum()),
    'changed_hash_rows': int(regeneration.comparison.eq('changed_hash').sum()),
    'identical_hash_rows': int(regeneration.comparison.eq('identical_hash').sum()),
    'identical_pixel_rows': int(pixels.pixel_comparison.eq('identical_pixels').sum()),
    'different_pixel_rows': int(pixels.pixel_comparison.eq('different_pixels').sum()),
    'identical_result_table_rows': int(result_tables.comparison.eq('identical_bytes').sum()),
    'changed_result_table_rows': int((~result_tables.comparison.isin(['identical_bytes', 'same_values_different_bytes'])).sum()),
    'readme_bytes': (ROOT / 'README.md').stat().st_size,
    'run_all_compiles': True,
}
(ROOT / 'PROVENANCE/day1_validation.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(summary, ensure_ascii=False, indent=2))
