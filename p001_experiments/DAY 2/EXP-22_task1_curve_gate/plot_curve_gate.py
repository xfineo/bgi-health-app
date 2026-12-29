"""EXP-22 figures: task 1 still has to beat the historical start curve."""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

DAY2 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DAY2 / "code"))
from day2_paths import load_modules
from exp_lib import apply_fonts

OUT = Path(__file__).resolve().parent
FIG = OUT / "figures"
BG, INK, GREEN, ORANGE, MUTED, LINE = "#F7F5F0", "#202622", "#1F5A4C", "#C76435", "#737970", "#D5D8D0"
BLUE = "#1872B6"


def main() -> None:
    _, engine = load_modules()
    apply_fonts(engine)
    plt.rcParams.update({
        "figure.facecolor": BG, "axes.facecolor": BG, "text.color": INK,
        "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
        "axes.edgecolor": LINE, "font.size": 10,
    })
    FIG.mkdir(parents=True, exist_ok=True)
    table = pd.read_csv(OUT / "task1_curve_gate.csv")
    day1 = table[table.source.eq("DAY1_EXP-12")]
    fig, ax = plt.subplots(figsize=(7.6, 4.6))
    labels = ["锁定 ExtraTrees", "历史开练曲线"]
    values = [
        float(day1.mae.iloc[0]),
        float(day1.historical_curve_mae.iloc[0]),
    ]
    ax.bar(labels, values, color=[GREEN, ORANGE])
    ax.set_title("EXP-22｜任务 1 原切分：模型对历史开练曲线")
    ax.set_ylabel("会话等权 MAE（bpm）")
    ax.grid(axis="y", alpha=0.25)
    for i, value in enumerate(values):
        ax.text(i, value + 0.05, f"{value:.2f}", ha="center")
    fig.text(0.5, -0.08, "原切分小幅领先不够；后续新特征仍必须对照这条历史曲线。", ha="center", fontsize=9, color=MUTED)
    fig.savefig(FIG / "task1_curve_gate.png", dpi=160, bbox_inches="tight", facecolor=BG)
    plt.close(fig)

    old = table[table.source.eq("ARCHIVE_old_EXP-16")]
    fig, ax = plt.subplots(figsize=(8.2, 4.8))
    for variant, color in (("old_locked", GREEN), ("old_D", BLUE)):
        z = old[old.variant.eq(variant)]
        ax.plot(z.fold, z.delta_vs_historical_curve, marker="o", label=variant, color=color)
    ax.axhline(0, color=MUTED, linewidth=1)
    ax.set_title("EXP-22｜归档旧 EXP-16：任务 1 相对历史开练曲线")
    ax.set_ylabel("ΔMAE（模型减历史曲线，负值更好）")
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=0.25)
    fig.text(0.5, -0.08, "旧 D 在回退 12 个月仍差于历史曲线，所以旧结果不能替换任务 1 方案。", ha="center", fontsize=9, color=MUTED)
    fig.savefig(FIG / "old_task1_vs_historical_curve.png", dpi=160, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("EXP-22 figures written")


if __name__ == "__main__":
    main()
