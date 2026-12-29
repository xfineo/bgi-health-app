"""Register DAY 2 figures against plotting scripts."""
from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd

DAY2 = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
SCRIPT_FOR_DIR = {
    "EXP-16_block_contract": DAY2 / "EXP-16_block_contract" / "plot_block_coverage.py",
    "EXP-21_sequence_models": DAY2 / "EXP-21_sequence_models" / "plot_mlp_comparison.py",
    "EXP-22_task1_curve_gate": DAY2 / "EXP-22_task1_curve_gate" / "plot_curve_gate.py",
    "EXP-23_task3_recovery_queue": DAY2 / "EXP-23_task3_recovery_queue" / "plot_recovery_queue.py",
    "SYNTHESIS": DAY2 / "SYNTHESIS" / "make_figures.py",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    digest.update(path.read_bytes())
    return digest.hexdigest()


def main() -> None:
    rows = []
    figures = sorted(DAY2.glob("EXP-*/figures/*.png")) + sorted((DAY2 / "SYNTHESIS" / "figures").glob("*.png"))
    for figure in figures:
        parent = figure.parent.parent.name
        script = SCRIPT_FOR_DIR.get(parent)
        source = script.read_text(encoding="utf-8") if script and script.is_file() else ""
        literal = figure.name in source
        rows.append({
            "figure": figure.relative_to(DAY2).as_posix(),
            "bytes": figure.stat().st_size,
            "sha256": sha256(figure),
            "status": "script_output" if literal else "needs_review",
            "source_script": script.relative_to(DAY2).as_posix() if script else "",
            "evidence": "文件名直接出现在绘图脚本中" if literal else "未在绘图脚本中找到文件名",
        })
    table = pd.DataFrame(rows)
    table.to_csv(OUT / "figure_provenance.csv", index=False, encoding="utf-8-sig")
    summary = {
        "figure_count": int(len(table)),
        "script_output_rows": int(table.status.eq("script_output").sum()) if len(table) else 0,
        "needs_review_rows": int(table.status.eq("needs_review").sum()) if len(table) else 0,
    }
    (OUT / "day2_validation.json").write_text(
        pd.Series(summary).to_json(force_ascii=False, indent=2),
        encoding="utf-8",
    )
    if summary["needs_review_rows"]:
        raise SystemExit(f"DAY 2 provenance needs review: {summary}")
    print(f"DAY 2 provenance passed: {summary['figure_count']} figures")


if __name__ == "__main__":
    main()
