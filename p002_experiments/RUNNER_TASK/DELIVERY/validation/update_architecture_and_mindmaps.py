from PIL import ImageDraw

from repair_visual_pages import (
    BG, BLUE, GREEN, GRID, INK, MUTED, ORANGE, ORANGE_PALE, PALE, WHITE,
    arrow, center, font, page, rect, save,
)


def layer_label(d, text, y):
    d.text((62, y), text, font=font(22, True), fill=GREEN)


def build_22_latest():
    im, d = page("模型图解 01｜最新正式整体框架", "共享基线＋三种模式＋F13，统一进入证据与发布链路", 49)
    d.text((1450, 65), "runner-model-v1-spec", font=font(21, True), fill=MUTED)
    x0, total = 230, 1590
    gap = 50
    small_w = 360
    xs = [x0, x0 + 410, x0 + 820, x0 + 1230]

    layer_label(d, "输入层", 190)
    inputs = ["Raw files", "Official records", "APP realtime stream", "User plan"]
    for i, (x, text) in enumerate(zip(xs, inputs)):
        box = (x, 170, x + small_w, 228)
        rect(d, box, fill=WHITE if i % 2 == 0 else PALE, outline=GRID)
        center(d, box, text, size=23, bold=True)
    arrow(d, (1025, 228), (1025, 249), color=GREEN, width=3, head=10)

    layer_label(d, "契约层", 272)
    rect(d, (x0, 255, x0 + total, 313), fill=GREEN, outline=GREEN)
    center(d, (x0, 255, x0 + total, 313), "schemas＋数据版本＋as-of＋质量门控＋plan_version", size=27, color=WHITE, bold=True)
    arrow(d, (1025, 313), (1025, 334), color=GREEN, width=3, head=10)

    layer_label(d, "特征层", 357)
    features = ["activity_ledger", "activity_stream", "race_labels", "route_checkpoints"]
    for i, (x, text) in enumerate(zip(xs, features)):
        box = (x, 340, x + small_w, 402)
        rect(d, box, fill=WHITE, outline=GREEN)
        center(d, box, text, size=21)
    arrow(d, (1025, 402), (1025, 424), color=GREEN, width=3, head=10)

    layer_label(d, "共享基线", 447)
    rect(d, (x0, 430, x0 + total, 494), fill=PALE, outline=GREEN)
    center(d, (x0, 430, x0 + total, 494),
           "表现：上一场／近3场／近5次／累计与上一段配速　｜　生理：persistence／历史曲线／recent5／阻尼趋势",
           size=22, bold=True)
    centers = [475, 1025, 1575]
    d.line((centers[0], 510, centers[-1], 510), fill=MUTED, width=3)
    arrow(d, (1025, 494), (1025, 510), color=MUTED, width=3, head=9)
    for cx in centers:
        arrow(d, (cx, 510), (cx, 520), color=MUTED, width=3, head=9)

    layer_label(d, "模式管线", 555)
    mode_cards = [
        (230, "free_run｜自由跑", "F12 日常目标｜临时目标\n共享 F04–F08｜F09/F10 数据充分后", PALE, GREEN),
        (780, "planned_route｜规划路线", "自由跑＋F03 目标分配\n检查点／终点 ETA｜plan_buffer", WHITE, GREEN),
        (1330, "race｜正式比赛", "路线＋F01/F02 成绩与增量\n官方 CP／cutoff_buffer｜净成绩复盘", ORANGE_PALE, ORANGE),
    ]
    for x, title, body, fill, outline in mode_cards:
        box = (x, 525, x + 490, 645)
        rect(d, box, fill=fill, outline=outline, width=2)
        d.text((x + 20, 545), title, font=font(23, True), fill=INK)
        d.multiline_text((x + 20, 586), body, font=font(20), fill=INK, spacing=9)

    for cx in centers:
        d.line((cx, 645, cx, 662), fill=MUTED, width=3)
    d.line((centers[0], 662, centers[-1], 662), fill=MUTED, width=3)
    arrow(d, (1025, 662), (1025, 675), color=MUTED, width=3, head=9)
    layer_label(d, "目标导航", 700)
    rect(d, (x0, 680, x0 + total, 746), fill=ORANGE_PALE, outline=ORANGE, width=2)
    center(d, (x0, 680, x0 + total, 746),
           "F13｜current／historical_reference／required／conservative／challenge → 统一求值 → 约束筛选／动态重规划",
           size=21, bold=True)

    d.line((610, 763, 1440, 763), fill=MUTED, width=3)
    arrow(d, (1025, 746), (1025, 763), color=MUTED, width=3, head=9)
    for cx in (610, 1440):
        arrow(d, (cx, 763), (cx, 775), color=MUTED, width=3, head=9)
    layer_label(d, "证据与服务", 810)
    rect(d, (230, 780, 990, 870), fill=WHITE, outline=GREEN)
    center(d, (230, 780, 990, 870), "证据层｜S0–S4｜quality_flags｜reason_codes\nscenarios｜calibration｜user_boundary", size=22, spacing=10)
    rect(d, (1060, 780, 1820, 870), fill=WHITE, outline=GREEN)
    center(d, (1060, 780, 1820, 870), "服务层｜prediction_log｜API｜state.predictions\n回退策略｜model_version／feature_version", size=22, spacing=10)
    arrow(d, (1025, 870), (1025, 899), color=GREEN, width=3, head=10)

    layer_label(d, "评估发布", 925)
    rect(d, (x0, 905, x0 + total, 967), fill=GREEN, outline=GREEN)
    center(d, (x0, 905, x0 + total, 967),
           "outcome_log → 分情况指标 → 发布门槛 → 冻结／回退 → 新活动 challenge",
           size=25, color=WHITE, bold=True)
    d.text((230, 1000), "离线训练与在线推理解耦；真实结果赛后才读取，旧预测不被新数据回写。当前：RAW_READY_BASELINE，不是 LAUNCH_READY。",
           font=font(20), fill=MUTED)
    save(im, 22)


