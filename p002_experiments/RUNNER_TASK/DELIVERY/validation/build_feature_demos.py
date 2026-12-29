from __future__ import annotations

import io

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw

from repair_visual_pages import (
    BG, BLUE, BOLD, FP, GREEN, GREEN_2, GRID, INK, MUTED, ORANGE,
    ORANGE_PALE, PALE, WHITE, arrow, center, font, page, rect, save,
)

DISCLAIMER = "预期功能演示｜全部为示意数据，不代表现有模型精度、真实用户结果或当前前端截图。"


def pill(d, box, text, fill=PALE, color=GREEN, size=20):
    d.rounded_rectangle(box, radius=18, fill=fill, outline=None)
    center(d, box, text, size=size, color=color, bold=True)


def button(d, box, text, fill=GREEN, color=WHITE):
    d.rounded_rectangle(box, radius=14, fill=fill)
    center(d, box, text, size=23, color=color, bold=True)


def phone(d, x, y, title, w=500, h=690):
    d.rounded_rectangle((x, y, x + w, y + h), radius=28, fill=WHITE, outline=GREEN, width=3)
    d.rounded_rectangle((x, y, x + w, y + 70), radius=26, fill=GREEN)
    d.rectangle((x, y + 40, x + w, y + 70), fill=GREEN)
    d.text((x + 24, y + 22), title, font=font(25, True), fill=WHITE)
    d.text((x + w - 112, y + 25), "预期界面", font=font(17), fill=WHITE)
    return x + 26, y + 92, w - 52


def small_note(d, x, y, text, width=440, size=19):
    d.multiline_text((x, y), text, font=font(size), fill=MUTED, spacing=7)


def map_mock(d, box, checkpoints=True):
    x1, y1, x2, y2 = box
    d.rounded_rectangle(box, radius=16, fill="#EFF2EC", outline=GRID, width=2)
    for i in range(1, 5):
        y = y1 + i * (y2 - y1) / 5
        d.line((x1 + 15, y, x2 - 15, y + 20), fill="#DDE4DC", width=2)
    for i in range(1, 6):
        x = x1 + i * (x2 - x1) / 6
        d.line((x, y1 + 10, x - 25, y2 - 10), fill="#DDE4DC", width=2)
    points = [(x1 + 45, y2 - 48), (x1 + 110, y2 - 90), (x1 + 155, y1 + 95),
              (x1 + 250, y1 + 55), (x2 - 55, y1 + 110)]
    d.line(points, fill=BLUE, width=7, joint="curve")
    for i, (x, y) in enumerate(points):
        d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=GREEN if i < len(points) - 1 else ORANGE)
        if checkpoints and i in (0, 2, 3, 4):
            label = "起点" if i == 0 else ("终点" if i == 4 else f"CP{i - 1}")
            d.text((x + 14, y - 14), label, font=font(18, True), fill=INK)


