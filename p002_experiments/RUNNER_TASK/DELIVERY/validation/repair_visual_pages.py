from __future__ import annotations

import io
import os
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.font_manager import FontProperties
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "validation" / "rendered_pages" / "full"
OUT.mkdir(parents=True, exist_ok=True)

W, H = 1920, 1080
BG = "#F7F5F0"
INK = "#202B2A"
MUTED = "#66716D"
GREEN = "#206354"
GREEN_2 = "#2F7C68"
PALE = "#E8F0EB"
ORANGE = "#C66A38"
ORANGE_PALE = "#F6EBE2"
BLUE = "#42717E"
WHITE = "#FCFCF9"
GRID = "#DADFD8"
REGULAR = os.environ["DAIMON_CJK_FONT_REGULAR"]
BOLD = os.environ["DAIMON_CJK_FONT_BOLD"]
FP = FontProperties(fname=REGULAR)
FP_BOLD = FontProperties(fname=BOLD)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(BOLD if bold else REGULAR, size)


def page(kicker: str, title: str, title_size: int = 54) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.text((100, 58), kicker, font=font(25, True), fill=GREEN)
    d.text((100, 112), title, font=font(title_size, True), fill=INK)
    return im, d


def rect(d: ImageDraw.ImageDraw, box, fill=WHITE, outline=GREEN, width=2):
    d.rectangle(box, fill=fill, outline=outline, width=width)


def center(d: ImageDraw.ImageDraw, box, text: str, size=27, color=INK, bold=False, spacing=8):
    x1, y1, x2, y2 = box
    d.multiline_text(
        ((x1 + x2) / 2, (y1 + y2) / 2),
        text,
        font=font(size, bold),
        fill=color,
        anchor="mm",
        align="center",
        spacing=spacing,
    )


def arrow(d: ImageDraw.ImageDraw, start, end, color=MUTED, width=3, head=13):
    x1, y1 = start
    x2, y2 = end
    d.line((x1, y1, x2, y2), fill=color, width=width)
    if abs(x2 - x1) >= abs(y2 - y1):
        sign = 1 if x2 >= x1 else -1
        points = [(x2, y2), (x2 - sign * head, y2 - head * 0.65), (x2 - sign * head, y2 + head * 0.65)]
    else:
        sign = 1 if y2 >= y1 else -1
        points = [(x2, y2), (x2 - head * 0.65, y2 - sign * head), (x2 + head * 0.65, y2 - sign * head)]
    d.polygon(points, fill=color)


def elbow_arrow(d: ImageDraw.ImageDraw, points, color=MUTED, width=3, head=13):
    d.line(points, fill=color, width=width, joint="curve")
    (x1, y1), (x2, y2) = points[-2], points[-1]
    arrow(d, (x1, y1), (x2, y2), color=color, width=width, head=head)


def table(d: ImageDraw.ImageDraw, x: int, y: int, widths: list[int], headers: list[str], rows: list[list[str]],
          header_h=68, row_h=70, body_size=24, aligns: list[str] | None = None):
    total_w = sum(widths)
    rect(d, (x, y, x + total_w, y + header_h), fill=GREEN, outline=GREEN, width=1)
    xpos = x
    for i, (w, text) in enumerate(zip(widths, headers)):
        center(d, (xpos, y, xpos + w, y + header_h), text, size=25, color=WHITE, bold=True)
        xpos += w
    aligns = aligns or ["left"] * len(widths)
    for r, row in enumerate(rows):
        top = y + header_h + r * row_h
        fill = WHITE if r % 2 == 0 else PALE
        rect(d, (x, top, x + total_w, top + row_h), fill=fill, outline=GRID, width=1)
        xpos = x
        for w, text, align in zip(widths, row, aligns):
            if align == "center":
                center(d, (xpos + 8, top, xpos + w - 8, top + row_h), text, size=body_size)
            else:
                d.multiline_text((xpos + 18, top + row_h / 2), text, font=font(body_size), fill=INK,
                                 anchor="lm", spacing=6)
            xpos += w


def save(im: Image.Image, number: int):
    path = OUT / f"page-{number}.png"
    im.save(path, optimize=True)
    print(path)


