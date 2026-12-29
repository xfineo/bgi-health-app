"""Build the current DAY 2 report decks from existing figures and audited results."""
from __future__ import annotations

import json
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).resolve().parent
DAY2 = HERE.parent
BG = RGBColor(0xF7, 0xF5, 0xF0)
INK = RGBColor(0x20, 0x26, 0x22)
GREEN = RGBColor(0x1F, 0x5A, 0x4C)
ORANGE = RGBColor(0xC7, 0x64, 0x35)
MUTED = RGBColor(0x73, 0x79, 0x70)
LINE = RGBColor(0xD5, 0xD8, 0xD0)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "PingFang SC"
W, H = Inches(13.333), Inches(7.5)

FIGURES = [
    ("EXP-22_task1_curve_gate/figures/task1_curve_gate.png", "任务 1 原切分与滚动切分相对历史开练曲线。回退后模型不再领先。"),
    ("EXP-22_task1_curve_gate/figures/old_task1_vs_historical_curve.png", "归档旧 D 块在回退 12 个月仍差历史曲线 0.42 bpm，不能当成新 D 块证据。"),
    ("EXP-23_task3_recovery_queue/figures/recovery_cohort_sessions.png", "任务 3 主分析场次为 149／15／4。历史开发主分析不足以支持调参。"),
    ("EXP-23_task3_recovery_queue/figures/recovery_end_restart_share.png", "全部保留会话约 58% 在结束后 15 分钟内再次检出锻炼；主分析队列这一比例为 0。"),
    ("EXP-16_block_contract/figures/block_feature_counts.png", "新 A–E 训练候选列数为 32／37／12／51／133。列数多不等于有预测增量。"),
    ("EXP-16_block_contract/figures/block_train_coverage.png", "五块训练集覆盖中位数都很高。覆盖高只说明能构造，不说明值得整块训练。"),
    ("EXP-16_block_contract/figures/diagnostic_low_coverage.png", "血氧、压力、血压、体温和夜间 RMSSD 只作诊断，不进训练块。"),
    ("EXP-16_block_contract/figures/block_readiness.png", "五块都达到至少 5 个训练候选列。契约通过后仍须先做 h=1 审计，再决定是否开训。"),
    ("EXP-21_sequence_models/figures/validation_mlp_comparison.png", "验证集 ExtraTrees 9.782，同特征 MLP 10.030，序列 MLP 11.665。"),
    ("EXP-21_sequence_models/figures/historical_development_mlp_comparison.png", "历史开发 ExtraTrees 11.329，同特征 MLP 11.495，序列 MLP 13.146。"),
    ("SYNTHESIS/figures/01_task1_curve_gate.png", "任务 1 仍必须对照历史开练曲线。原切分略好，跨期翻转。"),
    ("SYNTHESIS/figures/02_task3_main_sessions.png", "任务 3 主分析历史开发只有 4 场，不能据此给恢复模型排名。"),
    ("SYNTHESIS/figures/03_task2_block_counts.png", "任务 2 新 A–E 已构造，但还没有任何新块 MAE。"),
    ("SYNTHESIS/figures/04_mlp_negative_result.png", "MLP 负结果保留。这只说明简单全连接不够，不能外推成所有序列模型无效。"),
]


def set_run(run, text, size, color, bold=False):
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = FONT
    rpr = run._r.get_or_add_rPr()
    ea = rpr.find(qn("a:ea"))
    if ea is None:
        ea = etree.SubElement(rpr, qn("a:ea"))
    ea.set("typeface", FONT)


def add_text(slide, x, y, w, h, text, size=14, color=INK, bold=False, align="left"):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Emu(0)
    tf.margin_top = tf.margin_bottom = Emu(0)
    p = tf.paragraphs[0]
    p.alignment = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}[align]
    set_run(p.add_run(), text, size, color, bold)
    return box


def add_line(slide, x, y, w, color=LINE, thickness=1.25):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Pt(thickness))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()


