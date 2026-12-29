"""EXP-10: plot validation and historical-development MAE for causal load."""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE / "code"))
from bootstrap import load_modules
from report_style import BLUE, INK, LINE, ORANGE, save, setup

OUT = Path(__file__).resolve().parent
FIG = OUT / "figures"


def main() -> None:
    _, engine = load_modules()
    setup(engine)
    FIG.mkdir(parents=True, exist_ok=True)
    table = pd.read_csv(OUT / "task2_load_ablation.csv")
    fig, ax = plt.subplots(figsize=(8.6, 5.0))
    splits = [("validation", "验证集"), ("historical_development", "历史开发集")]
    x = np.arange(len(splits))
    locked = [float(table[(table.variant == "locked") & (table.split == s)].iloc[0].mae) for s, _ in splits]
    load = [float(table[(table.variant == "locked_plus_causal_load") & (table.split == s)].iloc[0].mae) for s, _ in splits]
    ax.bar(x - 0.18, locked, 0.36, color=BLUE, label="锁定特征")
    ax.bar(x + 0.18, load, 0.36, color=ORANGE, label="加上截至当前负荷")
    for i, (a, b) in enumerate(zip(locked, load)):
        ax.text(i, max(a, b) + 0.04, f"改善 {a - b:.3f} bpm", ha="center", fontsize=9, color=INK)
    ax.set_xticks(x, [label for _, label in splits])
    ax.set_ylabel("MAE（bpm）")
    ax.set_ylim(min(locked + load) - 0.25, max(locked + load) + 0.25)
    ax.set_title("任务 2 因果负荷：验证期刚过线，后期几乎没兑现")
    ax.legend(frameon=False, fontsize=8)
    ax.grid(axis="y", alpha=0.25, color=LINE)
    save(
        fig, FIG / "causal_load_two_periods.png",
        "验证集改善 0.110 bpm，历史开发只剩 0.036 bpm。没有滚动切分，所以先不替换锁定特征。",
    )
    readme = FIG / "README.md"
    extra = (
        "\n- `causal_load_two_periods.png`：验证集和历史开发集上，锁定特征与加入截至当前负荷后的 MAE。\n"
    )
    text = readme.read_text(encoding="utf-8") if readme.exists() else "# EXP-10 图\n\n"
    if "causal_load_two_periods.png" not in text:
        readme.write_text(text.rstrip() + extra, encoding="utf-8")
    print("EXP-10 figures done")


if __name__ == "__main__":
    main()
