"""EXP-07 figures: does ExtraTrees still beat the strongest simple curve?"""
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
DEPLOYABLE = (
    "persistence", "historical_median", "recent5_median", "historical_curve", "damped_trend",
)
METHOD_LABEL = {
    "v1_extratrees": "v1 ExtraTrees",
    "persistence": "持久性",
    "historical_median": "历史中位数",
    "recent5_median": "recent5",
    "historical_curve": "历史曲线",
    "damped_trend": "阻尼趋势",
}
FOLD_LABEL = {
    "F0_original": "原切分",
    "F1_back_6m": "回退6个月",
    "F2_back_12m": "回退12个月",
}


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


def require(path: Path) -> Path:
    if not path.exists():
        raise SystemExit(f"缺少上游结果: {path}")
    return path


def development_table() -> pd.DataFrame:
    metrics = pd.read_csv(require(PACKAGE / "EXP-03_eval_baselines" / "metrics_comparison.csv"))
    rows = []
    for task in (1, 2, 3):
        z = metrics[(metrics.task == task) & (metrics.split == "historical_development")]
        v1 = z[z.method == "v1_extratrees"].iloc[0]
        baselines = z[z.method.isin(DEPLOYABLE) & z.deployable.eq(True)]
        strongest = baselines.loc[baselines.mae.idxmin()]
        rows.append({
            "task": task,
            "v1_mae": float(v1.mae),
            "baseline": strongest.method,
            "baseline_mae": float(strongest.mae),
            "delta": float(v1.mae - strongest.mae),
            "sessions": int(v1.sessions),
        })
    return pd.DataFrame(rows)


def plot_model_vs_baseline(table: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(8.8, 5.0))
    x = np.arange(len(table))
    ax.bar(x - 0.18, table.v1_mae, 0.36, color=BLUE, label="v1 ExtraTrees")
    ax.bar(x + 0.18, table.baseline_mae, 0.36, color=ORANGE, label="最强可部署简单基线")
    for i, rec in table.iterrows():
        ax.text(i - 0.18, rec.v1_mae + 0.25, f"{rec.v1_mae:.2f}", ha="center", fontsize=8)
        ax.text(i + 0.18, rec.baseline_mae + 0.25, f"{rec.baseline_mae:.2f}", ha="center", fontsize=8)
        ax.text(
            i, max(rec.v1_mae, rec.baseline_mae) + 1.35,
            f"{METHOD_LABEL[rec.baseline]}\n差 {rec.delta:+.2f} bpm\n{int(rec.sessions)} 场",
            ha="center", va="bottom", fontsize=8, color=INK,
        )
    ax.set_xticks(x, [f"任务 {t}" for t in table.task])
    ax.set_ylabel("历史开发会话等权 MAE（bpm）")
    ax.set_ylim(0, max(table.v1_mae.max(), table.baseline_mae.max()) + 6.0)
    ax.set_title("原切分上，复杂模型有没有超过最强简单曲线")
    ax.legend(frameon=False, fontsize=8)
    ax.grid(axis="y", alpha=0.25, color=LINE)
    fig.text(
        0.5, -0.05,
        "前一分钟参照不是可部署基线，所以不画进本图。任务 3 只有 4 场，历史曲线更低也不能写成模型失败或成功的定论。",
        ha="center", fontsize=9, color=MUTED,
    )
    save(fig, "model_vs_strongest_baseline.png")


