from pathlib import Path
import json
import shutil
import sys
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from experiment_content import EXPERIMENTS, ANOMALIES
from figure_captions import caption_for

DAY1 = HERE.parents[1]
REPORT = HERE.parent
BG, INK, GREEN, ORANGE, MUTED, LINE, SOFT, WHITE, BLUE = (
    '$bg', '$ink', '$green', '$orange', '$muted', '$line', '$soft', '$white', '$blue'
)
FONT = {'latin': 'Liter', 'ea': 'MiSans'}


def fill(color):
    return {'type': 'solid', 'color': color}


def tx(eid, x, y, w, h, text, size=14, color=INK, bold=False, align='left', valign='top', lh=1.25, wrap=True):
    return {'elementId': eid, 'elementType': 'text', 'bounds': [x, y, w, h],
            'content': {'text': str(text), 'fontSize': size, 'color': color, 'bold': bold,
                        'fontFamily': FONT, 'lineHeight': lh, 'align': [align, valign], 'wrap': wrap}}


def line(eid, x, y, w, h=1, color=LINE, width=1):
    return {'elementId': eid, 'elementType': 'line', 'bounds': [x, y, w, h], 'viewBox': [w, h],
            'points': f'0,0 {w},{h}', 'curve': 'sharp', 'border': {'style': 'solid', 'width': width, 'color': color}}


def rect(eid, x, y, w, h, color=SOFT, border=LINE):
    data = {'elementId': eid, 'elementType': 'shape', 'bounds': [x, y, w, h],
            'shapeName': 'rect', 'fill': fill(color)}
    if border:
        data['border'] = {'style': 'solid', 'width': .7, 'color': border}
    return data


def table(eid, x, y, w, h, rows, widths, size=11):
    widths = [v / sum(widths) for v in widths]
    cooked = []
    for row in rows:
        cooked.append([
            {'text': str(value), 'fontSize': size, 'fontFamily': FONT, 'lineHeight': 1.1,
             'align': ['left' if c == 0 else 'center', 'middle']}
            for c, value in enumerate(row)
        ])
    return {'elementId': eid, 'elementType': 'table', 'bounds': [x, y, w, h],
            'columnWidths': widths, 'rowHeights': [1 / len(rows)] * len(rows), 'rows': cooked,
            'style': {'cellStyle': {'fill': fill(BG), 'border': {'style': 'solid', 'width': .5, 'color': LINE}},
                      'firstRowStyle': {'fill': fill(GREEN), 'color': WHITE, 'bold': True},
                      'bodyStyles': [{'fill': fill(BG)}, {'fill': fill(WHITE)}]}}


class Deck:
    def __init__(self, main_path, title):
        self.main_path = Path(main_path)
        self.title = title
        self.asset = self.main_path.parent / 'assets'
        self.pages_dir = self.asset / 'pages'
        self.media_dir = self.asset / 'media'
        self.pages_dir.mkdir(parents=True, exist_ok=True)
        self.media_dir.mkdir(parents=True, exist_ok=True)
        self.pages = []
        self.media_count = 0

    def image(self, source_rel):
        source = DAY1 / source_rel
        if not source.is_file():
            raise FileNotFoundError(source)
        self.media_count += 1
        target = self.media_dir / f'{self.media_count:03d}{source.suffix.lower()}'
        shutil.copy2(source, target)
        return f'assets/media/{target.name}'

    def image_element(self, eid, x, y, w, h, source_rel):
        return {'elementId': eid, 'elementType': 'image', 'bounds': [x, y, w, h],
                'src': self.image(source_rel), 'fit': {'mode': 'contain'}}

    def add(self, elements, page_type='content'):
        number = len(self.pages) + 1
        rel = f'assets/pages/page-{number:03d}.page'
        data = {'pageType': page_type, 'background': fill(BG), 'elements': elements}
        (self.main_path.parent / rel).write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding='utf-8')
        self.pages.append(rel)

    def finish(self):
        data = {
            'version': 'v2', 'title': self.title, 'size': [960, 540],
            'theme': {'colors': {
                'bg': '#F7F5F0', 'ink': '#202622', 'green': '#1F5A4C', 'orange': '#C76435',
                'muted': '#737970', 'line': '#D5D8D0', 'soft': '#ECEFE8', 'white': '#FFFFFF',
                'blue': '#1872B6',
            }},
            'pages': self.pages,
        }
        self.main_path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding='utf-8')
        return {'pptd': str(self.main_path.relative_to(REPORT)), 'pages': len(self.pages), 'media': self.media_count}