def chart_image(size: tuple[int, int], kind: str) -> Image.Image:
    w, h = size
    fig = plt.figure(figsize=(w / 160, h / 160), dpi=160, facecolor=BG)
    ax = fig.add_subplot(111)
    ax.set_facecolor(BG)
    if kind == "pace":
        fig.subplots_adjust(left=0.09, right=0.98, top=0.94, bottom=0.18)
        distance = np.arange(0, 11)
        stable = np.full_like(distance, 6.0, dtype=float)
        fading = np.linspace(5.5, 6.5, len(distance))
        ax.plot(distance, stable, color=GREEN_2, lw=3, marker="o", ms=6, label="稳定")
        ax.plot(distance, fading, color=ORANGE, lw=3, marker="o", ms=6, label="前快后慢")
        ax.set_xlim(0, 10)
        ax.set_ylim(5.2, 6.8)
        ax.set_xticks(np.arange(0, 11, 2))
        ax.set_xlabel("距离（km）", fontproperties=FP, fontsize=15, color=INK)
        ax.set_ylabel("配速（min/km）", fontproperties=FP, fontsize=15, color=INK)
        ax.legend(prop=FP, fontsize=14, loc="upper left", frameon=False, ncol=2)
    elif kind == "mae":
        fig.subplots_adjust(left=0.10, right=0.98, top=0.93, bottom=0.20)
        groups = np.arange(2)
        previous = [9.433, 23.650]
        median = [7.373, 19.600]
        bw = 0.32
        b1 = ax.bar(groups - bw / 2, previous, bw, color=BLUE, label="上一场")
        b2 = ax.bar(groups + bw / 2, median, bw, color=GREEN, label="近3场中位数")
        ax.bar_label(b1, fmt="%.3f", padding=5, fontsize=13, color=INK)
        ax.bar_label(b2, fmt="%.3f", padding=5, fontsize=13, color=INK)
        ax.set_xticks(groups, ["开发期前向验证", "最终测试（1场）"], fontproperties=FP, fontsize=14)
        ax.set_ylim(0, 26)
        ax.set_yticks([0, 5, 10, 15, 20, 25])
        ax.set_ylabel("MAE（分钟）", fontproperties=FP, fontsize=15, color=INK)
        ax.legend(prop=FP, fontsize=14, loc="upper left", frameon=False, ncol=2)
    else:
        raise ValueError(kind)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=12)
    for label in ax.get_yticklabels():
        label.set_fontproperties(FP)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=160, facecolor=BG)
    plt.close(fig)
    buf.seek(0)
    return Image.open(buf).convert("RGB")


def build_8():
    im, d = page("07｜规划路线的一天", "把“想去哪里”拆成“何时到点、是否跟得上计划”", 52)
    nodes = [
        ((150, 255, 310, 365), "起点", GREEN, WHITE),
        ((590, 255, 790, 365), "CP1\n累计 5 km", WHITE, INK),
        ((1030, 255, 1230, 365), "CP2\n累计 10 km", WHITE, INK),
        ((1440, 255, 1600, 365), "终点", ORANGE, WHITE),
    ]
    for i in range(len(nodes) - 1):
        left = nodes[i][0]
        right = nodes[i + 1][0]
        arrow(d, (left[2] + 8, 310), (right[0] - 10, 310), color=BLUE, width=4, head=15)
    for box, text, fill, color in nodes:
        rect(d, box, fill=fill, outline=GREEN if fill != ORANGE else ORANGE, width=2)
        center(d, box, text, size=28, color=color, bold=fill in (GREEN, ORANGE))
    d.text((590, 220), "逐段预测到达时间", font=font(23), fill=MUTED)
    table(d, 110, 475, [500, 650, 550], ["用户设置", "系统计算", "用户看到"], [
        ["路线＋检查点", "逐段预测到达时间", "预计何时到点"],
        ["检查点＋目标时刻", "目标时刻－预计到达时刻", "计划余量，可正可负"],
        ["临时改路线／目标", "新版本重新估计", "旧预测保留"],
    ], header_h=76, row_h=92, body_size=25)
    d.text((110, 930), "自设目标的计划余量，与正式比赛的官方关门余量，是两套不同规则。", font=font(22), fill=MUTED)
    save(im, 8)


def build_13():
    im, d = page("12｜历史活动与逐段过程", "整场平均只能告诉结果，逐段记录才能解释过程", 52)
    d.text((100, 210), "同样约 6 分配速，两种完全不同的过程（示意，非实测）", font=font(25, True), fill=GREEN)
    chart = chart_image((1110, 540), "pace")
    im.paste(chart, (100, 285))
    table(d, 1320, 300, [220, 300], ["层级", "用途"], [
        ["整场活动", "历史表现与负荷"],
        ["每公里 Lap", "下一段／疲劳"],
        ["连续轨迹点", "动态更新与降级"],
    ], header_h=80, row_h=125, body_size=23)
    d.multiline_text((100, 905), "平均数相同，下一次预测和疲劳解释却不同。\n所以要保留原始 TCX／FIT、Lap 和轨迹点，而不只是平均成绩。",
                     font=font(25), fill=INK, spacing=12)
    save(im, 13)


