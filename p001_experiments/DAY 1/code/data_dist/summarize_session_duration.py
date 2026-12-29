"""从 P001 原始分钟表统计四档会话跨度分布。"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent
DEFAULT_INPUT = HERE.parents[2] / 'data' / 'data_p001' / 'minute_hr_activity.csv'
DEFAULT_OUTPUT = HERE / 'session_duration_distribution.csv'
GAPS = (1, 3, 5, 10)
WALK, STAND = 5, 13
EXCLUDED = (6, 7, 8, 11, 12, 9999)
SPORT_ORDER = ('登山', '跑步', '骑行', '划船机', '爬楼', '室内单车', '力量训练',
               '自由训练', '徒步', '椭圆机', '户外探险', '水肺潜水', '游泳', '乒乓球',
               '自由潜水', '走路', '站立')
COLUMNS = ('归并间隔（分钟）', '运动类别', '活动分类', '有效运动段数目',
           '运动段<=5分钟数目', '运动段 >5分钟数目', '运动段>10分钟数目',
           '运动段>15分钟数目', '运动段>20分钟数目', '运动段>30分钟数目',
           '运动段中位时长（分钟）', '运动段平均时长（分钟）')


def sessions(minutes, codes, gap):
    if not len(minutes):
        return codes, minutes
    starts = np.flatnonzero(np.r_[True, (np.diff(minutes) != 1) | (np.diff(codes) != 0)])
    ends = np.r_[starts[1:] - 1, len(minutes) - 1]
    join = ((codes[starts[1:]] == codes[ends[:-1]])
            & (minutes[starts[1:]] - minutes[ends[:-1]] - 1 <= gap))
    first = np.flatnonzero(np.r_[True, ~join])
    last = np.r_[first[1:] - 1, len(starts) - 1]
    # 以首末分钟计算跨度，包含内部间隔，不等于实际运动分钟数。
    return codes[starts[first]], minutes[ends[last]] - minutes[starts[first]] + 1


def summarize(input_path):
    fields = ['minute_start_ms', 'sport_type_merged', 'sport_type_merged_cn']
    data = pd.read_csv(input_path, usecols=fields).sort_values('minute_start_ms')
    times = data.minute_start_ms
    if times.isna().any() or (times % 60000 != 0).any() or times.duplicated().any():
        raise ValueError('分钟时间戳必须非空、唯一且按 60000 毫秒对齐。')
    minutes = times.to_numpy(np.int64) // 60000
    codes = data.sport_type_merged.to_numpy(float)
    known = np.isfinite(codes) & ~np.isin(codes, EXCLUDED)
    names_by_code = data.loc[known, fields[1:]].drop_duplicates().set_index(fields[1])[fields[2]]
    if not names_by_code.index.is_unique or names_by_code.isna().any():
        raise ValueError('纳入统计的运动编码必须与非空中文名称一一对应（每个编码一个名称）。')
    names_by_code = names_by_code.replace({'探险模式(户外探险)': '户外探险'})
    nonstand = known & (codes != STAND)
    rows = []
    for gap in GAPS:
        # 站立不阻断其他活动；统计站立自身时，其他已知活动仍会断段。
        sc, spans = sessions(minutes[nonstand], codes[nonstand], gap)
        all_codes, all_spans = sessions(minutes[known], codes[known], gap)
        stand = all_codes == STAND
        sc = np.r_[sc, all_codes[stand]]
        spans = np.r_[spans, all_spans[stand]]
        names = names_by_code.reindex(sc).to_numpy()
        nonexercise = np.isin(sc, (WALK, STAND))
        bins = np.searchsorted([5, 10, 15, 20, 30], spans)
        groups = [('全部运动', '合计', spans > 0), ('小计', '锻炼型', ~nonexercise),
                  ('小计', '非锻炼型', nonexercise)]
        present = set(names)
        order = [name for name in SPORT_ORDER if name in present]
        order.extend(sorted(present - set(order)))
        for name in order:
            mask = names == name
            groups.append((name, '非锻炼型' if nonexercise[mask].all() else '锻炼型', mask))
        for name, category, mask in groups:
            count = np.count_nonzero(mask)
            counts = np.bincount(bins[mask], minlength=6)
            counts[1:] = counts[:0:-1].cumsum()[::-1]
            median = float(np.median(spans[mask])) if count else None
            mean = float(np.mean(spans[mask])) if count else None
            rows.append((gap, name, category, count, *counts, median, mean))
    return pd.DataFrame(rows, columns=COLUMNS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, default=DEFAULT_INPUT, help='原始分钟 CSV 路径')
    parser.add_argument('--output', type=Path, default=DEFAULT_OUTPUT, help='统计结果 CSV 路径')
    args = parser.parse_args()
    if args.output.resolve() == args.input.resolve():
        parser.error('输出路径不能与原始输入相同。')
    result = summarize(args.input)
    result.to_csv(args.output, index=False, encoding='utf-8-sig', float_format='%g')
    print(f'已保存 {len(result)} 行统计：{args.output}')


if __name__ == '__main__':
    main()