def blank(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG
    return slide


def footer(slide, doc, page, total):
    add_line(slide, 0.67, 7.11, 12.0, LINE, 0.75)
    add_text(slide, 0.67, 7.18, 9.4, 0.2, doc, 10, MUTED)
    add_text(slide, 10.6, 7.18, 2.05, 0.2, f"{page:02d} / {total}", 10, MUTED, align="right")


def header(slide, section, title, doc, page, total):
    add_text(slide, 0.67, 0.22, 10.5, 0.22, section, 12, GREEN, True)
    add_text(slide, 0.67, 0.48, 12.0, 0.5, title, 26, INK, True)
    add_line(slide, 0.67, 1.08, 12.0, GREEN, 1.75)
    footer(slide, doc, page, total)


def add_table(slide, x, y, w, h, rows, col_w=None, size=12):
    table = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(h)).table
    if col_w:
        total = sum(col_w)
        for i, cw in enumerate(col_w):
            table.columns[i].width = Inches(w * cw / total)
    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            cell = table.cell(r, c)
            cell.text = ""
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER
            set_run(p.add_run(), str(value), size, WHITE if r == 0 else INK, r == 0)
            cell.fill.solid()
            cell.fill.fore_color.rgb = GREEN if r == 0 else (BG if r % 2 else WHITE)


def add_picture_fit(slide, rel, x, y, w, h):
    slide.shapes.add_picture(str(DAY2 / rel), Inches(x), Inches(y), Inches(w), Inches(h))


def new_prs():
    prs = Presentation()
    prs.slide_width = W
    prs.slide_height = H
    return prs


def cover(prs, title, subtitle, status, version, figure):
    slide = blank(prs)
    add_text(slide, 0.8, 0.55, 11, 0.28, "P001  /  DAY 2 RESULTS & EVIDENCE", 12, GREEN, True)
    add_line(slide, 0.8, 1.02, 1.28, ORANGE, 4)
    add_text(slide, 0.8, 1.45, 11.5, 0.7, title, 34, INK, True)
    add_text(slide, 0.8, 2.25, 11.2, 0.4, subtitle, 20, GREEN, True)
    add_text(slide, 0.8, 3.15, 5.8, 1.4, status, 16, INK)
    add_picture_fit(slide, figure, 6.9, 3.2, 5.6, 2.9)
    add_text(slide, 0.8, 6.55, 10, 0.25, version, 12, MUTED)


def figure_page(prs, section, title, figure, caption, answer, src, doc, page, total):
    slide = blank(prs)
    header(slide, section, title, doc, page, total)
    add_picture_fit(slide, figure, 0.67, 1.28, 8.2, 4.15)
    add_text(slide, 9.25, 1.4, 3.4, 0.28, "图怎么看", 13, GREEN, True)
    add_text(slide, 9.25, 1.8, 3.4, 2.8, caption, 14, INK)
    add_line(slide, 0.67, 5.95, 12.0, GREEN, 1.25)
    add_text(slide, 0.67, 6.1, 12.0, 0.4, answer, 16, GREEN, True)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：" + src, 10, MUTED)


