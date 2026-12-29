from pathlib import Path

from repair_visual_pages import (
    BG, BLUE, GREEN, GRID, INK, MUTED, ORANGE, ORANGE_PALE, PALE, WHITE,
    ROOT, arrow, center, font, page, rect, table,
)
from build_feature_demos import button, phone, pill, postrun_chart, small_note

OUT = ROOT / "validation" / "rendered_pages" / "brief"
OUT.mkdir(parents=True, exist_ok=True)


def save(im, number):
    path = OUT / f"page-{number}.png"
    im.save(path, optimize=True)
    print(path)


def build_3():
    im, d = page("精简版｜用户需求与三种模式", "用户要的是四个答案，三种跑法共享同一内核", 50)
    questions = [
        (100, 230, "开跑前", "今天适合怎么跑？"),
        (100, 410, "定计划", "路线与目标怎么安排？"),
        (100, 590, "运动中", "状态如何，何时到点？"),
        (100, 770, "运动后", "为什么偏离，下次怎么改？"),
    ]
    for x, y, label, text in questions:
        rect(d, (x, y, 850, y + 140), fill=WHITE if label != "运动后" else ORANGE_PALE,
             outline=GREEN if label != "运动后" else ORANGE)
        pill(d, (x + 20, y + 20, x + 145, y + 58), label)
        d.text((x + 175, y + 48), text, font=font(28, True), fill=INK)
    modes = [
        (1020, 230, 1820, 455, "自由跑｜共享内核", "GPS／地图／配速／心率／疲劳／复盘\n日常建议＋临时检查点", PALE, GREEN),
        (1100, 500, 1820, 725, "规划路线｜自由跑＋路线", "预设路线、目标 T、检查点 ETA\n路线终点与 plan_buffer", WHITE, GREEN),
        (1180, 770, 1820, 950, "正式比赛｜路线＋官方", "官方成绩、检查点、目标分段\n官方 cutoff_buffer", ORANGE_PALE, ORANGE),
    ]
    for x1, y1, x2, y2, title, body, fill, outline in modes:
        rect(d, (x1, y1, x2, y2), fill=fill, outline=outline, width=2)
        d.text((x1 + 24, y1 + 25), title, font=font(27, True), fill=INK)
        d.multiline_text((x1 + 24, y1 + 85), body, font=font(22), fill=INK, spacing=11)
    d.text((100, 1000), "功能取并集：进入路线或比赛不会关闭 GPS、心率、疲劳与复盘。", font=font(21), fill=MUTED)
    save(im, 3)


def build_4():
    im, d = page("精简版｜Raw 维度与优先级", "Raw 决定能回答什么：先看八类事实，再按优先级补齐", 49)
    raw = ["① 人与背景", "② 历史活动", "③ 比赛结果", "④ 路线与规则",
           "⑤ 实时过程", "⑥ 目标与计划", "⑦ 恢复与后续", "⑧ 结果与授权"]
    for i, text in enumerate(raw):
        col, row = i % 2, i // 2
        x, y = 100 + col * 380, 240 + row * 155
        rect(d, (x, y, x + 340, y + 115), fill=WHITE, outline=GREEN)
        center(d, (x, y, x + 340, y + 115), text, size=24, bold=True)
    d.text((100, 890), "原始序列＋关联键＋可用时刻，\n不是文件数量或平均值。", font=font(22), fill=MUTED, spacing=8)

    levels = [
        (1180, 260, 1620, 360, "P4 恢复与准备度｜当前阻塞", ORANGE, WHITE),
        (1100, 390, 1700, 490, "P3 个体化增强｜42天／16周、睡眠、RHR、HRV、RPE", ORANGE_PALE, INK),
        (1020, 520, 1780, 620, "P2 目标执行｜目标历史、检查点、实际到点", WHITE, INK),
        (940, 650, 1860, 750, "P1 表现主线｜TCX＋成绩／分段、路线、GPS／HR", PALE, INK),
        (860, 780, 1860, 880, "P0 基础契约｜授权、档案、关联键、目标版本、原始文件", GREEN, WHITE),
    ]
    for x1, y1, x2, y2, text, fill, color in levels:
        rect(d, (x1, y1, x2, y2), fill=fill, outline=GREEN if fill != ORANGE else ORANGE)
        center(d, (x1 + 10, y1, x2 - 10, y2), text, size=19, color=color, bold=fill in (GREEN, ORANGE))
    d.text((1000, 930), "先保证能形成真实前向证据，再补精细修正。", font=font(21), fill=MUTED)
    save(im, 4)


