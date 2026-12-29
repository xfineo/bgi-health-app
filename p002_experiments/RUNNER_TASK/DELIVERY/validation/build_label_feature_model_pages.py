from PIL import ImageDraw

from repair_visual_pages import (
    BG, BLUE, GREEN, GRID, INK, MUTED, ORANGE, ORANGE_PALE, PALE, WHITE,
    arrow, center, font, page, rect, save,
)

LABEL = "#B96A3B"
FEATURE = "#2D7462"
MODEL = "#477583"
STATUS_COLORS = {
    "RESULT_LOCKED": GREEN,
    "REFERENCE_ONLY": BLUE,
    "COVERAGE_ONLY": BLUE,
    "PLANNED": MUTED,
    "BLOCKED": ORANGE,
}
FOOTNOTE = "方法设计示意｜Label、Feature 与模型顺序来自 runner_function_registry.csv；PLANNED／BLOCKED 不代表已训练或已验证。"


def status_pill(d, box, status):
    color = STATUS_COLORS.get(status, MUTED)
    d.rounded_rectangle(box, radius=16, fill=PALE if status != "BLOCKED" else ORANGE_PALE)
    center(d, box, status, size=15, color=color, bold=True)


def build_43():
    im, d = page("方法图解 01｜先分时间，再分字段", "Feature 是预测时已知，Label 是预测后才发生", 51)
    d.text((100, 190), "同一个字段可以在历史活动中是 Feature，在当前预测目标中是 Label；唯一决定因素是 as-of 截点。", font=font(24), fill=MUTED)
    # Timeline
    d.line((180, 390, 1740, 390), fill=GRID, width=8)
    d.line((180, 390, 940, 390), fill=FEATURE, width=8)
    d.line((980, 390, 1740, 390), fill=LABEL, width=8)
    d.ellipse((920, 370, 960, 410), fill=INK)
    d.text((850, 315), "预测截点 c", font=font(27, True), fill=INK)
    arrow(d, (940, 350), (940, 374), color=INK, width=3, head=10)
    d.text((180, 315), "截点前：允许成为 Feature", font=font(28, True), fill=FEATURE)
    d.text((1240, 315), "截点后：只能成为 Label", font=font(28, True), fill=LABEL)
    d.text((180, 435), "历史活动｜当前及过去 Lap｜最近有效 HR｜用户当时目标", font=font(23), fill=INK)
    d.text((1110, 435), "下一段｜未来 HR｜真实到点｜真实净成绩", font=font(23), fill=INK)

    examples = [
        (100, "F01｜净成绩", "过去赛事 net_time_sec\n→ Feature", "目标赛事 net_time_sec\n→ Label"),
        (710, "F04｜分段配速", "当前／上一段实际配速\n→ Feature", "下一赛段实际配速\n→ Label"),
        (1320, "F06｜未来心率", "最近 3／5／10／15 分钟 HR\n→ Feature", "c＋1…30 分钟真实 HR\n→ Label"),
    ]
    for x, title, left, right in examples:
        rect(d, (x, 560, x + 500, 845), fill=WHITE, outline=GRID, width=2)
        d.text((x + 24, 585), title, font=font(26, True), fill=INK)
        rect(d, (x + 22, 645, x + 478, 725), fill=PALE, outline=FEATURE)
        center(d, (x + 22, 645, x + 478, 725), left, size=21, color=FEATURE, bold=True)
        rect(d, (x + 22, 745, x + 478, 825), fill=ORANGE_PALE, outline=LABEL)
        center(d, (x + 22, 745, x + 478, 825), right, size=21, color=LABEL, bold=True)
    rect(d, (100, 900, 1820, 975), fill=ORANGE_PALE, outline=ORANGE)
    center(d, (100, 900, 1820, 975), "禁止：用 c 之后的成绩、轨迹、整场回顾统计或最终目标版本构造当时的 Feature。目标 T 是用户输入，不是实际完赛 Label。", size=22, bold=True)
    d.text((100, 1010), FOOTNOTE, font=font(19), fill=MUTED)
    save(im, 43)