def base(title, section, page, total, doc):
    return [
        tx('section', 48, 16, 760, 15, section, size=9.5, color=GREEN, bold=True, wrap=False),
        tx('title', 48, 39, 864, 46, title, size=24, bold=True, lh=1.12),
        line('title-rule', 48, 96, 864, 1, GREEN, 1.4),
        line('footer-rule', 48, 512, 864, 1, LINE, .6),
        tx('doc', 48, 519, 680, 11, doc, size=8, color=MUTED, wrap=False),
        tx('page', 850, 519, 62, 11, f'{page:02d} / {total}', size=8, color=MUTED, align='right', wrap=False),
    ]


def source(text):
    return tx('source', 48, 496, 864, 12, '来源：' + text, size=8.2, color=MUTED, wrap=False)


def cover(deck, title, subtitle, status, version, figure):
    deck.add([
        tx('eyebrow', 58, 40, 800, 18, 'P001  /  EXPERIMENT RESULTS & EVIDENCE', size=10, color=GREEN, bold=True, wrap=False),
        line('cover-rule', 58, 73, 92, 1, ORANGE, 4),
        tx('cover-title', 58, 108, 820, 55, title, size=35, bold=True, wrap=False),
        tx('cover-subtitle', 58, 178, 800, 32, subtitle, size=20, color=GREEN, bold=True),
        tx('cover-status', 58, 242, 420, 85, status, size=16, color=INK, lh=1.4),
        deck.image_element('cover-image', 500, 245, 410, 210, figure),
        tx('cover-version', 58, 474, 700, 16, version, size=10, color=MUTED, wrap=False),
    ], page_type='cover')


def experiment_sop(deck, exp, page, total):
    elements = base(f'EXP-{exp["num"]}｜{exp["title"]}', '逐个实验｜设置与代码 SOP', page, total,
                    'P001 实验闭环与稳健性评估 v2｜2026-12-23')
    elements += [
        tx('question', 48, 110, 864, 26, exp['question'], size=14, color=GREEN, bold=True),
        tx('inputs-label', 48, 151, 290, 18, '输入文件／对象', size=11, color=GREEN, bold=True),
        tx('inputs', 48, 175, 300, 48, exp['inputs'], size=12.5, lh=1.3),
        tx('outputs-label', 48, 236, 290, 18, '输出文件／产物', size=11, color=GREEN, bold=True),
        tx('outputs', 48, 260, 300, 65, exp['outputs'], size=12.5, lh=1.3),
        tx('scripts-label', 48, 340, 290, 18, '核心脚本与共享函数', size=11, color=GREEN, bold=True),
        tx('scripts', 48, 364, 300, 58, exp['script'], size=12.5, lh=1.3),
        tx('flow-title', 390, 119, 500, 18, '代码功能块与交互', size=11, color=GREEN, bold=True),
    ]
    for i, text in enumerate(exp['steps']):
        y = 150 + i * 80
        elements += [rect(f'flow-{i}', 390, y, 520, 58, SOFT if i % 2 == 0 else WHITE),
                     tx(f'flow-label-{i}', 403, y + 8, 490, 18, f'{i + 1:02d}｜{text}', size=12.5, bold=True, lh=1.15)]
        if i < 3:
            elements.append(line(f'flow-line-{i}', 650, y + 58, 1, 22, GREEN, 1.2))
    elements += [
        tx('control', 390, 474, 520, 18, '输入 → 处理 → 输出 → 结果校验；失败则停止，不跳过错误。', size=10.5, color=MUTED),
        source(f'{exp["slug"]}；{exp["outputs"]}'),
    ]
    deck.add(elements)


