"""EXP-02: plot archive MAE recompute and model-reload point checks."""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE / "code"))
from bootstrap import load_modules
from report_style import GREEN, INK, LINE, ORANGE, save, setup

OUT = Path(__file__).resolve().parent
FIG = OUT / "figures"


def main() -> None:
    _, engine = load_modules()
    setup(engine)
    FIG.mkdir(parents=True, exist_ok=True)
    recheck = pd.read_csv(OUT / "archived_test_recheck.csv")
    reload = pd.read_csv(OUT / "archived_model_reload.csv")
    fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.8), gridspec_kw={"width_ratios": [1.35, 1]})
    x = np.arange(len(recheck))
    axes[0].bar(x - 0.18, recheck.archived_model_mae, 0.36, color=GREEN, label="归档记录")
    axes[0].bar(x + 0.18, recheck.recomputed_model_mae, 0.36, color=ORANGE, label="重新计算")
    for i, rec in enumerate(recheck.itertuples()):
        axes[0].text(i, rec.archived_model_mae + 0.28, f"{rec.archived_model_mae:.3f}", ha="center", fontsize=8)
    axes[0].set_xticks(x, [f"任务 {int(t)}" for t in recheck.task])
    axes[0].set_ylabel("MAE（bpm）")
    axes[0].set_ylim(0, 18.5)
    axes[0].set_title("归档 MAE 与重算结果完全一致")
    axes[0].legend(frameon=False, fontsize=8)
    axes[0].grid(axis="y", alpha=0.25, color=LINE)

    axes[1].axis("off")
    axes[1].set_title("模型回读逐点核对", loc="left")
    ypos = 0.82
    for rec in reload.itertuples():
        axes[1].text(0.0, ypos, f"任务 {int(rec.task)}｜{int(rec.n_points)} 点", fontsize=12, color=INK, transform=axes[1].transAxes)
        axes[1].text(0.0, ypos - 0.10, f"max_abs_diff = {rec.max_abs_diff:.1f}", fontsize=12, color=GREEN, transform=axes[1].transAxes)
        ypos -= 0.28
    fig.suptitle("归档模型可恢复，但不等于独立重训或预测准确", fontsize=13, color=INK)
    save(
        fig, FIG / "archive_mae_and_reload.png",
        "这里证明的是归档回读一致，intersection 口径。不能写成从零重训逐点一致，也不能写成预测已经准确。",
    )
    (FIG / "README.md").write_text(
        "# EXP-02 图\n\n"
        "这张图回答：旧模型和旧指标能否精确恢复。\n\n"
        "- `archive_mae_and_reload.png`：归档 MAE 重算差，以及模型回读逐点差。\n\n"
        "各任务原有的 `mae.png` 和 `hr_quantiles.png` 仍保留，用来看逐步误差和心率分位。\n",
        encoding="utf-8",
    )
    print("EXP-02 figures done")


if __name__ == "__main__":
    main()
