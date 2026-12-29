"""Race-agnostic, user-facing pre/in/post-race panels for both P002 routes."""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

INK = '#202622'
MUTED = '#66716B'
GREEN = '#1F5A4C'
ORANGE = '#C76435'
BLUE = '#426B78'
PAPER = '#FBFAF7'
PALE_GREEN = '#EAF2EE'
PALE_ORANGE = '#F8EEE8'
PALE_BLUE = '#EBF1F3'
GRID = '#DDE2DE'


def _header(fig, title, subtitle, status, planned=False):
    fig.text(.035, .965, title, fontsize=22, color=INK, fontweight='bold', va='top')
    fig.text(.035, .916, subtitle, fontsize=11.5, color=MUTED, va='top')
    fig.text(
        .91, .955, status, ha='center', va='center', fontsize=11.5,
        color=ORANGE if planned else GREEN, fontweight='bold',
        bbox=dict(boxstyle='round,pad=.55', facecolor=PALE_ORANGE if planned else PALE_GREEN, edgecolor='none'),
    )


def _footer(fig, text):
    fig.text(.035, .018, text, fontsize=10.5, color=MUTED, va='bottom')


def _table(ax, rows, widths=(.19, .32, .31, .18)):
    """Draw a compact four-column user-panel table; text wraps explicitly."""
    ax.axis('off')
    headers = ['面板环节', '输入数据', '计算／操作', '用户看到／研究边界']
    left, top, header_h, row_h = 0.0, 1.0, .19, .81 / len(rows)
    xs = np.cumsum((0,) + widths)
    for j, header in enumerate(headers):
        ax.add_patch(plt.Rectangle((xs[j], top - header_h), widths[j], header_h,
                                   facecolor=BLUE, edgecolor='white', lw=1.2, transform=ax.transAxes))
        ax.text((xs[j] + xs[j + 1]) / 2, top - header_h / 2, header,
                ha='center', va='center', color='white', fontsize=11.2,
                fontweight='bold', transform=ax.transAxes)
    for i, row in enumerate(rows):
        y = top - header_h - (i + 1) * row_h
        fill = PAPER if i % 2 == 0 else '#F2F5F2'
        for j, value in enumerate(row):
            ax.add_patch(plt.Rectangle((xs[j], y), widths[j], row_h,
                                       facecolor=fill, edgecolor=GRID, lw=.8, transform=ax.transAxes))
            ax.text(xs[j] + .012, y + row_h / 2, value,
                    ha='left', va='center', color=INK, fontsize=9.5,
                    linespacing=1.45, transform=ax.transAxes)


def _new_figure(title, subtitle, status, planned=False):
    plt.rcParams['font.sans-serif'] = ['Noto Sans CJK SC', 'Arial Unicode MS', 'SimHei', 'DejaVu Sans']
    fig = plt.figure(figsize=(15, 8.2), facecolor='white')
    _header(fig, title, subtitle, status, planned)
    grid = fig.add_gridspec(
        2, 2, width_ratios=(1.65, 1), height_ratios=(1.45, 1),
        left=.055, right=.965, bottom=.105, top=.855, hspace=.38, wspace=.25,
    )
    return fig, grid


def _actual_seconds(pred):
    return pred['official_time_sec'] if 'official_time_sec' in pred else pred['actual_sec']


def _actual_distance(pred):
    return pred['official_actual_distance_km'] if 'official_actual_distance_km' in pred else pred['distance_km']