def build_22():
    im, d = page("模型图解 01｜整体框架", "三条主线汇入运动中预测，再由复盘与治理持续更新", 50)
    labels = ["档案", "历史训练", "路线", "实时流", "环境", "主观状态"]
    x0, y0, cell_w = 100, 195, 1720 // 6
    for i, label in enumerate(labels):
        box = (x0 + i * cell_w, y0, x0 + (i + 1) * cell_w, y0 + 62)
        rect(d, box, fill=WHITE if i % 2 == 0 else PALE, outline=GRID, width=1)
        center(d, box, label, size=26, bold=True)
    arrow(d, (960, 263), (960, 292), color=GREEN, width=3)
    rect(d, (380, 300, 1540, 362), fill=GREEN, outline=GREEN)
    center(d, (380, 300, 1540, 362), "M00  数据契约、质量与路线映射", size=29, color=WHITE, bold=True)

    columns = [110, 710, 1310]
    headers = ["开跑前目标与计划", "实时心率与疲劳", "恢复与下一次"]
    for x, text in zip(columns, headers):
        rect(d, (x, 405, x + 500, 461), fill=PALE if x != 710 else ORANGE_PALE,
             outline=GREEN if x != 710 else ORANGE)
        center(d, (x, 405, x + 500, 461), text, size=27, bold=True)
    d.line((360, 384, 1560, 384), fill=MUTED, width=3)
    arrow(d, (960, 362), (960, 384), color=MUTED, width=3)
    for x in (360, 960, 1560):
        arrow(d, (x, 384), (x, 400), color=MUTED, width=3, head=10)

    left_items = ["F12  日常训练建议", "F01／F02  比赛成绩参考", "F03  目标 T 分段"]
    for i, text in enumerate(left_items):
        box = (110, 480 + i * 70, 610, 536 + i * 70)
        rect(d, box, fill=WHITE, outline=GREEN)
        center(d, box, text, size=25)
    center(d, (710, 480, 1210, 550), "F06／F07  心率与疲劳", size=27, bold=True)
    rect(d, (710, 480, 1210, 550), fill=ORANGE_PALE, outline=ORANGE)
    center(d, (710, 480, 1210, 550), "F06／F07  心率与疲劳", size=27, bold=True)
    d.text((770, 568), "心率曲线｜疲劳漂移｜安全边界", font=font(23), fill=MUTED)
    rect(d, (1310, 480, 1810, 550), fill=WHITE, outline=GREEN)
    center(d, (1310, 480, 1810, 550), "F09／F10  恢复与准备度", size=27, bold=True)
    d.text((1370, 568), "恢复曲线｜下一次训练准备度", font=font(23), fill=MUTED)

    elbow_arrow(d, [(360, 676), (360, 690), (660, 690), (660, 714)], color=GREEN, width=3)
    arrow(d, (960, 620), (960, 714), color=ORANGE, width=3)
    elbow_arrow(d, [(1560, 620), (1560, 690), (1260, 690), (1260, 714)], color=GREEN, width=3)
    rect(d, (340, 722, 1580, 792), fill=ORANGE_PALE, outline=ORANGE, width=3)
    center(d, (340, 722, 1580, 792), "F04／F05  运动中配速、ETA、计划／关门", size=30, bold=True)
    arrow(d, (960, 792), (960, 830), color=GREEN, width=3)
    rect(d, (460, 838, 1460, 900), fill=PALE, outline=GREEN, width=2)
    center(d, (460, 838, 1460, 900), "F08  运动后复盘与历史更新", size=28, bold=True)
    arrow(d, (960, 900), (960, 932), color=GREEN, width=3)
    rect(d, (300, 940, 1620, 1002), fill=GREEN, outline=GREEN, width=2)
    center(d, (300, 940, 1620, 1002), "F11  情景模拟、证据分级、校准、冻结与部署", size=28, color=WHITE, bold=True)
    d.text((100, 1030), "预测日志 → 真实结果 → 前向评估 → 保留／降级／冻结；旧预测不被新数据回写。",
           font=font(21), fill=MUTED)
    save(im, 22)