def result_page(deck, title, section, page, total, figure, key, interpretation, answer, src, simple=False):
    doc = 'P001 简易汇报 v2｜2026-12-23' if simple else 'P001 实验闭环与稳健性评估 v2｜2026-12-23'
    elements = base(title, section, page, total, doc)
    if simple:
        elements += [
            deck.image_element('figure', 48, 130, 610, 285, figure),
            line('divider', 675, 135, 1, 280, LINE, .8),
            tx('key-label', 699, 137, 210, 18, '图怎么看', size=11.5, color=GREEN, bold=True),
            tx('key', 699, 166, 213, 105, key, size=14.5, lh=1.3),
            tx('interpretation-label', 699, 286, 210, 18, '怎么优化', size=11.5, color=ORANGE, bold=True),
            tx('interpretation', 699, 315, 213, 100, interpretation, size=14.5, lh=1.3),
            line('answer-rule', 48, 447, 864, 1, GREEN, 1),
            tx('answer', 48, 461, 864, 32, answer, size=16, color=GREEN, bold=True, lh=1.2),
            source(src),
        ]
    else:
        elements += [
            deck.image_element('figure', 48, 124, 610, 310, figure),
            line('divider', 675, 130, 1, 300, LINE, .8),
            tx('key-label', 690, 127, 220, 18, '关键结果', size=11, color=GREEN, bold=True),
            tx('key', 690, 153, 222, 105, key, size=12.8, lh=1.3),
            tx('interpretation-label', 690, 270, 220, 18, '专业解读', size=11, color=ORANGE, bold=True),
            tx('interpretation', 690, 296, 222, 118, interpretation, size=12.2, lh=1.28),
            line('answer-rule', 48, 447, 864, 1, GREEN, 1),
            tx('answer', 48, 461, 864, 32, answer, size=15, color=GREEN, bold=True, lh=1.2),
            source(src),
        ]
    deck.add(elements)


def two_figure_page(deck, title, page, total, figure_a, figure_b, key, answer, src, simple=False):
    doc = 'P001 简易汇报 v2｜2026-12-23' if simple else 'P001 实验闭环与稳健性评估 v2｜2026-12-23'
    elements = base(title, '跨实验对照', page, total, doc)
    elements += [
        deck.image_element('figure-a', 48, 126, 420, 280, figure_a),
        deck.image_element('figure-b', 492, 126, 420, 280, figure_b),
        tx('key', 58, 418, 844, 38, key, size=13.5 if not simple else 15, lh=1.25),
        line('answer-rule', 48, 459, 864, 1, GREEN, 1),
        tx('answer', 48, 470, 864, 24, answer, size=14.5 if not simple else 16, color=GREEN, bold=True),
        source(src),
    ]
    deck.add(elements)