def _pre_race_panel(out_dir, pred, route, official):
    fig, grid = _new_figure(
        '赛前｜下一场大概能跑多久？',
        f'{route}｜多场历史前向结果＋通用输入／计算／用户输出',
        '历史参考｜全部 15 场',
    )
    ax = fig.add_subplot(grid[0, 0])
    road = pred[pred.role.ne('history_only') & pred.race_family.eq('road')].copy()
    actual_sec = _actual_seconds(road).astype(float)
    reference_sec = road.m1_pred_pace_sec_km * _actual_distance(road)
    x = np.arange(len(road))
    ax.plot(x, actual_sec / 3600, color=INK, marker='o', lw=2.2, ms=6, label='实际完赛')
    ax.plot(x, reference_sec / 3600, color=GREEN, marker='s', lw=2.0, ms=6, label='近3场中位数参考')
    ax.set_xticks(x, road.race_id, rotation=25, ha='right')
    ax.set_ylabel('完赛时间（小时）')
    ax.set_title('多场全马｜历史参考与真实完赛', loc='left', fontsize=13, fontweight='bold')
    ax.legend(frameon=False, loc='upper center', ncol=2, fontsize=10)
    ax.grid(axis='y', alpha=.25)
    ax.spines[['top', 'right']].set_visible(False)

    ax = fig.add_subplot(grid[0, 1])
    errors, labels, counts = [], [], []
    for family, label in [('road', '全马'), ('trail', '越野')]:
        z = pred[pred.role.ne('history_only') & pred.race_family.eq(family)]
        error_min = (z.m1_pred_pace_sec_km - z.actual_pace_sec_km).abs() * _actual_distance(z) / 60
        errors.append(float(error_min.mean()))
        labels.append(label)
        counts.append(len(z))
    bars = ax.bar(labels, errors, color=[GREEN, ORANGE], width=.52)
    for bar, value, count in zip(bars, errors, counts):
        ax.text(bar.get_x() + bar.get_width() / 2, value + max(errors) * .035,
                f'{value:.1f} 分钟\n{count} 场', ha='center', va='bottom', fontsize=11)
    ax.set_ylim(0, max(errors) * 1.30)
    ax.set_ylabel('平均绝对完赛偏差（分钟）')
    ax.set_title('近3场中位数参考｜按各场距离换算', loc='left', fontsize=13, fontweight='bold')
    ax.grid(axis='y', alpha=.25)
    ax.spines[['top', 'right']].set_visible(False)

    date_text = '官方日期统一排序' if official else '证书日期；3 场仅用 TCX 辅助排序'
    distance_text = '官方实际距离' if official else '证书组别距离'
    _table(fig.add_subplot(grid[1, :]), [
        ('历史记录', f'以往净成绩＋{distance_text}\n{date_text}',
         '全部 15 场进入统一数据框架\n按时间顺序读取历史', '历史赛事清单\n成绩与数据来源'),
        ('同类筛选', '当前赛事日期与项目类型',
         '只取当前场之前的同项目历史\n全马／半马／越野不混算', '可用的历史场数\n历史不足时不出预测'),
        ('历史参考', '上一场配速；近 3 场配速',
         '近 3 场取中位数\n预计完赛＝参考配速×目标距离', '参考配速｜预计完赛\n历史波动与证据等级'),
        ('前向评估', '逐场预测与赛后实际成绩',
         '至少 3 场历史后开始评估\n最后 1 场冻结为最终测试', '多场平均偏差｜单场快慢\n半马仅入历史库'),
    ])
    _footer(fig, '读图：偏差是既有前向样本的历史结果，不是下一场误差保证；越野赛道差异大，不能沿用全马精度。')
    fig.savefig(out_dir / 'model_pre_race_structure.png', dpi=160, facecolor='white')
    plt.close(fig)


def _in_race_panel(out_dir, route, official):
    summary = pd.read_csv(Path(out_dir).parent / 'in_race_summary.csv')
    overall = summary[summary.scope.eq('overall')]
    fig, grid = _new_figure(
        '赛中｜预计何时完赛，关门余量多少？',
        f'{route}｜P001 式 as-of 逐公里切分｜8 场全马 TCX，5 场前向验证',
        '已实现｜5 场前向验证',
    )
    ax = fig.add_subplot(grid[0, 0])
    progress = np.array([0, 25, 50, 75, 100])
    ax.plot(progress[:3], progress[:3], color=GREEN, lw=2.4, marker='o')
    ax.plot(progress[2:], progress[2:], color=MUTED, lw=1.8, ls='--', marker='o')
    ax.axvline(50, color=BLUE, ls='--', lw=1.5)
    ax.axvspan(50, 100, color=ORANGE, alpha=.07)
    ax.text(50, 104, '当前 Lap 截点（结构示意）', ha='center', fontsize=10.5, color=BLUE)
    ax.text(74, 38, '右侧为未来赛段\n禁止读取', ha='center', fontsize=12, color=ORANGE)
    ax.text(17, 67, '每完成 1 个 Lap 更新一次\n只用当前及过去赛段', ha='center', fontsize=11, color=GREEN)
    ax.set(xlim=(0, 100), ylim=(0, 112), xlabel='比赛进度（%）', ylabel='允许读取的本场轨迹（%）')
    ax.set_title('信息边界｜1 个 Lap＝1 个预测截点', loc='left', fontsize=13, fontweight='bold')
    ax.grid(alpha=.22)
    ax.spines[['top', 'right']].set_visible(False)

    ax = fig.add_subplot(grid[0, 1])
    method_names = ['累计配速延续', '上一公里配速延续', '近3场历史分段曲线']
    short_names = ['累计配速', '上一公里', '近3场历史曲线']
    values = [float(overall[overall.method.eq(name)].finish_mae_min.iloc[0]) for name in method_names]
    bars = ax.bar(short_names, values, color=[BLUE, ORANGE, GREEN], width=.56)
    for bar, value in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, value + max(values) * .035,
                f'{value:.2f}', ha='center', fontsize=11)
    ax.set_ylim(0, max(values) * 1.28)
    ax.set_ylabel('预计完赛 MAE（分钟）')
    ax.set_title('209 个窗口｜5 场赛事等权', loc='left', fontsize=13, fontweight='bold')
    ax.tick_params(axis='x', rotation=12)
    ax.grid(axis='y', alpha=.25)
    ax.spines[['top', 'right']].set_visible(False)

    cutoff_output = (
        '8 场中 5 场有数值规则；当前窗口覆盖 3 场\n关门余量＝关门时刻−预计完赛'
        if official else '不使用官方关门设置\n关门余量不可计算'
    )
    rows = [
        ('逐公里输入', '8 场全马原始 TCX 的 Lap 元数据\n累计时间、累计距离、上一公里配速',
         '每完成 1 个 Lap 生成一个 as-of 截点\n不读取本场未来 Lap', '当前进度｜当前配速\n可用历史场数'),
        ('质量处理', 'Lap 时长、距离与相邻 Lap 开始时间',
         '杨凌剔除首 1 km 热身\n2 处缺失时长由相邻开始时间相减恢复', '保留完整每公里序列\n不能恢复的字段不补造'),
        ('三种对照', '当前累计／上一公里配速\n近 3 场历史同类赛事',
         '累计配速延续｜上一公里延续\n历史曲线预测下一公里与剩余时间', '下一公里配速｜预计完赛\n按赛事等权计算 MAE'),
        ('用户输出', '当前预测与目标距离\n官方关门时刻（增强路线）',
         cutoff_output, '预计完赛｜下一公里参考\n关门余量或不可用原因'),
    ]
    _table(fig.add_subplot(grid[1, :]), rows)
    _footer(fig, '边界：5 场均属开发期前向验证；窗口不是独立赛事。深圳无 TCX，因此没有赛中独立最终测试；设备用时也不等于官方净计时。')
    fig.savefig(out_dir / 'model_in_race_structure.png', dpi=160, facecolor='white')
    plt.close(fig)


