"""EXP-16 figures: can the new A–E blocks be constructed legally, and is coverage enough?"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DAY2 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DAY2 / "code"))
from day2_paths import load_modules
from exp_lib import apply_fonts

OUT = Path(__file__).resolve().parent
FIG = OUT / "figures"
BG, INK, GREEN, ORANGE, MUTED, LINE = "#F7F5F0", "#202622", "#1F5A4C", "#C76435", "#737970", "#D5D8D0"
BLUE = "#1872B6"
BLOCK_COLOR = {"A": GREEN, "B": BLUE, "C": ORANGE, "D": "#7A5C3E", "E": "#5C6B73"}


def setup() -> None:
    _, engine = load_modules()
    apply_fonts(engine)
    plt.rcParams.update({
        "figure.facecolor": BG, "axes.facecolor": BG, "text.color": INK,
        "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
        "axes.edgecolor": LINE, "font.size": 10,
    })
    FIG.mkdir(parents=True, exist_ok=True)


def save(fig, name: str, note: str) -> None:
    fig.text(0.5, -0.08, note, ha="center", fontsize=9, color=MUTED)
    fig.savefig(FIG / name, dpi=160, bbox_inches="tight", facecolor=BG)
    plt.close(fig)


def main() -> None:
    setup()
    counts = pd.read_csv(OUT / "block_feature_counts.csv")
    coverage = pd.read_csv(OUT / "block_coverage.csv")
    readiness = pd.read_csv(OUT / "block_readiness.csv")
    diagnostics = coverage[coverage.split.eq("train")]

    fig, ax = plt.subplots(figsize=(8.4, 4.8))
    labels = []
    values = []
    colors = []
    for task in (1, 2, 3):
        for block in ("A", "B", "C", "D", "E"):
            row = counts[(counts.task.eq(task)) & (counts.block.eq(block))].iloc[0]
            labels.append(f"T{task}-{block}")
            values.append(row.n_training_features)
            colors.append(BLOCK_COLOR[block])
    ax.bar(labels, values, color=colors)
    ax.axhline(5, color=ORANGE, linestyle="--", linewidth=1, label="每块至少 5 列")
    ax.set_title("EXP-16｜新 A–E 训练候选列数")
    ax.set_ylabel("进入训练候选的列数")
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=0.25)
    save(fig, "block_feature_counts.png", "列数只说明构造完成，不说明这些列已经能降低预测误差。")

    train = coverage[coverage.split.eq("train") & coverage.in_training_block.eq(True)]
    fig, ax = plt.subplots(figsize=(8.4, 4.8))
    x = np.arange(5)
    width = 0.24
    for i, task in enumerate((1, 2, 3)):
        medians = [
            float(train[(train.task.eq(task)) & (train.block.eq(block))].coverage.median())
            for block in ("A", "B", "C", "D", "E")
        ]
        ax.bar(x + (i - 1) * width, medians, width=width, label=f"任务 {task}", color=[GREEN, BLUE, ORANGE][i])
    ax.set_xticks(x)
    ax.set_xticklabels(["A 力学", "B 设备", "C 生理", "D 日背景", "E 缺失"])
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("训练集窗口覆盖率中位数")
    ax.set_title("EXP-16｜新 A–E 训练集覆盖")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3)
    ax.grid(axis="y", alpha=0.25)
    save(fig, "block_train_coverage.png", "覆盖率分母是该任务训练窗口；低覆盖诊断列不进入训练候选。")

    keys = [
        ("C_spo2_mean_prev1d", "血氧日前"),
        ("C_stress_mean_prev1d", "压力日前"),
        ("C_rest_bpm_last", "最近 rest_bpm"),
        ("D_bp_sbp_mean_prev1d", "血压日前"),
        ("E_body_temp_mean_prev1d", "体温日前"),
        ("E_night_rmssd_median_prev1d", "夜间 RMSSD"),
    ]
    fig, ax = plt.subplots(figsize=(8.8, 4.8))
    x = np.arange(len(keys))
    width = 0.24
    for i, task in enumerate((1, 2, 3)):
        values = []
        for feature, _ in keys:
            hit = diagnostics[(diagnostics.task.eq(task)) & (diagnostics.feature.eq(feature))]
            values.append(float(hit.coverage.iloc[0]) if len(hit) else 0.0)
        ax.bar(x + (i - 1) * width, values, width=width, label=f"任务 {task}", color=[GREEN, BLUE, ORANGE][i])
    ax.set_xticks(x)
    ax.set_xticklabels([label for _, label in keys])
    ax.set_ylim(0, 1.05)
    ax.set_title("EXP-16｜低覆盖或全空字段")
    ax.set_ylabel("训练集窗口覆盖率")
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=0.25)
    save(fig, "diagnostic_low_coverage.png", "训练前会丢掉拟合集覆盖不足 5% 的列。rest_bpm 中位年龄仍超过 1 小时，继续不进训练块。")

    ready = readiness.copy()
    fig, ax = plt.subplots(figsize=(8.4, 4.8))
    pivot = ready.pivot(index="block", columns="task", values="n_features_coverage_ge_5pct").reindex(["A", "B", "C", "D", "E"])
    pivot.plot(kind="bar", ax=ax, color=[GREEN, BLUE, ORANGE])
    ax.axhline(5, color=ORANGE, linestyle="--", linewidth=1)
    ax.set_title("EXP-16｜训练覆盖达到 5% 的候选列数")
    ax.set_ylabel("列数")
    ax.set_xlabel("特征块")
    ax.legend(title="任务", frameon=False)
    ax.grid(axis="y", alpha=0.25)
    save(fig, "block_readiness.png", "达到 5 列且覆盖足够，才允许进入 EXP-17 单块消融。")
    print("EXP-16 figures written")


if __name__ == "__main__":
    main()