def build_1_mindmap():
    im = __import__("PIL.Image", fromlist=["Image"]).new("RGB", (1920, 1080), BG)
    d = ImageDraw.Draw(im)
    d.text((110, 82), "RUNNER DIGITAL MIRROR · 视觉版", font=font(25, True), fill=GREEN)
    d.text((110, 195), "跑者数字镜像", font=font(65, True), fill=INK)
    d.text((110, 290), "从记录到下一次决策", font=font(58, True), fill=INK)
    d.text((110, 450), "给不了解项目背景的 mentor：用图看懂用户、模型、数据与实现。", font=font(26), fill=MUTED)
    d.multiline_text((110, 710), "真实赛前基线＋可运行基础工程\n下一步：真实 Raw 验证更多场景", font=font(28), fill=INK, spacing=18)
    d.text((110, 1010), "概念｜数据｜模型｜Raw 清单｜实现与验证｜2026-12-28", font=font(20), fill=MUTED)

    # Connect exact node edges first; boxes and central node cover all line endpoints.
    connections = [
        ((1395, 420), (1320, 280)),
        ((1525, 420), (1570, 280)),
        ((1395, 540), (1320, 650)),
        ((1525, 540), (1570, 650)),
    ]
    for start, end in connections:
        d.line((*start, *end), fill=BLUE, width=3)
    cards = [
        ((1130, 190, 1360, 280), "活动", "TCX／FIT"),
        ((1530, 190, 1760, 280), "目标", "plan_version"),
        ((1130, 650, 1360, 740), "结果", "预测 vs 实际"),
        ((1530, 650, 1760, 740), "环境", "天气／地形"),
    ]
    for box, title, subtitle in cards:
        rect(d, box, fill=WHITE, outline=GREEN, width=2)
        x1, y1, x2, y2 = box
        center(d, (x1, y1 + 5, x2, y1 + 52), title, size=27, bold=True)
        center(d, (x1, y1 + 48, x2, y2 - 5), subtitle, size=18, color=MUTED)
    d.ellipse((1340, 400, 1580, 560), fill=GREEN)
    center(d, (1340, 400, 1580, 560), "跑者", size=38, color=WHITE, bold=True)
    save(im, 1)


def build_11_mindmap():
    im, d = page("10｜Raw 的八类事实", "Raw 是描述一次跑步的八个维度，而不只是文件数量", 52)
    center_box = (760, 445, 1160, 595)
    top_nodes = [
        ((80, 230, 430, 345), "① 人与背景", "你是谁、最近怎样"),
        ((550, 230, 900, 345), "② 历史活动", "以前怎样跑"),
        ((1020, 230, 1370, 345), "③ 比赛结果", "实际成绩怎样"),
        ((1490, 230, 1840, 345), "④ 路线与规则", "去哪里、有何限制"),
    ]
    bottom_nodes = [
        ((80, 755, 430, 870), "⑤ 实时过程", "现在发生什么"),
        ((550, 755, 900, 870), "⑥ 目标与计划", "当时想做什么"),
        ((1020, 755, 1370, 870), "⑦ 恢复与后续", "恢复怎样、能否继续"),
        ((1490, 755, 1840, 870), "⑧ 结果与授权", "能否评估与使用"),
    ]
    top_targets = [(800, 480), (900, 455), (1020, 455), (1120, 480)]
    bottom_targets = [(800, 560), (900, 585), (1020, 585), (1120, 560)]
    for (box, _, _), target in zip(top_nodes, top_targets):
        x1, _, x2, y2 = box
        d.line(((x1 + x2) / 2, y2, *target), fill="#AAB9B2", width=3)
    for (box, _, _), target in zip(bottom_nodes, bottom_targets):
        x1, y1, x2, _ = box
        d.line(((x1 + x2) / 2, y1, *target), fill="#AAB9B2", width=3)
    d.ellipse(center_box, fill=GREEN)
    center(d, center_box, "一次跑步\n八类原始事实", size=32, color=WHITE, bold=True, spacing=10)
    for box, title, subtitle in [*top_nodes, *bottom_nodes]:
        rect(d, box, fill=WHITE, outline=GREEN, width=2)
        x1, y1, x2, y2 = box
        center(d, (x1 + 8, y1 + 8, x2 - 8, y1 + 58), title, size=24, bold=True)
        center(d, (x1 + 8, y1 + 58, x2 - 8, y2 - 8), subtitle, size=20, color=MUTED)
    d.text((100, 970), "每条线都连接一个明确节点；同一份 Raw 可服务多个功能，但标签、预测时刻和输出语义分别校验。",
           font=font(21), fill=MUTED)
    save(im, 11)


if __name__ == "__main__":
    build_1_mindmap()
    build_11_mindmap()
    build_22_latest()