def build_7():
    im, d = page("精简版｜F01–F13 模型地图", "Label、Feature 与模型顺序一页总览", 51)
    table(d, 100, 205, [300, 450, 520, 450], ["功能组", "Label｜预测后对答案", "Feature｜截点前可用", "Model｜基线 → 候选"], [
        ["开跑前\nF01／02／03／12", "净成绩、历史分段时间、\n目标完成／配速／HR／RPE", "历史成绩、42天／16周负荷、\n路线／目标 T、问卷与近5次", "上一场／近3场中位数 → Ridge\n均匀／历史分段 → Huber＋ridge"],
        ["运动中表现\nF04／F05", "下一赛段配速／时间、\n真实 CP 到达与完赛时间", "累计／上一段配速、历史同类段、\n剩余路线、地形与质量", "累计／上一段 → 历史曲线\n→ 逐段前推／Ridge"],
        ["实时生理\nF06／F07", "未来 1…30 分钟 HR、\n配速残差与速度／心率变化", "HR 统计与锚点、recent5、\n前后半配速、地形与上下文", "persistence／历史／recent5／ET\n个人分位规则 → Ridge"],
        ["赛后与恢复\nF08／F09／F10", "真实误差、恢复 HR；\n准备度当前无可靠金标准", "预测—实际、恢复流、睡眠、\nHRV／RHR、负荷与 RPE", "规则复盘／历史恢复／recent5\nF09 缺数据；F10 缺标签"],
        ["情景与导航\nF11／F13", "情景本身无 Label；\nETA／HR／触限／约束分别对齐", "冻结输入＋一个情景变量；\n当前状态＋目标＋plan_version", "调用冻结模型；生成候选 →\n统一求值 → 约束筛选／重规划"],
    ], header_h=60, row_h=142, body_size=19)
    d.text((100, 1005), "状态：F01 RESULT_LOCKED｜F03 REFERENCE_ONLY｜F05 COVERAGE_ONLY｜F09／F10 BLOCKED｜其余主要 PLANNED。", font=font(20), fill=MUTED)
    save(im, 7)


