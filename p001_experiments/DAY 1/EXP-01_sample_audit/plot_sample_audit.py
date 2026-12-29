"""EXP-01 figures: do the three tasks reconcile on sessions, windows and labels?"""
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
SPLIT_ORDER = ("训练", "验证", "测试")
SPLIT_LABEL = {"训练": "训练", "验证": "验证", "测试": "历史开发"}
TASK_NAME = {1: "任务 1 运动前", 2: "任务 2 运动中", 3: "任务 3 恢复"}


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


def load_audits() -> dict[int, pd.DataFrame]:
    audits = {}
    for task in (1, 2, 3):
        path = OUT / f"task_{task}" / "sample_audit.csv"
        if not path.exists():
            raise SystemExit(f"缺少 {path}")
        audits[task] = pd.read_csv(path)
    return audits


def split_row(audit: pd.DataFrame, split: str) -> pd.Series:
    rows = audit[(audit.split == split) & (audit.step.astype(str) == "全部")]
    if rows.empty:
        raise SystemExit(f"sample_audit 缺少 {split}/全部")
    return rows.iloc[0]


def analysis_sessions(task: int, row: pd.Series) -> int:
    return int(row.main_sessions) if task == 3 else int(row.sessions)


def plot_counts(audits: dict[int, pd.DataFrame]) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(12.8, 7.2), sharex=True)
    x = np.arange(len(SPLIT_ORDER))
    for col, task in enumerate((1, 2, 3)):
        sessions, windows = [], []
        for split in SPLIT_ORDER:
            row = split_row(audits[task], split)
            sessions.append(analysis_sessions(task, row))
            windows.append(int(row.windows))
        axes[0, col].bar(x, sessions, 0.55, color=GREEN)
        axes[1, col].bar(x, windows, 0.55, color=BLUE)
        for i, (s, w) in enumerate(zip(sessions, windows)):
            axes[0, col].text(i, s + max(sessions) * 0.03, str(s), ha="center", fontsize=8, color=INK)
            axes[1, col].text(i, w + max(windows) * 0.03, str(w), ha="center", fontsize=8, color=INK)
        axes[0, col].set_title(TASK_NAME[task])
        axes[0, col].set_ylim(0, max(sessions) * 1.18)
        axes[1, col].set_ylim(0, max(windows) * 1.18)
        axes[1, col].set_xticks(x, [SPLIT_LABEL[s] for s in SPLIT_ORDER])
        axes[0, col].grid(axis="y", alpha=0.25, color=LINE)
        axes[1, col].grid(axis="y", alpha=0.25, color=LINE)
    axes[0, 0].set_ylabel("场次")
    axes[1, 0].set_ylabel("窗口")
    fig.suptitle("三个任务各切分实际有多少场、多少窗口", fontsize=13, color=INK)
    fig.text(
        0.5, -0.04,
        "任务 3 用主分析场次：训练 149、验证 15、历史开发 4。任务 2 一场可以有多个窗口，所以窗口数高于场次。",
        ha="center", fontsize=9, color=MUTED,
    )
    save(fig, "sample_counts_by_split.png")


def plot_label_coverage(audits: dict[int, pd.DataFrame]) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(12.8, 4.6), sharex=True)
    for ax, task in zip(axes, (1, 2, 3)):
        audit = audits[task]
        dev = audit[(audit.split == "测试") & audit.step.astype(str).str.fullmatch(r"\d+")].copy()
        dev["step"] = dev.step.astype(int)
        series = dev.main_sessions if task == 3 else dev.sessions
        ax.plot(dev.step, series, color=GREEN, linewidth=1.8, marker="o", markersize=3.5)
        ax.set_xlim(1, 30)
        ax.set_xticks([1, 5, 10, 15, 20, 25, 30])
        ax.set_title(TASK_NAME[task])
        ax.set_xlabel("预测步长（分钟）")
        ax.set_ylabel("历史开发有效场次")
        ax.grid(alpha=0.25, color=LINE)
        ax.set_ylim(0, int(series.max()) + 4)
    fig.suptitle("历史开发集每个预测步还剩多少有效标签", fontsize=13, color=INK)
    fig.text(
        0.5, -0.04,
        "步长变长后有效场次下降，说明 30 步标签并不总是完整。任务 3 历史开发主分析本来就只有 4 场。",
        ha="center", fontsize=9, color=MUTED,
    )
    save(fig, "label_coverage_by_step.png")