def function_row(d, y, h, item):
    boxes = [(100, y, 350, y + h), (365, y, 795, y + h), (810, y, 1345, y + h), (1360, y, 1820, y + h)]
    rect(d, boxes[0], fill=PALE if item["status"] != "BLOCKED" else ORANGE_PALE, outline=GRID)
    d.text((122, y + 20), item["id"], font=font(28, True), fill=INK)
    d.multiline_text((122, y + 62), item["name"], font=font(21, True), fill=INK, spacing=7)
    status_pill(d, (120, y + h - 43, 330, y + h - 12), item["status"])
    for box, key, color in zip(boxes[1:], ("label", "feature", "model"), (LABEL, FEATURE, MODEL)):
        rect(d, box, fill=WHITE, outline=color, width=2)
        d.multiline_text((box[0] + 18, box[1] + 18), item[key], font=font(20), fill=INK, spacing=8)


def model_page(number, kicker, title, items, footer):
    im, d = page(kicker, title, 49)
    headers = [(100, 350, "功能"), (365, 795, "LABEL｜预测后对答案"), (810, 1345, "FEATURE｜截点前可用"), (1360, 1820, "MODEL｜基线 → 候选")]
    for x1, x2, text in headers:
        rect(d, (x1, 185, x2, 237), fill=GREEN if x1 == 100 else (ORANGE_PALE if x1 == 365 else PALE), outline=GRID)
        center(d, (x1, 185, x2, 237), text, size=20, color=WHITE if x1 == 100 else (LABEL if x1 == 365 else FEATURE), bold=True)
    n = len(items)
    row_h = {4: 170, 3: 220, 2: 260}[n]
    y = 255
    for item in items:
        function_row(d, y, row_h, item)
        y += row_h + 12
    d.multiline_text((100, max(975, y + 12)), footer, font=font(20), fill=MUTED, spacing=7)
    save(im, number)


def build_44():
    items = [
        dict(id="F01", name="赛前历史成绩\n与完赛情景", status="RESULT_LOCKED",
             label="目标赛事净成绩 net_time_sec\n辅助：official_pace_sec_km",
             feature="上一场／近3场同项目成绩\n历史波动、距上场天数\n截点前可用历史场数",
             model="上一场 → 近3场中位数\n残差足够后才校准\nhistory_n≤3"),
        dict(id="F02", name="训练负荷与\n心率赛前增量", status="PLANNED",
             label="同 F01、同场同切分\n只比较增量，不另换标签",
             feature="42天负荷、16周训练块\n速度／心率、漂移、衰减\n覆盖与设备质量",
             model="F01 → Ridge 训练负荷\n→ 心率增量\nHuber／ET 仅作敏感性"),
        dict(id="F03", name="目标 T 的\n检查点参考分段", status="REFERENCE_ONLY",
             label="历史 segment_time_sec\n仅用于学习分配形状\n目标 T 不是实际完赛 Label",
             feature="目标 T、CP、赛段距离／坡度\n累计爬升\n个人历史分段比例",
             model="均匀分配 → 历史模板\n→ 加权 Huber＋ridge\nΣ tau_j = T、检查点单调"),
        dict(id="F12", name="日常训练目标\n与开跑建议", status="PLANNED",
             label="规则阶段无强制 Label\n后续：目标完成、配速／HR\nRPE 与计划余量误差",
             feature="近5次同类训练、42天负荷\n问卷、路线／检查点／目标 T\n恢复／天气（有则）",
             model="保守规则 → 历史中位数\n→ 复用 F03／F04／F05\n→ Ridge 候选"),
    ]
    model_page(44, "方法图解 02｜开跑前与日常建议", "F01／F02／F03／F12：先确定标签语义，再谈增量模型", items,
               "默认边界：比赛 history_n=3、日常 lookback_sessions=5；Ridge α∈{0.1,1,10,100}。F03 为参考分配，不是最优配速。\n" + FOOTNOTE)


