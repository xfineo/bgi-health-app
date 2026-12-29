"""Run the delivered P001 experiments, then write figures and README files."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent
PYTHON = sys.executable
STEPS = (
    PACKAGE / "EXP-00_env_manifest" / "check_env.py",
    PACKAGE / "EXP-00_env_manifest" / "plot_input_fingerprint.py",
    PACKAGE / "EXP-01_sample_audit" / "run_audit.py",
    PACKAGE / "EXP-01_sample_audit" / "plot_sample_audit.py",
    PACKAGE / "EXP-02_v1_reproduce" / "run_reproduce.py",
    PACKAGE / "EXP-02_v1_reproduce" / "plot_archive_reload.py",
    PACKAGE / "EXP-03_eval_baselines" / "run_eval.py",
    PACKAGE / "EXP-03_eval_baselines" / "plot_baseline_summary.py",
    PACKAGE / "EXP-04_seed_stability" / "run_seeds.py",
    PACKAGE / "EXP-04_seed_stability" / "plot_seed_stability.py",
    PACKAGE / "EXP-05_tree_count" / "run_trees.py",
    PACKAGE / "EXP-05_tree_count" / "plot_tree_count.py",
    PACKAGE / "EXP-06_rolling_splits" / "run_rolling.py",
    PACKAGE / "EXP-06_rolling_splits" / "plot_rolling_delta.py",
    PACKAGE / "EXP-08_light_tuning" / "run_tuning.py",
    PACKAGE / "EXP-08_light_tuning" / "write_readme.py",
    PACKAGE / "EXP-08_light_tuning" / "validate_results.py",
    PACKAGE / "EXP-08_light_tuning" / "plot_tuning_decision.py",
    PACKAGE / "EXP-09_feature_contract" / "run_contract.py",
    PACKAGE / "EXP-09_feature_contract" / "plot_feature_contract.py",
    PACKAGE / "EXP-10_task2_causal_load" / "run_load.py",
    PACKAGE / "EXP-10_task2_causal_load" / "plot_causal_load.py",
    PACKAGE / "EXP-11_hrr_audit" / "run_audit.py",
    PACKAGE / "EXP-11_hrr_audit" / "plot_hrr_audit.py",
    PACKAGE / "EXP-12_task1_curves" / "run_curves.py",
    PACKAGE / "EXP-12_task1_curves" / "plot_task1_curve_summary.py",
    PACKAGE / "EXP-13_recovery_baselines" / "run_recovery.py",
    PACKAGE / "EXP-13_recovery_baselines" / "plot_recovery_summary.py",
    PACKAGE / "EXP-07_strong_baselines" / "plot_strong_baseline_decision.py",
    PACKAGE / "EXP-14_pca_ablation" / "run_pca.py",
    PACKAGE / "EXP-14_pca_ablation" / "plot_pca_ablation.py",
    PACKAGE / "EXP-15_classical_models" / "run_classical_compare.py",
    PACKAGE / "EXP-15_classical_models" / "export_figures.py",
    PACKAGE / "EXP-15_classical_models" / "plot_classical_selection.py",
    PACKAGE / "write_readmes.py",
    PACKAGE / "write_followup_readmes.py",
    PACKAGE / "SYNTHESIS" / "make_figures.py",
    PACKAGE.parent / "analysis" / "update_readmes.py",
    PACKAGE.parent / "analysis" / "validate_readmes.py",
)


def main() -> None:
    if sys.version_info[:2] != (3, 12):
        raise SystemExit(f"需要 Python 3.12，当前是 {sys.version.split()[0]}")
    env = os.environ.copy()
    env.setdefault("MPLCONFIGDIR", str(PACKAGE / ".mplconfig"))
    Path(env["MPLCONFIGDIR"]).mkdir(parents=True, exist_ok=True)
    for script in STEPS:
        print(f"\n===== {script.relative_to(PACKAGE)} =====", flush=True)
        subprocess.run([PYTHON, str(script)], check=True, cwd=PACKAGE, env=env)
    print("\n全部完成。请从根目录 README 按实验编号阅读。")


if __name__ == "__main__":
    main()