def build_10():
    im, d = page("精简版｜用户视角功能演示", "三种模式共享实时状态，目标与规则逐层增加", 50)
    xs = [100, 710, 1320]
    x, y, w = phone(d, xs[0], 245, "自由跑｜当前状态", h=680)
    d.text((x, y), "5.20 km｜32:48", font=font(34, True), fill=INK)
    d.text((x, y + 65), "配速 6:18/km｜HR 146", font=font(23), fill=MUTED)
    pill(d, (x, y + 120, x + w, y + 165), "动态目标：8 km")
    d.text((x, y + 195), "剩余 2.8 km｜约 18:12", font=font(26, True), fill=GREEN)
    d.text((x, y + 240), "预计总用时 51:00", font=font(23), fill=INK)
    small_note(d, x, y + 295, "可随时在地图上增加临时检查点；\n新目标版本不覆盖旧预测。")
    button(d, (x, y + 470, x + w, y + 530), "追加临时目标")

    x, y, w = phone(d, xs[1], 245, "规划路线｜检查点", h=680)
    d.text((x, y), "3.0 / 10 km", font=font(36, True), fill=INK)
    d.text((x, y + 65), "CP1 实际 18:20｜计划 18:00", font=font(21), fill=MUTED)
    rect(d, (x, y + 120, x + w, y + 240), fill=WHITE, outline=GRID)
    d.text((x + 16, y + 138), "下一 CP 预计 42:30", font=font(25, True), fill=INK)
    rect(d, (x, y + 260, x + w, y + 380), fill=PALE, outline=GRID)
    d.text((x + 16, y + 278), "终点 59:20｜余量 +0:40", font=font(24, True), fill=GREEN)
    small_note(d, x, y + 410, "目标改为 58:00 后立即重算；\n当前预计余量 −1:20，提示需调整。")
    button(d, (x, y + 470, x + w, y + 530), "修改目标并重算")

    x, y, w = phone(d, xs[2], 245, "正式比赛｜21.1 km", h=680)
    d.text((x, y), "已用时 1:55:12", font=font(32, True), fill=INK)
    d.text((x, y + 60), "预计完赛 3:52:40", font=font(28, True), fill=GREEN)
    d.text((x, y + 115), "目标余量 −2:40", font=font(23), fill=INK)
    rect(d, (x, y + 170, x + w, y + 290), fill=WHITE, outline=GRID)
    d.text((x + 16, y + 188), "官方关门余量", font=font(20), fill=MUTED)
    d.text((x + 16, y + 225), "+2:07:20", font=font(29, True), fill=INK)
    pill(d, (x, y + 325, x + 210, y + 367), "疲劳趋势上升", fill=ORANGE_PALE, color=ORANGE)
    small_note(d, x, y + 395, "目标余量与官方关门余量分开展示；\n预测不是医学安全保证。")
    d.text((100, 985), "预期界面与示意数据，不代表现有模型精度、真实用户结果或当前前端截图。", font=font(20), fill=MUTED)
    save(im, 10)


def build_11():
    im, d = page("精简版｜目标反算与赛后复盘", "从“我该怎么跑”到“预测在哪里开始偏离”", 50)
    d.text((100, 200), "当前示例：5.0 km｜30:00｜6:00/km｜HR 150 bpm", font=font(23, True), fill=GREEN)
    qa = [
        (100, 270, "完成 10 km 还要多久？", "剩余 5 km，约 30 分钟；总计约 60 分钟。"),
        (100, 445, "再跑多久到 12 km？", "剩余 7 km，约 42 分钟；总计约 72 分钟。"),
        (100, 620, "17:45 想 18:15 完成？", "参考 6:00/km；HR≤160 候选中可行（示意）。"),
        (100, 795, "50 分钟完成且 HR≤160？", "需 4:00/km，候选超限；当前无可行解。"),
    ]
    for x, y, question, answer in qa:
        rect(d, (x, y, 800, y + 145), fill=WHITE if y != 795 else ORANGE_PALE,
             outline=GREEN if y != 795 else ORANGE)
        d.text((x + 18, y + 16), question, font=font(22, True), fill=INK)
        d.multiline_text((x + 18, y + 58), answer, font=font(20), fill=MUTED, spacing=6)

    im.paste(postrun_chart().resize((900, 430)), (900, 260))
    cards = [(900, 720, 1300, 810), (1340, 720, 1820, 810)]
    for box, label, value in zip(cards, ["实际总用时", "开跑前预计／偏差"], ["50:48", "50:00／+0:48"]):
        rect(d, box, fill=WHITE, outline=GRID)
        x1, y1, x2, y2 = box
        d.text((x1 + 18, y1 + 12), label, font=font(19), fill=MUTED)
        d.text((x1 + 18, y1 + 42), value, font=font(27, True), fill=GREEN)
    rect(d, (900, 845, 1820, 950), fill=ORANGE_PALE, outline=ORANGE)
    d.multiline_text((925, 865), "5 km 后实际配速逐渐变慢。\n缺少结束后 30 分钟 HR，恢复曲线与准备度不出数。", font=font(21), fill=INK, spacing=9)
    d.text((100, 1000), "预期功能演示；数值为内部一致的示例，不是实际用户评估结果。", font=font(20), fill=MUTED)
    save(im, 11)


if __name__ == "__main__":
    build_3()
    build_4()
    build_7()
    build_10()
    build_11()
