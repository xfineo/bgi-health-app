"""EXP-13: plot task-3 recovery baseline MAE, Bias and session count."""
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
    ("historical_curve", "历史恢复曲线", GREEN),
    ("persistence", "持久性", ORANGE),
    ("recent5_median", "recent5", TEAL),
    ("historical_median", "历史中位数", "#7A5C3E"),
)


def main() -> None:
    _, engine = load_modules()
    setup(engine)
    FIG.mkdir(parents=True, exist_ok=True)
    table = pd.read_csv(OUT / "recovery_baseline_report.csv")
    fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.8))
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
        axes[0].text(i, value + 0.3, f"{value:.2f}", ha="center", fontsize=8)
    axes[0].set_xticks(x, labels, rotation=18)
    axes[0].set_ylabel("历史开发 MAE（bpm）")
    axes[0].set_title("整体误差，仅 4 场")
    axes[0].grid(axis="y", alpha=0.25, color=LINE)
    axes[1].bar(x, biases, color=colors, width=0.68)
    axes[1].axhline(0, color=INK, linewidth=1)
    for i, value in enumerate(biases):
        axes[1].text(i, value - 0.8 if value < 0 else value + 0.3, f"{value:.2f}", ha="center", fontsize=8)
    axes[1].set_xticks(x, labels, rotation=18)
    axes[1].set_ylabel("Bias（bpm）")
    axes[1].set_title("系统偏差")
    axes[1].grid(axis="y", alpha=0.25, color=LINE)
    fig.suptitle("恢复基线数值更好，但只有 4 场", fontsize=13, color=INK)
    save(
        fig, FIG / "recovery_mae_bias.png",
        "历史恢复曲线 MAE 12.44，v1 为 15.64。仅 4 场，不能选模型或调参。先核查结束点和恢复窗。",
    )
    readme = FIG / "README.md"
    text = readme.read_text(encoding="utf-8") if readme.exists() else "# EXP-13 图\n\n"
    if "recovery_mae_bias.png" not in text:
        readme.write_text(text.rstrip() + "\n- `recovery_mae_bias.png`：整体 MAE 和 Bias，并标明只有 4 场。\n", encoding="utf-8")
    print("EXP-13 figures done")


if __name__ == "__main__":
    main()
