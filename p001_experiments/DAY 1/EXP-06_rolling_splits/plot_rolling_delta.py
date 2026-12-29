"""EXP-06: plot rolling ExtraTrees delta versus the strongest simple baseline."""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE / "code"))
from bootstrap import load_modules
from report_style import GREEN, INK, LINE, ORANGE, save, setup

OUT = Path(__file__).resolve().parent
FIG = OUT / "figures"
FOLDS = ["F0_original", "F1_back_6m", "F2_back_12m"]
FOLD_LABEL = {"F0_original": "原切分", "F1_back_6m": "回退 6 个月", "F2_back_12m": "回退 12 个月"}


def main() -> None:
    _, engine = load_modules()
    setup(engine)
    FIG.mkdir(parents=True, exist_ok=True)
    rolling = pd.read_csv(OUT / "rolling_summary.csv")
    fig, axes = plt.subplots(1, 3, figsize=(13.2, 4.8), sharey=False)
    y = list(range(len(FOLDS)))[::-1]
    for ax, task in zip(axes, (1, 2, 3)):
        z = rolling[rolling.task == task].set_index("fold").loc[FOLDS]
        span = max(1.4, float(z.delta_vs_baseline.abs().max()) + 0.9)
        ax.set_xlim(-span, span)
        for i, fold in enumerate(FOLDS):
            delta = float(z.loc[fold, "delta_vs_baseline"])
            sessions = int(z.loc[fold, "sessions"])
            color = GREEN if delta < 0 else ORANGE
            ax.plot([0, delta], [y[i], y[i]], color=color, linewidth=2)
            ax.scatter([delta], [y[i]], color=color, s=56, zorder=3)
            ax.text(delta, y[i] + 0.28, f"{delta:+.2f}   {sessions}场", ha="center", va="bottom", fontsize=8, color=INK)
        ax.axvline(0, color=INK, linewidth=1)
        ax.set_yticks(y, [FOLD_LABEL[f] for f in FOLDS])
        ax.set_ylim(-0.7, 2.85)
        ax.tick_params(axis="y", pad=8)
        ax.set_title(f"任务 {task}")
        ax.set_xlabel("模型 MAE - 最强简单基线（bpm）")
        ax.grid(axis="x", alpha=0.25, color=LINE)
    fig.suptitle("滚动切分：负值表示 ExtraTrees 更好", fontsize=13, color=INK, y=1.02)
    fig.tight_layout(rect=(0, 0.06, 1, 0.96))
    fig.subplots_adjust(wspace=0.42)
    save(
        fig, FIG / "rolling_delta_forest.png",
        "任务 1 只在原切分超过历史开练曲线。任务 2 三个时期都更好。任务 3 回退 12 个月对照变成历史中位数，所以 -5.91 不能和另外两个切分直接比。",
    )
    (FIG / "README.md").write_text(
        "# EXP-06 图\n\n"
        "这张图回答：ExtraTrees 相对每个切分最强简单基线的差值能否跨期保持。\n\n"
        "- `rolling_delta_forest.png`：三个任务、三个时间切分的 ΔMAE 和场次数。\n\n"
        "各任务原有的滚动 MAE 柱状图仍保留。\n",
        encoding="utf-8",
    )
    print("EXP-06 figures done")


if __name__ == "__main__":
    main()