def build_45():
    items = [
        dict(id="F04", name="运动中下一赛段\n配速／时间", status="PLANNED",
             label="下一赛段 actual_segment_time_sec\n／actual_pace_sec_km\n缺测留空，不用未来插值",
             feature="累计／上一段配速、近期斜率\n比赛进度、历史同类段\n可选心率、地形、检查点",
             model="累计配速 → 上一段配速\n→ 近3场历史曲线\n→ Ridge 候选\n每 Lap／CP 滚动更新"),
        dict(id="F05", name="动态完赛、检查点\nETA 与计划／关门", status="COVERAGE_ONLY",
             label="真实 CP 到达、设备完赛时间\n官方净计时另列\n三种标签不能混用",
             feature="已赛段表现、剩余各段预测\n历史衰减、进入时刻\n地形／补给／轨迹质量",
             model="累计外推 → 历史剩余比例\n→ 逐段前推\n可选 Ridge 路线校正\n余量由规则计算"),
    ]
    model_page(45, "方法图解 03｜运动中表现预测", "F04／F05：下一段先预测，再逐段前推到检查点与终点", items,
               "T_finish = elapsed ＋ Σ remaining tau_j ＋ aid　｜　plan_buffer = 用户目标时刻 − ETA　｜　cutoff_buffer = 官方关门 − ETA\n" + FOOTNOTE)


def build_46():
    items = [
        dict(id="F06", name="运动中未来\n心率曲线", status="PLANNED",
             label="c 后 1…30 分钟真实 HR\n缺测 NaN，不插值、不补零\n短视野与长视野分开评估",
             feature="3／5／10／15 分钟 HR 统计\n最近锚点、配速／时长／负荷\n历史曲线、recent5、日背景",
             model="persistence → 历史曲线\n→ recent5 → 阻尼趋势\n→ ExtraTrees 候选\nP002 必须重新训练"),
        dict(id="F07", name="配速疲劳与\n心率漂移提示", status="PLANNED",
             label="个人历史配速残差与衰减\n速度／心率变化\n没有疾病／伤病 Label",
             feature="前后半配速与速度／心率比\n同类地形分位与历史残差\n停留／天气／补给／质量",
             model="个人历史分位规则\n→ 可选 Ridge 残差解释\n不做医学分类器\n不输出“疲劳概率”"),
    ]
    model_page(46, "方法图解 04｜实时生理与疲劳", "F06／F07：心率轴独立建模，不直接换算完赛时间", items,
               "ET 候选：trees{48,256}、leaf{6,12,24}、depth{13,None}、features{.8,1}、seed=42；超过 persistence／历史曲线才保留。\n" + FOOTNOTE)


def build_47():
    items = [
        dict(id="F08", name="运动后复盘\n与历史更新", status="PLANNED",
             label="真实分段／净成绩误差\n配速衰减、心率漂移\n不设“原因”伪标签",
             feature="预测—实际差、地形\n前后半配速／HR、停留\n历史同类表现与质量",
             model="规则误差分解\n不训练原因分类器\n按 F01 固定规则更新历史\n旧预测保持冻结"),
        dict(id="F09", name="运动后心率\n恢复曲线", status="BLOCKED",
             label="结束后 1…30 分钟真实 HR\n设备结束≠恢复完成\n再锻炼段不能冒充安静恢复",
             feature="运动末 HR／强度／时长\n历史恢复、recent5、RHR／睡眠\n再锻炼与缺测覆盖",
             model="persistence → 历史恢复\n→ recent5\n→ ExtraTrees 后续候选\n缺恢复流与结束语义"),
        dict(id="F10", name="下一次训练\n准备度", status="BLOCKED",
             label="当前无“已恢复”金标准\n候选：下次同强度表现／RPE\n或用户确认准备度",
             feature="恢复 HR、HRV／RHR、睡眠\n急慢性负荷、RPE\n计划强度与主观状态",
             model="无标签：仅规则提示\n有标签后：规则／Ridge\n不输出恢复天数\n不做医疗许可"),
    ]
    model_page(47, "方法图解 05｜赛后、恢复与下一次", "F08／F09／F10：缺数据与缺标签，是两种不同的阻塞", items,
               "F09＝MISSING_DATA＋结束语义不足；F10＝MISSING_LABEL。两者都保留接口，但不训练、不报监督性能、不输出“恢复 2 天”。\n" + FOOTNOTE)