def plot_rolling() -> None:
    rolling = pd.read_csv(require(PACKAGE / "EXP-06_rolling_splits" / "rolling_summary.csv"))
    fig, axes = plt.subplots(1, 3, figsize=(12.6, 4.6), sharey=True)
    folds = ["F0_original", "F1_back_6m", "F2_back_12m"]
    x = np.arange(len(folds))
    for ax, task in zip(axes, (1, 2, 3)):
        z = rolling[rolling.task == task].set_index("fold").loc[folds]
        colors = [GREEN if delta < 0 else ORANGE for delta in z.delta_vs_baseline]
        ax.bar(x, z.delta_vs_baseline, color=colors, width=0.62)
        ax.axhline(0, color=INK, linewidth=1)
        ax.axhline(-0.1, color=MUTED, linewidth=1, linestyle="--")
        for i, rec in enumerate(z.itertuples()):
            offset = 0.28 if rec.delta_vs_baseline >= 0 else -0.28
            va = "bottom" if rec.delta_vs_baseline >= 0 else "top"
            ax.text(
                i, rec.delta_vs_baseline + offset,
                f"{rec.delta_vs_baseline:+.2f}\n{int(rec.sessions)}场",
                ha="center", va=va, fontsize=8,
            )
        ax.set_xticks(x, [FOLD_LABEL[f] for f in folds], rotation=15)
        ax.set_title(f"任务 {task}")
        ax.set_ylim(-8.4, 4.6)
        ax.grid(axis="y", alpha=0.25, color=LINE)
    axes[0].set_ylabel("模型 MAE - 最强简单基线（bpm）")
    fig.suptitle("跨期之后，复杂模型是否仍稳定超过最强简单基线", fontsize=13, color=INK)
    fig.text(
        0.5, -0.06,
        "负值表示模型更好。任务 2 三次都为负；任务 1 在回退后翻转；任务 3 队列随切分变化，不能直接排名。虚线是 -0.1 bpm。",
        ha="center", fontsize=9, color=MUTED,
    )
    save(fig, "rolling_delta_vs_strongest.png")


def plot_win_rate() -> None:
    wins = pd.read_csv(require(PACKAGE / "EXP-03_eval_baselines" / "session_win_rate.csv"))
    fig, ax = plt.subplots(figsize=(8.4, 4.8))
    x = np.arange(len(wins))
    ax.bar(x - 0.25, wins.wins, 0.25, color=GREEN, label="模型更好")
    ax.bar(x, wins.losses, 0.25, color=ORANGE, label="基线更好")
    ax.bar(x + 0.25, wins.ties, 0.25, color=MUTED, label="持平")
    for i, rec in enumerate(wins.itertuples()):
        ax.text(i - 0.25, rec.wins + 0.4, str(int(rec.wins)), ha="center", fontsize=8)
        ax.text(i, rec.losses + 0.4, str(int(rec.losses)), ha="center", fontsize=8)
        ax.text(i + 0.25, rec.ties + 0.4, str(int(rec.ties)), ha="center", fontsize=8)
        ax.text(i, max(rec.wins, rec.losses, rec.ties) + 2.0, f"{int(rec.sessions)} 场", ha="center", fontsize=8)
    ax.set_ylim(0, max(wins.wins.max(), wins.losses.max()) + 5)
    ax.set_xticks(x, [f"任务 {int(t)}" for t in wins.task])
    ax.set_ylabel("场次数")
    ax.set_title("原切分历史开发集：模型相对历史曲线的逐场胜负")
    ax.legend(frameon=False, fontsize=8)
    ax.grid(axis="y", alpha=0.25, color=LINE)
    fig.text(
        0.5, -0.04,
        "任务 1 为 17 胜 14 负，优势并不一边倒。任务 3 只有 4 场，胜负只能观察。",
        ha="center", fontsize=9, color=MUTED,
    )
    save(fig, "session_win_rate.png")


def main() -> None:
    setup()
    require(PACKAGE / "EXP-12_task1_curves" / "task1_curve_baselines.csv")
    require(PACKAGE / "EXP-13_recovery_baselines" / "recovery_baseline_report.csv")
    table = development_table()
    plot_model_vs_baseline(table)
    plot_rolling()
    plot_win_rate()
    (FIG / "README.md").write_text(
        "# EXP-07 图\n\n"
        "这三张图回答：ExtraTrees 相对简单历史曲线是否仍有不可替代的增益。\n\n"
        "- `model_vs_strongest_baseline.png`：原切分历史开发集上，v1 与最强可部署简单基线的 MAE。\n"
        "- `rolling_delta_vs_strongest.png`：三个滚动切分里，模型相对当期最强简单基线的差值。\n"
        "- `session_win_rate.png`：原切分上模型相对历史曲线的逐场胜负。\n\n"
        "本目录不重新训练。数字来自 EXP-03、EXP-06、EXP-12 和 EXP-13。前一分钟参照不作为可部署基线。\n",
        encoding="utf-8",
    )
    print("EXP-07 figures done")


if __name__ == "__main__":
    main()
