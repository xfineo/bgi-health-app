"""EXP-11 figures: can RHR, HRmax and RMSSD legally support personal-state features?"""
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
ITEM_LABEL = {
    "daily.rhr_median": "日表静息心率\nrhr_median",
    "minute.rest_bpm": "分钟 rest_bpm",
    "HRmax": "可靠 HRmax",
    "daily.night_rmssd_median": "夜间 RMSSD",
    "daily.rhr_max": "日表 rhr_max",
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


def require_csv(name: str) -> pd.DataFrame:
    path = OUT / name
    if not path.exists():
        raise SystemExit(f"缺少 {path}")
    return pd.read_csv(path)


def plot_coverage(report: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 5.0))
    daily = report[report.item.isin(["daily.rhr_median", "daily.night_rmssd_median", "daily.rhr_max", "HRmax"])]
    y = np.arange(len(daily))[::-1]
    rates = [0.0 if rec.n == 0 else 100.0 * rec.non_null / rec.n for rec in daily.itertuples()]
    colors = [GREEN if rec.usable else ORANGE for rec in daily.itertuples()]
    axes[0].barh(y, rates, color=colors, height=0.62)
    axes[0].set_yticks(y, [ITEM_LABEL[item] for item in daily.item])
    axes[0].set_xlim(0, 125)
    axes[0].set_xlabel("覆盖率（%）")
    axes[0].set_title("日级个人状态来源")
    for i, rec in enumerate(daily.itertuples()):
        note = "无可靠来源" if rec.n == 0 else f"{int(rec.non_null)}/{int(rec.n)}"
        axes[0].text(rates[i] + 1.5, y[i], note, va="center", fontsize=8)
    axes[0].grid(axis="x", alpha=0.25, color=LINE)

    rest = report[report.item.eq("minute.rest_bpm")].iloc[0]
    axes[1].bar([0], [100.0 * rest.non_null / rest.n], color=ORANGE, width=0.45)
    axes[1].set_xticks([0], ["minute.rest_bpm"])
    axes[1].set_ylim(0, 12)
    axes[1].set_ylabel("分钟表覆盖率（%）")
    axes[1].set_title("分钟静息通道不能直接当 HRR 分母")
    axes[1].text(0, 100.0 * rest.non_null / rest.n + 0.4, f"{int(rest.non_null):,}/{int(rest.n):,}", ha="center")
    axes[1].grid(axis="y", alpha=0.25, color=LINE)
    fig.suptitle("静息心率、RMSSD 和最大心率能不能合法支持 HRR", fontsize=13, color=INK)
    fig.text(
        0.5, -0.05,
        "绿色表示可保留为候选，橙色表示当前不能进入模型。分钟 rest_bpm 的分母是 P001 分钟表行数，不能和日表覆盖或 W001 横比。",
        ha="center", fontsize=9, color=MUTED,
    )
    save(fig, "hrr_channel_coverage.png")


def plot_hrmax_scan(scan: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(9.2, 4.8))
    labels, values, colors = [], [], []
    for rec in scan.itertuples():
        hit = rec.matched_column if isinstance(rec.matched_column, str) and rec.matched_column else "无命中列"
        labels.append(f"{rec.source_file}\n{hit}")
        values.append(0.0 if rec.n == 0 else 100.0 * rec.non_null / rec.n)
        colors.append(GREEN if rec.reliable_hrmax else ORANGE)
    y = np.arange(len(labels))[::-1]
    ax.barh(y, values, color=colors, height=0.55)
    ax.set_yticks(y, labels)
    ax.set_xlim(0, 125)
    ax.set_xlabel("非空覆盖率（%）")
    ax.set_title("当前输入列扫描有没有找到可靠 HRmax")
    for i, rec in enumerate(scan.itertuples()):
        status = "可靠 HRmax" if rec.reliable_hrmax else "不是可靠 HRmax"
        ax.text(values[i] + 1.5, y[i], status, va="center", fontsize=8)
    ax.grid(axis="x", alpha=0.25, color=LINE)
    fig.text(
        0.5, -0.05,
        "扫描只命中 rhr_max，它是静息心率窗口最大值，不是运动最大心率。协议禁止用 220-年龄补 HRmax，所以本实验停在审计。",
        ha="center", fontsize=9, color=MUTED,
    )
    save(fig, "hrmax_scan_result.png")


def main() -> None:
    setup()
    report = require_csv("hrr_feature_report.csv")
    scan = require_csv("hrmax_column_scan.csv")
    if bool(scan.reliable_hrmax.any()):
        raise SystemExit("发现可靠 HRmax 候选，停止画“不能构造 HRR”的图，先复核扫描结果")
    plot_coverage(report)
    plot_hrmax_scan(scan)
    (FIG / "README.md").write_text(
        "# EXP-11 图\n\n"
        "这两张图回答：静息心率、最大心率和 RMSSD 能否合法支持个人状态特征。\n\n"
        "- `hrr_channel_coverage.png`：RHR、分钟 rest_bpm、夜间 RMSSD 和 HRmax 的覆盖与可用性。\n"
        "- `hrmax_scan_result.png`：当前输入列扫描是否找到可靠 HRmax。\n\n"
        "图只回答一个问题。配套数字在 `hrr_feature_report.csv` 和 `hrmax_column_scan.csv`。\n",
        encoding="utf-8",
    )
    print("EXP-11 figures done")


if __name__ == "__main__":
    main()