def build_48():
    im, d = page("方法图解 06｜情景模拟与目标导航", "F11／F13：调用已有模型求值，不再训一个孤立黑箱", 49)
    # F11 strip
    rect(d, (100, 185, 1820, 345), fill=WHITE, outline=BLUE, width=2)
    d.text((125, 207), "F11｜情景模拟与敏感性　PLANNED", font=font(27, True), fill=BLUE)
    columns = [
        (125, 550, "Label", "情景本身无 Label；\n新赛事发生后才转前向样本", LABEL),
        (610, 1120, "Feature", "冻结输入＋明确改变的一个情景变量\n保留原始对照", FEATURE),
        (1180, 1795, "Model", "调用冻结 F01–F07\n不另训反事实模型；残差足够后才校准", MODEL),
    ]
    for x1, x2, title, body, color in columns:
        d.text((x1, 257), title, font=font(20, True), fill=color)
        d.multiline_text((x1, 288), body, font=font(20), fill=INK, spacing=7)

    # F13 flow
    d.text((100, 390), "F13｜目标导航与约束求解　PLANNED", font=font(28, True), fill=ORANGE)
    rect(d, (100, 445, 480, 665), fill=PALE, outline=GREEN)
    center(d, (100, 445, 480, 520), "当前状态 S(t)＋目标 G", size=25, bold=True)
    center(d, (120, 525, 460, 645), "距离／时间／配速／HR\n剩余距离与目标时刻\nplan_version＋质量覆盖", size=21, spacing=10)
    arrow(d, (480, 555), (565, 555), color=MUTED, width=3)

    rect(d, (575, 445, 960, 665), fill=WHITE, outline=GREEN)
    center(d, (575, 445, 960, 510), "生成少量候选情景", size=24, bold=True)
    center(d, (595, 520, 940, 645), "current｜historical_reference\nrequired｜conservative｜challenge\n±5% 仅作敏感性设计", size=20, spacing=11)
    arrow(d, (960, 555), (1045, 555), color=MUTED, width=3)

    rect(d, (1055, 445, 1435, 665), fill=WHITE, outline=MODEL)
    center(d, (1055, 445, 1435, 510), "统一求值", size=24, color=MODEL, bold=True)
    center(d, (1075, 520, 1415, 645), "F04 配速 → F05 ETA\nF06 心率 → F07 疲劳／质量\n同一候选同时看表现与生理", size=20, spacing=11)
    arrow(d, (1435, 555), (1520, 555), color=MUTED, width=3)

    rect(d, (1530, 445, 1820, 665), fill=ORANGE_PALE, outline=ORANGE)
    center(d, (1530, 445, 1820, 510), "筛选与输出", size=24, color=ORANGE, bold=True)
    center(d, (1545, 520, 1805, 645), "feasible\nfeasible_with_change\nno_feasible_solution\ninsufficient_data", size=19, spacing=8)

    rect(d, (100, 720, 1820, 920), fill=WHITE, outline=GRID)
    d.text((125, 745), "Label 按输出分别对齐，不设“真实最优解”", font=font(25, True), fill=LABEL)
    labels = ["实际剩余时间", "里程碑到达", "真实 HR 曲线", "首次触限时间", "目标完成／约束违反"]
    x = 125
    for text in labels:
        w = 305 if text != "目标完成／约束违反" else 350
        rect(d, (x, 805, x + w, 870), fill=ORANGE_PALE, outline=LABEL)
        center(d, (x, 805, x + w, 870), text, size=20, color=LABEL, bold=True)
        x += w + 25
    d.text((100, 960), "没有可行解时不强行给“最佳配速”；30 分钟视野内未触限，不等于全程不会触限。新数据或目标版本到来后重新求值，旧预测保留。", font=font(20), fill=MUTED)
    d.text((100, 1010), FOOTNOTE, font=font(19), fill=MUTED)
    save(im, 48)


if __name__ == "__main__":
    build_43()
    build_44()
    build_45()
    build_46()
    build_47()
    build_48()
