"""EXP-00: plot input fingerprints and recorded runtime versions."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter, LogLocator

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE / "code"))
from bootstrap import COVERAGE, DAILY, MINUTE, STUB_SLEEP, load_modules
from report_style import BG, GREEN, INK, LINE, MUTED, ORANGE, TEAL, save, setup

OUT = Path(__file__).resolve().parent
FIG = OUT / "figures"
EXPECTED = {
    MINUTE: "6383123a3beab0b1924588a178beb0a93ba372575b03f1dfe1002c96204da4fa",
    DAILY: "1e7de019ce3b2ca6500043b8749e1664802b17eac38a8860e679f55891864ce5",
    COVERAGE: "602d884a0de76709e0d7cf3c24a2d26eeece7c7638fe59dbf91cf987f549e15a",
}
LABELS = {
    MINUTE: "分钟原始表",
    DAILY: "日级状态表",
    COVERAGE: "任务覆盖表",
}
BAR_COLOR = {MINUTE: GREEN, DAILY: TEAL, COVERAGE: ORANGE}


def sha256(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def fingerprint_rows() -> pd.DataFrame:
    manifest = pd.read_csv(OUT / "input_manifest.csv")
    rows = []
    for path, expected in EXPECTED.items():
        if not path.exists():
            raise SystemExit(f"缺少输入文件: {path}")
        digest = sha256(path)
        rel = str(path.relative_to(PACKAGE))
        recorded = manifest.loc[manifest.path.eq(rel)]
        if recorded.empty:
            raise SystemExit(f"input_manifest.csv 缺少 {rel}")
        rec = recorded.iloc[0]
        match = digest == expected == rec.sha256 and int(rec.bytes) == path.stat().st_size
        rows.append({
            "path": path, "label": LABELS[path], "bytes": int(path.stat().st_size),
            "mb": path.stat().st_size / 1e6, "sha256": digest, "match": match,
        })
    if not all(row["match"] for row in rows):
        raise SystemExit("EXP-00 指纹图失败：输入哈希或清单不一致")
    if not STUB_SLEEP.exists():
        raise SystemExit(f"缺少睡眠占位文件: {STUB_SLEEP}")
    return pd.DataFrame(rows)


def plot_fingerprints(rows: pd.DataFrame) -> None:
    env = json.loads((OUT / "environment.json").read_text(encoding="utf-8"))
    fig, axes = plt.subplots(1, 2, figsize=(11.6, 5.0), gridspec_kw={"width_ratios": [1.35, 1]})
    y = list(range(len(rows)))
    axes[0].barh(y, rows.mb, color=[BAR_COLOR[p] for p in rows.path], height=0.62)
    axes[0].set_yticks(y, rows.label)
    axes[0].set_xscale("log")
    axes[0].xaxis.set_major_locator(LogLocator(base=10))
    axes[0].xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}"))
    axes[0].set_xlabel("文件大小（MB）")
    axes[0].set_title("三份核心输入均记录 SHA256")
    for i, rec in enumerate(rows.itertuples()):
        axes[0].text(rec.mb * 1.08, y[i], f"{rec.mb:.3f} MB", va="center", fontsize=9, color=INK)
    axes[0].grid(axis="x", alpha=0.25, color=LINE)

    axes[1].axis("off")
    axes[1].set_title("运行环境", loc="left")
    axes[1].text(0.0, 0.92, f"Python {env['python']}", fontsize=16, color=GREEN, transform=axes[1].transAxes)
    ypos = 0.78
    for name, value in env["libraries"].items():
        axes[1].text(0.0, ypos, name, fontsize=11, color=INK, transform=axes[1].transAxes)
        axes[1].text(0.72, ypos, str(value), fontsize=11, color=INK, transform=axes[1].transAxes)
        axes[1].plot([0.0, 0.95], [ypos - 0.035, ypos - 0.035], color=LINE, transform=axes[1].transAxes, clip_on=False)
        ypos -= 0.10
    fig.suptitle("输入指纹与运行环境已登记", fontsize=13, color=INK)
    save(
        fig, FIG / "input_fingerprint_and_environment.png",
        "三份输入哈希与 EXPECTED、input_manifest.csv 一致。sleep_events 仍是表头占位。输入固定只保证比较可比，不代表模型已经有效。",
    )


def main() -> None:
    _, engine = load_modules()
    setup(engine)
    FIG.mkdir(parents=True, exist_ok=True)
    rows = fingerprint_rows()
    plot_fingerprints(rows)
    (FIG / "README.md").write_text(
        "# EXP-00 图\n\n"
        "这张图按汇报 PPT 的画法，同时看输入文件大小、SHA256 是否登记，以及 Python 和依赖版本。\n\n"
        "- `input_fingerprint_and_environment.png`：三份核心输入指纹与当前环境版本。\n\n"
        "图只回答一个问题。配套数字在上一级目录的 CSV 和 JSON 里。\n",
        encoding="utf-8",
    )
    print("EXP-00 figures done")


if __name__ == "__main__":
    main()