def plot_cross_split(audits: dict[int, pd.DataFrame]) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(11.6, 4.6))
    tasks = [1, 2, 3]
    cross = []
    rejected = []
    for task in tasks:
        audit = audits[task]
        cross.append(int(audit.cross_split_sessions.max()))
        rejected.append(int(audit.boundary_rejected_sessions.max()))
    x = np.arange(len(tasks))
    axes[0].set_xlim(-0.5, 2.5)
    axes[0].set_ylim(0, 1)
    axes[0].set_xticks([])
    axes[0].set_yticks([])
    axes[0].set_title("同一场运动有没有同时进入两个集合")
    for i, (task, value) in enumerate(zip(tasks, cross)):
        axes[0].text(
            i, 0.55, f"任务 {task}\n跨切分会话 {value}",
            ha="center", va="center", fontsize=12, color=GREEN if value == 0 else ORANGE,
            bbox={"boxstyle": "round,pad=0.6", "facecolor": "#E7EFEA", "edgecolor": LINE},
        )
    axes[0].grid(False)

    t3 = audits[3]
    all_sessions = [int(split_row(t3, split).sessions) for split in SPLIT_ORDER]
    main_sessions = [int(split_row(t3, split).main_sessions) for split in SPLIT_ORDER]
    axes[1].bar(x - 0.18, all_sessions, 0.36, color=MUTED, label="全部恢复会话")
    axes[1].bar(x + 0.18, main_sessions, 0.36, color=ORANGE, label="主分析场次")
    axes[1].set_xticks(x, [SPLIT_LABEL[s] for s in SPLIT_ORDER])
    axes[1].set_ylabel("场次")
    axes[1].set_title("任务 3 主分析比全部恢复会话更少")
    axes[1].legend(frameon=False, fontsize=8)
    axes[1].grid(axis="y", alpha=0.25, color=LINE)
    for i, (a, m) in enumerate(zip(all_sessions, main_sessions)):
        axes[1].text(i - 0.18, a + 1.2, str(a), ha="center", fontsize=8)
        axes[1].text(i + 0.18, m + 1.2, str(m), ha="center", fontsize=8)
    fig.suptitle("样本口径能否用于实验，取决于泄漏和任务 3 样本量", fontsize=13, color=INK)
    fig.text(
        0.5, -0.04,
        f"三个任务跨切分会话都是 0。边界剔除会话最大值为 {max(rejected)}。任务 3 历史开发主分析只有 4 场，不能靠调参弥补。",
        ha="center", fontsize=9, color=MUTED,
    )
    save(fig, "cross_split_sessions.png")


def main() -> None:
    setup()
    audits = load_audits()
    plot_counts(audits)
    plot_label_coverage(audits)
    plot_cross_split(audits)
    (FIG / "README.md").write_text(
        "# EXP-01 图\n\n"
        "这三张图回答：三个任务的会话、窗口、标签和切分是否对账一致。\n\n"
        "- `sample_counts_by_split.png`：训练、验证、历史开发各有多少场和窗口。\n"
        "- `label_coverage_by_step.png`：历史开发集每个预测步还剩多少有效标签。\n"
        "- `cross_split_sessions.png`：跨切分会话是否为 0，以及任务 3 主分析样本量。\n\n"
        "图只回答一个问题。配套数字在 `task_*/sample_audit.csv`。\n",
        encoding="utf-8",
    )
    print("EXP-01 figures done")


if __name__ == "__main__":
    main()
