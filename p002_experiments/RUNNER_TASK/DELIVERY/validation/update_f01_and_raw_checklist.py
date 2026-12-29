from repair_visual_pages import (
    BLUE, GREEN, GRID, INK, MUTED, ORANGE, ORANGE_PALE, PALE, WHITE,
    arrow, center, font, page, rect, save, table,
)


def flow_card(d, box, title, body, fill=WHITE, outline=GREEN, body_size=21):
    rect(d, box, fill=fill, outline=outline, width=2)
    x1, y1, x2, y2 = box
    d.text((x1 + 20, y1 + 20), title, font=font(25, True), fill=INK)
    d.multiline_text((x1 + 20, y1 + 70), body, font=font(body_size), fill=INK, spacing=10)


def mode_performance_card(d, box, title, label, model, output, fill=WHITE, outline=GREEN):
    x1, y1, x2, y2 = box
    rect(d, box, fill=fill, outline=outline, width=2)
    d.text((x1 + 22, y1 + 20), title, font=font(27, True), fill=INK)
    d.text((x1 + 22, y1 + 75), "LABEL", font=font(18, True), fill=MUTED)
    d.multiline_text((x1 + 22, y1 + 105), label, font=font(20), fill=INK, spacing=8)
    d.text((x1 + 22, y1 + 180), "MODEL", font=font(18, True), fill=MUTED)
    d.multiline_text((x1 + 22, y1 + 210), model, font=font(20), fill=INK, spacing=8)
    d.text((x1 + 22, y1 + 285), "OUTPUT", font=font(18, True), fill=MUTED)
    d.multiline_text((x1 + 22, y1 + 315), output, font=font(20, True), fill=outline, spacing=8)


def build_52():
    im, d = page("功能图解｜跨模式表现预测", "成绩预测贯穿三种模式：共享表现轴，按模式增加目标与标签", 49)
    rect(d, (100, 180, 1820, 240), fill=PALE, outline=GREEN)
    center(d, (100, 180, 1820, 240), "predict_performance(session_mode, target, as_of)　｜　F12／F01–F05 协同", size=24, bold=True)

    mode_performance_card(d, (100, 275, 600, 670), "自由跑｜日常与动态目标",
                          "实际活动时长／距离／配速\n目标完成与计划余量误差",
                          "F12 日常历史基线\n＋F04 下一赛段＋F05 动态 ETA",
                          "下一赛段配速、里程点 ETA\n剩余时间与动态目标完成", fill=PALE)
    mode_performance_card(d, (710, 275, 1210, 670), "规划路线｜检查点与终点",
                          "真实检查点到达、路线完成\n用户计划余量误差",
                          "F03 目标 T 参考分段\n＋F04／F05 逐段前推",
                          "检查点／路线终点 ETA\nplan_buffer（不是官方关门）")
    mode_performance_card(d, (1320, 275, 1820, 670), "正式比赛｜官方成绩与规则",
                          "官方净成绩、真实 CP、关门\nT−7d 主截点；T−28d 敏感性",
                          "F01 上一场／近3场中位数\n＋F02 增量＋F03／F04／F05",
                          "pred_net_sec／pred_pace\n完赛／CP ETA、cutoff_buffer\nreference／conservative／challenge",
                          fill=ORANGE_PALE, outline=ORANGE)

    rect(d, (100, 710, 1820, 800), fill=WHITE, outline=BLUE)
    center(d, (100, 710, 1820, 800),
           "共享表现轴：F04 下一赛段 → F05 逐段前推；累计／上一段／历史曲线 → Ridge 候选。T_finish = elapsed＋Σ remaining tau_j＋aid。",
           size=22, color=BLUE, bold=True)

    rect(d, (100, 840, 900, 1000), fill=PALE, outline=GREEN)
    d.text((125, 858), "F01 当前真实证据｜不是通用精度", font=font(23, True), fill=GREEN)
    d.multiline_text((125, 900), "开发 MAE：近3场中位数 7.373 分钟；上一场 9.433。\n最终深圳单场 19.600／23.650 分钟，只报告该场。",
                     font=font(20), fill=INK, spacing=9)
    rect(d, (1020, 840, 1820, 1000), fill=ORANGE_PALE, outline=ORANGE)
    d.text((1045, 858), "共同边界与回退", font=font(23, True), fill=ORANGE)
    d.multiline_text((1045, 900), "无同项目历史 S0；公路／越野分开；不使用未来数据。\nF04 为 PLANNED，F05 Official 仅 COVERAGE_ONLY；F06／F07 生理轴独立。",
                     font=font(20), fill=INK, spacing=9)
    save(im, 52)


def build_51_checklist():
    im, d = page("总结 03｜Raw Checklist", "现有、部分与缺失 Raw 清单", 50)
    table(d, 100, 195, [140, 390, 570, 620], ["状态", "数据项", "我现在已有", "还缺／下一步"], [
        ["已有", "历史活动 TCX／FIT", "393 个活动、15 场赛事；13／15 场有匹配 TCX", "新活动按原关联键继续入库；旧数据无需重复提供"],
        ["部分", "比赛 TCX＋官方净成绩／分段", "F01 可用的净成绩与部分官方记录", "更多全马／半马／越野同类型比赛；明确 race_id、证书与真实分段"],
        ["缺失", "官方 GPX／完整路线", "部分路线文字信息，不等价完整 GPX", "官方 GPX、公里点、坡度／爬升、来源与版本"],
        ["部分", "官方检查点／关门", "数值关门 11 场、CP 6 场；余量 9 场、CP ETA 5 场", "官方 CP 位置、开赛／关门时间、时区与规则版本"],
        ["部分", "连续实时 GPS＋HR", "历史 TCX 与 APP 蓝牙心率可研究", "实时持久化时间戳、设备、采样率、断连／暂停／停留"],
        ["缺失", "结束后 30 分钟恢复 HR", "当前缺少可信恢复流与结束语义", "安静恢复、再锻炼时间、设备结束原因；否则 F09／F10 不启动"],
        ["已有", "42 天／16 周训练序列", "可由历史活动派生训练负荷", "继续更新原始活动与 as-of；不要只给汇总平均值"],
        ["部分", "日级背景、版本与授权", "部分 RHR／睡眠背景；manifest 模板已有", "HRV／RPE／天气、来源、可用时间、功能与训练授权、版本"],
    ], header_h=60, row_h=86, body_size=18)
    rect(d, (100, 965, 1820, 1035), fill=ORANGE_PALE, outline=ORANGE)
    center(d, (100, 965, 1820, 1035), "优先补：官方 GPX、实时持久化 GPS／HR、恢复后 HR，以及缺失日级背景；没有恢复标签不做准备度，没有 GPX 不声称精确地形预测。", size=20, color=ORANGE, bold=True)
    save(im, 51)


if __name__ == "__main__":
    build_52()
    build_51_checklist()