def build_37():
    im, d = page("功能演示 01｜自由跑", "我只想自在地跑，也能随时追加一个目标", 50)
    d.text((100, 190), "用户：今天不想设比赛，只想轻松跑；跑起来以后，也可能临时想去某个点。", font=font(24), fill=MUTED)
    xs = [100, 710, 1320]

    x, y, w = phone(d, xs[0], 255, "自由跑｜开跑前")
    pill(d, (x, y, x + 170, y + 38), "今日建议")
    d.text((x, y + 62), "轻松跑 40 分钟", font=font(32, True), fill=INK)
    d.text((x, y + 122), "根据最近训练与可用历史", font=font(20), fill=MUTED)
    rect(d, (x, y + 175, x + w, y + 292), fill=PALE, outline=GRID)
    d.text((x + 18, y + 192), "参考配速", font=font(20), fill=MUTED)
    d.text((x + 18, y + 228), "6:20–6:45 /km", font=font(29, True), fill=GREEN)
    rect(d, (x, y + 310, x + w, y + 427), fill=WHITE, outline=GRID)
    d.text((x + 18, y + 327), "参考心率", font=font(20), fill=MUTED)
    d.text((x + 18, y + 363), "138–152 bpm", font=font(29, True), fill=GREEN)
    button(d, (x, y + 445, x + w, y + 505), "开始自由跑")
    small_note(d, x, y + 525, "不需要先设终点；GPS、心率和地图\n仍会继续记录。")

    x, y, w = phone(d, xs[1], 255, "自由跑｜进行中")
    d.text((x, y), "已跑距离", font=font(21), fill=MUTED)
    d.text((x, y + 32), "5.20 km", font=font(43, True), fill=INK)
    d.text((x + 275, y + 48), "32:48", font=font(30, True), fill=GREEN)
    d.line((x, y + 112, x + w, y + 112), fill=GRID, width=2)
    d.text((x, y + 137), "当前配速", font=font(20), fill=MUTED)
    d.text((x + 260, y + 137), "当前心率", font=font(20), fill=MUTED)
    d.text((x, y + 172), "6:18 /km", font=font(29, True), fill=INK)
    d.text((x + 260, y + 172), "146 bpm", font=font(29, True), fill=INK)
    pill(d, (x, y + 242, x + w, y + 288), "动态目标：8 km", fill=PALE)
    d.text((x, y + 314), "剩余 2.8 km", font=font(26, True), fill=INK)
    d.text((x, y + 355), "约 18:12 后完成", font=font(26), fill=GREEN)
    d.text((x, y + 404), "预计总用时 51:00", font=font(23), fill=INK)
    small_note(d, x, y + 460, "未来 10 分钟心率参考：148–154 bpm\n状态变化时会重新估计，而不是坚持旧答案。")

    x, y, w = phone(d, xs[2], 255, "自由跑｜临时检查点")
    map_mock(d, (x, y, x + w, y + 280), checkpoints=False)
    pill(d, (x + 20, y + 20, x + 200, y + 58), "地图上点一下")
    d.text((x, y + 305), "已创建临时检查点", font=font(27, True), fill=INK)
    d.text((x, y + 352), "距离 1.3 km｜约 8:27", font=font(24), fill=GREEN)
    small_note(d, x, y + 408, "已保存为新目标版本；之前的预测仍然保留，\n不会被覆盖。")
    button(d, (x, y + 505, x + w, y + 565), "继续跑")
    d.text((100, 1005), DISCLAIMER, font=font(20), fill=MUTED)
    save(im, 37)


def build_38():
    im, d = page("功能演示 02｜规划路线", "先告诉我能否按计划到点，改目标后立即重新计算", 50)
    d.text((100, 190), "用户：我要跑这条 10 km 路线，希望 60 分钟完成；途中可能改成 58 分钟。", font=font(24), fill=MUTED)
    xs = [100, 710, 1320]

    x, y, w = phone(d, xs[0], 255, "规划路线｜开跑前")
    map_mock(d, (x, y, x + w, y + 255), checkpoints=True)
    d.text((x, y + 280), "10 km｜目标 60:00", font=font(29, True), fill=INK)
    rect(d, (x, y + 335, x + w, y + 455), fill=PALE, outline=GRID)
    d.text((x + 18, y + 352), "预计完成 58:40", font=font(27, True), fill=GREEN)
    d.text((x + 18, y + 397), "计划余量 +1:20", font=font(24), fill=INK)
    button(d, (x, y + 505, x + w, y + 565), "按这条路线开始")

    x, y, w = phone(d, xs[1], 255, "路线跑｜运动中")
    pill(d, (x, y, x + 190, y + 40), "已过 CP1")
    d.text((x, y + 66), "3.0 / 10 km", font=font(39, True), fill=INK)
    d.text((x, y + 125), "实际到点 18:20｜计划 18:00", font=font(21), fill=MUTED)
    rect(d, (x, y + 180, x + w, y + 315), fill=WHITE, outline=GRID)
    d.text((x + 18, y + 198), "下一检查点 CP2", font=font(21), fill=MUTED)
    d.text((x + 18, y + 238), "预计 42:30 到达", font=font(28, True), fill=INK)
    rect(d, (x, y + 335, x + w, y + 470), fill=PALE, outline=GRID)
    d.text((x + 18, y + 352), "终点预计 59:20", font=font(28, True), fill=GREEN)
    d.text((x + 18, y + 397), "计划余量 +0:40", font=font(24), fill=INK)
    small_note(d, x, y + 505, "仍可按计划完成，但余量比开跑前少 40 秒。")

    x, y, w = phone(d, xs[2], 255, "修改目标｜重新求值")
    d.text((x, y), "新目标：58:00", font=font(31, True), fill=INK)
    pill(d, (x, y + 60, x + 160, y + 102), "需调整", fill=ORANGE_PALE, color=ORANGE)
    d.text((x, y + 132), "当前预计 59:20", font=font(26), fill=INK)
    d.text((x, y + 177), "计划余量 −1:20", font=font(27, True), fill=ORANGE)
    rect(d, (x, y + 235, x + w, y + 390), fill=ORANGE_PALE, outline=ORANGE)
    d.multiline_text((x + 18, y + 253), "若坚持 58:00，后续参考配速约 5:40/km。\n当前状态下不保证能维持。", font=font(22), fill=INK, spacing=10)
    button(d, (x, y + 435, x + w, y + 495), "保存新目标并重算")
    button(d, (x, y + 515, x + w, y + 570), "保留原目标", fill=PALE, color=GREEN)
    d.text((100, 1005), DISCLAIMER, font=font(20), fill=MUTED)
    save(im, 38)


