"""EXP-14: plot PCA/PLS validation curves and development comparison."""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE / "code"))
from bootstrap import load_modules
from report_style import BLUE, GREEN, INK, LINE, ORANGE, save, setup

OUT = Path(__file__).resolve().parent
FIG = OUT / "figures"


def main() -> None:
    _, engine = load_modules()
    setup(engine)
    FIG.mkdir(parents=True, exist_ok=True)
    table = pd.read_csv(OUT / "feature_selection_comparison.csv")
    fig, axes = plt.subplots(1, 3, figsize=(12.6, 4.6))
    for ax, task in zip(axes, (1, 2, 3)):
        z = table[(table.task == task) & (table.split == "validation")]
        locked = float(z[z.variant == "locked"].iloc[0].mae)
        ax.axhline(locked, color=BLUE, linestyle="--", linewidth=1.2, label="锁定特征")
        for prefix, color, label in (("PCA", ORANGE, "PCA"), ("PLS", GREEN, "PLS")):
            xs, ys = [], []
            for n in (2, 4, 8):
                row = z[z.variant == f"{prefix}_{n}"]
                if row.empty:
                    continue
                xs.append(n)
                ys.append(float(row.iloc[0].mae))
            ax.plot(xs, ys, marker="o", color=color, label=label)
        ax.set_xticks([2, 4, 8])
        ax.set_title(f"任务 {task} 验证集")
        ax.set_xlabel("成分数")
        ax.set_ylabel("MAE（bpm）")
        ax.grid(alpha=0.25, color=LINE)
    axes[0].legend(frameon=False, fontsize=8)
    fig.suptitle("PCA / PLS 在验证集上的成分数曲线", fontsize=13, color=INK)
    save(
        fig, FIG / "pca_pls_validation_components.png",
        "任务 1、2 的 PLS_8 验证集更好。任务 3 没有超过锁定特征。选型只把验证最优变体拿到历史开发集复核。",
    )

    fig, ax = plt.subplots(figsize=(8.8, 4.8))
    x = np.arange(3)
    locked, pls = [], []
    for task in (1, 2, 3):
        z = table[(table.task == task) & (table.split == "historical_development")]
        locked.append(float(z[z.variant == "locked"].iloc[0].mae))
        row = z[z.variant == "PLS_8"]
        pls.append(float(row.iloc[0].mae) if not row.empty else np.nan)
    ax.bar(x - 0.18, locked, 0.36, color=BLUE, label="锁定特征")
    for i, value in enumerate(locked):
        ax.text(i - 0.18, value + 0.18, f"{value:.2f}", ha="center", fontsize=8, color=INK)
    for i, value in enumerate(pls):
        if np.isnan(value):
            ax.text(i + 0.18, locked[i] * 0.55, "验证集未选出\n降维方案", ha="center", fontsize=8, color=INK)
        else:
            ax.bar(i + 0.18, value, 0.36, color=ORANGE, label="PLS_8" if i == 0 else None)
            ax.text(i + 0.18, value + 0.18, f"{value:.2f}", ha="center", fontsize=8, color=INK)
    ax.set_xticks(x, ["任务 1", "任务 2", "任务 3"])
    ax.set_ylabel("历史开发 MAE（bpm）")
    ax.set_title("验证集最好的 PLS_8，拿到后期没有稳定更好")
    ax.legend(frameon=False, fontsize=8)
    ax.grid(axis="y", alpha=0.25, color=LINE)
    save(
        fig, FIG / "pca_pls_development.png",
        "任务 1 开发集 PLS_8 为 9.78，锁定特征为 9.55。任务 2 两者几乎一样。任务 3 验证集没有选出降维方案。",
    )
    (FIG / "README.md").write_text(
        "# EXP-14 图\n\n"
        "这两张图回答：PCA/PLS 是验证期偶然获益，还是跨期稳定改善。\n\n"
        "- `pca_pls_validation_components.png`：验证集上 PCA/PLS 随成分数变化。\n"
        "- `pca_pls_development.png`：锁定特征与验证最优 PLS_8 的历史开发 MAE。\n\n"
        "各任务原有的逐步 MAE 图仍保留。\n",
        encoding="utf-8",
    )
    print("EXP-14 figures done")


if __name__ == "__main__":
    main()
