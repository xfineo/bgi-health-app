from repair_visual_pages import (
    BLUE, GREEN, GRID, INK, MUTED, ORANGE, ORANGE_PALE, PALE, WHITE,
    arrow, center, font, page, rect, save, table,
)


def idea_card(d, box, number, title, body, accent=GREEN, body_size=23):
    x1, y1, x2, y2 = box
    rect(d, box, fill=WHITE if accent == GREEN else ORANGE_PALE, outline=accent, width=2)
    d.ellipse((x1 + 24, y1 + 24, x1 + 76, y1 + 76), fill=accent)
    center(d, (x1 + 24, y1 + 24, x1 + 76, y1 + 76), str(number), size=24, color=WHITE, bold=True)
    d.text((x1 + 96, y1 + 28), title, font=font(28, True), fill=INK)
    d.multiline_text((x1 + 28, y1 + 105), body, font=font(body_size), fill=INK, spacing=12)


def build_49():
    im, d = page("总结 01｜我的想法", "模型不是终点，跑者的下一次决策才是", 52)
    d.text((100, 190), "从单场比赛成绩，扩展为日常、路线、比赛共享的自主预测框架。", font=font(25), fill=MUTED)
    idea_card(d, (100, 260, 900, 520), 1, "用户不是每天都在比赛",
              "自由跑也有 GPS、地图、心率和复盘。\n规划路线＝自由跑＋路线能力；\n正式比赛＝规划路线＋官方标签与规则。")
    idea_card(d, (1020, 260, 1820, 520), 2, "先理解目标，再计算答案",
              "用户可能问剩余时间、下一里程、所需配速，\n也可能随时改检查点和目标。\n每次修改生成新版本，旧预测不能回写。")
    idea_card(d, (100, 575, 900, 835), 3, "表现与生理分开建模",
              "配速／ETA 是表现轴；心率／疲劳／恢复是生理轴。\nF13 对同一候选统一求值，\n不把心率未经独立验证硬转成完赛时间。")
    idea_card(d, (1020, 575, 1820, 835), 4, "证据比复杂模型更重要",
              "严格 as-of，先强基线再候选。\n缺数据、缺标签、无可行解都明确返回；\n不把功能覆盖、单场结果或占位测试当真实精度。")
    rect(d, (100, 900, 1820, 980), fill=GREEN, outline=GREEN)
    center(d, (100, 900, 1820, 980), "“数字镜像”不是复制人体，而是保存：当时知道什么、预测了什么、后来实际发生什么。", size=25, color=WHITE, bold=True)
    save(im, 49)


def build_50():
    im, d = page("总结 02｜我做了什么", "真实结果、模型设计、工程链路和交付材料已分别落地", 50)
    idea_card(d, (100, 205, 900, 520), 1, "数据审计与真实实验",
              "393 个活动、15 场赛事：全马 9／半马 1／越野 5；\n13／15 场有匹配 TCX。\nEXP-01：近3场中位数开发 MAE 7.373 分钟，\n上一场 9.433；最终深圳单场 19.600／23.650。", body_size=20)
    idea_card(d, (1020, 205, 1820, 520), 2, "最新模型与功能框架",
              "建立输入→契约→特征→模式→F13→证据→发布架构；\n三种模式能力累加，F01–F13 已登记 Raw、\nLabel、Feature、模型顺序、超参与边界。", body_size=20)
    idea_card(d, (100, 565, 900, 880), 3, "可运行基线与替换链路",
              "真实 CSV 可替换；15 项测试通过；\n3 个独立占位活动、123 个预测窗口。\n已实现 S0、回退、plan_version、预测日志\n和基础规则；未实现模块不伪造结果。", body_size=20)
    idea_card(d, (1020, 565, 1820, 880), 4, "完整交付与用户演示",
              "形成架构、Raw 清单、功能注册、API／发布协议；\n画出三模式、Label／Feature／模型方法、\n自由跑／路线／比赛、目标反算、复盘与降级界面。", body_size=20)
    rect(d, (100, 925, 1820, 1000), fill=ORANGE_PALE, outline=ORANGE)
    center(d, (100, 925, 1820, 1000), "当前是 RAW_READY_BASELINE：基础工程可运行，但动态模型真实前向性能、独立 challenge、APP 联调和上线资格仍未证明。", size=22, color=ORANGE, bold=True)
    save(im, 50)


def build_51():
    from update_f01_and_raw_checklist import build_51_checklist

    build_51_checklist()


if __name__ == "__main__":
    build_49()
    build_50()
    build_51()