def build_39():
    im, d = page("功能演示 03｜正式比赛", "成绩、目标余量和官方关门，在同一屏分清含义", 50)
    d.text((100, 190), "用户：我参加一场全马，目标 3:50；赛中既想追目标，也想知道是否会被关门。", font=font(24), fill=MUTED)
    xs = [100, 710, 1320]

    x, y, w = phone(d, xs[0], 255, "正式比赛｜赛前")
    d.text((x, y), "城市马拉松｜42.195 km", font=font(27, True), fill=INK)
    pill(d, (x, y + 55, x + 175, y + 97), "历史参考 S1")
    d.text((x, y + 128), "目标 3:50:00", font=font(30, True), fill=INK)
    rect(d, (x, y + 185, x + w, y + 305), fill=PALE, outline=GRID)
    d.text((x + 18, y + 202), "历史成绩参考 3:58:00", font=font(26, True), fill=GREEN)
    d.text((x + 18, y + 247), "不是完赛承诺", font=font(20), fill=MUTED)
    d.multiline_text((x, y + 340), "官方检查点：10 km｜21.1 km｜30 km｜终点\n官方关门：6:00:00", font=font(22), fill=INK, spacing=12)
    button(d, (x, y + 505, x + w, y + 565), "查看比赛计划")

    x, y, w = phone(d, xs[1], 255, "比赛中｜21.1 km")
    d.text((x, y), "已用时 1:55:12", font=font(33, True), fill=INK)
    d.text((x, y + 62), "当前心率 162 bpm", font=font(23), fill=MUTED)
    rect(d, (x, y + 115, x + w, y + 240), fill=PALE, outline=GRID)
    d.text((x + 18, y + 132), "预计完赛 3:52:40", font=font(28, True), fill=GREEN)
    d.text((x + 18, y + 180), "目标余量 −2:40", font=font(23), fill=INK)
    rect(d, (x, y + 260, x + w, y + 385), fill=WHITE, outline=GRID)
    d.text((x + 18, y + 277), "官方关门余量", font=font(21), fill=MUTED)
    d.text((x + 18, y + 317), "+2:07:20", font=font(30, True), fill=INK)
    small_note(d, x, y + 420, "目标余量与官方关门余量是两套规则，\n不会混为一个数字。")

    x, y, w = phone(d, xs[2], 255, "比赛中｜趋势提醒")
    pill(d, (x, y, x + 195, y + 42), "疲劳趋势上升", fill=ORANGE_PALE, color=ORANGE)
    d.text((x, y + 70), "接下来 5 km", font=font(29, True), fill=INK)
    d.text((x, y + 118), "配速可能继续下降", font=font(26), fill=ORANGE)
    rect(d, (x, y + 175, x + w, y + 345), fill=ORANGE_PALE, outline=ORANGE)
    d.multiline_text((x + 18, y + 194), "当前状态下，目标 3:50 可能需要继续提速。\n请优先按身体状态调整，不把预测当指令。", font=font(22), fill=INK, spacing=10)
    button(d, (x, y + 390, x + w, y + 450), "按当前状态重估")
    button(d, (x, y + 470, x + w, y + 530), "调整目标", fill=PALE, color=GREEN)
    small_note(d, x, y + 555, "心率参考上限不是医学危险阈值。")
    d.text((100, 1005), DISCLAIMER, font=font(20), fill=MUTED)
    save(im, 39)


