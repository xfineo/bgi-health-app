"""Run the default DAY 2 audit and documentation flow. Does not train EXP-17～20."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent
PYTHON = sys.executable
STEPS = (
    PACKAGE / "EXP-22_task1_curve_gate" / "run_curve_gate.py",
    PACKAGE / "EXP-22_task1_curve_gate" / "plot_curve_gate.py",
    PACKAGE / "EXP-23_task3_recovery_queue" / "run_recovery_queue.py",
    PACKAGE / "EXP-23_task3_recovery_queue" / "plot_recovery_queue.py",
    PACKAGE / "EXP-16_block_contract" / "run_contract.py",
    PACKAGE / "EXP-16_block_contract" / "plot_block_coverage.py",
    PACKAGE / "EXP-21_sequence_models" / "validate_results.py",
    PACKAGE / "EXP-21_sequence_models" / "plot_mlp_comparison.py",
    PACKAGE / "EXP-17_single_block_ablation" / "validate_results.py",
    PACKAGE / "EXP-18_greedy_blocks" / "run_greedy.py",
    PACKAGE / "EXP-19_block_redundancy" / "run_redundancy.py",
    PACKAGE / "EXP-17_48_single_block_ablation" / "validate_results.py",
    PACKAGE / "EXP-18_48_greedy_blocks" / "run_greedy.py",
    PACKAGE / "EXP-19_48_block_redundancy" / "run_redundancy.py",
    PACKAGE / "SYNTHESIS" / "make_figures.py",
    PACKAGE / "PROVENANCE" / "build_provenance.py",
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
    # Never downgrade a running or completed exploratory experiment to "pending".
    # Validate it only when its own completion marker and full outputs exist.
    for name in ("EXP-20_exhaustive_exploratory", "EXP-20_48_exhaustive_exploratory"):
        out = PACKAGE / name
        status_path = out / "stage_status.json"
        if status_path.is_file():
            import json
            status = json.loads(status_path.read_text(encoding="utf-8"))
            if status.get("status") == "completed":
                script = out / "validate_results.py"
                print(f"\n===== {script.relative_to(PACKAGE)} =====", flush=True)
                subprocess.run([PYTHON, str(script)], check=True, cwd=PACKAGE, env=env)
                continue
        print(f"\n===== {name}: 尚未完成，保留现有状态，不改写 =====", flush=True)
    print("\nDAY 2 默认复核完成；未重训 EXP-17～21，也未覆盖已停止的 EXP-20 归档状态。")


if __name__ == "__main__":
    main()