def build_technical():
    deck = Deck(REPORT / '_v2_technical' / 'P001_实验闭环与稳健性评估_v2.pptd', 'P001 实验闭环与稳健性评估 v2')
    total = 45
    cover(deck, '实验闭环与稳健性评估 v2', '设置与 SOP｜最新结果｜证据边界｜PLAN TO-DO',
          '任务 2 跨期证据最稳；任务 1 优势翻转；任务 3 样本与恢复语义未解决。',
          '包含 EXP-00～15 与修正后的 EXP-08／Huber 结果｜2026-12-23',
          'SYNTHESIS/figures/02_rolling_delta_forest.png')
    deck.add(base('实验导览｜先检查设置，再读结果，最后横向比较', '实验导览', 2, total,
                  'P001 实验闭环与稳健性评估 v2｜2026-12-23') + [
        table('guide', 48, 125, 864, 270, [
            ['模块', '页码', '回答的问题'],
            ['EXP-00～02', '04–09', '输入、样本与 v1 是否可信？'],
            ['EXP-03～08', '10–19', '强基线、随机波动、跨期与轻量调参怎样？'],
            ['EXP-09～14', '20–31', '手工特征、负荷、HRR、曲线和降维是否合理？'],
            ['EXP-15', '32–33', '换模型家族是否有真实收益？'],
            ['异常与跨实验对照', '34–42', '最差场次为何失败，结论能否互相印证？'],
            ['结论与 PLAN TO-DO', '43–45', '当前能说什么，下一轮具体做什么？'],
        ], [2.0, 1.0, 4.5], size=11),
        tx('note', 48, 420, 864, 46, 'EXP-07 结果保留在原实验目录，只做导航；EXP-08 已实际完成。每个 EXP 均包含“设置与 SOP”和“结果与回应”。', size=13, color=ORANGE),
        source('EXP-00～15 全部最新结果目录与独立图片复核。'),
    ])
    deck.add(base('共享输入与评价协议｜不同实验必须保持相同比较口径', '实验导览', 3, total,
                  'P001 实验闭环与稳健性评估 v2｜2026-12-23') + [
        table('protocol', 48, 125, 864, 270, [
            ['环节', '共享规则', '为什么重要'],
            ['样本', '同会话窗口与标签不跨集合；任务 3 另用 train_ok／test_ok', '避免同场泄漏'],
            ['特征', '只用预测时点 c 及以前的信息；整场 plan_* 不作实时输入', '保证部署时可用'],
            ['训练', '拟合 y−anchor；会话窗口数与有效标签数共同归一权重', '避免长会话主导'],
            ['指标', '会话等权 MAE 为主；Bias、P90、胜率与覆盖率为辅', '防止均值掩盖难场'],
            ['比较', '验证选型，历史开发只报告；滚动切分检查跨期方向', '避免反向挑模型'],
            ['最终确认', '冻结配置后使用新的前向数据', '历史开发已多轮使用'],
        ], [1.0, 4.4, 2.1], size=10.5),
        tx('note', 48, 420, 864, 42, '共同链路：Samples.extract → features／masks → fit_residual → predict_residual → engine.points → point_metrics。', size=13, color=GREEN),
        source('EXP-01～15 及 code/exp_lib.py。'),
    ])
    page = 4
    for exp in EXPERIMENTS:
        experiment_sop(deck, exp, page, total)
        page += 1
        result_page(deck, f'EXP-{exp["num"]}｜{exp["title"]}', '逐个实验｜结果与回应', page, total,
                    exp['figure'], exp['key'], exp['interpretation'], exp['answer'],
                    f'{exp["slug"]}；{exp["outputs"]}')
        page += 1
    for item in ANOMALIES:
        result_page(deck, f'异常轨迹｜任务 {item["task"]} sid={item["sid"]}', '异常轨迹', page, total,
                    item['figure'], item['key'], item['interpretation'],
                    '先核查设备、标签和结束边界，不能只归因于模型结构。',
                    'SYNTHESIS 原始轨迹与 make_figures.py。')
        page += 1
    result_page(deck, '对照｜验证集与历史开发集', '跨实验对照', page, total,
                'SYNTHESIS/figures/01_val_vs_development_scatter.png',
                '任务 1 验证选 RandomForest，历史开发却是 ExtraTrees 更好；对角线上方表示后期误差更大。',
                '模型排序随时期变化，单次验证不能替代跨期验证。',
                '验证期表现好不能成为换模的充分条件。', 'EXP-15 双期结果。')
    page += 1
    result_page(deck, '对照｜滚动切分稳定性', '跨实验对照', page, total,
                'SYNTHESIS/figures/02_rolling_delta_forest.png',
                '任务 2 三个切分均为负差值；任务 1 只有原切分为负；任务 3 队列与基线变化。',
                '负值表示 ExtraTrees 更好。任务 3 的 −5.91 不能与其他切分直接比较。',
                '任务 2 最稳定，任务 1/3 需要更多前向证据。', 'EXP-06 与 SYNTHESIS。')
    page += 1
    two_figure_page(deck, '对照｜因果负荷与 PLS 都没有跨期兑现', page, total,
                    'SYNTHESIS/figures/05_causal_load_two_periods.png',
                    'SYNTHESIS/figures/06b_pca_pls_development.png',
                    '因果负荷验证改善 0.110，开发仅 0.036；PLS_8 验证更好，开发未复现。',
                    '特征有效必须跨期复现，当前保留手工锁定特征。', 'EXP-10 与 EXP-14。')
    page += 1
    two_figure_page(deck, '对照｜样本覆盖与模型成本必须一起解释', page, total,
                    'SYNTHESIS/figures/04_split_coverage.png',
                    'SYNTHESIS/figures/08_accuracy_time_size.png',
                    '任务 3 为 4/16/40 场且队列不同；HistGB 文件更小，但训练更慢且未滚动复核。',
                    '训练秒数不等于部署延迟；精度跨期成立后再比较成本。', 'EXP-06 与 EXP-15。')
    page += 1
    deck.add(base('大结论｜当前能回答什么，不能回答什么', '大结论', page, total,
                  'P001 实验闭环与稳健性评估 v2｜2026-12-23') + [
        table('summary', 48, 122, 864, 310, [
            ['初始问题', '当前结论', '证据'],
            ['基线可信吗？', '可信，可复用', '哈希、样本、归档回读差为 0'],
            ['任务 1 解决了吗？', '没有稳定解决', '仅原切分胜过历史曲线；EXP-08 只作后续对照'],
            ['任务 2 解决了吗？', '目前最可靠', 'ExtraTrees 三个切分均优于历史曲线'],
            ['因果负荷／PLS 有用吗？', '有信号但未兑现', '验证改善未在历史开发复现'],
            ['Huber 未收敛吗？', '已全部收敛', '6 次拟合均低于 8000 次且无 warning'],
            ['任务 3 恢复有效吗？', '未解决', '仅 4 场，结束边界仍待审计'],
            ['能上线吗？', '不能', '缺独立前向确认、区间、监控和回退'],
        ], [2.0, 1.8, 4.2], size=10.3),
        tx('note', 48, 449, 864, 35, '当前工程决策：任务 2 保留 ExtraTrees；任务 1 继续以历史开练曲线为强基线；任务 3 不宣称有效。', size=13, color=GREEN, bold=True),
        source('EXP-00～15 全部实验与 SYNTHESIS。'),
    ])
    page += 1
    deck.add(base('PLAN TO-DO｜先补数据边界与跨期证据', '下一轮实验计划', page, total,
                  'P001 实验闭环与稳健性评估 v2｜2026-12-23') + [
        table('plan1', 48, 125, 864, 275, [
            ['优先级', '实验', '通过与失败分支'],
            ['NEXT-01', '设备切换、心率覆盖、会话 GAP 敏感性', '排名随规则翻转则先修样本，不换模'],
            ['NEXT-02', 'causal_load、PLS_8、HistGB 同口径滚动复核', '未复现则淘汰候选，不扩大搜索'],
            ['NEXT-03', '任务 1 历史曲线与 ExtraTrees 简单融合', '须同时胜过两者；否则保留简单曲线'],
        ], [1.0, 3.8, 3.3], size=11),
        tx('note', 48, 425, 864, 48, '顺序：数据边界 → 候选滚动复核 → 简单融合。数据边界未通过时，模型结果只作诊断，不作发布依据。', size=13, color=ORANGE),
        source('基于 EXP-04～06、EXP-09～15 的失败分支。'),
    ])
    page += 1
    deck.add(base('PLAN TO-DO｜任务优化、神经对照与独立确认', '下一轮实验计划', page, total,
                  'P001 实验闭环与稳健性评估 v2｜2026-12-23') + [
        table('plan2', 48, 122, 864, 300, [
            ['优先级', '实验', '通过与失败分支'],
            ['NEXT-04', '任务 2 概率区间与实时负荷', '区间覆盖失准或点预测退化则保留点模型并重新校准'],
            ['NEXT-05', '任务 3 结束确认与恢复曲线', '样本不足时输出不可判定，不强行排名'],
            ['NEXT-06', '简单方案通过后再做 TCN／NHITS 等对照', '不能超过强基线则记录负结果并停止扩模'],
            ['NEXT-07', '独立前向确认与工程交接', '冻结 schema、特征、种子、模型和阈值，只评估一次'],
        ], [1.0, 3.4, 4.0], size=10.7),
        tx('note', 48, 445, 864, 40, '最终发布门槛：独立前向数据复现任务 2 优势；任务 1/3 未达门槛则保留简单基线或标记未解决。', size=13, color=GREEN, bold=True),
        source('后续实验协议与当前未决问题。'),
    ])
    assert len(deck.pages) == total, (len(deck.pages), page, total)
    return deck.finish()