def qa_card(d, box, question, answer, accent=GREEN, status=None):
    x1, y1, x2, y2 = box
    rect(d, box, fill=WHITE, outline=accent, width=2)
    d.text((x1 + 24, y1 + 20), "我", font=font(21, True), fill=MUTED)
    d.multiline_text((x1 + 65, y1 + 20), question, font=font(25, True), fill=INK, spacing=7)
    d.rounded_rectangle((x1 + 22, y1 + 105, x2 - 22, y2 - 22), radius=14, fill=PALE if accent == GREEN else ORANGE_PALE)
    d.text((x1 + 42, y1 + 124), "系统", font=font(20, True), fill=accent)
    d.multiline_text((x1 + 42, y1 + 164), answer, font=font(23), fill=INK, spacing=9)
    if status:
        pill(d, (x2 - 175, y1 + 18, x2 - 22, y1 + 56), status, fill=ORANGE_PALE if accent == ORANGE else PALE, color=accent, size=18)


def build_40():
    im, d = page("功能演示 04｜目标反算", "同一个实时状态，可以回答四种不同的问题", 50)
    rect(d, (100, 190, 1820, 250), fill=PALE, outline=GRID)
    center(d, (100, 190, 1820, 250), "当前示例：已跑 5.0 km｜用时 30:00｜当前配速 6:00/km｜心率 150 bpm", size=25, bold=True)
    qa_card(d, (100, 285, 920, 555), "按这个状态跑完 10 km，\n还需要多久？", "剩余 5 km，保持当前状态约 30 分钟。\n预计总用时约 60 分钟；状态变化后重估。")
    qa_card(d, (1000, 285, 1820, 555), "再跑多久可以达到\n12 km 总跑程？", "还需 7 km，按当前配速约 42 分钟。\n预计总用时约 72 分钟。")
    qa_card(d, (100, 610, 920, 900), "现在 17:45，想 18:15\n完成 10 km，该怎么跑？", "剩余 30 分钟、5 km：参考配速 6:00/km。\n心率≤160 的候选中，当前方案可行（示意）。", status="可行")
    qa_card(d, (1000, 610, 1820, 900), "想 50 分钟完成 10 km，\n心率不能超过 160。", "剩余 20 分钟需 4:00/km；候选心率超限。\n当前无可行解，建议调整目标或强度。", accent=ORANGE, status="需调整")
    d.text((100, 965), "每个答案都经过候选生成、统一求值与约束筛选；不是只做距离÷配速。", font=font(22), fill=MUTED)
    d.text((100, 1005), DISCLAIMER, font=font(20), fill=MUTED)
    save(im, 40)


def postrun_chart():
    w, h = 1050, 500
    fig = plt.figure(figsize=(w / 160, h / 160), dpi=160, facecolor=BG)
    ax = fig.add_subplot(111)
    ax.set_facecolor(BG)
    fig.subplots_adjust(left=0.09, right=0.97, top=0.90, bottom=0.18)
    km = np.arange(1, 9)
    predicted = np.full(8, 6.25)
    actual = np.array([6.10, 6.15, 6.20, 6.25, 6.35, 6.45, 6.60, 6.70])
    ax.plot(km, predicted, color=BLUE, lw=3, marker="o", label="当时预测")
    ax.plot(km, actual, color=ORANGE, lw=3, marker="o", label="实际完成")
    ax.set_xticks(km)
    ax.set_ylim(5.8, 6.9)
    ax.set_xlabel("公里", fontproperties=FP, fontsize=15)
    ax.set_ylabel("配速（min/km）", fontproperties=FP, fontsize=15)
    ax.legend(prop=FP, loc="upper left", frameon=False, ncol=2)
    ax.grid(axis="y", color=GRID)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=12)
    for label in ax.get_yticklabels():
        label.set_fontproperties(FP)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=160, facecolor=BG)
    plt.close(fig)
    buf.seek(0)
    return Image.open(buf).convert("RGB")


