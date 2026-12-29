"""EXP-05: plot 48 vs 256 tree seed range and mean MAE."""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE / "code"))
from bootstrap import load_modules
from report_style import GREEN, INK, LINE, ORANGE, save, setup

OUT = Path(__file__).resolve().parent
FIG = OUT / "figures"


def main() -> None:
    _, engine = load_modules()
    setup(engine)
    FIG.mkdir(parents=True, exist_ok=True)
    table = pd.read_csv(OUT / "tree_count_comparison.csv")
    fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.8))
    x = np.arange(len(table))
    axes[0].bar(x - 0.18, table.range_48, 0.36, color=GREEN, label="48 棵")
    axes[0].bar(x + 0.18, table.range_256, 0.36, color=ORANGE, label="256 棵")
    for i, rec in enumerate(table.itertuples()):
        axes[0].text(i - 0.18, rec.range_48 + 0.015, f"{rec.range_48:.3f}", ha="center", fontsize=8)
        axes[0].text(i + 0.18, rec.range_256 + 0.015, f"{rec.range_256:.3f}", ha="center", fontsize=8)
    axes[0].set_xticks(x, [f"任务 {int(t)}" for t in table.task])
    axes[0].set_ylabel("MAE 极差（bpm）")
    axes[0].set_title("随机种子极差：越低越稳定")
    axes[0].legend(frameon=False, fontsize=8)
    axes[0].grid(axis="y", alpha=0.25, color=LINE)

    axes[1].bar(x - 0.18, table.mean_48, 0.36, color=GREEN, label="48 棵")
    axes[1].bar(x + 0.18, table.mean_256, 0.36, color=ORANGE, label="256 棵")
    for i, rec in enumerate(table.itertuples()):
        axes[1].text(i - 0.18, rec.mean_48 + 0.12, f"{rec.mean_48:.3f}", ha="center", fontsize=8)
        axes[1].text(i + 0.18, rec.mean_256 + 0.12, f"{rec.mean_256:.3f}", ha="center", fontsize=8)
    axes[1].set_xticks(x, [f"任务 {int(t)}" for t in table.task])
    axes[1].set_ylabel("平均 MAE（bpm）")
    axes[1].set_title("平均 MAE：不能因加树而退化")
    axes[1].legend(frameon=False, fontsize=8)
    axes[1].grid(axis="y", alpha=0.25, color=LINE)
    fig.suptitle("树数量同时影响稳定性与平均误差", fontsize=13, color=INK)
    save(
        fig, FIG / "tree_count_range_and_mae.png",
        "任务 1/2 加到 256 棵可降波动；任务 3 极差下降，但平均 MAE 从 12.563 升到 12.810，不应照搬。",
    )
    (FIG / "README.md").write_text(
        "# EXP-05 图\n\n"
        "这张图回答：把 ExtraTrees 从 48 棵加到 256 棵，波动和平均误差怎么变。\n\n"
        "- `tree_count_range_and_mae.png`：三种子极差和平均 MAE。\n\n"
        "各任务原有的 256 棵逐步曲线仍保留。\n",
        encoding="utf-8",
    )
    print("EXP-05 figures done")


if __name__ == "__main__":
    main()