def build_simple():
    deck = Deck(REPORT / '_v2_simple' / 'P001_简易汇报_v2.pptd', 'P001 简易汇报 v2')
    total = 28
    cover(deck, '全实验结果与优化方向 v2', '每个实验做了什么｜结果图怎么看｜下一步怎么优化',
          '任务 2 方向最稳；任务 1 原切分赢、跨期翻转；任务 3 样本太少。',
          'EXP-00～15 全覆盖，不展开代码实现｜2026-12-23',
          'SYNTHESIS/figures/02_rolling_delta_forest.png')
    deck.add(base('实验导览｜从基础审计到结果优化，逐项覆盖', '实验导览', 2, total,
                  'P001 简易汇报 v2｜2026-12-23') + [
        table('guide', 48, 125, 864, 270, [
            ['模块', '页码', '本部分回答的问题'],
            ['EXP-00～02', '04–06', '输入、样本和旧模型可信吗？'],
            ['EXP-03～08', '07–12', '强基线、随机波动、跨期与调参结果怎样？'],
            ['EXP-09～14', '13–18', '特征、负荷、HRR、曲线与降维值得改吗？'],
            ['EXP-15', '19', '换模型家族是否有真实收益？'],
            ['异常与跨实验对照', '20–26', '最差场次为何失败，结论能否互相印证？'],
            ['总决策与下一步', '27–28', '保留什么、停止什么、接下来做什么？'],
        ], [2.0, 1.0, 4.5], size=11),
        tx('note', 48, 420, 864, 42, 'EXP-07 已完成强基线裁决，EXP-08 已完成轻量调参；未完成的最终前向确认不作为结果汇报。', size=13, color=ORANGE),
        source('EXP-00～15 全部最新结果目录。'),
    ])
    deck.add(base('评价实验结果时，统一遵守这五条口径', '实验导览', 3, total,
                  'P001 简易汇报 v2｜2026-12-23') + [
        table('rules', 48, 125, 864, 270, [
            ['规则', '通俗解释'],
            ['同会话不跨集合', '避免同一场运动同时进入训练和评估，造成虚高。'],
            ['只用预测时点已知信息', '不能用未来配速、整场统计或尚未结束的日汇总。'],
            ['不只看平均 MAE', '同时看 Bias、P90、逐场胜率、覆盖率和最差场次。'],
            ['验证选型，历史开发只报告', '不能反复用同一批数据挑模型；滚动切分检查跨期效果。'],
            ['最后独立前向确认', '冻结配置后使用 2026-11-16 之后的新数据，不再调参。'],
        ], [2.0, 5.4], size=11),
        tx('note', 48, 420, 864, 35, 'P001 与 W001 样本口径不同，场次数和结论分开汇报。', size=13, color=ORANGE),
        source('EXP-01～15 的统一样本与评估协议。'),
    ])
    page = 4
    for exp in EXPERIMENTS:
        result_page(deck, f'EXP-{exp["num"]}｜{exp["title"]}', '逐项实验结果', page, total,
                    exp['figure'], exp['simple'], exp['optimize'], exp['answer'],
                    f'{exp["slug"]}；{exp["outputs"]}', simple=True)
        page += 1
    for item in ANOMALIES:
        result_page(deck, f'异常 {item["task"]}｜sid={item["sid"]}', '异常场次', page, total,
                    item['figure'], item['key'],
                    '先标记异常设备和边界，再比较剔除／标记／修正三版，不立即删除数据。',
                    '极端误差首先指向数据规则，不能只靠调模型修正。',
                    'SYNTHESIS 原始轨迹与 make_figures.py。', simple=True)
        page += 1
    result_page(deck, '对照 1｜验证期最优，换时期后不一定最优', '跨实验对照', page, total,
                'SYNTHESIS/figures/01_val_vs_development_scatter.png',
                '任务 1 验证选 RandomForest，历史开发却是 ExtraTrees 更好；对角线上方表示后期误差更大。',
                '候选模型必须补滚动切分，历史开发不能反向用于挑模型。',
                '验证集表现好不能成为换模的充分条件。', 'EXP-15 双期结果。', simple=True)
    page += 1
    result_page(deck, '对照 2｜滚动切分：任务 2 的优势最一致', '跨实验对照', page, total,
                'SYNTHESIS/figures/02_rolling_delta_forest.png',
                '任务 2 三个切分均为负差值；任务 1 只有原切分为负；任务 3 队列和基线都变化。',
                '任务 2 继续补统计证据；任务 1 找翻转来源；任务 3 统一恢复队列。',
                '跨期方向一致比单期最低 MAE 更有决策价值。', 'EXP-06 与 SYNTHESIS。', simple=True)
    page += 1
    two_figure_page(deck, '对照 3｜因果负荷与 PLS 都不能直接替换手工特征', page, total,
                    'SYNTHESIS/figures/05_causal_load_two_periods.png',
                    'SYNTHESIS/figures/06b_pca_pls_development.png',
                    '因果负荷验证改善 0.110，开发仅 0.036；PLS_8 验证更好，开发未复现。',
                    '候选先归档为未兑现结果，只有相同滚动切分复现才重新进入生产候选。',
                    'EXP-10 与 EXP-14。', simple=True)
    page += 1
    two_figure_page(deck, '对照 4｜样本覆盖与模型成本必须一起解释', page, total,
                    'SYNTHESIS/figures/04_split_coverage.png',
                    'SYNTHESIS/figures/08_accuracy_time_size.png',
                    '任务 3 为 4/16/40 场且队列不同；HistGB 文件更小，但训练更慢且未滚动复核。',
                    '训练秒数不等于部署延迟；精度跨期成立后再比较成本。', 'EXP-06 与 EXP-15。', simple=True)
    page += 1
    deck.add(base('总决策｜保留主线、降级弱证据、停止无依据扩展', '总决策', page, total,
                  'P001 简易汇报 v2｜2026-12-23') + [
        table('decision', 48, 120, 864, 310, [
            ['对象', '当前决策', '下一步优化'],
            ['任务 2', '保留当前模型，方向最稳', '锁树数，补逐点明细、区间、胜率与切片'],
            ['任务 1', '收益不稳定', '找翻转来源；EXP-08 候选只作后续对照'],
            ['任务 3', '当前不可结论', '只做队列审计、扩样与前向回测，不调参'],
            ['因果负荷／PLS', '暂不替换', '滚动未复现就归档为负结果'],
            ['HistGB', '候选但未坐实', '补滚动或明确不替换'],
            ['HRR／自动特征工程', '暂停', '先补 HRmax，不扩大自动搜索'],
            ['发布', '暂不上线', '冻结配置后使用新前向数据确认'],
        ], [1.8, 2.1, 4.3], size=10.4),
        tx('note', 48, 449, 864, 36, '核心原则：没有跨期证据就不换生产模型；没有恢复语义就不做恢复调参；没有新数据就不宣称最终完成。', size=13, color=GREEN, bold=True),
        source('EXP-00～15 全部实验。'),
    ])
    page += 1
    deck.add(base('下一步｜先补证据，再决定模型是否值得继续优化', '下一步', page, total,
                  'P001 简易汇报 v2｜2026-12-23') + [
        table('todo', 48, 125, 864, 270, [
            ['优先级', '行动', '验收标准'],
            ['P0｜任务 2', '保存每切分逐点预测与基线明细，补区间、胜率和切片', '三个切分方向一致，多数切片不反向'],
            ['P0｜任务 1', '对照 ExtraTrees、RandomForest、历史曲线与 EXP-08 候选', '解释翻转来源，不用原切分单点宣称提升'],
            ['P1｜异常与任务 3', '标记设备与结束边界，比较剔除／标记／修正三版', '列出 4/16/40 场并统一恢复窗，样本不足则不可判定'],
            ['最终', '冻结特征、模型、基线和切分，使用新前向数据', '只确认一次，不再反复调参'],
        ], [1.3, 4.2, 3.0], size=10.7),
        tx('note', 48, 425, 864, 42, 'P001 与 W001 分开汇报；先补证据，再决定是否扩模。', size=13, color=GREEN, bold=True),
        source('当前失败分支与后续实验顺序。'),
    ])
    assert len(deck.pages) == total, (len(deck.pages), page, total)
    return deck.finish()


