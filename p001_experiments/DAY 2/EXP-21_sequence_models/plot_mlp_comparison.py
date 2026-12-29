"""EXP-21 figures: did a small MLP or 30-minute sequence beat ExtraTrees?"""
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
LABELS = {"ExtraTrees": "ExtraTrees", "MLP_tabular": "同特征 MLP", "MLP_sequence": "30 分钟序列 MLP"}
SPLIT_ZH = {"validation": "验证集", "historical_development": "历史开发集"}


def main() -> None:
    _, engine = load_modules()
    apply_fonts(engine)
    plt.rcParams.update({
        "figure.facecolor": BG, "axes.facecolor": BG, "text.color": INK,
        "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
        "axes.edgecolor": LINE, "font.size": 10,
    })
    FIG.mkdir(parents=True, exist_ok=True)
    table = pd.read_csv(OUT / "mlp_comparison.csv")
    for split, filename in (
        ("validation", "validation_mlp_comparison.png"),
        ("historical_development", "historical_development_mlp_comparison.png"),
    ):
        z = table[table.split.eq(split)].set_index("variant").loc[["ExtraTrees", "MLP_tabular", "MLP_sequence"]]
        fig, ax = plt.subplots(figsize=(8.0, 4.8))
        names = [LABELS[v] for v in z.index]
        ax.bar(names, z.mae, color=[GREEN, ORANGE, BLUE])
        ax.set_title(f"EXP-21｜任务 2 {SPLIT_ZH[split]} MLP 对照")
        ax.set_ylabel("会话等权 MAE（bpm）")
        ax.grid(axis="y", alpha=0.25)
        for i, value in enumerate(z.mae):
            ax.text(i, value + 0.05, f"{value:.3f}", ha="center")
        fig.text(
            0.5, -0.08,
            "MAE 越低越好。当前只使用 seed=42；多个 MLP 达到 80 轮上限，结果按负结果停止。",
            ha="center", fontsize=9, color=MUTED,
        )
        fig.savefig(FIG / filename, dpi=160, bbox_inches="tight", facecolor=BG)
        plt.close(fig)
    print("EXP-21 figures written")


if __name__ == "__main__":
    main()
