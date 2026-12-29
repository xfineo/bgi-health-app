"""EXP-23 figures: how large is the recovery queue, and what does session end mean?"""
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
    cohort = pd.read_csv(OUT / "recovery_cohort_counts.csv")
    detail = pd.read_csv(OUT / "recovery_end_semantics.csv")

    fig, ax = plt.subplots(figsize=(8.0, 4.6))
    show = cohort[cohort.queue.isin(["train_main", "validation_main", "development_main", "development_base"])]
    ax.bar(show.queue, show.sessions, color=[GREEN, BLUE, ORANGE, MUTED])
    ax.set_title("EXP-23｜任务 3 恢复队列场次")
    ax.set_ylabel("会话数")
    ax.grid(axis="y", alpha=0.25)
    fig.text(0.5, -0.08, "历史开发主分析场次太少，不能在这 4 场上调特征或换模型。", ha="center", fontsize=9, color=MUTED)
    fig.savefig(FIG / "recovery_cohort_sessions.png", dpi=160, bbox_inches="tight", facecolor=BG)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8.0, 4.6))
    main = detail[((detail.split.eq(0)) & detail.train_ok) | ((detail.split.gt(0)) & detail.test_ok)]
    kept_share = detail.groupby("split").next_exercise_within_15m.mean()
    main_share = main.groupby("split").next_exercise_within_15m.mean()
    labels = ["训练", "验证", "历史开发"]
    x = [0, 1, 2]
    ax.bar([i - 0.18 for i in x], [kept_share.get(i, 0) for i in x], width=0.36, color=MUTED, label="全部保留会话")
    ax.bar([i + 0.18 for i in x], [main_share.get(i, 0) for i in x], width=0.36, color=ORANGE, label="主分析队列")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 1)
    ax.set_title("EXP-23｜记录结束后 15 分钟内再次检出锻炼的比例")
    ax.set_ylabel("会话比例")
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=0.25)
    fig.text(0.5, -0.08, "设备记录结束不等于恢复完成；再次检出锻炼会截断恢复标签。", ha="center", fontsize=9, color=MUTED)
    fig.savefig(FIG / "recovery_end_restart_share.png", dpi=160, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print("EXP-23 figures written")


if __name__ == "__main__":
    main()
