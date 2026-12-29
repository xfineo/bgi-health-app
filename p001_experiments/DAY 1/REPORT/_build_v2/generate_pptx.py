"""Rebuild the current Day 1 PPT decks with the 2026-12-23 h=1 and Day 2口径."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import nsmap, qn
from pptx.util import Emu, Inches, Pt
from lxml import etree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from experiment_content import ANOMALIES, EXPERIMENTS
from figure_captions import caption_for

DAY1 = HERE.parents[1]
REPORT = HERE.parent
BG = RGBColor(0xF7, 0xF5, 0xF0)
INK = RGBColor(0x20, 0x26, 0x22)
GREEN = RGBColor(0x1F, 0x5A, 0x4C)
ORANGE = RGBColor(0xC7, 0x64, 0x35)
MUTED = RGBColor(0x73, 0x79, 0x70)
LINE = RGBColor(0xD5, 0xD8, 0xD0)
SOFT = RGBColor(0xEC, 0xEF, 0xE8)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "PingFang SC"
W, H = Inches(13.333), Inches(7.5)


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


def add_text(slide, x, y, w, h, text, size=14, color=INK, bold=False, align="left", valign="top"):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left = tf.margin_right = Emu(0)
    tf.margin_top = tf.margin_bottom = Emu(0)
    tf.vertical_anchor = {"top": MSO_ANCHOR.TOP, "middle": MSO_ANCHOR.MIDDLE, "bottom": MSO_ANCHOR.BOTTOM}[valign]
    p = tf.paragraphs[0]
    p.alignment = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}[align]
    set_run(p.add_run(), text, size, color, bold)
    return box


def add_line(slide, x, y, w, color=LINE, thickness=1.25):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Pt(thickness))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    return shape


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
    table_shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(h))
    table = table_shape.table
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
            fill = GREEN if r == 0 else (BG if r % 2 else WHITE)
            cell.fill.solid()
            cell.fill.fore_color.rgb = fill
    return table_shape


def add_picture_fit(slide, rel, x, y, w, h):
    path = DAY1 / rel
    slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))


def new_prs():
    prs = Presentation()
    prs.slide_width = W
    prs.slide_height = H
    return prs


def cover(prs, title, subtitle, status, version, figure):
    slide = blank(prs)
    add_text(slide, 0.8, 0.55, 11, 0.28, "P001  /  EXPERIMENT RESULTS & EVIDENCE", 12, GREEN, True)
    add_line(slide, 0.8, 1.02, 1.28, ORANGE, 4)
    add_text(slide, 0.8, 1.45, 11.5, 0.7, title, 34, INK, True)
    add_text(slide, 0.8, 2.25, 11.2, 0.4, subtitle, 20, GREEN, True)
    add_text(slide, 0.8, 3.15, 5.8, 1.3, status, 16, INK)
    add_picture_fit(slide, figure, 6.9, 3.2, 5.6, 2.9)
    add_text(slide, 0.8, 6.55, 10, 0.25, version, 12, MUTED)


def result_page(prs, title, section, page, total, figure, key, interpretation, answer, src, doc, simple=False):
    slide = blank(prs)
    header(slide, section, title, doc, page, total)
    add_picture_fit(slide, figure, 0.67, 1.28, 8.2, 4.15)
    add_line(slide, 9.05, 1.35, 0.01, LINE, 280)
    add_text(slide, 9.25, 1.35, 3.4, 0.28, "图怎么看" if simple else "关键结果", 13, GREEN, True)
    add_text(slide, 9.25, 1.7, 3.4, 1.45, key, 14 if simple else 13, INK)
    add_text(slide, 9.25, 3.3, 3.4, 0.28, "怎么优化" if simple else "专业解读", 13, ORANGE, True)
    add_text(slide, 9.25, 3.65, 3.4, 1.5, interpretation, 14 if simple else 13, INK)
    add_line(slide, 0.67, 5.95, 12.0, GREEN, 1.25)
    add_text(slide, 0.67, 6.1, 12.0, 0.4, answer, 16, GREEN, True)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：" + src, 10, MUTED)


def two_figure_page(prs, title, page, total, fig_a, fig_b, key, answer, src, doc):
    slide = blank(prs)
    header(slide, "跨实验对照", title, doc, page, total)
    add_picture_fit(slide, fig_a, 0.67, 1.3, 5.85, 3.7)
    add_picture_fit(slide, fig_b, 6.8, 1.3, 5.85, 3.7)
    add_text(slide, 0.75, 5.15, 11.8, 0.55, key, 15, INK)
    add_line(slide, 0.67, 5.8, 12.0, GREEN, 1.25)
    add_text(slide, 0.67, 5.95, 12.0, 0.4, answer, 16, GREEN, True)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：" + src, 10, MUTED)


def sop_page(prs, exp, page, total, doc):
    slide = blank(prs)
    header(slide, "逐个实验｜设置与代码 SOP", f'EXP-{exp["num"]}｜{exp["title"]}', doc, page, total)
    add_text(slide, 0.67, 1.25, 12.0, 0.35, exp["question"], 16, GREEN, True)
    add_text(slide, 0.67, 1.75, 4.1, 0.25, "输入文件／对象", 13, GREEN, True)
    add_text(slide, 0.67, 2.05, 4.1, 0.7, exp["inputs"], 14, INK)
    add_text(slide, 0.67, 2.85, 4.1, 0.25, "输出文件／产物", 13, GREEN, True)
    add_text(slide, 0.67, 3.15, 4.1, 0.9, exp["outputs"], 14, INK)
    add_text(slide, 0.67, 4.15, 4.1, 0.25, "核心脚本与共享函数", 13, GREEN, True)
    add_text(slide, 0.67, 4.45, 4.1, 0.8, exp["script"], 14, INK)
    add_text(slide, 5.2, 1.7, 7.3, 0.25, "代码功能块与交互", 13, GREEN, True)
    for i, text in enumerate(exp["steps"]):
        y = 2.1 + i * 1.05
        shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(5.2), Inches(y), Inches(7.3), Inches(0.8))
        shape.fill.solid()
        shape.fill.fore_color.rgb = SOFT if i % 2 == 0 else WHITE
        shape.line.color.rgb = LINE
        add_text(slide, 5.4, y + 0.2, 6.95, 0.45, f"{i + 1:02d}｜{text}", 14, INK, True)
    add_text(slide, 5.2, 6.35, 7.3, 0.25, "输入 → 处理 → 输出 → 结果校验；失败则停止，不跳过错误。", 12, MUTED)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, f'来源：{exp["slug"]}；{exp["outputs"]}', 10, MUTED)


def build_simple():
    prs = new_prs()
    total = 30
    doc = "P001 简易汇报 v2｜2026-12-23"
    cover(prs, "全实验结果与优化方向 v2", "每个实验做了什么｜结果图怎么看｜下一步怎么优化",
          "任务 2 方向最稳；任务 1 跨期翻转；任务 3 样本太少。30 步平均不能代替下一分钟。",
          "EXP-00～15 全覆盖，并补 h=1 口径与 Day 2 边界｜2026-12-23",
          "SYNTHESIS/figures/02_rolling_delta_forest.png")
    slide = blank(prs)
    header(slide, "实验导览", "实验导览｜从基础审计到结果优化，逐项覆盖", doc, 2, total)
    add_table(slide, 0.67, 1.4, 12.0, 3.8, [
        ["模块", "页码", "本部分回答的问题"],
        ["EXP-00～02", "04–06", "输入、样本和旧模型可信吗？"],
        ["EXP-03～08", "07–12", "强基线、随机波动、跨期与调参结果怎样？"],
        ["EXP-09～14", "13–18", "特征、负荷、HRR、曲线与降维值得改吗？"],
        ["EXP-15", "19", "换模型家族是否有真实收益？"],
        ["异常与跨实验对照", "20–26", "最差场次为何失败，结论能否互相印证？"],
        ["h=1 与 Day 2", "27–28", "下一分钟怎么读，第二天已经说明了什么？"],
        ["总决策与下一步", "29–30", "保留什么、停止什么、接下来做什么？"],
    ], [2.2, 1.4, 6.4], 13)
    add_text(slide, 0.67, 5.5, 12.0, 0.7, "EXP-07 已完成强基线裁决，EXP-08 已完成轻量调参。未完成的最终前向确认不作为结果汇报。", 14, ORANGE)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：EXP-00～15 全部最新结果目录。", 10, MUTED)

    slide = blank(prs)
    header(slide, "实验导览", "评价实验结果时，统一遵守这六条口径", doc, 3, total)
    add_table(slide, 0.67, 1.35, 12.0, 4.3, [
        ["规则", "通俗解释"],
        ["同会话不跨集合", "避免同一场运动同时进入训练和评估，造成虚高。"],
        ["只用预测时点已知信息", "不能用未来配速、整场统计或尚未结束的日汇总。"],
        ["不只看平均 MAE", "同时看 Bias、P90、逐场胜率、覆盖率和最差场次。"],
        ["30 步平均 ≠ 下一分钟", "h=1 必须单列。h=1 时 previous_minute 等于 persistence。"],
        ["验证选型，历史开发只报告", "不能反复用同一批数据挑模型；滚动切分检查跨期效果。"],
        ["最后独立前向确认", "冻结配置后使用新的前向数据，不再调参。"],
    ], [3.2, 8.8], 13)
    add_text(slide, 0.67, 5.9, 12.0, 0.4, "P001 与 W001 样本口径不同，场次数和结论分开汇报。", 14, ORANGE)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：EXP-01～15 的统一样本与评估协议。", 10, MUTED)

    page = 4
    for exp in EXPERIMENTS:
        result_page(prs, f'EXP-{exp["num"]}｜{exp["title"]}', "逐项实验结果", page, total,
                    exp["figure"], exp["simple"], exp["optimize"], exp["answer"],
                    f'{exp["slug"]}；{exp["outputs"]}', doc, simple=True)
        page += 1
    for item in ANOMALIES:
        result_page(prs, f'异常 {item["task"]}｜sid={item["sid"]}', "异常场次", page, total,
                    item["figure"], item["key"],
                    "先标记异常设备和边界，再比较剔除／标记／修正三版，不立即删除数据。",
                    "极端误差首先指向数据规则，不能只靠调模型修正。",
                    "SYNTHESIS 原始轨迹与 make_figures.py。", doc, simple=True)
        page += 1
    result_page(prs, "对照 1｜验证期最优，换时期后不一定最优", "跨实验对照", page, total,
                "SYNTHESIS/figures/01_val_vs_development_scatter.png",
                "任务 1 验证选 RandomForest，历史开发却是 ExtraTrees 更好；对角线上方表示后期误差更大。",
                "候选模型必须补滚动切分，历史开发不能反向用于挑模型。",
                "验证集表现好不能成为换模的充分条件。", "EXP-15 双期结果。", doc, simple=True)
    page += 1
    result_page(prs, "对照 2｜滚动切分：任务 2 的优势最一致", "跨实验对照", page, total,
                "SYNTHESIS/figures/02_rolling_delta_forest.png",
                "任务 2 三个切分均为负差值；任务 1 只有原切分为负；任务 3 队列和基线都变化。",
                "任务 2 继续补统计证据；任务 1 找翻转来源；任务 3 统一恢复队列。",
                "跨期方向一致比单期最低 MAE 更有决策价值。", "EXP-06 与 SYNTHESIS。", doc, simple=True)
    page += 1
    two_figure_page(prs, "对照 3｜因果负荷与 PLS 都不能直接替换手工特征", page, total,
                    "SYNTHESIS/figures/05_causal_load_two_periods.png",
                    "SYNTHESIS/figures/06b_pca_pls_development.png",
                    "因果负荷验证改善 0.110，开发仅 0.036；PLS_8 验证更好，开发未复现。",
                    "候选先归档为未兑现结果，只有相同滚动切分复现才重新进入生产候选。",
                    "EXP-10 与 EXP-14。", doc)
    page += 1
    two_figure_page(prs, "对照 4｜样本覆盖与模型成本必须一起解释", page, total,
                    "SYNTHESIS/figures/04_split_coverage.png",
                    "SYNTHESIS/figures/08_accuracy_time_size.png",
                    "任务 3 为 4/16/40 场且队列不同；HistGB 文件更小，但训练更慢且未滚动复核。",
                    "训练秒数不等于部署延迟；精度跨期成立后再比较成本。", "EXP-06 与 EXP-15。", doc)
    page += 1

    slide = blank(prs)
    header(slide, "下一分钟口径", "h=1｜30 步平均不能代替下一分钟", doc, page, total)
    add_table(slide, 0.67, 1.3, 12.0, 3.3, [
        ["任务", "模型 h=1", "persistence h=1", "历史曲线 h=1", "模型 30 步", "persistence 30 步"],
        ["1", "12.66", "18.14", "11.78", "9.57", "57.10"],
        ["2", "8.26", "8.30", "12.47", "11.37", "17.49"],
        ["3", "9.73", "9.25", "23.00", "15.64", "15.37"],
    ], [1.2, 1.8, 2.3, 2.3, 2.0, 2.4], 13)
    add_text(slide, 0.67, 4.8, 12.0, 1.5,
             "历史开发 practical 口径。任务 2 的 30 步模型明显好于 persistence，但 h=1 几乎打平。任务 2 intersection 同点集上，模型 7.97、persistence／previous_minute 7.27，不能拿 8.26 直接对 7.27。任务 1 的 h=1 已好于 persistence，但仍略差于历史开练曲线。h=2～30 的 previous_minute 只作事后参照。",
             14, INK)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：EXP-03 by_step 表与 EXP-02 锁定逐点预测。", 10, MUTED)
    page += 1

    slide = blank(prs)
    header(slide, "Day 2 边界", "Day 2｜已经说明什么，还不能说什么", doc, page, total)
    add_table(slide, 0.67, 1.3, 12.0, 3.6, [
        ["实验", "当前能说的", "当前不能说的"],
        ["EXP-22", "任务 1 跨期仍输给历史开练曲线", "任务 1 已经解决"],
        ["EXP-23", "记录结束不是恢复完成；主分析仅 4 场", "可以在 4 场上调恢复模型"],
        ["EXP-16", "新 A–E 已能按 as-of 构造", "新块已经降低 MAE"],
        ["EXP-21", "MLP 没有超过 ExtraTrees", "所有序列模型都无效"],
        ["EXP-17～20", "契约已通过，等待训练指令", "任何单块消融结果"],
    ], [2.0, 5.0, 5.0], 13)
    add_text(slide, 0.67, 5.15, 12.0, 1.2,
             "Day 2 推进的是门槛、契约和负结果，不是新的精度增益。下一步先做零训练 h=1 差距审计，再决定是否开 EXP-17。",
             15, INK)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：DAY 2 README、EXP-16／21／22／23。", 10, MUTED)
    page += 1

    slide = blank(prs)
    header(slide, "总决策", "总决策｜保留主线、降级弱证据、停止无依据扩展", doc, page, total)
    add_table(slide, 0.67, 1.3, 12.0, 4.3, [
        ["对象", "当前决策", "下一步优化"],
        ["任务 2", "保留当前模型，30 步方向最稳", "先拆 h=1；再补区间、胜率与切片"],
        ["任务 1", "收益不稳定", "对照历史曲线；h=1 也不能只看 persistence"],
        ["任务 3", "当前不可结论", "只做队列审计、扩样与前向回测，不调参"],
        ["因果负荷／PLS", "暂不替换", "滚动未复现就归档为负结果"],
        ["HistGB／MLP", "候选或负结果，均未坐实", "不凭单次验证换模"],
        ["HRR／自动特征工程", "暂停", "先补 HRmax，不扩大自动搜索"],
        ["发布", "暂不上线", "冻结配置后使用新前向数据确认"],
    ], [2.2, 4.4, 5.4], 12)
    add_text(slide, 0.67, 5.85, 12.0, 0.55, "核心原则：没有跨期证据就不换生产模型；没有恢复语义就不做恢复调参；没有 h=1 证据就不宣称下一分钟已经跟上。", 14, GREEN, True)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：EXP-00～15 与 DAY 2 当前结果。", 10, MUTED)
    page += 1

    slide = blank(prs)
    header(slide, "下一步", "下一步｜先补下一分钟证据，再决定是否扩特征或扩模", doc, page, total)
    add_table(slide, 0.67, 1.35, 12.0, 4.0, [
        ["优先级", "行动", "验收标准"],
        ["P0｜h=1 审计", "用已有预测按任务、切分、点集报告 h=1／h=1～5／30 步", "说清差距是普遍存在，还是少数场造成"],
        ["P0｜任务 2", "保存每切分逐点预测与基线明细，补区间、胜率和切片", "三个切分方向一致，多数切片不反向"],
        ["P0｜任务 1", "对照 ExtraTrees、历史曲线与 EXP-08 候选", "解释翻转来源，不用原切分单点宣称提升"],
        ["P1｜任务 3 与特征", "先统一恢复队列；h=1 审计后再决定是否开 EXP-17", "样本不足则不可判定；新块必须跨期复核"],
        ["最终", "冻结特征、模型、基线和切分，使用新前向数据", "只确认一次，不再反复调参"],
    ], [2.2, 5.6, 4.2], 12)
    add_text(slide, 0.67, 5.6, 12.0, 0.7, "P001 与 W001 分开汇报。不要以全面打败 previous_minute 为目标。", 15, GREEN, True)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：当前失败分支与后续实验顺序。", 10, MUTED)
    assert len(prs.slides) == total, len(prs.slides)
    out = REPORT / "P001_简易汇报_v2.pptx"
    prs.save(out)
    (REPORT / "_v2_simple" / out.name).write_bytes(out.read_bytes())
    return {"file": out.name, "pages": total}


def build_technical():
    prs = new_prs()
    total = 47
    doc = "P001 实验闭环与稳健性评估 v2｜2026-12-23"
    cover(prs, "实验闭环与稳健性评估 v2", "设置与 SOP｜最新结果｜证据边界｜PLAN TO-DO",
          "任务 2 跨期证据最稳；任务 1 优势翻转；任务 3 样本与恢复语义未解决。30 步平均不能代替 h=1。",
          "包含 EXP-00～15、修正后的 EXP-08／Huber，以及 h=1 与 Day 2 边界｜2026-12-23",
          "SYNTHESIS/figures/02_rolling_delta_forest.png")
    slide = blank(prs)
    header(slide, "实验导览", "实验导览｜先检查设置，再读结果，最后横向比较", doc, 2, total)
    add_table(slide, 0.67, 1.4, 12.0, 3.8, [
        ["模块", "页码", "回答的问题"],
        ["EXP-00～02", "04–09", "输入、样本与 v1 是否可信？"],
        ["EXP-03～08", "10–21", "强基线、随机波动、跨期与轻量调参怎样？"],
        ["EXP-09～14", "22–33", "手工特征、负荷、HRR、曲线和降维是否合理？"],
        ["EXP-15", "34–35", "换模型家族是否有真实收益？"],
        ["异常与跨实验对照", "36–42", "最差场次为何失败，结论能否互相印证？"],
        ["h=1、Day 2 与结论", "43–47", "下一分钟怎么读，当前能说什么，下一轮做什么？"],
    ], [2.4, 1.4, 6.2], 13)
    add_text(slide, 0.67, 5.5, 12.0, 0.7, "EXP-07 结果保留在原实验目录，只做导航；EXP-08 已实际完成。每个 EXP 均包含设置与 SOP、结果与回应。", 14, ORANGE)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：EXP-00～15 全部最新结果目录与独立图片复核。", 10, MUTED)

    slide = blank(prs)
    header(slide, "实验导览", "共享输入与评价协议｜不同实验必须保持相同比较口径", doc, 3, total)
    add_table(slide, 0.67, 1.3, 12.0, 4.4, [
        ["环节", "共享规则", "为什么重要"],
        ["样本", "同会话窗口与标签不跨集合；任务 3 另用 train_ok／test_ok", "避免同场泄漏"],
        ["特征", "只用预测时点 c 及以前的信息；整场 plan_* 不作实时输入", "保证部署时可用"],
        ["训练", "拟合 y−anchor；会话窗口数与有效标签数共同归一权重", "避免长会话主导"],
        ["指标", "会话等权 MAE 为主；同时报告 h=1、Bias、P90、胜率", "防止 30 步均值掩盖下一分钟"],
        ["比较", "验证选型，历史开发只报告；滚动切分检查跨期方向", "避免反向挑模型"],
        ["最终确认", "冻结配置后使用新的前向数据", "历史开发已多轮使用"],
    ], [1.6, 6.6, 3.8], 12)
    add_text(slide, 0.67, 5.95, 12.0, 0.45, "h=1 时 previous_minute 等于 persistence；h=2～30 的 previous_minute 只作事后参照。", 14, GREEN, True)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：EXP-01～15 及 code/exp_lib.py。", 10, MUTED)

    page = 4
    for exp in EXPERIMENTS:
        sop_page(prs, exp, page, total, doc)
        page += 1
        result_page(prs, f'EXP-{exp["num"]}｜{exp["title"]}', "逐个实验｜结果与回应", page, total,
                    exp["figure"], exp["key"], exp["interpretation"], exp["answer"],
                    f'{exp["slug"]}；{exp["outputs"]}', doc)
        page += 1
    for item in ANOMALIES:
        result_page(prs, f'异常轨迹｜任务 {item["task"]} sid={item["sid"]}', "异常轨迹", page, total,
                    item["figure"], item["key"], item["interpretation"],
                    "先核查设备、标签和结束边界，不能只归因于模型结构。",
                    "SYNTHESIS 原始轨迹与 make_figures.py。", doc)
        page += 1
    result_page(prs, "对照｜验证集与历史开发集", "跨实验对照", page, total,
                "SYNTHESIS/figures/01_val_vs_development_scatter.png",
                "任务 1 验证选 RandomForest，历史开发却是 ExtraTrees 更好；对角线上方表示后期误差更大。",
                "模型排序随时期变化，单次验证不能替代跨期验证。",
                "验证期表现好不能成为换模的充分条件。", "EXP-15 双期结果。", doc)
    page += 1
    result_page(prs, "对照｜滚动切分稳定性", "跨实验对照", page, total,
                "SYNTHESIS/figures/02_rolling_delta_forest.png",
                "任务 2 三个切分均为负差值；任务 1 只有原切分为负；任务 3 队列与基线变化。",
                "负值表示 ExtraTrees 更好。任务 3 的 −5.91 不能与其他切分直接比较。",
                "任务 2 最稳定，任务 1/3 需要更多前向证据。", "EXP-06 与 SYNTHESIS。", doc)
    page += 1
    two_figure_page(prs, "对照｜因果负荷与 PLS 都没有跨期兑现", page, total,
                    "SYNTHESIS/figures/05_causal_load_two_periods.png",
                    "SYNTHESIS/figures/06b_pca_pls_development.png",
                    "因果负荷验证改善 0.110，开发仅 0.036；PLS_8 验证更好，开发未复现。",
                    "特征有效必须跨期复现，当前保留手工锁定特征。", "EXP-10 与 EXP-14。", doc)
    page += 1
    two_figure_page(prs, "对照｜样本覆盖与模型成本必须一起解释", page, total,
                    "SYNTHESIS/figures/04_split_coverage.png",
                    "SYNTHESIS/figures/08_accuracy_time_size.png",
                    "任务 3 为 4/16/40 场且队列不同；HistGB 文件更小，但训练更慢且未滚动复核。",
                    "训练秒数不等于部署延迟；精度跨期成立后再比较成本。", "EXP-06 与 EXP-15。", doc)
    page += 1

    slide = blank(prs)
    header(slide, "下一分钟口径", "h=1｜把下一分钟从 30 步平均里拆出来", doc, page, total)
    add_table(slide, 0.67, 1.3, 12.0, 3.2, [
        ["任务", "模型 h=1", "persistence h=1", "同点集模型／persistence", "模型 30 步"],
        ["1", "12.66", "18.14", "9.67／18.50", "9.57"],
        ["2", "8.26", "8.30", "7.97／7.27", "11.37"],
        ["3", "9.73", "9.25", "9.73／9.25", "15.64"],
    ], [1.3, 2.0, 2.6, 3.6, 2.5], 13)
    add_text(slide, 0.67, 4.7, 12.0, 1.6,
             "practical 与 intersection 不能交叉比较。任务 2 在 practical 上 h=1 几乎打平，同点集上仍落后约 0.7 bpm，且模型偏高、persistence 偏低。任务 1 的 h=1 主对照是历史开练曲线 11.78。任务 3 仅 4 场，只作描述。不要以全面打败 previous_minute 为目标。",
             14, INK)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：EXP-02／EXP-03 历史开发逐点与 by_step 表。", 10, MUTED)
    page += 1

    slide = blank(prs)
    header(slide, "Day 2 边界", "Day 2｜门槛、契约和负结果已经完成，训练尚未开始", doc, page, total)
    add_table(slide, 0.67, 1.3, 12.0, 3.8, [
        ["问题", "当前回答", "证据"],
        ["任务 1 稳定了吗？", "没有", "回退 6／12 个月差历史曲线 0.26／0.86"],
        ["任务 3 能调参吗？", "不能", "主分析 4 场；58% 会话 15 分钟内再锻炼"],
        ["新 A–E 能构造吗？", "能", "契约通过；窗口 239／5364／204"],
        ["MLP 超过 ExtraTrees 吗？", "没有", "验证 10.03／11.67 vs 9.78"],
        ["旧 A–E 能替换 X 吗？", "不能", "验证改善未在开发和滚动稳住"],
    ], [3.0, 2.4, 6.6], 13)
    add_text(slide, 0.67, 5.35, 12.0, 1.0, "下一步先做零训练 h=1 差距审计。EXP-17 即使开训，也必须同时报告 h=1、历史曲线门槛，并处理 E 块恒零列。", 15, INK)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：DAY 2 EXP-16／21／22／23 与归档旧 EXP-16。", 10, MUTED)
    page += 1

    slide = blank(prs)
    header(slide, "大结论", "大结论｜当前能回答什么，不能回答什么", doc, page, total)
    add_table(slide, 0.67, 1.3, 12.0, 4.5, [
        ["初始问题", "当前结论", "证据"],
        ["基线可信吗？", "可信，可复用", "哈希、样本、归档回读差为 0"],
        ["任务 1 解决了吗？", "没有稳定解决", "仅原切分胜过历史曲线；h=1 仍略差于历史曲线"],
        ["任务 2 解决了吗？", "30 步目前最可靠", "三个切分均优于历史曲线；h=1 与 persistence 近乎打平"],
        ["因果负荷／PLS 有用吗？", "有信号但未兑现", "验证改善未在历史开发复现"],
        ["Huber 未收敛吗？", "已全部收敛", "6 次拟合均低于 8000 次且无 warning"],
        ["任务 3 恢复有效吗？", "未解决", "仅 4 场，结束边界仍待审计"],
        ["能上线吗？", "不能", "缺独立前向确认、区间、监控和回退"],
    ], [2.6, 2.6, 6.8], 12)
    add_text(slide, 0.67, 6.05, 12.0, 0.4, "当前工程决策：任务 2 保留 ExtraTrees；任务 1 继续以历史开练曲线为强基线；任务 3 不宣称有效。", 14, GREEN, True)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：EXP-00～15、SYNTHESIS 与 DAY 2。", 10, MUTED)
    page += 1

    slide = blank(prs)
    header(slide, "下一轮实验计划", "PLAN TO-DO｜先补下一分钟与数据边界", doc, page, total)
    add_table(slide, 0.67, 1.35, 12.0, 4.0, [
        ["优先级", "实验", "通过与失败分支"],
        ["NEXT-00", "零训练 h=1 差距审计", "说不清差距来源时，不开始新特征训练"],
        ["NEXT-01", "设备切换、心率覆盖、会话 GAP 敏感性", "排名随规则翻转则先修样本，不换模"],
        ["NEXT-02", "causal_load、PLS_8、HistGB 同口径滚动复核", "未复现则淘汰候选，不扩大搜索"],
        ["NEXT-03", "任务 1 历史曲线与 ExtraTrees 简单融合", "须同时胜过两者；否则保留简单曲线"],
    ], [1.5, 5.3, 5.2], 13)
    add_text(slide, 0.67, 5.6, 12.0, 0.7, "顺序：h=1 审计 → 数据边界 → 候选滚动复核 → 简单融合。数据边界未通过时，模型结果只作诊断。", 14, ORANGE)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：基于 EXP-04～06、EXP-09～15 与当前 h=1 口径。", 10, MUTED)
    page += 1

    slide = blank(prs)
    header(slide, "下一轮实验计划", "PLAN TO-DO｜任务优化、特征消融与独立确认", doc, page, total)
    add_table(slide, 0.67, 1.3, 12.0, 4.3, [
        ["优先级", "实验", "通过与失败分支"],
        ["NEXT-04", "任务 2 概率区间与实时负荷", "区间覆盖失准或点预测退化则保留点模型并重新校准"],
        ["NEXT-05", "任务 3 结束确认与恢复曲线", "样本不足时输出不可判定，不强行排名"],
        ["NEXT-06", "h=1 审计后再决定是否开新 A–E 单块消融", "验证改善未跨期复现则保留锁定特征"],
        ["NEXT-07", "简单方案通过后再做 TCN／NHITS 等对照", "不能超过强基线则记录负结果并停止扩模"],
        ["NEXT-08", "独立前向确认与工程交接", "冻结 schema、特征、种子、模型和阈值，只评估一次"],
    ], [1.5, 5.0, 5.5], 12)
    add_text(slide, 0.67, 5.85, 12.0, 0.5, "最终发布门槛：独立前向数据复现任务 2 优势；任务 1/3 未达门槛则保留简单基线或标记未解决。", 14, GREEN, True)
    add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：后续实验协议与当前未决问题。", 10, MUTED)
    assert len(prs.slides) == total, (len(prs.slides), page)
    out = REPORT / "P001_实验闭环与稳健性评估_v2.pptx"
    prs.save(out)
    (REPORT / "_v2_technical" / out.name).write_bytes(out.read_bytes())
    return {"file": out.name, "pages": total}


def pretty_name(name):
    mapping = {
        "mae": "逐步 MAE", "hr_quantiles": "心率分位轨迹", "mae_by_seed": "三种子逐步 MAE",
        "val_mae_256": "256 棵逐步 MAE", "rolling_mae": "滚动切分 MAE",
        "mae_by_step": "逐步 MAE 对照", "validation_mae": "验证候选 MAE",
        "rolling_delta": "滚动 ΔMAE", "development_mae_by_step": "历史开发逐步 MAE",
        "task_1_mae_by_step": "七模型逐步 MAE", "task_2_mae_by_step": "七模型逐步 MAE",
        "task_3_mae_by_step": "七模型逐步 MAE",
    }
    return mapping.get(name, name.replace("_", " "))


def build_atlas():
    prs = new_prs()
    total = 129
    doc = "P001 全图集｜2026-12-23"
    cover(prs, "EXP-00～15 与 SYNTHESIS 全图集", "一页一图｜按实验顺序组织｜一句结果解读",
          "共 128 张最新结果图。逐步 MAE 图需同时读第 1 步，不能只看 30 步平均。",
          "图片已独立重跑并核对来源｜2026-12-23",
          "SYNTHESIS/figures/09_tuning_decision.png")
    figures = []
    for exp in EXPERIMENTS:
        figures.extend(sorted((DAY1 / exp["slug"]).glob("**/*.png")))
    figures.extend(sorted((DAY1 / "SYNTHESIS").glob("figures/*.png")))
    assert len(figures) == 128, len(figures)
    manifest = []
    for index, figure in enumerate(figures, start=2):
        rel = figure.relative_to(DAY1).as_posix()
        exp_name = figure.parts[figure.parts.index("DAY 1") + 1] if "DAY 1" in figure.parts else figure.parent.name
        caption = caption_for(rel)
        slide = blank(prs)
        header(slide, "全图集｜一页一图", f"{exp_name}｜{pretty_name(figure.stem)}", doc, index, total)
        add_picture_fit(slide, rel, 0.5, 1.25, 12.3, 4.7)
        add_text(slide, 0.75, 6.1, 11.8, 0.5, caption, 14, INK)
        add_text(slide, 0.67, 6.7, 12.0, 0.22, "来源：" + rel, 10, MUTED)
        manifest.append({"page": index, "figure": rel, "caption": caption})
    (HERE / "figure_atlas_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    assert len(prs.slides) == total, len(prs.slides)
    out = REPORT / "P001_EXP00-15_SYNTHESIS_图集.pptx"
    prs.save(out)
    (REPORT / "_figure_atlas" / out.name).write_bytes(out.read_bytes())
    return {"file": out.name, "pages": total, "figures": 128}


if __name__ == "__main__":
    summary = {"simple": build_simple(), "technical": build_technical(), "atlas": build_atlas()}
    (HERE / "pptx_build_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
