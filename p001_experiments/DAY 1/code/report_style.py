"""Shared report-figure style aligned with the Day 1 PPT decks."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

BG = "#F7F5F0"
INK = "#202622"
GREEN = "#1F5A4C"
TEAL = "#2F6F8F"
ORANGE = "#C76435"
MUTED = "#737970"
LINE = "#D5D8D0"
BLUE = "#1872B6"
SPLIT_COLOR = {"训练": GREEN, "验证": TEAL, "历史开发": ORANGE, "测试": ORANGE}


def setup(engine) -> None:
    plt.rcParams.update({
        "font.sans-serif": engine.plt.rcParams["font.sans-serif"],
        "axes.unicode_minus": False,
        "figure.facecolor": BG,
        "axes.facecolor": BG,
        "text.color": INK,
        "axes.labelcolor": INK,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "axes.edgecolor": LINE,
        "font.size": 10,
    })


def save(fig, path: Path, note: str | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if note:
        fig.text(0.5, -0.10, note, ha="center", fontsize=9, color=MUTED)
    fig.savefig(path, dpi=160, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
