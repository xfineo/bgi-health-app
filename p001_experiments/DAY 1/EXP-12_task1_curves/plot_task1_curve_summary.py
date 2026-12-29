"""EXP-12: plot task-1 overall MAE and Bias against historical curves."""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE / "code"))
from bootstrap import load_modules
from report_style import BLUE, GREEN, INK, LINE, ORANGE, TEAL, save, setup

OUT = Path(__file__).resolve().parent
FIG = OUT / "figures"
ORDER = (
    ("v1_extratrees", "v1 ExtraTrees", BLUE),
    ("historical_curve", "历史曲线", GREEN),
    ("historical_median", "历史中位数", TEAL),
    ("recent5_median", "recent5", ORANGE),
)


def main() -> None:
    _, engine = load_modules()
    setup(engine)
    FIG.mkdir(parents=True, exist_ok=True)
    table = pd.read_csv(OUT / "task1_curve_baselines.csv")
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.8))
    labels, maes, biases, colors = [], [], [], []
    for method, label, color in ORDER:
        row = table[table.method == method].iloc[0]
        labels.append(label)
        maes.append(float(row.mae))
        biases.append(float(row.bias))
        colors.append(color)
    x = np.arange(len(labels))
    axes[0].bar(x, maes, color=colors, width=0.68)
    for i, value in enumerate(maes):
        axes[0].text(i, value + 0.15, f"{value:.2f}", ha="center", fontsize=8)
    axes[0].set_xticks(x, labels, rotation=15)
    axes[0].set_ylabel("历史开发 MAE（bpm）")
    axes[0].set_title("整体误差")
    axes[0].grid(axis="y", alpha=0.25, color=LINE)
    axes[1].bar(x, biases, color=colors, width=0.68)
    axes[1].axhline(0, color=INK, linewidth=1)
    for i, value in enumerate(biases):
        axes[1].text(i, value + (0.2 if value >= 0 else -0.45), f"{value:.2f}", ha="center", fontsize=8)
    axes[1].set_xticks(x, labels, rotation=15)
    axes[1].set_ylabel("Bias（bpm）")
    axes[1].set_title("系统偏差")
    axes[1].grid(axis="y", alpha=0.25, color=LINE)
    fig.suptitle("任务 1 历史开练曲线已接近原模型", fontsize=13, color=INK)
    save(
        fig, FIG / "task1_curve_mae_bias.png",
        "v1 MAE 9.57，历史曲线 9.83，只差 0.26 bpm。历史曲线 Bias 更高。原切分微弱优势不能写成稳定提升。",
    )
    readme = FIG / "README.md"
    text = readme.read_text(encoding="utf-8") if readme.exists() else "# EXP-12 图\n\n"
    if "task1_curve_mae_bias.png" not in text:
        readme.write_text(text.rstrip() + "\n- `task1_curve_mae_bias.png`：整体 MAE 和 Bias。\n", encoding="utf-8")
    print("EXP-12 figures done")


if __name__ == "__main__":
    main()