def build_23():
    im, d = page("模型图解 02｜自由跑架构", "自由跑：共享强度与过程预测，目标按需追加", 52)
    cards = [
        ("F12 日常训练建议", "问卷＋近 5 次训练\n→ 保守强度或历史中位数", PALE, GREEN),
        ("F04 下一赛段", "累计＋上一 Lap\n＋历史曲线\n→ 下一公里配速", WHITE, GREEN),
        ("F05 动态目标", "临时检查点／终点\n→ ETA＋可选计划余量", ORANGE_PALE, ORANGE),
        ("F08 运动后复盘", "预测—实际\n→ 下一次历史更新", WHITE, GREEN),
    ]
    xs = [80, 540, 1000, 1460]
    for i in range(3):
        arrow(d, (xs[i] + 388, 385), (xs[i + 1] - 10, 385), color=MUTED, width=3)
    for x, (title, body, fill, outline) in zip(xs, cards):
        box = (x, 260, x + 380, 510)
        rect(d, box, fill=fill, outline=outline, width=2)
        d.text((x + 24, 294), title, font=font(28, True), fill=INK)
        d.multiline_text((x + 24, 352), body, font=font(24), fill=INK, spacing=13)
    d.text((100, 585), "并行生理轴与降级", font=font(25, True), fill=GREEN)
    table(d, 100, 640, [430, 740, 550], ["模块", "作用", "当前边界"], [
        ["F06 未来心率", "persistence／历史曲线 → 未来心率", "PLANNED；不直接换算完赛"],
        ["F07 疲劳漂移", "配速衰减＋心率漂移＋历史同类段", "PLANNED；不作伤病判断"],
        ["目标不存在／质量异常", "只关闭对应输出，其他预测继续", "S0 或回退到简单基线"],
    ], header_h=62, row_h=64, body_size=23)
    d.text((100, 960), "临时打点／改目标 → plan_version＋1 → 新预测与日志；旧版本不回写。", font=font(22), fill=MUTED)
    save(im, 23)


def build_28():
    im, d = page("F13｜输出语义与用户边界", "目标导航不强行给解：可行、需调整、无可行解、数据不足", 50)
    cards = [
        ((120, 250, 580, 430), "当前状态＋用户目标\n距离／时间／心率／版本", PALE, GREEN),
        ((730, 250, 1190, 430), "候选情景\ncurrent／historical_reference\nrequired／conservative／challenge", WHITE, GREEN),
        ((1340, 250, 1800, 430), "统一求值\n配速＋ETA＋心率＋质量", ORANGE_PALE, ORANGE),
    ]
    arrow(d, (590, 340), (720, 340), color=MUTED, width=3)
    arrow(d, (1200, 340), (1330, 340), color=MUTED, width=3)
    for box, text, fill, outline in cards:
        rect(d, box, fill=fill, outline=outline, width=2)
        center(d, box, text, size=23, spacing=11)
    table(d, 120, 520, [450, 680, 550], ["筛选结果", "用户得到什么", "不能怎样说"], [
        ["可行／需调整", "可行配速范围、ETA、计划余量与原因", "不是最佳配速或到达保证"],
        ["无可行解", "所有候选超限，需改目标或强度", "不强行给一个解"],
        ["数据不足", "S0＋缺什么、为什么不出数", "不把未知当正常"],
    ], header_h=70, row_h=88, body_size=24)
    d.text((120, 945), "心率参考上限不是医学危险阈值；预测视野内未触限不等于全程不触限。", font=font(22), fill=MUTED)
    save(im, 28)


def build_31():
    im, d = page("30｜真实证据与占位验证", "真实 EXP-01 有初步结果；占位测试只验证工程链路", 52)
    d.text((100, 210), "EXP-01｜全马净计时 MAE（分钟）", font=font(25, True), fill=GREEN)
    d.text((1170, 210), "占位工程验证", font=font(25, True), fill=GREEN)
    chart = chart_image((1040, 550), "mae")
    im.paste(chart, (100, 275))
    table(d, 1170, 275, [350, 250], ["检查项", "结果"], [
        ["自动化测试", "15 项通过"],
        ["独立活动", "3 场"],
        ["预测窗口", "123 个"],
        ["production_ready", "false"],
    ], header_h=78, row_h=82, body_size=24, aligns=["left", "center"])
    d.multiline_text((1170, 800), "占位数据用于验证计算、S0、回退、目标版本和真实 CSV 替换。\n它不是实际用户数据，不用于证明模型有效或 launch。",
                     font=font(22), fill=MUTED, spacing=10)
    d.text((100, 885), "来源：EXP-01 T−7d。开发期 5 场；最终测试仅深圳 1 场，不能外推为普遍性能。",
           font=font(22), fill=MUTED)
    save(im, 31)


if __name__ == "__main__":
    build_8()
    build_13()
    build_22()
    build_23()
    build_28()
    build_31()