def build_simple():
    prs = new_prs()
    total = 14
    doc = "P001 DAY 2 简易汇报｜2026-12-23"
    cover(prs, "DAY 2 结果与边界", "门槛｜契约｜负结果｜下一步",
          "新 A–E 已能构造，但还没有训练。任务 1 仍要对照历史曲线；任务 3 仍只有 4 场。",
          "只汇报已完成实验，不把未训练消融写成结果｜2026-12-23",
          "SYNTHESIS/figures/01_task1_curve_gate.png")
    slide = blank(prs)
    header(slide, "导览", "先看门槛，再看契约，最后看负结果", doc, 2, total)
    add_table(slide, 0.67, 1.35, 12.0, 4.2, [
        ["顺序", "实验", "回答的问题"],
        ["1", "EXP-22", "任务 1 是否仍必须超过历史开练曲线？"],
        ["2", "EXP-23", "任务 3 样本和结束语义是否已经够做特征实验？"],
        ["3", "EXP-16", "新 A–E 能否按 as-of 合法构造？"],
        ["4", "EXP-21", "MLP 有没有超过锁定 ExtraTrees？"],
        ["5", "旧 EXP-16", "旧 A–E 穷举有没有稳定替换证据？"],
        ["6", "h=1 口径", "30 步平均之外，下一分钟现在处在什么位置？"],
    ], [1.2, 2.2, 8.6], 13)
    add_text(slide, 0.67, 5.8, 12.0, 0.6, "EXP-17～20 尚未训练。不要从空结果目录开始读。", 15, ORANGE)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：DAY 2 README。", 10, MUTED)

    figure_page(prs, "任务 1 门槛", "EXP-22｜任务 1 还没有稳定方案",
                "EXP-22_task1_curve_gate/figures/task1_curve_gate.png",
                "原切分模型比历史曲线好 0.28 bpm；回退 6 个月和 12 个月后分别差 0.26 和 0.86 bpm。",
                "新特征即使验证集更好，也必须再过历史开练曲线这一关。",
                "EXP-22 task1_curve_gate.csv", doc, 3, total)
    figure_page(prs, "任务 3 门槛", "EXP-23｜记录结束不是恢复完成",
                "EXP-23_task3_recovery_queue/figures/recovery_end_restart_share.png",
                "全部保留会话约 58% 在 15 分钟内再次检出锻炼。主分析验证和历史开发这一比例为 0，因为这些场次进不了 test_ok。",
                "先解决队列和结束语义，不在 4 场上调特征或换模型。",
                "EXP-23 recovery_end_semantics.csv", doc, 4, total)
    figure_page(prs, "新特征契约", "EXP-16｜新 A–E 已能构造，但还没有 MAE",
                "EXP-16_block_contract/figures/block_feature_counts.png",
                "窗口仍是 239／5364／204，锁定列仍是 107／53／30。五块训练候选列是 32／37／12／51／133。",
                "契约通过只说明可以准备消融，不能说明新块已经更好。",
                "EXP-16 contract_checks.csv", doc, 5, total)
    figure_page(prs, "神经对照", "EXP-21｜MLP 没有超过 ExtraTrees",
                "EXP-21_sequence_models/figures/validation_mlp_comparison.png",
                "验证 MAE：ExtraTrees 9.782，同特征 MLP 10.030，序列 MLP 11.665。多个模型达到 80 轮上限。",
                "停止 MLP 扩模。这不能证明所有序列模型无效，但现在不应先上 TCN。",
                "EXP-21 mlp_comparison.csv", doc, 6, total)

    slide = blank(prs)
    header(slide, "旧特征归档", "旧 EXP-16｜另一套 A–E，不能和新契约混读", doc, 7, total)
    add_table(slide, 0.67, 1.35, 12.0, 3.4, [
        ["任务", "验证最优", "历史开发", "滚动结论"],
        ["1", "D，验证改善 0.33", "D 仍低于锁定特征", "回退 12 个月仍差历史曲线 0.42"],
        ["2", "AE，验证改善 0.21", "AE 11.42 vs 锁定 11.37", "单块改善只有 0.02～0.07"],
        ["3", "AC，验证改善 0.72", "AC 没有优于锁定特征", "仅 4 场，只作观察"],
    ], [1.2, 3.2, 3.8, 3.8], 13)
    add_text(slide, 0.67, 5.0, 12.0, 1.2, "验证集上能找到更好组合，但没有一块同时满足开发集不回吐、滚动同向、幅度超过 0.1 bpm。锁定特征保持不变。", 15, INK)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：ARCHIVE/EXP-16_old_AE_exhaustive_2026-12-23。", 10, MUTED)

    slide = blank(prs)
    header(slide, "下一分钟口径", "h=1｜Day 2 现有实验还没有回答这个问题", doc, 8, total)
    add_table(slide, 0.67, 1.3, 12.0, 3.2, [
        ["任务", "模型 h=1", "persistence h=1", "历史曲线 h=1", "模型 30 步"],
        ["1", "12.66", "18.14", "11.78", "9.57"],
        ["2", "8.26", "8.30", "12.47", "11.37"],
        ["3", "9.73", "9.25", "23.00", "15.64"],
    ], [1.4, 2.2, 2.8, 2.8, 2.8], 13)
    add_text(slide, 0.67, 4.7, 12.0, 1.5,
             "这些数字来自 Day 1 锁定预测，不是 Day 2 新训练。任务 2 的 30 步优势不能代替下一分钟结论。任务 2 同点集上模型 7.97、persistence 7.27。下一步先做零训练差距审计。",
             15, INK)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：DAY 1 EXP-02／EXP-03 历史开发结果。", 10, MUTED)

    slide = blank(prs)
    header(slide, "当前能说与不能说", "Day 2 推进的是边界，不是新的精度增益", doc, 9, total)
    add_table(slide, 0.67, 1.35, 12.0, 3.8, [
        ["能说", "不能说"],
        ["锁定 ExtraTrees 继续作为主线", "新 A–E 已经降低 MAE"],
        ["新块已按 as-of 构造", "可以替换锁定特征"],
        ["MLP 没有超过 ExtraTrees", "所有序列模型都无效"],
        ["任务 1 仍要对照历史曲线", "任务 1 已经解决"],
        ["任务 3 主分析只有 4 场", "可以在 4 场上选型"],
    ], [6.0, 6.0], 13)
    add_text(slide, 0.67, 5.4, 12.0, 0.8, "E 块 133 列里有不少恒零或近乎恒零列。整块训练前应先处理这些列。", 15, ORANGE)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：DAY 2 SYNTHESIS 与 EXP-16 覆盖表。", 10, MUTED)

    figure_page(prs, "综合图", "任务 3 主分析场次仍然太少",
                "SYNTHESIS/figures/02_task3_main_sessions.png",
                "训练／验证／历史开发主分析为 149／15／4。基础队列历史开发有 10 场，但仍不是同一评估口径。",
                "任务 3 当前不可判定。",
                "EXP-23 recovery_cohort_counts.csv", doc, 10, total)
    figure_page(prs, "综合图", "新块列数已经登记，训练还没有开始",
                "SYNTHESIS/figures/03_task2_block_counts.png",
                "任务 2 新 A–E 训练候选列已经构造完成。EXP-17 目录目前只有状态文件。",
                "没有 MAE 表，就不能讨论哪一块更好。",
                "EXP-16 block_feature_counts.csv", doc, 11, total)

    slide = blank(prs)
    header(slide, "下一步", "先做 h=1 审计，再决定是否开 EXP-17", doc, 12, total)
    add_table(slide, 0.67, 1.35, 12.0, 3.8, [
        ["顺序", "行动", "停止条件"],
        ["1", "零训练 h=1 差距审计", "说不清差距来源，就不开始新特征训练"],
        ["2", "若开 EXP-17，同时报告 h=1 和历史曲线", "验证改善不到 0.1 或不能跨期，不进入组合"],
        ["3", "任务 3 继续只描述", "不在 4 场上选特征"],
        ["4", "简单方案通过后再考虑序列模型", "不能超过强基线就记录负结果"],
    ], [1.2, 5.6, 5.2], 13)
    add_text(slide, 0.67, 5.4, 12.0, 0.8, "不要以全面打败 previous_minute 为目标。h=2～30 的 previous_minute 只作事后参照。", 15, GREEN, True)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：当前 Day 2 边界与 Day 1 h=1 口径。", 10, MUTED)

    slide = blank(prs)
    header(slide, "阅读入口", "结果以 README、CSV 和本汇报为准", doc, 13, total)
    add_table(slide, 0.67, 1.4, 12.0, 3.8, [
        ["先看", "路径"],
        ["总入口", "DAY 2/README.md"],
        ["任务 1 门槛", "EXP-22_task1_curve_gate/"],
        ["任务 3 队列", "EXP-23_task3_recovery_queue/"],
        ["新 A–E 契约", "EXP-16_block_contract/"],
        ["MLP 负结果", "EXP-21_sequence_models/"],
        ["旧穷举归档", "ARCHIVE/EXP-16_old_AE_exhaustive_2026-12-23/"],
    ], [3.0, 9.0], 13)
    add_text(slide, 0.67, 5.5, 12.0, 0.7, "默认 run_all.py 不训练 EXP-17～20，也不重训 MLP。", 15, ORANGE)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：DAY 2/run_all.py。", 10, MUTED)

    slide = blank(prs)
    header(slide, "总决策", "保留主线，停止无证据扩展", doc, 14, total)
    add_text(slide, 0.67, 1.5, 12.0, 3.5,
             "任务 2 继续保留锁定 ExtraTrees。\n任务 1 继续以历史开练曲线为强基线。\n任务 3 标记为不可判定。\n新 A–E 先停在契约，等 h=1 审计后再决定是否开训。\nMLP 负结果保留，不继续扩模。",
             20, INK)
    add_text(slide, 0.67, 5.4, 12.0, 0.8, "没有跨期证据就不换生产模型；没有恢复语义就不做恢复调参；没有 h=1 证据就不宣称下一分钟已经跟上。", 16, GREEN, True)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：DAY 1 与 DAY 2 当前结论。", 10, MUTED)
    assert len(prs.slides) == total, len(prs.slides)
    out = HERE / "P001_DAY2_简易汇报.pptx"
    prs.save(out)
    return {"file": out.name, "pages": total}