def build_41():
    im, d = page("功能演示 05｜运动后复盘", "不仅告诉我跑了多少，也说明预测在哪里开始偏离", 50)
    cards = [(100, 190, 475, 275), (525, 190, 900, 275), (950, 190, 1325, 275), (1375, 190, 1820, 275)]
    values = [("实际完成", "8.00 km"), ("总用时", "50:48"), ("开跑前预计", "50:00"), ("ETA 偏差", "+0:48")]
    for box, (label, value) in zip(cards, values):
        rect(d, box, fill=WHITE, outline=GRID)
        x1, y1, x2, y2 = box
        d.text((x1 + 18, y1 + 12), label, font=font(19), fill=MUTED)
        d.text((x1 + 18, y1 + 40), value, font=font(27, True), fill=GREEN if label != "ETA 偏差" else ORANGE)
    im.paste(postrun_chart(), (100, 315))
    rect(d, (1200, 315, 1820, 640), fill=WHITE, outline=GRID)
    d.text((1225, 340), "这次看到了什么", font=font(27, True), fill=INK)
    d.multiline_text((1225, 395), "• 前 4 km 基本符合当时预测\n• 5 km 后实际配速逐渐变慢\n• 下一次应保留更多后程余量\n• 预测与实际都按当时版本保存", font=font(23), fill=INK, spacing=14)
    rect(d, (100, 850, 920, 975), fill=PALE, outline=GRID)
    d.text((125, 868), "下一次建议", font=font(23, True), fill=GREEN)
    d.text((125, 912), "历史参考：轻松跑 40 分钟；不是恢复准备度结论。", font=font(22), fill=INK)
    rect(d, (1000, 850, 1820, 975), fill=ORANGE_PALE, outline=ORANGE)
    d.text((1025, 868), "恢复功能为何没有出数", font=font(23, True), fill=ORANGE)
    d.text((1025, 912), "缺少结束后至少 30 分钟心率，恢复曲线暂不显示。", font=font(22), fill=INK)
    d.text((100, 1010), DISCLAIMER, font=font(20), fill=MUTED)
    save(im, 41)


def edge_card(d, box, title, status, user_sees, continues, accent=GREEN):
    x1, y1, x2, y2 = box
    rect(d, box, fill=WHITE, outline=accent, width=2)
    d.text((x1 + 24, y1 + 22), title, font=font(28, True), fill=INK)
    pill(d, (x2 - 175, y1 + 20, x2 - 24, y1 + 60), status, fill=ORANGE_PALE if accent == ORANGE else PALE, color=accent, size=19)
    d.multiline_text((x1 + 24, y1 + 95), user_sees, font=font(24), fill=INK, spacing=11)
    d.line((x1 + 24, y2 - 92, x2 - 24, y2 - 92), fill=GRID, width=2)
    d.multiline_text((x1 + 24, y2 - 72), continues, font=font(21), fill=MUTED, spacing=7)


def build_42():
    im, d = page("功能演示 06｜数据不足与边界", "缺数据时，我会知道什么不能用、什么还能继续看", 50)
    edge_card(d, (100, 205, 920, 510), "GPS 信号中断", "距离 S0", "地图与距离变灰：\n“暂时无法可靠计算剩余距离和 ETA。”", "心率曲线仍可独立显示；不会用旧 GPS 冒充实时位置。", accent=ORANGE)
    edge_card(d, (1000, 205, 1820, 510), "心率数据中断", "心率 S0", "心率与疲劳显示“暂不可用”，\n并说明最后一次有效数据时间。", "已有 GPS 时，配速、路线进度和 ETA 仍可继续。", accent=ORANGE)
    edge_card(d, (100, 575, 920, 880), "我还没有设目标", "自由跑", "只显示当前配速、心率、距离和历史参考；\n不出现“计划余量”。", "可以随时在地图上增加临时检查点，再生成新的目标版本。")
    edge_card(d, (1000, 575, 1820, 880), "目标与约束冲突", "无可行解", "“当前候选都无法同时满足目标与心率限制。”\n给出调整目标或强度的原因。", "不会强行显示一个“最佳配速”，也不会把未知当成正常。", accent=ORANGE)
    d.text((100, 955), "用户看到的是可理解的降级原因，而不是空白页、假数字或静默失败。", font=font(23), fill=MUTED)
    d.text((100, 1005), DISCLAIMER, font=font(20), fill=MUTED)
    save(im, 42)


if __name__ == "__main__":
    build_37()
    build_38()
    build_39()
    build_40()
    build_41()
    build_42()
