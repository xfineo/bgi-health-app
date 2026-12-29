"""EXP-09 figures: where does each hand-crafted feature come from, and is it available at prediction time?"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE / "code"))
from bootstrap import load_modules
from exp_lib import apply_fonts

OUT = Path(__file__).resolve().parent
FIG = OUT / "figures"
BG, INK, GREEN, ORANGE, MUTED, LINE = "#F7F5F0", "#202622", "#1F5A4C", "#C76435", "#737970", "#D5D8D0"
BLUE = "#1872B6"
GROUP_COLOR = {"context": GREEN, "activity": BLUE, "daily": ORANGE, "sleep": "#7A5C3E"}
GROUP_ORDER = ("context", "activity", "daily", "sleep")


def setup() -> None:
    _, engine = load_modules()
    apply_fonts(engine)
    plt.rcParams.update({
        "figure.facecolor": BG, "axes.facecolor": BG, "text.color": INK,
        "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
        "axes.edgecolor": LINE, "font.size": 10,
    })
    FIG.mkdir(parents=True, exist_ok=True)


def save(fig, name: str) -> None:
    fig.savefig(FIG / name, dpi=160, bbox_inches="tight", facecolor=BG)
    plt.close(fig)


def require_csv(name: str) -> pd.DataFrame:
    path = OUT / name
    if not path.exists():
        raise SystemExit(f"缺少 {path}")
    return pd.read_csv(path)


def plot_locked_groups(locked: pd.DataFrame, dictionary: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(11.8, 4.8))
    x = np.arange(len(locked))
    bottom = np.zeros(len(locked))
    for group in GROUP_ORDER:
        counts = []
        for task in locked.task:
            n = int(((dictionary.task == task) & dictionary.in_locked_v1.eq(True) & dictionary.group.eq(group)).sum())
            counts.append(n)
        axes[0].bar(x, counts, bottom=bottom, color=GROUP_COLOR[group], label=group, width=0.62)
        bottom += np.array(counts)
    for i, rec in enumerate(locked.itertuples()):
        axes[0].text(i, rec.locked_features + 2, f"{int(rec.locked_features)} 列", ha="center", fontsize=8)
    axes[0].set_xticks(x, [f"任务 {int(t)}" for t in locked.task])
    axes[0].set_ylabel("锁定列数")
    axes[0].set_title("每个任务允许使用哪些特征组")
    axes[0].legend(frameon=False, fontsize=8)
    axes[0].grid(axis="y", alpha=0.25, color=LINE)

    axes[1].bar(x, locked.n_windows, 0.55, color=BLUE)
    for i, rec in enumerate(locked.itertuples()):
        axes[1].text(
            i, rec.n_windows + 180,
            f"{int(rec.n_windows)} 窗\n恒缺失 {int(rec.constant_missing_locked)} 列",
            ha="center", va="bottom", fontsize=8, color=INK,
        )
    axes[1].set_xticks(x, [f"任务 {int(t)}" for t in locked.task])
    axes[1].set_ylabel("窗口数")
    axes[1].set_ylim(0, locked.n_windows.max() + 1400)
    axes[1].set_title("各任务窗口数，以及恒缺失锁定列")
    axes[1].grid(axis="y", alpha=0.25, color=LINE)
    fig.suptitle("手工特征先按部署时信息可得性分组，再进入模型", fontsize=13, color=INK)
    fig.text(
        0.5, -0.04,
        "任务 1 用四组共 107 列，其中 6 列按契约恒缺失。任务 2 用 context+activity，任务 3 只用 context。整场 plan_* 没有进入锁定集。",
        ha="center", fontsize=9, color=MUTED,
    )
    save(fig, "locked_groups_by_task.png")


def plot_source_coverage(matrix: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(9.6, 5.2))
    labels, rates, colors, notes = [], [], [], []
    for rec in matrix.itertuples():
        labels.append(rec.field)
        if rec.n == 0:
            rates.append(0.0)
        else:
            rates.append(100.0 * rec.non_null / rec.n)
        colors.append(GREEN if rec.used_in_v1 else ORANGE)
        notes.append(f"{int(rec.non_null)}/{int(rec.n)}" if rec.n else "无可靠来源")
    y = np.arange(len(labels))[::-1]
    ax.barh(y, rates, color=colors, height=0.62)
    ax.set_yticks(y, labels)
    ax.set_xlim(0, 118)
    ax.set_xlabel("非空覆盖率（%）")
    for i, (rate, note) in enumerate(zip(rates, notes)):
        ax.text(rate + 1.5, y[i], note, va="center", fontsize=8, color=INK)
    ax.set_title("原始字段在预测前是否真的有来源")
    ax.grid(axis="x", alpha=0.25, color=LINE)
    fig.text(
        0.5, -0.05,
        "绿色表示进入 v1 候选，橙色表示本轮不进模型。日表 rhr_median 覆盖高，不等于锁定列 rhr_median_prev* 已验证可用。HRmax 没有可靠来源。",
        ha="center", fontsize=9, color=MUTED,
    )
    save(fig, "source_coverage.png")


def plot_missing_rates(dictionary: pd.DataFrame) -> None:
    locked = dictionary[dictionary.in_locked_v1.eq(True)].copy()
    fig, axes = plt.subplots(1, 3, figsize=(13.0, 4.8), sharey=True)
    for ax, task in zip(axes, (1, 2, 3)):
        z = locked[locked.task == task]
        means, maxes, labels = [], [], []
        for group in GROUP_ORDER:
            g = z[z.group == group]
            if g.empty:
                continue
            labels.append(group)
            means.append(float(g.missing_rate_all.mean()))
            maxes.append(float(g.missing_rate_all.max()))
        x = np.arange(len(labels))
        ax.bar(x - 0.18, means, 0.36, color=GREEN, label="组内平均缺失率")
        ax.bar(x + 0.18, maxes, 0.36, color=ORANGE, label="组内最大缺失率")
        ax.set_xticks(x, labels)
        ax.set_ylim(0, 1.25)
        ax.set_title(f"任务 {task}")
        ax.grid(axis="y", alpha=0.25, color=LINE)
        const = z[z.constant_missing_by_contract.eq(True)]
        if len(const):
            ax.text(0.98, 0.92, f"恒缺失 {len(const)} 列", transform=ax.transAxes,
                    ha="right", fontsize=8, color=ORANGE)
    axes[0].set_ylabel("缺失率")
    axes[0].legend(frameon=False, fontsize=8)
    fig.suptitle("锁定特征在样本里是否真的有值", fontsize=13, color=INK)
    fig.text(
        0.5, -0.05,
        "任务 1 的 daily 组最大缺失率为 1，对应 intensity_midhigh_min_prev* 和 rhr_median_prev* 六列按契约恒缺失。这不是把日表覆盖直接填回模型。",
        ha="center", fontsize=9, color=MUTED,
    )
    save(fig, "locked_missing_rates.png")


def main() -> None:
    setup()
    dictionary = require_csv("feature_dictionary.csv")
    locked = require_csv("locked_feature_sets.csv")
    matrix = require_csv("feature_availability_matrix.csv")
    checks = require_csv("contract_checks.csv")
    if not bool(checks.passed.all()):
        raise SystemExit("EXP-09 契约检查未通过，停止画图")
    plot_locked_groups(locked, dictionary)
    plot_source_coverage(matrix)
    plot_missing_rates(dictionary)
    (FIG / "README.md").write_text(
        "# EXP-09 图\n\n"
        "这三张图回答：每个手工特征来自哪里，在预测时点是否真的已经可用。\n\n"
        "- `locked_groups_by_task.png`：三个任务锁定了哪些特征组、多少列。\n"
        "- `source_coverage.png`：原始字段覆盖，以及哪些字段本轮不进模型。\n"
        "- `locked_missing_rates.png`：锁定特征缺失率，并标出按契约恒缺失的列。\n\n"
        "图只回答一个问题。配套数字在上一级目录的 CSV 里。\n",
        encoding="utf-8",
    )
    print("EXP-09 figures done")


if __name__ == "__main__":
    main()