def pretty_name(name):
    mapping = {
        'mae': '逐步 MAE', 'hr_quantiles': '心率分位轨迹', 'mae_by_seed': '三种子逐步 MAE',
        'val_mae_256': '256 棵逐步 MAE', 'rolling_mae': '滚动切分 MAE',
        'mae_by_step': '逐步 MAE 对照', 'validation_mae': '验证候选 MAE',
        'rolling_delta': '滚动 ΔMAE', 'development_mae_by_step': '历史开发逐步 MAE',
        'task_1_mae_by_step': '七模型逐步 MAE', 'task_2_mae_by_step': '七模型逐步 MAE',
        'task_3_mae_by_step': '七模型逐步 MAE',
    }
    return mapping.get(name, name.replace('_', ' '))


def build_atlas():
    deck = Deck(REPORT / '_figure_atlas' / 'P001_EXP00-15_SYNTHESIS_图集.pptd', 'P001 EXP-00～15 与 SYNTHESIS 全图集')
    cover(deck, 'EXP-00～15 与 SYNTHESIS 全图集', '一页一图｜按实验顺序组织｜一句结果解读',
          '共 128 张最新结果图；87 张独立重跑后逐像素一致，其余为字体与排版差异。',
          '图片已独立重跑并核对来源｜2026-12-23',
          'SYNTHESIS/figures/09_tuning_decision.png')
    figures = []
    for exp in EXPERIMENTS:
        folder = DAY1 / exp['slug']
        figures.extend(sorted(folder.glob('**/*.png')))
    figures.extend(sorted((DAY1 / 'SYNTHESIS').glob('figures/*.png')))
    assert len(figures) == 128, len(figures)
    manifest = []
    for index, figure in enumerate(figures, start=2):
        rel = figure.relative_to(DAY1).as_posix()
        exp_name = figure.parts[figure.parts.index('DAY 1') + 1] if 'DAY 1' in figure.parts else figure.parent.name
        caption = caption_for(rel)
        title = f'{exp_name}｜{pretty_name(figure.stem)}'
        elements = base(title, '全图集｜一页一图', index, 129, 'P001 全图集｜2026-12-23')
        elements += [
            deck.image_element('figure', 35, 105, 890, 350, rel),
            tx('caption', 55, 462, 850, 32, caption, size=13.2, color=INK, lh=1.22),
            source(rel),
        ]
        deck.add(elements)
        manifest.append({'page': index, 'figure': rel, 'caption': caption})
    (HERE / 'figure_atlas_manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    assert len(deck.pages) == 129
    return deck.finish()


if __name__ == '__main__':
    summary = {
        'technical': build_technical(),
        'simple': build_simple(),
        'atlas': build_atlas(),
    }
    (HERE / 'build_summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=2))
