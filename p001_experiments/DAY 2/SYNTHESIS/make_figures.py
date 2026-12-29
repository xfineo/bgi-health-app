"""DAY 2 synthesis figures from existing CSV results. No training."""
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


def save(fig, name, note):
    fig.text(0.5, -0.08, note, ha="center", fontsize=9, color=MUTED)
    fig.savefig(FIG / name, dpi=160, bbox_inches="tight", facecolor=BG)
    plt.close(fig)


def main() -> None:
    _, engine = load_modules()
    apply_fonts(engine)
    plt.rcParams.update({
        "figure.facecolor": BG, "axes.facecolor": BG, "text.color": INK,
        "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
        "axes.edgecolor": LINE, "font.size": 10,
    })
    FIG.mkdir(parents=True, exist_ok=True)

    gate = pd.read_csv(DAY2 / "EXP-22_task1_curve_gate" / "task1_curve_gate.csv")
    day1 = gate[gate.source.eq("DAY1_EXP-06")]
    fig, ax = plt.subplots(figsize=(8.0, 4.6))
    ax.plot(day1.fold, day1.delta_vs_historical_curve, marker="o", color=GREEN, label="锁定 ExtraTrees")
    ax.axhline(0, color=MUTED, linewidth=1)
    ax.set_title("DAY 2 综合｜任务 1 相对历史开练曲线")
    ax.set_ylabel("ΔMAE（负值更好）")
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=0.25)
    save(fig, "01_task1_curve_gate.png", "任务 1 只在原切分超过历史曲线，新特征不能跳过这道门槛。")

    cohort = pd.read_csv(DAY2 / "EXP-23_task3_recovery_queue" / "recovery_cohort_counts.csv")
    show = cohort[cohort.queue.isin(["train_main", "validation_main", "development_main"])]
    fig, ax = plt.subplots(figsize=(7.6, 4.6))
    ax.bar(["训练", "验证", "历史开发"], show.sessions, color=[GREEN, BLUE, ORANGE])
    ax.set_title("DAY 2 综合｜任务 3 主分析场次")
    ax.set_ylabel("会话数")
    ax.grid(axis="y", alpha=0.25)
    save(fig, "02_task3_main_sessions.png", "历史开发主分析只有 4 场，任务 3 继续不可判定。")

    ready = pd.read_csv(DAY2 / "EXP-16_block_contract" / "block_readiness.csv")
    fig, ax = plt.subplots(figsize=(8.0, 4.6))
    task2 = ready[ready.task.eq(2)]
    ax.bar(task2.block, task2.n_candidate_features, color=[GREEN, BLUE, ORANGE, "#7A5C3E", "#5C6B73"])
    ax.set_title("DAY 2 综合｜任务 2 新 A–E 训练候选列数")
    ax.set_ylabel("列数")
    ax.grid(axis="y", alpha=0.25)
    save(fig, "03_task2_block_counts.png", "契约只说明新块能构造，还没有单块 MAE。")

    mlp = pd.read_csv(DAY2 / "EXP-21_sequence_models" / "mlp_comparison.csv")
    val = mlp[mlp.split.eq("validation")]
    fig, ax = plt.subplots(figsize=(7.8, 4.6))
    ax.bar(["ExtraTrees", "同特征 MLP", "序列 MLP"], val.mae, color=[GREEN, ORANGE, BLUE])
    ax.set_title("DAY 2 综合｜任务 2 验证集神经对照")
    ax.set_ylabel("会话等权 MAE（bpm）")
    ax.grid(axis="y", alpha=0.25)
    save(fig, "04_mlp_negative_result.png", "MLP 没有超过 ExtraTrees，神经扩模停止。")
    print("DAY 2 synthesis figures written")


if __name__ == "__main__":
    main()