def _post_race_panel(out_dir, pred, route):
    fig, grid = _new_figure(
        '赛后｜比历史参考快或慢多少，下一场怎么更新？',
        f'{route}｜全部评估场的近3场中位数参考复盘＋通用历史更新面板',
        '已实现｜逐场复盘',
    )
    z = pred[pred.role.ne('history_only')].copy()
    error = z.m1_error_pace_sec_km
    x = np.arange(len(z))
    ax = fig.add_subplot(grid[0, 0])
    colors = [GREEN if value > 0 else ORANGE for value in error]
    ax.bar(x, error, color=colors, width=.62)
    ax.axhline(0, color=INK, lw=1)
    ax.set_xticks(x, z.race_id, rotation=35, ha='right')
    ax.set_ylabel('历史参考配速 − 实际配速（秒／公里）')
    ax.set_title('全部评估场｜正值＝实际更快；负值＝实际更慢', loc='left', fontsize=13, fontweight='bold')
    ax.grid(axis='y', alpha=.25)
    ax.spines[['top', 'right']].set_visible(False)

    ax = fig.add_subplot(grid[0, 1])
    faster = int((error > 0).sum())
    slower = int((error < 0).sum())
    bars = ax.barh(['实际更慢', '实际更快'], [slower, faster], color=[ORANGE, GREEN], height=.48)
    for bar, value in zip(bars, [slower, faster]):
        ax.text(value + .10, bar.get_y() + bar.get_height() / 2, f'{value} 场', va='center', fontsize=12)
    ax.set_xlim(0, max(faster, slower) + 1.4)
    ax.set_xlabel('赛事数')
    ax.set_title('近3场中位数参考｜快慢方向汇总', loc='left', fontsize=13, fontweight='bold')
    ax.text(.98, .05, f'共 {len(z)} 场可复盘\n{int(pred.role.eq("history_only").sum())} 场仅作历史储备',
            transform=ax.transAxes, ha='right', va='bottom', fontsize=10.5, color=MUTED)
    ax.grid(axis='x', alpha=.25)
    ax.spines[['top', 'right']].set_visible(False)

    _table(fig.add_subplot(grid[1, :]), [
        ('对齐结果', '赛前历史参考＋本场实际净成绩\n使用同口径实际距离',
         '误差＝参考配速−实际配速\n逐场保留，不只汇报平均值', '本场快／慢方向与幅度\n全部评估场对比'),
        ('历史汇总', '全部前向预测与实际结果',
         '分别汇总全马与越野\n保留平均、方向和最大偏差', '参考通常偏快还是偏慢\n最差单场与证据限制'),
        ('下一场更新', '本场成为新的历史标签',
         '刷新上一场／近 3 场参考\n不反复改写旧预测', '下一场自动使用新增历史\n最终测试保持冻结'),
        ('解释边界', '赛道、爬升、天气等上下文可能缺失',
         '只描述运动表现差异\n不训练“原因分类器”', '不把快慢直接解释为能力变化\n不作训练、伤病或生理因果诊断'),
    ])
    _footer(fig, '读图：全马与越野共用配速单位，但赛道难度不同；快慢复盘用于更新历史参考，不等于证明体能变化。')
    fig.savefig(out_dir / 'model_post_race_structure.png', dpi=160, facecolor='white')
    plt.close(fig)


def make_stage_schematics(out_dir, official):
    """Generate three race-agnostic user panels from each route's own outputs."""
    out_dir = Path(out_dir) / 'figures'
    out_dir.mkdir(parents=True, exist_ok=True)
    pred = pd.read_csv(Path(out_dir).parent / 'baseline_predictions.csv')
    route = 'EXP-02 Raw＋Official' if official else 'EXP-01 Raw-only'
    _pre_race_panel(out_dir, pred, route, official)
    _in_race_panel(out_dir, route, official)
    _post_race_panel(out_dir, pred, route)