def build_technical():
    prs = new_prs()
    total = 16
    doc = "P001 DAY 2 实验闭环｜2026-12-23"
    cover(prs, "DAY 2 实验闭环与证据边界", "设置｜已完成结果｜未训练项｜下一步",
          "契约先于训练。旧 A–E 与新 A–E 分开。任务 1／3 门槛先于任何新特征 MAE。",
          "EXP-16／21／22／23 已完成；EXP-17～20 未训练｜2026-12-23",
          "SYNTHESIS/figures/01_task1_curve_gate.png")
    slide = blank(prs)
    header(slide, "协议", "第二天必须继续遵守的比较口径", doc, 2, total)
    add_table(slide, 0.67, 1.3, 12.0, 4.4, [
        ["环节", "规则", "为什么重要"],
        ["特征版本", "新块只能加在锁定 X 上；旧 A–E 只作归档", "避免两套定义混读"],
        ["契约", "字段、单位、as-of、覆盖审计完才能训练", "防止未审计列进入模型"],
        ["任务 1", "必须继续对照历史开练曲线，h=1 也一样", "persistence 对开练前任务太弱"],
        ["任务 3", "主分析 4 场只描述，不选型", "队列和结束语义未解决"],
        ["指标", "30 步 MAE 之外必须报 h=1 和 h=1～5", "避免只优化平均曲线"],
        ["树数量", "任务 1／2 用 256 棵，任务 3 用 48 棵", "不能混用 Day 1 锁定设定"],
    ], [1.8, 6.2, 4.0], 12)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：DAY 2 README 与 GLOSSARY。", 10, MUTED)

    pages = [
        (3, "EXP-22", "任务 1 历史开练曲线门槛", "EXP-22_task1_curve_gate/figures/task1_curve_gate.png",
         "读取 Day 1 EXP-12／EXP-06 和归档旧 EXP-16，不重新训练。原切分 ΔMAE −0.28，回退 6／12 个月为 +0.26／+0.86。",
         "任务 1 还没有稳定方案。", "EXP-22_task1_curve_gate"),
        (4, "EXP-23", "任务 3 恢复队列与结束语义", "EXP-23_task3_recovery_queue/figures/recovery_cohort_sessions.png",
         "主分析 149／15／4 场。设备记录结束是最后一次目标运动编码。历史开发被排除的 6 场全部在 15 分钟内再锻炼。",
         "先解决队列，不在 4 场上调参。", "EXP-23_task3_recovery_queue"),
        (5, "EXP-16", "新 A–E 构造与 as-of 审计", "EXP-16_block_contract/figures/block_train_coverage.png",
         "日前字段不含当天，分钟窗停在截点 c。rest_bpm 中位年龄约 75–86 分钟，只作诊断。E 块存在大量恒零列。",
         "可以准备消融，但还没有任何新块 MAE。", "EXP-16_block_contract"),
        (6, "EXP-21", "任务 2 小规模神经基线", "EXP-21_sequence_models/figures/historical_development_mlp_comparison.png",
         "同特征 MLP 和 30 分钟序列 MLP 都没有超过 ExtraTrees。本实验不是 TCN，也不是预训练模型。",
         "停止 MLP 扩模，不安装新的深度学习栈。", "EXP-21_sequence_models"),
    ]
    for page, section, title, figure, caption, answer, src in pages:
        figure_page(prs, section, title, figure, caption, answer, src, doc, page, total)

    slide = blank(prs)
    header(slide, "待训练项", "EXP-17～20｜目录已建好，结果还没有", doc, 7, total)
    add_table(slide, 0.67, 1.35, 12.0, 3.6, [
        ["实验", "计划问题", "当前状态"],
        ["EXP-17", "单块加到完整 X 上有没有稳定增量", "未训练"],
        ["EXP-18", "过线块按验证改善贪心组合", "等待 EXP-17"],
        ["EXP-19", "增量是独立贡献还是替代旧特征", "等待 EXP-18；任务 3 不做"],
        ["EXP-20", "32 组合只作探索", "默认不跑"],
    ], [2.0, 6.5, 3.5], 13)
    add_text(slide, 0.67, 5.2, 12.0, 1.0, "开训前应先完成 h=1 差距审计，并同时规定任务 1 历史曲线门槛、任务 3 只报告、E 块先处理恒零列。", 15, INK)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：EXP-17～20 stage_status.json。", 10, MUTED)

    slide = blank(prs)
    header(slide, "归档", "旧 EXP-16 不能改写成新 A–E 的训练结果", doc, 8, total)
    add_text(slide, 0.67, 1.5, 12.0, 2.2, "旧 A–E 是心率动态、运动码、因果负荷、日背景、生理质量。新 A–E 是运动力学、设备质量、生理扩展、日背景扩展、缺失标记。32 组合穷举没有形成可替换 X 的稳定证据。", 18, INK)
    add_text(slide, 0.67, 4.0, 12.0, 1.5, "任务 2 的 AE 验证改善没有在历史开发保住。任务 1 的旧 D 块即使局部更好，回退 12 个月仍差历史曲线。", 16, INK)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：ARCHIVE/EXP-16_old_AE_exhaustive_2026-12-23。", 10, MUTED)

    slide = blank(prs)
    header(slide, "h=1", "下一分钟必须从 30 步平均里拆出来", doc, 9, total)
    add_table(slide, 0.67, 1.3, 12.0, 3.2, [
        ["任务", "practical 模型／persistence", "intersection 模型／persistence", "主对照"],
        ["1", "12.66／18.14", "9.67／18.50", "历史开练曲线 11.78"],
        ["2", "8.26／8.30", "7.97／7.27", "persistence，同点集比较"],
        ["3", "9.73／9.25", "9.73／9.25", "只描述，4 场"],
    ], [1.3, 3.5, 3.8, 3.4], 13)
    add_text(slide, 0.67, 4.8, 12.0, 1.4, "Day 2 现有实验没有重算这些数字。它们来自 Day 1 锁定预测，用来防止在没有差距证据时继续调参。", 15, INK)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：DAY 1 EXP-02／EXP-03。", 10, MUTED)

    figure_page(prs, "诊断", "低覆盖生理字段继续不进训练块",
                "EXP-16_block_contract/figures/diagnostic_low_coverage.png",
                "血氧、压力、血压、体温、夜间 RMSSD 覆盖不足或年龄过大。日前 RHR 中位数作为新特征版本接入，不回填 v1 恒缺失列。",
                "覆盖不足的字段不能靠填补变成可用特征。",
                "EXP-16 diagnostic tables", doc, 10, total)
    figure_page(prs, "综合", "MLP 负结果进入第二天总图",
                "SYNTHESIS/figures/04_mlp_negative_result.png",
                "综合图只读取已完成的门槛、契约和 MLP 结果。它不会假装 EXP-17～20 已经完成。",
                "没有训练结果的实验，不进入精度结论。",
                "DAY 2 SYNTHESIS", doc, 11, total)

    slide = blank(prs)
    header(slide, "结论", "当前能回答什么，不能回答什么", doc, 12, total)
    add_table(slide, 0.67, 1.3, 12.0, 4.3, [
        ["问题", "回答", "边界"],
        ["新块合法吗？", "能构造", "没有 MAE"],
        ["MLP 更好吗？", "没有", "仅 seed=42，任务 2"],
        ["任务 1 解决了吗？", "没有", "跨期输给历史曲线"],
        ["任务 3 能建模吗？", "不能下结论", "4 场且结束语义未解决"],
        ["下一步先做什么？", "h=1 差距审计", "不是直接穷举新块"],
    ], [3.2, 3.0, 5.8], 13)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：DAY 2 全部已完成实验。", 10, MUTED)

    slide = blank(prs)
    header(slide, "计划", "后续实验顺序", doc, 13, total)
    add_table(slide, 0.67, 1.35, 12.0, 4.0, [
        ["优先级", "实验", "通过条件"],
        ["P0", "零训练 h=1 差距表", "同点集、分任务、分切分，同时报 h=1～5 和 30 步"],
        ["P1", "EXP-17 单块消融", "验证改善 ≥0.1，多种子和滚动同向，任务 1 过历史曲线"],
        ["P2", "EXP-18／19", "只组合过线块，并检查是否替代旧特征"],
        ["P3", "小序列模型", "仅在简单方案仍有稳定缺口时进行"],
    ], [1.5, 3.5, 7.0], 13)
    add_text(slide, 0.67, 5.6, 12.0, 0.7, "达不到停止条件就停止，不靠扩大搜索拯救。", 15, GREEN, True)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：DAY 2 README 后续实验顺序。", 10, MUTED)

    slide = blank(prs)
    header(slide, "复现", "查看结果不需要重跑；默认流程不训练", doc, 14, total)
    add_text(slide, 0.67, 1.5, 12.0, 2.0, "在 p001_experiments/ 下运行：\n.venv/bin/python \"DAY 2/run_all.py\"\n\n该流程只做审计、门槛复核、契约构造、已有 MLP 结果核对和综合图。", 18, INK)
    add_text(slide, 0.67, 4.0, 12.0, 1.5, "如确需单块消融，必须显式训练，并先满足契约、树数量、历史曲线门槛和 h=1 报告要求。", 16, INK)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：DAY 2/run_all.py。", 10, MUTED)

    slide = blank(prs)
    header(slide, "文件", "第二天汇报与结果位置", doc, 15, total)
    add_table(slide, 0.67, 1.4, 12.0, 4.0, [
        ["文件", "用途"],
        ["P001_DAY2_简易汇报.pptx", "给非实现读者看边界和下一步"],
        ["P001_DAY2_实验闭环.pptx", "给复核者看设置、口径和未训练项"],
        ["P001_DAY2_图集.pptx", "一页一图覆盖当前 14 张结果图"],
        ["各 EXP README／CSV／figures", "数字与图片的原始出处"],
    ], [4.5, 7.5], 13)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：DAY 2/REPORT。", 10, MUTED)

    slide = blank(prs)
    header(slide, "总决策", "第二天结束时的工程决策", doc, 16, total)
    add_text(slide, 0.67, 1.6, 12.0, 3.2, "主线不变：任务 2 锁定 ExtraTrees。\n任务 1 未解决。\n任务 3 不可判定。\n新特征未证明有效。\n神经扩模停止。\n下一分钟问题回到 Day 1 逐点表先做审计。", 20, INK)
    add_text(slide, 0.67, 5.3, 12.0, 0.9, "Day 2 的价值是把不能说的话说清楚。精度增益要等下一轮有口径的实验。", 16, GREEN, True)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：DAY 2 SYNTHESIS。", 10, MUTED)
    assert len(prs.slides) == total, len(prs.slides)
    out = HERE / "P001_DAY2_实验闭环.pptx"
    prs.save(out)
    return {"file": out.name, "pages": total}


def build_atlas():
    prs = new_prs()
    total = 1 + len(FIGURES)
    doc = "P001 DAY 2 图集｜2026-12-23"
    cover(prs, "DAY 2 全图集", "一页一图｜只收录当前结果图",
          f"共 {len(FIGURES)} 张当前图。归档旧 EXP-16 图不纳入本轮计数。",
          "图片均有对应绘图脚本｜2026-12-23",
          "SYNTHESIS/figures/01_task1_curve_gate.png")
    for index, (rel, caption) in enumerate(FIGURES, start=2):
        slide = blank(prs)
        header(slide, "全图集｜一页一图", Path(rel).stem.replace("_", " "), doc, index, total)
        add_picture_fit(slide, rel, 0.5, 1.25, 12.3, 4.7)
        add_text(slide, 0.75, 6.1, 11.8, 0.5, caption, 14, INK)
        add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：" + rel, 10, MUTED)
    assert len(prs.slides) == total
    out = HERE / "P001_DAY2_图集.pptx"
    prs.save(out)
    return {"file": out.name, "pages": total, "figures": len(FIGURES)}


if __name__ == "__main__":
    summary = {"simple": build_simple(), "technical": build_technical(), "atlas": build_atlas()}
    (HERE / "pptx_build_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
